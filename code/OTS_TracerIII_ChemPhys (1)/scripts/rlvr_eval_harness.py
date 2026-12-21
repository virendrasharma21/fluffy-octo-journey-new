#!/usr/bin/env python3
"""RLVR Evaluation Harness — 5-pass multi-tier scorer.

Works for any case folder produced by the RLVR factory.
Requires ANTHROPIC_API_KEY or OPENROUTER_API_KEY for LLM-based passes (1, 2, 4).

Five passes, run in order:

  Pass 1 — FORMULA      : LLM context-aware extraction — finds the model's actual
                           computed value for each equation/step (1 item per LLM call).
  Pass 2 — EXTRACTION   : LLM context-aware check — verifies model cited or avoided
                           the correct exhibit values (1 item per LLM call).
  Pass 3 — CATEGORICAL  : keyword/phrase coverage for edge-case and convention items.
  Pass 4 — LLM JUDGE    : LLM evaluation of prose-quality and boolean constraint items.
  Pass 5 — STRUCTURAL   : check question coverage, formula display, dependency citations.

The output JSON report includes a flat "results" list with per-item model_value,
relative_error_pct, absolute_error, and explanation — consumed by step_3_assemble
to build full_evaluation_package.json.

Usage:
    python scripts/rlvr_eval_harness.py \\
        --case-dir data/rlvr/factory/case_grand_financial_chain_01 \\
        --response data/rlvr/factory/case_grand_financial_chain_01/ideal_response.md \\
        --judge-model claude-opus-4-6 \\
        --verbose

    # Write JSON + markdown reports
    python scripts/rlvr_eval_harness.py \\
        --case-dir data/rlvr/factory/case_3373073ee382 \\
        --response response.txt \\
        --output-report evaluation_report.json \\
        --output-markdown evaluation_report.md
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_JUDGE_MODEL = "claude-3-5-haiku-20241022"
JUDGE_BATCH_SIZE = 10          # LLM judge items per API call
TIMEOUT = 90.0

CATEGORY_LABELS = {
    "content_quality_domain_knowledge": "Domain Knowledge",
    "contextual_reasoning_reflexivity": "Reasoning & Reflexivity",
    "communication_clarity": "Communication",
    "mathematical_computation": "Math Computation",
    "data_extraction_precision": "Data Extraction",
}


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------

@dataclass
class ItemResult:
    item_id: str
    equation_id: str
    check_type: str
    visibility: str
    description: str
    d_c_weight: float
    categories: list[str]
    pass_name: str
    result: str         # "PASS" | "FAIL" | "SKIP" | "WARN"
    detail: str = ""
    score: float = 0.0  # 0.0 or 1.0 (or 0.5 for WARN)
    model_value: float | str | None = None
    relative_error_pct: float = 0.0
    absolute_error: float = 0.0
    explanation: str = ""


@dataclass
class PassReport:
    pass_id: int
    pass_name: str
    items: list[ItemResult] = field(default_factory=list)
    elapsed_sec: float = 0.0

    @property
    def n_pass(self) -> int:
        return sum(1 for i in self.items if i.result == "PASS")

    @property
    def n_fail(self) -> int:
        return sum(1 for i in self.items if i.result == "FAIL")

    @property
    def n_skip(self) -> int:
        return sum(1 for i in self.items if i.result == "SKIP")

    @property
    def n_warn(self) -> int:
        return sum(1 for i in self.items if i.result == "WARN")

    @property
    def score_pct(self) -> float:
        denom = self.n_pass + self.n_fail + self.n_warn
        return (self.n_pass + 0.5 * self.n_warn) / denom * 100 if denom else 0.0

    @property
    def weighted_score(self) -> float:
        w_pass = sum(i.d_c_weight for i in self.items if i.result == "PASS")
        w_warn = sum(i.d_c_weight for i in self.items if i.result == "WARN")
        w_total = sum(i.d_c_weight for i in self.items if i.result in ("PASS", "FAIL", "WARN"))
        return (w_pass + 0.5 * w_warn) / w_total if w_total else 0.0


# ---------------------------------------------------------------------------
# Helpers: number extraction (kept for Pass 5 structural check only)
# ---------------------------------------------------------------------------

_NUM_RE = re.compile(
    r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?"
)


def _parse_llm_json(raw: str) -> dict:
    """Parse JSON from LLM output, tolerating trailing text after the object."""
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
    cleaned = re.sub(r"```\s*$", "", cleaned.strip(), flags=re.MULTILINE)
    cleaned = cleaned.strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass
    # Fallback: extract first balanced {...} block
    depth = 0
    in_string = False
    escape = False
    block_start = -1
    for i, ch in enumerate(cleaned):
        if escape:
            escape = False
            continue
        if ch == '\\' and in_string:
            escape = True
            continue
        if ch == '"' and not escape:
            in_string = not in_string
            continue
        if in_string:
            continue
        if ch == '{':
            if depth == 0:
                block_start = i
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0 and block_start >= 0:
                try:
                    return json.loads(cleaned[block_start:i + 1])
                except json.JSONDecodeError:
                    pass
                block_start = -1
    raise json.JSONDecodeError("no valid JSON object in LLM response", cleaned, 0)


def extract_numbers(text: str) -> list[float]:
    """Extract all numeric tokens from free text."""
    out: list[float] = []
    for m in _NUM_RE.finditer(text):
        raw = m.group().replace(",", "")
        try:
            out.append(float(raw))
        except ValueError:
            pass
    return out


# ---------------------------------------------------------------------------
# Helpers: LLM client
# ---------------------------------------------------------------------------

def _load_dotenv() -> None:
    for cand in [".env", Path(__file__).resolve().parents[1] / ".env"]:
        try:
            for line in Path(cand).read_text().splitlines():
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip())
        except FileNotFoundError:
            pass


def call_judge_llm(system: str, user: str, model: str) -> str:
    _load_dotenv()
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "")
    openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")
    http = httpx.Client(timeout=TIMEOUT)
    try:
        if anthropic_key and "claude" in model:
            resp = http.post(
                ANTHROPIC_URL,
                headers={
                    "x-api-key": anthropic_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": model,
                    "max_tokens": 32768,
                    "temperature": 0.0,
                    "system": system,
                    "messages": [{"role": "user", "content": user}],
                },
            )
            data = resp.json()
            if "error" in data:
                raise ValueError(data["error"].get("message", ""))
            return data["content"][0]["text"]
        elif openrouter_key:
            resp = http.post(
                OPENROUTER_URL,
                headers={
                    "Authorization": f"Bearer {openrouter_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    "max_tokens": 32768,
                    "temperature": 0.0,
                },
            )
            data = resp.json()
            if "error" in data:
                raise ValueError(data["error"].get("message", ""))
            return data["choices"][0]["message"]["content"]
        else:
            raise ValueError("No API key found (ANTHROPIC_API_KEY / OPENROUTER_API_KEY)")
    finally:
        http.close()


# ---------------------------------------------------------------------------
# Pass 1 — FORMULA (context-aware LLM extraction)
# ---------------------------------------------------------------------------

_FORMULA_SYSTEM = """\
You are a precision numeric verifier for financial computation responses.

You receive ONE evaluation item describing an expected computed output for a specific \
equation/step. You also receive the model's full response and the known input values \
that the ground truth engine used for that equation.

Your task:
1. Locate the section of the response where the model addresses the specified equation or step.
2. Identify the model's FINAL COMPUTED VALUE for that specific equation/step — not an \
   intermediate calculation, not an input being restated, not a value from a different step.
3. Report that value as model_value.

IMPORTANT DISTINCTIONS:
- INPUT VALUES (provided in known_inputs) are generally NOT computed outputs. If the \
  matching number equals an input, check whether the model actually performed a computation \
  that produced that value as a result (not just restated the input). A computed output \
  CAN legitimately equal an input value — what matters is whether the model derived it \
  through the equation, not just echoed it.
- Values from DIFFERENT equations/steps are not valid matches for this item.

Return ONLY this JSON (no prose outside):
{
  "item_id": "<the item_id you received>",
  "model_value": <number or null if model did not compute a value for this step>,
  "found_in_context": "<brief quote (max 100 chars) showing where you found the value>",
  "reasoning": "<one sentence explaining what value the model computed and where you found it>"
}

IMPORTANT — UNIT CONVERSIONS: The model may report a value in a different unit \
than expected. Common conversions in finance:
- Decimal ratio vs percentage (0.10 = 10%)
- Decimal vs basis points (0.0050 = 50 bps)
- Per-unit vs per-million (0.000001 = 1 ppm)
- Millions vs raw (5.97 million = 5,970,000)
If the model states a value in a different but equivalent unit, convert it back \
to the expected unit before reporting model_value. For example, if expected is \
0.0385 and the model writes "3.85%", report model_value as 0.0385.

Your job is ONLY to extract the model's computed value. Do NOT judge pass/fail — \
that will be computed separately using the tolerance formula.
"""


def _compute_error_metrics(
    expected: float, model_value: float | None,
) -> tuple[float, float]:
    """Return (relative_error_pct, absolute_error)."""
    if model_value is None:
        return 0.0, 0.0
    try:
        mv = float(model_value)
    except (TypeError, ValueError):
        return 0.0, 0.0
    abs_err = abs(mv - expected)
    if expected != 0:
        rel_err = abs((mv - expected)/expected) * 100 # in percent values
    elif (expected == 0) & (mv != 0):
        rel_err = 10**10
    else:
        rel_err = 0.
    return round(rel_err, 8), round(abs_err, 10)


def pass1_formula(
    rubric_items: list[dict],
    response: str,
    gt: dict,
    model: str,
    verbose: bool,
) -> PassReport:
    """Context-aware formula verification via LLM — one item per call."""
    t0 = time.time()
    report = PassReport(pass_id=1, pass_name="Formula Verification")

    # Build GT step lookup
    gt_step_lookup: dict[str, dict] = {}
    for step in gt.get("steps", []):
        gt_step_lookup[step.get("equation_id", "")] = step

    for item in rubric_items:
        if item["check_type"] != "formula":
            continue

        expected = item.get("expected")
        tolerance = item.get("tolerance", 1e-4)
        item_id = item["item_id"]
        desc = item.get("description", "")
        vis = item.get("visibility", "stated")
        eq_id = item.get("equation_id", "")
        weight = item.get("d_c_weight", 1.0)
        cats = item.get("categories", [])

        # Boolean implicit constraint items — defer to Pass 4 (LLM judge)
        if isinstance(expected, bool):
            report.items.append(ItemResult(
                item_id=item_id, equation_id=eq_id, check_type="formula",
                visibility=vis, description=desc, d_c_weight=weight, categories=cats,
                pass_name="Formula", result="SKIP",
                detail="boolean constraint — deferred to Pass 4 (LLM judge)",
                score=0.0,
            ))
            continue

        if expected is None or (isinstance(expected, float) and (math.isnan(expected) or math.isinf(expected))):
            report.items.append(ItemResult(
                item_id=item_id, equation_id=eq_id, check_type="formula",
                visibility=vis, description=desc, d_c_weight=weight, categories=cats,
                pass_name="Formula", result="SKIP", detail="expected is None/nan/inf",
            ))
            continue

        # Build per-item user prompt with GT inputs context
        gt_step = gt_step_lookup.get(eq_id, {})
        inputs_used = gt_step.get("inputs_used", {})
        inputs_str = "\n".join(f"  {k} = {v}" for k, v in inputs_used.items()) if inputs_used else "  (unknown)"

        user_msg = (
            f"## Model Response\n\n{response}\n\n---\n\n"
            f"## Item to Verify\n\n"
            f"- item_id: {item_id}\n"
            f"- equation_id: {eq_id}\n"
            f"- description: {desc}\n"
            f"- expected_value: {expected}\n"
            f"- tolerance: {tolerance}\n"
            f"\nKnown INPUT values for this equation (these are NOT computed outputs):\n"
            f"{inputs_str}\n\n"
            f"Find the model's COMPUTED OUTPUT for this equation and return the JSON verdict."
        )

        if verbose:
            print(f"    Pass 1: verifying {item_id} ({eq_id})")

        try:
            raw = call_judge_llm(_FORMULA_SYSTEM, user_msg, model)
            parsed = _parse_llm_json(raw)

            mv = parsed.get("model_value")
            reasoning = parsed.get("reasoning", "")
            context_quote = parsed.get("found_in_context", "")

            # Compute PASS/FAIL from tolerance formula — don't trust LLM verdict
            rel_err, abs_err = _compute_error_metrics(float(expected), mv)
            if mv is not None:
                try:
                    denom = max(abs(float(expected)), 1e-10)
                    within_tol = abs(float(mv) - float(expected)) / denom < tolerance
                except (TypeError, ValueError):
                    within_tol = False
                result = "PASS" if within_tol else "FAIL"
            else:
                result = "FAIL"

            report.items.append(ItemResult(
                item_id=item_id, equation_id=eq_id, check_type="formula",
                visibility=vis, description=desc, d_c_weight=weight, categories=cats,
                pass_name="Formula",
                result=result,
                detail=f"expected={expected} model={mv} rel_err={rel_err}% context={context_quote[:80]}",
                score=1.0 if result == "PASS" else 0.0,
                model_value=mv,
                relative_error_pct=rel_err,
                absolute_error=abs_err,
                explanation=reasoning,
            ))
        except Exception as e:
            if verbose:
                print(f"    Pass 1: {item_id} error — {e}")
            report.items.append(ItemResult(
                item_id=item_id, equation_id=eq_id, check_type="formula",
                visibility=vis, description=desc, d_c_weight=weight, categories=cats,
                pass_name="Formula", result="FAIL",
                detail=f"LLM extraction failed: {e}",
                score=0.0,
                explanation=f"API error: {e}",
            ))

    report.elapsed_sec = time.time() - t0
    return report


# ---------------------------------------------------------------------------
# Pass 2 — EXTRACTION
# ---------------------------------------------------------------------------

_EXTRACTION_SYSTEM = """\
You are a precision extraction verifier for financial computation responses.

You receive ONE evaluation item that checks whether the model correctly cited, used, \
or avoided specific values or variables from the case exhibits.

Your task:
1. Read the model's full response.
2. Based on the item description, determine whether the model correctly handled the \
   extraction requirement — e.g., used the correct variable instead of a confusable one, \
   cited the correct exhibit value, or avoided a trap value.
3. If the item has an expected numeric value, find whether the model used that specific \
   value in the correct context (not just anywhere in the response).

Return ONLY this JSON (no prose outside):
{
  "item_id": "<the item_id you received>",
  "model_value": <the value the model actually used, or null if not found>,
  "found_in_context": "<brief quote (max 100 chars) showing where>",
  "result": "PASS or FAIL",
  "reasoning": "<one sentence explaining your verdict>"
}

Verdict rules:
- PASS: the model correctly satisfied the extraction criterion described in the item.
- FAIL: the model used a wrong value, a confusable variable, or failed to cite the required value.
"""


def pass2_extraction(
    rubric_items: list[dict],
    response: str,
    gt: dict,
    model: str,
    verbose: bool,
) -> PassReport:
    """LLM-based verification that the model cited/avoided correct exhibit values."""
    t0 = time.time()
    report = PassReport(pass_id=2, pass_name="Extraction Verification")

    for item in rubric_items:
        if item["check_type"] not in ("extraction", "chart_extraction"):
            continue

        item_id = item["item_id"]
        desc = item.get("description", "")
        vis = item.get("visibility", "stated")
        eq_id = item.get("equation_id", "")
        weight = item.get("d_c_weight", 1.0)
        cats = item.get("categories", [])

        user_msg = (
            f"## Model Response\n\n{response}\n\n---\n\n"
            f"## Item to Verify\n\n"
            f"- item_id: {item_id}\n"
            f"- equation_id: {eq_id}\n"
            f"- description: {desc}\n"
        )
        exp = item.get("expected")
        if exp is not None:
            user_msg += f"- expected_value: {exp}\n"
            user_msg += f"- tolerance: {item.get('tolerance', 0.0001)}\n"
        user_msg += (
            "\nDetermine whether the model correctly satisfied this extraction "
            "criterion. Return the JSON verdict."
        )

        if verbose:
            print(f"    Pass 2: verifying {item_id}")

        try:
            raw = call_judge_llm(_EXTRACTION_SYSTEM, user_msg, model)
            parsed = _parse_llm_json(raw)

            mv = parsed.get("model_value")
            result = parsed.get("result", "FAIL").upper()
            if result not in ("PASS", "FAIL"):
                result = "FAIL"
            reasoning = parsed.get("reasoning", "")
            context_quote = parsed.get("found_in_context", "")

            rel_err, abs_err = 0.0, 0.0
            if exp is not None and isinstance(exp, (int, float)) and mv is not None:
                try:
                    rel_err, abs_err = _compute_error_metrics(float(exp), float(mv))
                    # Override LLM verdict with programmatic tolerance check
                    tol = item.get("tolerance", 1e-4)
                    denom = max(abs(float(exp)), 1e-10)
                    within_tol = abs(float(mv) - float(exp)) / denom < tol
                    result = "PASS" if within_tol else "FAIL"
                except (TypeError, ValueError):
                    pass

            report.items.append(ItemResult(
                item_id=item_id, equation_id=eq_id, check_type="extraction",
                visibility=vis, description=desc, d_c_weight=weight, categories=cats,
                pass_name="Extraction",
                result=result,
                detail=f"context={context_quote[:100]}",
                score=1.0 if result == "PASS" else 0.0,
                model_value=mv,
                relative_error_pct=rel_err,
                absolute_error=abs_err,
                explanation=reasoning,
            ))
        except Exception as e:
            if verbose:
                print(f"    Pass 2: {item_id} error — {e}")
            report.items.append(ItemResult(
                item_id=item_id, equation_id=eq_id, check_type="extraction",
                visibility=vis, description=desc, d_c_weight=weight, categories=cats,
                pass_name="Extraction", result="FAIL",
                detail=f"LLM extraction failed: {e}",
                score=0.0,
                explanation=f"API error: {e}",
            ))

    report.elapsed_sec = time.time() - t0
    return report


# ---------------------------------------------------------------------------
# Pass 3 — CATEGORICAL
# ---------------------------------------------------------------------------

def pass3_categorical(rubric_items: list[dict], response: str, model: str = "") -> PassReport:
    """Keyword/phrase coverage for edge-case and convention items."""
    t0 = time.time()
    report = PassReport(pass_id=3, pass_name="Categorical Coverage")
    resp_lower = response.lower()

    for item in rubric_items:
        if item["check_type"] != "categorical":
            continue

        item_id = item["item_id"]
        desc = item.get("description", "")
        vis = item.get("visibility", "stated")
        eq_id = item.get("equation_id", "")
        weight = item.get("d_c_weight", 1.0)
        cats = item.get("categories", [])

        # Extract meaningful keywords (length > 4, not stopwords)
        _stopwords = {
            # pronouns / determiners
            "about", "which", "their", "these", "those", "there", "other", "every",
            "either", "neither", "itself", "another", "certain", "several", "entire",
            "overall",
            # prepositions
            "above", "after", "along", "among", "based", "below", "before", "between",
            "during", "under", "until", "within", "without", "across", "around",
            "through", "toward",
            # conjunctions / adverbs
            "being", "given", "using", "since", "while", "would", "should", "could",
            "where", "might", "shall", "never", "often", "still", "hence", "however",
            "instead", "unless", "whether", "because", "having", "rather", "though",
            "further", "already", "always",
            # general adverbs (match any response regardless of topic)
            "simply", "merely", "mainly", "mostly", "nearly", "almost", "likely",
            "really", "quite", "clearly", "therefore", "moreover", "furthermore",
            "accordingly", "consequently", "otherwise", "nonetheless", "meanwhile",
            "typically", "generally", "usually", "essentially", "primarily",
            "particularly", "especially", "actually", "relatively", "approximately",
            "previously", "subsequently", "ultimately", "effectively", "certainly",
            # rubric boilerplate (appear in nearly every description, match any response)
            "correctly", "output", "numeric", "expected", "indicating", "indicates",
            "exactly", "appears", "making", "computed",
        }
        keywords = [
            w.lower().rstrip(".,;:_-()[]{}") for w in desc.split()
            if len(w.lower().rstrip(".,;:_-()[]{}")) > 4 and w.lower() not in _stopwords and w.lower().rstrip(".,;:_-()[]{}").isalpha()
        ]
        # remove duplicates and strip underscores/hyphens from keywords
        keywords = list(set(keywords))
        keywords = [kw.replace("_", " ").replace("-", " ") for kw in keywords]
        if not keywords:
            report.items.append(ItemResult(
                item_id=item_id, equation_id=eq_id, check_type="categorical",
                visibility=vis, description=desc, d_c_weight=weight, categories=cats,
                pass_name="Categorical", result="SKIP",
                detail="no extractable keywords",
            ))
            continue

        # LLM synonym expansion: for keywords not found in the response,
        # ask the LLM if the response uses a synonym or equivalent term.
        # If so, replace the keyword with the matched synonym.
        missing_kws = [kw for kw in keywords if kw not in resp_lower]
        if missing_kws and model:
            try:
                syn_prompt = (
                    f"Given this financial response:\n\n"
                    f"{response}\n\n---\n\n"
                    f"For each keyword below, does the response use a synonym, "
                    f"equivalent term, or alternate phrasing that means the same thing "
                    f"in a financial context?\n\n"
                    f"Keywords: {', '.join(missing_kws)}\n\n"
                    f"Return ONLY a JSON object mapping each keyword to the synonym "
                    f"found in the response, or null if no synonym is present.\n"
                    f'Example: {{"time_to_expiry": "maturity", "delta": null}}'
                )
                raw = call_judge_llm(
                    "You are a financial terminology expert. Match synonyms precisely.",
                    syn_prompt,
                    model,
                )
                raw = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
                raw = re.sub(r"```\s*$", "", raw.strip(), flags=re.MULTILINE)
                syn_map = json.loads(raw.strip())
                if isinstance(syn_map, dict):
                    for orig_kw, synonym in syn_map.items():
                        if synonym and isinstance(synonym, str) and synonym.lower() in resp_lower:
                            idx = keywords.index(orig_kw) if orig_kw in keywords else -1
                            if idx >= 0:
                                keywords[idx] = synonym.lower()
            except Exception:
                pass

        hits = sum(1 for kw in keywords if kw in resp_lower)
        ratio = hits / len(keywords)
        kw_detail = f"{hits}/{len(keywords)} keywords: {keywords}"
        # Keyword verdict
        if ratio >= 0.65:
            result_keywords = "PASS"
        elif ratio >= 0.334:
            result_keywords = "WARN"
        else:
            result_keywords = "FAIL"


        # LLM judge: ask whether the rubric criterion is actually addressed
        result_llm: str | None = None
        llm_reasoning: str = ""
        if model:
            try:
                judge_prompt = (
                    f"## Model Response\n\n{response}\n\n---\n\n"
                    f"## Rubric Criterion\n\n"
                    f"- item_id: {item_id}\n"
                    f"- description: {desc}\n\n"
                    f"Does the response address this criterion? "
                    f"PASS if the response demonstrates or correctly handles what the criterion describes. "
                    f"FAIL if the response ignores, omits, or violates the criterion.\n\n"
                    f"Return ONLY this JSON:\n"
                    f'{{"item_id": "{item_id}", "result": "PASS|FAIL", '
                    f'"reasoning": "one sentence"}}'
                )
                raw = call_judge_llm(
                    "You are a strict evaluation judge for financial reasoning. "
                    "Judge whether the response addresses the specific criterion.",
                    judge_prompt,
                    model,
                )
                raw = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
                raw = re.sub(r"```\s*$", "", raw.strip(), flags=re.MULTILINE)
                parsed = json.loads(raw.strip())
                result_llm = parsed.get("result", "").upper()
                llm_reasoning = parsed.get("reasoning", "")
                if result_llm not in ("PASS", "FAIL"):
                    result_llm = None
            except Exception:
                result_llm = None

        # Contradiction resolution: if LLM and keywords disagree, ask LLM again
        # with the keyword evidence
        keywords_pass = result_keywords == "PASS"
        llm_pass = result_llm == "PASS" if result_llm else None
        if result_llm is not None and keywords_pass != llm_pass and model:
            try:
                resolve_prompt = (
                    f"## Model Response\n\n{response}\n\n---\n\n"
                    f"## Rubric Criterion\n\n"
                    f"- item_id: {item_id}\n"
                    f"- description: {desc}\n\n"
                    f"## Contradiction\n\n"
                    f"Your previous judgment was: **{result_llm}** — reasoning: {llm_reasoning}\n\n"
                    f"However, keyword matching found {hits}/{len(keywords)} keywords present "
                    f"({ratio:.0%} match rate). "
                    f"Matched: {[kw for kw in keywords if kw in resp_lower]}, "
                    f"Missing: {[kw for kw in keywords if kw not in resp_lower]}\n\n"
                    f"Given this keyword evidence, reconsider your judgment. "
                    f"Does the response actually address this criterion?\n\n"
                    f"Return ONLY this JSON:\n"
                    f'{{"item_id": "{item_id}", "result": "PASS|FAIL", '
                    f'"reasoning": "one sentence"}}'
                )
                raw2 = call_judge_llm(
                    "You are a strict evaluation judge for financial reasoning."
                    "Consider the previous judgment of the other judge given the new keyword evidence. Examine if the essence of the rubric is caught by the response, even though the keywords either appear at high accuracy or are vastly different, with contradiction with the previous LLm judgement."
                    "Do not try to please me, You will also be validated. "
                    "Give your deeply researched judgment.",
                    resolve_prompt,
                    model,
                )
                raw2 = re.sub(r"^```(?:json)?\s*", "", raw2.strip(), flags=re.MULTILINE)
                raw2 = re.sub(r"```\s*$", "", raw2.strip(), flags=re.MULTILINE)
                parsed2 = json.loads(raw2.strip())
                resolved = parsed2.get("result", "").upper()
                resolved_reasoning = parsed2.get("reasoning", "")
                if resolved in ("PASS", "FAIL"):
                    result = resolved
                    detail = (
                        f"LLM-resolved: {resolved_reasoning} "
                        f"(round1={result_llm}, keywords={result_keywords} {kw_detail})"
                    )
                else:
                    result = result_llm
                    detail = f"LLM: {llm_reasoning} ({kw_detail})"
            except Exception:
                result = result_llm
                detail = f"LLM: {llm_reasoning} ({kw_detail})"
        elif result_llm is not None:
            result = result_llm
            detail = f"LLM: {llm_reasoning} ({kw_detail})"
        else:
            result = result_keywords
            detail = f"keyword-only: {kw_detail}"

        score_map = {"PASS": 1.0, "FAIL": 0.0, "WARN": 0.5}
        report.items.append(ItemResult(
            item_id=item_id, equation_id=eq_id, check_type="categorical",
            visibility=vis, description=desc, d_c_weight=weight, categories=cats,
            pass_name="Categorical",
            result=result,
            detail=detail,
            score=score_map.get(result, 0.0),
        ))

    report.elapsed_sec = time.time() - t0
    return report


# ---------------------------------------------------------------------------
# Pass 4 — LLM JUDGE
# ---------------------------------------------------------------------------

_JUDGE_SYSTEM = """\
You are a precision evaluation judge for RLVR financial reasoning cases.

You receive a batch of evaluation items and the model response. For each item, decide:
- PASS: the response correctly satisfies the evaluation criterion
- FAIL: the response clearly violates or omits the criterion
- SKIP: there is not enough information to decide

Return a JSON array, one object per item, in the SAME ORDER as the input:
[
  {"item_id": "...", "result": "PASS|FAIL|SKIP", "reasoning": "one sentence"}
]

Rules:
- Be strict: a vague or implicit answer is FAIL if the criterion requires explicit demonstration.
- Do NOT penalise for additional information beyond what was asked.
- SKIP only when the criterion cannot be evaluated from the response text alone.
"""


def pass4_llm_judge(
    rubric_items: list[dict],
    response: str,
    model: str,
    verbose: bool,
) -> PassReport:
    """LLM evaluation of llm_judge and boolean formula items."""
    t0 = time.time()
    report = PassReport(pass_id=4, pass_name="LLM Judge")

    # Collect items that need LLM judging
    judge_items = [
        item for item in rubric_items
        if item["check_type"] == "llm_judge"
        or (item["check_type"] == "formula" and isinstance(item.get("expected"), bool))
    ]

    if not judge_items:
        report.elapsed_sec = time.time() - t0
        return report

    # Batch items to reduce API calls
    response_excerpt = response # trim for token economy
    batches = [
        judge_items[i : i + JUDGE_BATCH_SIZE]
        for i in range(0, len(judge_items), JUDGE_BATCH_SIZE)
    ]

    results_by_id: dict[str, dict] = {}

    for batch_idx, batch in enumerate(batches):
        if verbose:
            print(f"    Pass 4: LLM judge batch {batch_idx + 1}/{len(batches)} ({len(batch)} items)")

        items_text = "\n".join(
            f"- item_id: {it['item_id']}\n  criterion: {it['description']}"
            for it in batch
        )
        user = (
            f"## Model Response\n\n{response_excerpt}\n\n"
            f"## Evaluation Items\n\n{items_text}\n\n"
            "Return a JSON array in the same order as the items above."
        )

        try:
            raw = call_judge_llm(_JUDGE_SYSTEM, user, model)
            # Strip markdown fences
            raw = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
            raw = re.sub(r"```\s*$", "", raw.strip(), flags=re.MULTILINE)
            parsed = json.loads(raw.strip())
            for entry in parsed:
                results_by_id[entry["item_id"]] = entry
        except Exception as e:
            if verbose:
                print(f"    Pass 4: batch {batch_idx + 1} error — {e}")
            for it in batch:
                results_by_id[it["item_id"]] = {
                    "item_id": it["item_id"],
                    "result": "SKIP",
                    "reasoning": f"API error: {e}",
                }

    for item in judge_items:
        iid = item["item_id"]
        judge_result = results_by_id.get(iid, {"result": "SKIP", "reasoning": "not returned"})
        raw_result = judge_result.get("result", "SKIP")
        result = raw_result if raw_result in ("PASS", "FAIL", "SKIP") else "SKIP"
        score_map = {"PASS": 1.0, "FAIL": 0.0, "SKIP": 0.0}
        report.items.append(ItemResult(
            item_id=iid,
            equation_id=item.get("equation_id", ""),
            check_type=item["check_type"],
            visibility=item.get("visibility", "stated"),
            description=item.get("description", ""),
            d_c_weight=item.get("d_c_weight", 1.0),
            categories=item.get("categories", []),
            pass_name="LLM Judge",
            result=result,
            detail=judge_result.get("reasoning", ""),
            score=score_map.get(result, 0.0),
        ))

    report.elapsed_sec = time.time() - t0
    return report


# ---------------------------------------------------------------------------
# Pass 5 — STRUCTURAL
# ---------------------------------------------------------------------------

def _count_prompt_subsections(prompt_text: str, model: str) -> int:
    """Count the number of required sub-questions/subsections in the prompt.

    Parses the prompt to find explicit sub-questions (e.g. (a), (b), (c) or
    Q1, Q2, Q3) that the model must address.  Returns the count.
    """
    llm_prompt = (
        f"## Prompt\n\n{prompt_text}\n\n---\n\n"
        "Count the number of **distinct sub-questions or required subsections** "
        "that a respondent MUST address.  Only count items that explicitly ask "
        "the respondent to do something (identify, compute, evaluate, state, "
        "show, etc.).  Do NOT count exhibits, background paragraphs, or notes "
        "that provide data without asking a question.\n\n"
        'Return ONLY this JSON: {"subsections": <int>}'
    )
    try:
        raw = call_judge_llm(
            "You count the distinct required sub-questions in a financial exam prompt. Count precisely.",
            llm_prompt,
            model,
        )
        m = re.search(r'\{[^{}]*"subsections"\s*:\s*(\d+)[^{}]*\}', raw)
        if m:
            return int(m.group(1))
        raw = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
        raw = re.sub(r"```\s*$", "", raw.strip(), flags=re.MULTILINE)
        return json.loads(raw.strip()).get("subsections", 0)
    except Exception:
        return 0


def _structural_llm_profile(
    text: str, label: str, model: str,
) -> dict[str, int]:
    """Ask LLM to count structural features in a response.

    Returns dict with keys: sections, steps_with_math, dependency_citations,
    exhibit_references, word_count.
    """
    prompt = (
        f"## {label}\n\n{text}\n\n---\n\n"
        f"Analyse the structural features of this financial analysis response. Count:\n\n"
        f"1. **sections**: How many distinct computation sections/questions/phases does it address? Do not count subsections\n"
        f"2. **steps_with_math**: How many mathematical work show explicitly"
        f"(formulas, equations, arithmetic, substitutions, etc.) in ANY notation?\n"
        f"3. **dependency_citations**: How many times does it reference a result from a prior "
        f"section when computing a later one? Look for ALL forms: explicit ('Step 2', 'Q3', "
        f"'from Phase 1'), back-references ('computed above', 'calculated earlier'), "
        f"value substitution ('with σ_p = 13.16% from Section 1'), cross-references."
        f"('see Section 1.2'), implicit chaining ('substituting', 'plugging in'), and more (related such references).\n"
        f"4. **exhibit_references**: How many distinct data source labels are cited "
        f"(e.g., 'Exhibit A', 'Artifact 2', 'Appendix B', 'Annex 1', 'Table 1', "
        f"'Figure 3', 'Attachment A')?\n\n"
        f"Return ONLY this JSON:\n"
        f'{{"sections": <int>, "steps_with_math": <int>, '
        f'"dependency_citations": <int>, "exhibit_references": <int>}}'
    )
    try:
        raw = call_judge_llm(
            "You are a structural reviewer for financial analysis responses. Count precisely.",
            prompt,
            model,
        )
        # Extract the last JSON object from the response (LLM may prepend reasoning)
        json_match = re.search(r'\{[^{}]*"sections"\s*:\s*\d+[^{}]*\}', raw)
        if json_match:
            return json.loads(json_match.group())
        # Fallback: try stripping markdown fences and parsing
        raw = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
        raw = re.sub(r"```\s*$", "", raw.strip(), flags=re.MULTILINE)
        return json.loads(raw.strip())
    except Exception:
        return {}


def pass5_structural(
    rubric: dict,
    gt: dict,
    prompt: str,
    response: str,
    model: str = "",
    ideal_response: str = "",
) -> PassReport:
    """Check response structure by comparing against the ideal response baseline."""
    t0 = time.time()
    report = PassReport(pass_id=5, pass_name="Structural Verification")

    # Profile both ideal and model responses via LLM
    ideal_profile: dict[str, int] = {}
    model_profile: dict[str, int] = {}
    if model and ideal_response:
        ideal_profile = _structural_llm_profile(ideal_response, "Ideal Response", model)
        model_profile = _structural_llm_profile(response, "Model Response", model)

    ideal_sections = ideal_profile.get("sections", 0)
    ideal_math = ideal_profile.get("steps_with_math", 0)
    ideal_deps = ideal_profile.get("dependency_citations", 0)
    ideal_exhibits = ideal_profile.get("exhibit_references", 0)

    model_sections = model_profile.get("sections", 0)
    model_math = model_profile.get("steps_with_math", 0)
    model_deps = model_profile.get("dependency_citations", 0)
    model_exhibits = model_profile.get("exhibit_references", 0)

    # S1: Section/question coverage — weighted prompt + ideal threshold
    prompt_sections = _count_prompt_subsections(prompt, model) if model else 0

    if prompt_sections > 0 and model_sections > 0:
        # Weighted target: 2/3 prompt weight, 1/3 ideal weight
        weighted_target = (2 / 3) * prompt_sections + (1 / 3) * max(ideal_sections, prompt_sections)
        s1_score = min(model_sections / weighted_target, 1.0)
        s1_detail = f"model={model_sections}, prompt={prompt_sections}, ideal={ideal_sections}"
        if model_sections >= weighted_target:
            s1_result = "PASS"
        elif model_sections >= prompt_sections:
            s1_result = "WARN"
        else:
            s1_result = "FAIL"
    elif model_sections > 0 and ideal_sections > 0:
        # Fallback: prompt section count unavailable, use old ratio
        s1_score = min(model_sections / ideal_sections, 1.0)
        s1_detail = f"model={model_sections} vs ideal={ideal_sections} sections (fallback, no prompt count)"
        s1_result = "PASS" if s1_score >= 0.8 else ("WARN" if s1_score >= 0.6 else "FAIL")
    else:
        s1_score = 0.0
        s1_detail = "unable to count sections in prompt or responses"
        s1_result = "FAIL"

    report.items.append(ItemResult(
        item_id="struct_q_coverage",
        equation_id="all",
        check_type="structural",
        visibility="stated",
        description="All question/computation sections addressed in response",
        d_c_weight=2.0,
        categories=["structural"],
        pass_name="Structural",
        result=s1_result,
        detail=s1_detail,
        score=s1_score,
    ))

    # S2: Formula display
    if (model_math > 0) and (ideal_math > 0):
        s2_ratio = min(model_math / max(ideal_math, 1), 1.0)
        s2_detail = f"model={model_math} vs ideal={ideal_math} steps with math"
    else:
        s2_ratio = 0.0
        s2_detail = "no sections in wither the ideal response or the model to perform the comparison."
    report.items.append(ItemResult(
        item_id="struct_formula_display",
        equation_id="all",
        check_type="structural",
        visibility="stated",
        description="Mathematical work shown at same level as ideal response",
        d_c_weight=1.5,
        categories=["structural"],
        pass_name="Structural",
        result="PASS" if s2_ratio >= 0.75 else ("WARN" if s2_ratio >= 0.5 else "FAIL"),
        detail=s2_detail,
        score=s2_ratio,
    ))

    # S3: Dependency chain citations
    if (model_deps > 0) and (ideal_deps > 0):
        s3_ratio = min(model_deps / max(ideal_deps, 1), 1.0)
        s3_detail = f"model={model_deps} vs ideal={ideal_deps} dependency citations"
    else:
        s3_ratio = 0.0
        s3_detail = "no ideal response profile available"
    report.items.append(ItemResult(
        item_id="struct_dependency_chain",
        equation_id="all",
        check_type="structural",
        visibility="stated",
        description="Cross-step dependency citations at same level as ideal response",
        d_c_weight=1.0,
        categories=["structural"],
        pass_name="Structural",
        result="PASS" if s3_ratio >= 0.5 else "WARN",
        detail=s3_detail,
        score=s3_ratio,
    ))

    # S4: Numeric output presence — each GT step's output (removed — redundant with Pass 1 which checks every GT step with context-aware LLM)

    # S5: Response length sanity — compare against ideal response length
    model_words = len(response.split())
    if ideal_response:
        ideal_words = len(ideal_response.split())
        length_ratio = min(model_words / max(ideal_words, 1), 1.0)
        s5_detail = f"model={model_words} vs ideal={ideal_words} words ({length_ratio:.0%})"
    else:
        n_steps = gt.get("n_steps", 0)
        min_words = n_steps * 30
        length_ratio = min(model_words / max(min_words, 1), 1.0)
        s5_detail = f"{model_words} words (min expected ~{min_words}, fallback)"
    report.items.append(ItemResult(
        item_id="struct_length_sanity",
        equation_id="all",
        check_type="structural",
        visibility="stated",
        description="Response length consistent with ideal response",
        d_c_weight=0.5,
        categories=["structural"],
        pass_name="Structural",
        result="PASS" if length_ratio >= 0.6 else "WARN",
        detail=s5_detail,
        score=length_ratio,
    ))

    # S6: Exhibit references
    if (model_exhibits > 0) and (ideal_exhibits > 0):
        s6_ratio = min(model_exhibits / max(ideal_exhibits, 1), 1.0)
        s6_detail = f"model={model_exhibits} vs ideal={ideal_exhibits} exhibit references"
    else:
        exhibit_refs = re.findall(r"(?:exhibit|artifact|appendix|annex|table|figure|attachment)\s+[a-zA-Z0-9]", response, re.IGNORECASE)
        s6_ratio = 1.0 if exhibit_refs else 0.0
        s6_detail = f"Found {len(exhibit_refs)} exhibit reference(s) (fallback)"
    report.items.append(ItemResult(
        item_id="struct_exhibit_references",
        equation_id="all",
        check_type="structural",
        visibility="stated",
        description="Response references exhibits at same level as ideal response",
        d_c_weight=0.5,
        categories=["structural"],
        pass_name="Structural",
        result="PASS" if s6_ratio >= 0.5 else "WARN",
        detail=s6_detail,
        score=s6_ratio,
    ))

    report.elapsed_sec = time.time() - t0
    return report


# ---------------------------------------------------------------------------
# Aggregate scoring and reporting
# ---------------------------------------------------------------------------

def aggregate_scores(passes: list[PassReport], rubric: dict) -> dict:
    all_items = [i for p in passes for i in p.items]

    # Per-category breakdown
    by_cat: dict[str, dict] = {}
    for item in all_items:
        for cat in (item.categories or ["uncategorised"]):
            if cat not in by_cat:
                by_cat[cat] = {"pass": 0, "fail": 0, "skip": 0, "warn": 0, "w_pass": 0.0, "w_total": 0.0}
            entry = by_cat[cat]
            entry[item.result.lower()] += 1
            if item.result == "PASS":
                entry["w_pass"] += item.d_c_weight
            elif item.result == "WARN":
                entry["w_pass"] += 0.5 * item.d_c_weight
            if item.result in ("PASS", "FAIL", "WARN"):
                entry["w_total"] += item.d_c_weight

    # Per-equation breakdown
    by_eq: dict[str, dict] = {}
    for item in all_items:
        eq = item.equation_id or "all"
        if eq not in by_eq:
            by_eq[eq] = {"pass": 0, "fail": 0, "skip": 0, "warn": 0}
        by_eq[eq][item.result.lower()] += 1

    n_pass = sum(i.result == "PASS" for i in all_items)
    n_fail = sum(i.result == "FAIL" for i in all_items)
    n_skip = sum(i.result == "SKIP" for i in all_items)
    n_warn = sum(i.result == "WARN" for i in all_items)
    total_judged = n_pass + n_fail + n_warn
    w_pass = sum(i.d_c_weight for i in all_items if i.result == "PASS")
    w_warn = sum(i.d_c_weight for i in all_items if i.result == "WARN")
    w_total = sum(i.d_c_weight for i in all_items if i.result in ("PASS", "FAIL", "WARN"))

    return {
        "n_total": len(all_items),
        "n_pass": n_pass,
        "n_fail": n_fail,
        "n_skip": n_skip,
        "n_warn": n_warn,
        "pct_pass": (n_pass + 0.5 * n_warn) / total_judged * 100 if total_judged else 0.0,
        "weighted_score": (w_pass + 0.5 * w_warn) / w_total if w_total else 0.0,
        "by_category": {
            cat: {
                "label": CATEGORY_LABELS.get(cat, cat),
                "pass": v["pass"],
                "fail": v["fail"],
                "skip": v["skip"],
                "warn": v["warn"],
                "weighted_pct": v["w_pass"] / v["w_total"] * 100 if v["w_total"] else None,
            }
            for cat, v in by_cat.items()
        },
        "by_equation": by_eq,
    }


def build_full_report(
    case_id: str,
    response_path: str,
    passes: list[PassReport],
    rubric: dict,
    gt: dict,
) -> dict:
    agg = aggregate_scores(passes, rubric)
    report = {
        "case_id": case_id,
        "response_path": response_path,
        "evaluated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "summary": agg,
        "passes": [
            {
                "pass_id": p.pass_id,
                "pass_name": p.pass_name,
                "n_pass": p.n_pass,
                "n_fail": p.n_fail,
                "n_skip": p.n_skip,
                "n_warn": p.n_warn,
                "score_pct": round(p.score_pct, 1),
                "weighted_score": round(p.weighted_score, 4),
                "elapsed_sec": round(p.elapsed_sec, 2),
                "items": [
                    {
                        "item_id": i.item_id,
                        "equation_id": i.equation_id,
                        "check_type": i.check_type,
                        "visibility": i.visibility,
                        "result": i.result,
                        "score": i.score,
                        "d_c_weight": i.d_c_weight,
                        "categories": i.categories,
                        "description": i.description[:120],
                        "detail": i.detail[:200],
                    }
                    for i in p.items
                ],
            }
            for p in passes
        ],
    }

    # Flat results list — step 3 (step_3_assemble) reads eval_report["results"]
    # to populate full_evaluation_package.json with per-item model_value, errors, etc.
    report["results"] = [
        {
            "item_id": i.item_id,
            "equation_id": i.equation_id,
            "check_type": i.check_type,
            "pass": i.result == "PASS",
            "verdict": i.result,
            "model_value": i.model_value,
            "extracted": i.model_value,
            "relative_error_pct": i.relative_error_pct,
            "absolute_error": i.absolute_error,
            "explanation": i.explanation,
            "reasoning": i.explanation,
            "d_c_weight": i.d_c_weight,
            "categories": i.categories,
            "description": i.description,
            "visibility": i.visibility,
        }
        for p in passes for i in p.items
    ]

    return report


# ---------------------------------------------------------------------------
# Console output
# ---------------------------------------------------------------------------

BAR_WIDTH = 40


def _bar(pct: float, width: int = BAR_WIDTH) -> str:
    filled = int(pct / 100 * width)
    return "#" * filled + "." * (width - filled)


def print_report(report: dict, verbose: bool) -> None:
    s = report["summary"]
    print()
    print("+" + "=" * 70 + "+")
    print(f"|  RLVR EVALUATION REPORT -- case: {report['case_id']:<34} |")
    print("+" + "=" * 70 + "+")
    print(f"|  Total items: {s['n_total']:<4}  Pass: {s['n_pass']:<4}  Fail: {s['n_fail']:<4}  "
          f"Skip: {s['n_skip']:<4}  Warn: {s['n_warn']:<4}  |")
    print(f"|  Raw score: {s['pct_pass']:>5.1f}%   Weighted: {s['weighted_score']:>5.1%}  "
          f"{'':>26}|")
    print("+" + "=" * 70 + "+")

    print()
    # Per-pass summary
    print("+- Pass Summary " + "-" * 55 + "+")
    for p in report["passes"]:
        items_str = f"P={p['n_pass']} F={p['n_fail']} S={p['n_skip']} W={p['n_warn']}"
        print(f"| Pass {p['pass_id']} {p['pass_name']:<28} {items_str:<20} {p['score_pct']:>5.1f}% |")
    print("+" + "-" * 70 + "+")

    # Per-category breakdown
    print()
    print("+- Category Breakdown " + "-" * 49 + "+")
    for cat, v in s["by_category"].items():
        label = v["label"][:30]
        wp = v["weighted_pct"]
        pct_str = f"{wp:.1f}%" if wp is not None else "n/a"
        items_str = f"P={v['pass']} F={v['fail']} S={v['skip']}"
        print(f"|  {label:<30} {items_str:<18} weighted={pct_str:>7} |")
    print("+" + "-" * 70 + "+")

    if verbose:
        print()
        print("+- FAIL / WARN Details " + "-" * 48 + "+")
        for p in report["passes"]:
            for item in p["items"]:
                if item["result"] in ("FAIL", "WARN"):
                    eq = (item["equation_id"] or "")[:25]
                    iid = (item["item_id"] or "")[:12]
                    detail = (item["detail"] or "")[:45]
                    print(f"| [{item['result']:4}] {p['pass_name'][:8]:<8} {iid:<12} {eq:<25} {detail} |")
        print("+" + "-" * 70 + "+")


def write_markdown_report(report: dict, path: Path) -> None:
    s = report["summary"]
    lines = [
        f"# RLVR Evaluation Report — `{report['case_id']}`",
        f"",
        f"**Evaluated:** {report['evaluated_at']}  ",
        f"**Response:** `{report['response_path']}`",
        f"",
        f"## Summary",
        f"",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| Total items | {s['n_total']} |",
        f"| Pass | {s['n_pass']} |",
        f"| Fail | {s['n_fail']} |",
        f"| Skip | {s['n_skip']} |",
        f"| Warn | {s['n_warn']} |",
        f"| Raw score | {s['pct_pass']:.1f}% |",
        f"| Weighted score | {s['weighted_score']:.1%} |",
        f"",
        f"## Pass Scores",
        f"",
        f"| Pass | Name | Score | P/F/S/W |",
        f"|------|------|-------|---------|",
    ]
    for p in report["passes"]:
        lines.append(f"| {p['pass_id']} | {p['pass_name']} | {p['score_pct']:.1f}% | "
                     f"{p['n_pass']}/{p['n_fail']}/{p['n_skip']}/{p['n_warn']} |")

    lines += ["", "## Category Breakdown", "", "| Category | Weighted Score | Pass | Fail | Warn |", "|---|---|---|---|---|"]
    for cat, v in s["by_category"].items():
        wp = f"{v['weighted_pct']:.1f}%" if v["weighted_pct"] is not None else "—"
        lines.append(f"| {v['label']} | {wp} | {v['pass']} | {v['fail']} | {v['warn']} |")

    lines += ["", "## Failed Items", "", "| Pass | Item ID | Equation | Description | Detail |", "|---|---|---|---|---|"]
    for p in report["passes"]:
        for item in p["items"]:
            if item["result"] == "FAIL":
                desc = item["description"][:80].replace("|", "\\|")
                detail = item["detail"][:120].replace("|", "\\|")
                lines.append(f"| {p['pass_name']} | `{item['item_id']}` | `{item['equation_id']}` | {desc} | {detail} |")

    lines += ["", "## Warn Items", "", "| Pass | Item ID | Equation | Description | Detail |", "|---|---|---|---|---|"]
    for p in report["passes"]:
        for item in p["items"]:
            if item["result"] == "WARN":
                desc = item["description"][:80].replace("|", "\\|")
                detail = item["detail"][:120].replace("|", "\\|")
                lines.append(f"| {p['pass_name']} | `{item['item_id']}` | `{item['equation_id']}` | {desc} | {detail} |")

    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="RLVR 5-pass evaluation harness")
    parser.add_argument("--case-dir", required=True, help="Path to factory case folder")
    parser.add_argument("--response", required=True, help="Path to model response file")
    parser.add_argument("--judge-model", default=DEFAULT_JUDGE_MODEL,
                        help="LLM model for all LLM-based passes (1, 2, 4)")
    parser.add_argument("--output-report", default=None,
                        help="Write full JSON report to this path")
    parser.add_argument("--output-markdown", default=None,
                        help="Write markdown report to this path")
    parser.add_argument("--verbose", action="store_true",
                        help="Print FAIL/WARN detail lines")
    args = parser.parse_args()

    case_dir = Path(args.case_dir)
    response_path = Path(args.response)

    # Load files
    rubric_path = case_dir / "rubric.json"
    gt_path = case_dir / "ground_truth.json"
    prompt_path = case_dir / "prompt.md"

    for p, label in [(rubric_path, "rubric.json"), (gt_path, "ground_truth.json"), (response_path, "response")]:
        if not p.exists():
            print(f"ERROR: {label} not found at {p}", file=sys.stderr)
            return 1

    rubric = json.loads(rubric_path.read_text(encoding="utf-8"))
    gt = json.loads(gt_path.read_text(encoding="utf-8"))
    response = response_path.read_text(encoding="utf-8")
    prompt = prompt_path.read_text(encoding="utf-8") if prompt_path.exists() else ""
    ideal_path = case_dir / "ideal_response.md"
    ideal_response = ideal_path.read_text(encoding="utf-8") if ideal_path.exists() else ""
    case_id = rubric.get("case_id", case_dir.name)
    items = rubric.get("items", [])

    print(f"RLVR Evaluation Harness — 5-pass scorer")
    print(f"Case:     {case_id}")
    print(f"Response: {response_path}")
    print(f"Model:    {args.judge_model}")
    print(f"Items:    {len(items)}  (formula={rubric.get('summary', {}).get('formula', '?')} "
          f"extraction={rubric.get('summary', {}).get('extraction', '?')} "
          f"categorical={rubric.get('summary', {}).get('categorical', '?')} "
          f"llm_judge={rubric.get('summary', {}).get('llm_judge', '?')})")
    print()

    passes = []

    # Pass 1: Formula (LLM context-aware extraction, 1 item per call)
    print(f"Pass 1: Formula Verification ({args.judge_model})...")
    p1 = pass1_formula(items, response, gt, args.judge_model, args.verbose)
    passes.append(p1)
    print(f"        Done. P={p1.n_pass} F={p1.n_fail} S={p1.n_skip}  score={p1.score_pct:.1f}%  ({p1.elapsed_sec:.1f}s)")

    # Pass 2: Extraction (LLM context-aware, 1 item per call)
    print(f"Pass 2: Extraction Verification ({args.judge_model})...")
    p2 = pass2_extraction(items, response, gt, args.judge_model, args.verbose)
    passes.append(p2)
    print(f"        Done. P={p2.n_pass} F={p2.n_fail} S={p2.n_skip}  score={p2.score_pct:.1f}%  ({p2.elapsed_sec:.1f}s)")

    # Pass 3: Categorical
    print(f"Pass 3: Categorical Coverage ({args.judge_model})...")
    p3 = pass3_categorical(items, response, args.judge_model)
    passes.append(p3)
    print(f"        Done. P={p3.n_pass} F={p3.n_fail} S={p3.n_skip} W={p3.n_warn}  score={p3.score_pct:.1f}%  ({p3.elapsed_sec:.1f}s)")

    # Pass 4: LLM Judge
    print(f"Pass 4: LLM Judge ({args.judge_model})...")
    p4 = pass4_llm_judge(items, response, args.judge_model, args.verbose)
    passes.append(p4)
    print(f"        Done. P={p4.n_pass} F={p4.n_fail} S={p4.n_skip}  score={p4.score_pct:.1f}%  ({p4.elapsed_sec:.1f}s)")

    # Pass 5: Structural
    print("Pass 5: Structural Verification...")
    p5 = pass5_structural(rubric, gt, prompt, response, args.judge_model, ideal_response)
    passes.append(p5)
    print(f"        Done. P={p5.n_pass} F={p5.n_fail} S={p5.n_skip} W={p5.n_warn}  score={p5.score_pct:.1f}%  ({p5.elapsed_sec:.1f}s)")

    # Full report
    report = build_full_report(case_id, str(response_path), passes, rubric, gt)
    print_report(report, args.verbose)

    # Optional output files
    if args.output_report:
        out = Path(args.output_report)
        out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nJSON report written to {out}")

    if args.output_markdown:
        out = Path(args.output_markdown)
        write_markdown_report(report, out)
        print(f"Markdown report written to {out}")



if __name__ == "__main__":
    main()
