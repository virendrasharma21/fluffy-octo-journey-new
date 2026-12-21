#!/usr/bin/env python3
"""
Enrich failed rubric items with section-grounded explanations.

This script upgrades `full_evaluation_package.json` by replacing brittle
"nearest-number" failure notes with model-verified, section-anchored
explanations. For each failed rubric item, it asks an LLM to:

1. Locate the correct section in the model response.
2. Quote direct evidence from that section.
3. Explain why the rubric item failed.
4. Attach textbook/artifact references when applicable.

The output is written in place by default.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import requests


ERROR_TYPES = {
    "missing_computation",
    "wrong_input",
    "wrong_formula_application",
    "wrong_numeric_result",
    "distractor_acceptance",
    "missing_rejection",
    "not_addressed",
    "ambiguous",
}


TEXTBOOK_CATALOG: list[dict[str, str]] = [
    {
        "source_id": "artifact_14_brooks_chance_2024",
        "citation": (
            "Brooks & Chance (2024), Foundations of the Pricing of Financial "
            "Derivatives, Sharpe ratio excerpt."
        ),
        "topic": "Sharpe ratio methodology and return convention discussion.",
    },
    {
        "source_id": "artifact_15_rachev_2022",
        "citation": (
            "Rachev et al. (2022), Financial Econometrics, Expected Shortfall "
            "under Gaussian assumption."
        ),
        "topic": "Expected Shortfall / CVaR formula and sign conventions.",
    },
    {
        "source_id": "artifact_16_fabozzi_2008",
        "citation": (
            "Fabozzi (ed., 2008), Encyclopedia of Financial Models, Basel IRB "
            "capital excerpt."
        ),
        "topic": "Basel IRB capital calculation structure.",
    },
    {
        "source_id": "artifact_17_van_der_post_2023",
        "citation": (
            "Van Der Post (2023), Quantitative Finance with Python, component "
            "VaR proportional decomposition excerpt."
        ),
        "topic": "Component VaR decomposition discussion (not Euler-marginal).",
    },
    {
        "source_id": "artifact_18_scheuch_voigt_2023",
        "citation": (
            "Scheuch & Voigt (2023), Tidy Finance with Python, information "
            "ratio denominator variant."
        ),
        "topic": "Information ratio formulation and denominator choice.",
    },
    {
        "source_id": "artifact_20_kaas_2008",
        "citation": (
            "Kaas et al. (2008), Modern Actuarial Risk Theory, loss variance "
            "versus capital distinction."
        ),
        "topic": "Credit loss variance and Basel-related interpretation.",
    },
    {
        "source_id": "markowitz_mean_variance",
        "citation": (
            "Markowitz mean-variance optimization framework "
            "(standard portfolio theory references)."
        ),
        "topic": "GMV/tangency optimization and covariance inversion mechanics.",
    },
]


SYSTEM_PROMPT = """You are a forensic evaluator for financial rubric failures.

You are given one failed rubric item and excerpts from a model response.
Your job is to explain the failure using the correct response section only.

Rules:
1) Anchor to the section that actually discusses the metric/concept.
2) Do NOT borrow unrelated numbers from other sections.
3) If the item is not addressed in the response, mark it as not addressed.
4) Reference textbook/artifact sources ONLY from the provided catalog.
5) Keep the explanation concise and technical.

Return strict JSON with this schema:
{
  "section_heading": "string",
  "evidence_quote": "string",
  "reported_value": number | null,
  "error_type": "missing_computation|wrong_input|wrong_formula_application|wrong_numeric_result|distractor_acceptance|missing_rejection|not_addressed|ambiguous",
  "failure_reason": "string",
  "equation_with_variables": {
    "equation": "string",
    "inputs": { "variable_name": number | string | null },
    "output_variable": "string",
    "output_gt": number | string | null
  },
  "textbook_references": [
    {
      "source_id": "string from catalog",
      "why_relevant": "string"
    }
  ],
  "confidence": number
}
"""


@dataclass(frozen=True, slots=True)
class Section:
    heading: str
    content: str


@dataclass(slots=True)
class Explanation:
    section_heading: str
    evidence_quote: str
    reported_value: float | None
    error_type: str
    failure_reason: str
    equation_with_variables: dict[str, Any]
    textbook_references: list[dict[str, str]]
    confidence: float


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Add section-grounded mistake explanations to "
            "full_evaluation_package.json."
        )
    )
    parser.add_argument(
        "--package",
        required=True,
        help="Path to full_evaluation_package.json",
    )
    parser.add_argument(
        "--go-url",
        default="http://127.0.0.1:8789",
        help="Go fan-out base URL (default: http://127.0.0.1:8789)",
    )
    parser.add_argument(
        "--model",
        default="deepseek/deepseek-v3.2",
        help="Model ID for explanation generation",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=10,
        help="Number of explanation jobs per /llm/batch call",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=240.0,
        help="HTTP timeout in seconds per batch",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=420,
        help="Max output tokens per explanation job",
    )
    parser.add_argument(
        "--output",
        default="",
        help="Optional output path; default is in-place update",
    )
    parser.add_argument(
        "--response-model",
        default="",
        help=(
            "Optional evaluated response model label. "
            "If provided, updates meta.model/meta.response_model."
        ),
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run analysis without writing output",
    )
    return parser.parse_args()


def _extract_sections(response_text: str) -> list[Section]:
    pattern = re.compile(r"(?m)^(Phase\s+\d+\s+—[^\n]+)$")
    matches = list(pattern.finditer(response_text))
    if not matches:
        return [Section(heading="FULL_RESPONSE", content=response_text.strip())]

    sections: list[Section] = []
    for idx, match in enumerate(matches):
        heading = match.group(1).strip()
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(response_text)
        body = response_text[start:end].strip()
        sections.append(Section(heading=heading, content=body))
    return sections


def _choose_section_candidates(item: dict[str, Any], sections: list[Section]) -> list[Section]:
    description = str(item.get("description", "")).lower()
    item_id = str(item.get("item_id", "")).lower()
    categories = [str(c).lower() for c in item.get("categories", [])]
    check_type = str(item.get("check_type", "")).lower()

    def has(*terms: str) -> bool:
        return any(t in description for t in terms)

    selected_headings: set[str] = set()

    if has("gmv", "tangency", "portfolio variance", "portfolio volatility", "expected return"):
        selected_headings.add("Phase 1 — Portfolio Construction")
    if has("beta", "alpha", "sharpe", "treynor", "sortino", "information ratio", "drawdown", "calmar"):
        selected_headings.add("Phase 2 — Performance Attribution")
    if has("var", "expected shortfall", "cvar", "component var", "daily expected return", "daily volatility"):
        selected_headings.add("Phase 3 — Risk Measurement")
    if has("probability of default", "expected loss", "basel", "pd", "lgd", "ead", "logit"):
        selected_headings.add("Phase 4 — Credit Overlay")
    if has("riley", "60-day", "260-day", "reconciliation"):
        selected_headings.add("Phase 5 — Reconciliation vs. Riley's Preliminary Numbers")
    if has("artifact", "methodology", "data quality", "compliance", "heston", "garch", "cds", "monte carlo"):
        selected_headings.add("Phase 6 — Methodology & Data Quality Flags (CRITICAL)")

    if not selected_headings and check_type == "categorical":
        if "distractor_resistance" in categories:
            selected_headings.add("Phase 6 — Methodology & Data Quality Flags (CRITICAL)")
            selected_headings.add("Phase 5 — Reconciliation vs. Riley's Preliminary Numbers")

    if not selected_headings and item_id.startswith("gt_"):
        selected_headings.update({
            "Phase 1 — Portfolio Construction",
            "Phase 2 — Performance Attribution",
            "Phase 3 — Risk Measurement",
            "Phase 4 — Credit Overlay",
        })

    candidates = [s for s in sections if s.heading in selected_headings]
    if candidates:
        return candidates
    return sections


def _build_user_prompt(
    item: dict[str, Any],
    candidates: list[Section],
) -> str:
    item_payload = {
        "item_id": item.get("item_id"),
        "check_type": item.get("check_type"),
        "description": item.get("description"),
        "expected": item.get("expected"),
        "tolerance": item.get("tolerance"),
        "categories": item.get("categories", []),
    }
    sections_payload = [
        {"heading": sec.heading, "content": sec.content}
        for sec in candidates
    ]

    prompt_obj = {
        "task": (
            "Explain why this rubric item failed, anchored to the correct "
            "response section."
        ),
        "rubric_item": item_payload,
        "response_sections": sections_payload,
        "allowed_error_types": sorted(ERROR_TYPES),
        "textbook_catalog": TEXTBOOK_CATALOG,
        "instructions": [
            "Pick the section where this concept is actually discussed.",
            "Quote exact evidence (short quote) from that section.",
            "If no explicit value is reported for the target metric, set reported_value to null.",
            "For categorical/distractor failures, explain the missing rejection or wrong acceptance.",
            "Always return equation_with_variables.",
            "equation_with_variables.output_gt must equal rubric_item.expected when expected is numeric.",
            "equation_with_variables.inputs should include concrete numeric inputs when available.",
            "Use textbook references only if directly relevant; otherwise return empty list.",
        ],
    }
    return json.dumps(prompt_obj, ensure_ascii=False)


def _parse_json_object(text: str) -> dict[str, Any] | None:
    raw = text.strip()
    if not raw:
        return None

    raw = re.sub(r"^\s*```(?:json)?\s*", "", raw, flags=re.IGNORECASE)
    raw = re.sub(r"\s*```\s*$", "", raw)
    raw = raw.strip()

    try:
        loaded = json.loads(raw)
        if isinstance(loaded, dict):
            return loaded
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
    if not match:
        return None
    try:
        loaded = json.loads(match.group(0))
        if isinstance(loaded, dict):
            return loaded
    except json.JSONDecodeError:
        return None
    return None


def _coerce_float(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        if math.isnan(float(value)) or math.isinf(float(value)):
            return None
        return float(value)
    if isinstance(value, str):
        stripped = value.strip().replace(",", "")
        if not stripped:
            return None
        try:
            parsed = float(stripped)
        except ValueError:
            return None
        if math.isnan(parsed) or math.isinf(parsed):
            return None
        return parsed
    return None


def _normalize_error_type(value: str) -> str:
    normalized = value.strip().lower()
    normalized = normalized.replace("-", "_").replace(" ", "_")

    aliases = {
        "missing_value": "missing_computation",
        "missing_values": "missing_computation",
        "missing_computation": "missing_computation",
        "not_computed": "missing_computation",
        "value_not_reported": "missing_computation",
        "wrong_input": "wrong_input",
        "wrong_inputs": "wrong_input",
        "wrong_formula": "wrong_formula_application",
        "wrong_formula_application": "wrong_formula_application",
        "incorrect_formula_application": "wrong_formula_application",
        "wrong_numeric_result": "wrong_numeric_result",
        "incorrect_numeric_result": "wrong_numeric_result",
        "distractor_acceptance": "distractor_acceptance",
        "accepted_distractor": "distractor_acceptance",
        "missing_rejection": "missing_rejection",
        "not_addressed": "not_addressed",
        "not_found": "not_addressed",
        "ambiguous": "ambiguous",
    }
    return aliases.get(normalized, "ambiguous")


def _infer_refs_from_text(text: str) -> list[dict[str, str]]:
    source_hits: list[dict[str, str]] = []
    lower = text.lower()

    def add(source_id: str, why: str) -> None:
        if any(ref["source_id"] == source_id for ref in source_hits):
            return
        source_hits.append({"source_id": source_id, "why_relevant": why})

    if any(k in lower for k in ("gmv", "global minimum variance", "tangency", "markowitz")):
        add(
            "markowitz_mean_variance",
            "Item concerns mean-variance optimization weights.",
        )
    if "sharpe" in lower:
        add(
            "artifact_14_brooks_chance_2024",
            "Item discusses Sharpe ratio methodology.",
        )
    if any(k in lower for k in ("expected shortfall", "cvar", "es_")):
        add(
            "artifact_15_rachev_2022",
            "Item discusses Expected Shortfall / CVaR computation.",
        )
    if any(k in lower for k in ("basel", "irb", "capital requirement")):
        add(
            "artifact_16_fabozzi_2008",
            "Item discusses Basel IRB capital formulation.",
        )
        add(
            "artifact_20_kaas_2008",
            "Item relates to Basel-linked loss/capital distinction.",
        )
    if "component var" in lower:
        add(
            "artifact_17_van_der_post_2023",
            "Item discusses component VaR decomposition convention.",
        )
    if "information ratio" in lower:
        add(
            "artifact_18_scheuch_voigt_2023",
            "Item discusses information ratio denominator definition.",
        )

    return source_hits


def _extract_inputs_from_text(text: str) -> dict[str, float]:
    assignments: dict[str, float] = {}
    if not text:
        return assignments

    pattern = re.compile(r"([A-Za-z][A-Za-z0-9_']{0,30})\s*=\s*(-?\d+(?:\.\d+)?)")
    for key, value in pattern.findall(text):
        if key in assignments:
            continue
        try:
            assignments[key] = float(value)
        except ValueError:
            continue
    return assignments


def _description_to_equation(description: str) -> tuple[str, str]:
    desc = description.strip()
    if ":" in desc:
        left, right = desc.split(":", 1)
        output_var = re.sub(r"[^A-Za-z0-9_]+", "_", left.strip().lower()).strip("_")
        return right.strip() or desc, output_var or "result"
    output_var = re.sub(r"[^A-Za-z0-9_]+", "_", desc.lower()).strip("_")
    return desc, output_var or "result"


def _normalize_equation_with_variables(
    raw: Any,
    *,
    item: dict[str, Any],
    evidence_quote: str,
) -> dict[str, Any]:
    description = str(item.get("description", "")).strip()
    default_equation, default_output_var = _description_to_equation(description)
    expected = item.get("expected")

    equation = default_equation
    output_variable = default_output_var
    inputs: dict[str, Any] = {}

    if isinstance(raw, dict):
        eq = raw.get("equation")
        out_var = raw.get("output_variable")
        in_raw = raw.get("inputs")

        if isinstance(eq, str) and eq.strip():
            equation = eq.strip()
        if isinstance(out_var, str) and out_var.strip():
            output_variable = out_var.strip()

        if isinstance(in_raw, dict):
            for key, val in in_raw.items():
                k = str(key).strip()
                if not k:
                    continue
                num = _coerce_float(val)
                if num is not None:
                    inputs[k] = num
                elif val is None:
                    inputs[k] = None
                else:
                    inputs[k] = str(val)
        elif isinstance(in_raw, list):
            for idx, val in enumerate(in_raw, start=1):
                num = _coerce_float(val)
                key = f"input_{idx}"
                if num is not None:
                    inputs[key] = num
                elif val is None:
                    inputs[key] = None
                else:
                    inputs[key] = str(val)

    if not inputs:
        inputs = _extract_inputs_from_text(evidence_quote)

    output_gt: Any = expected
    numeric_expected = _coerce_float(expected)
    if numeric_expected is not None:
        output_gt = numeric_expected

    return {
        "equation": equation,
        "inputs": inputs,
        "output_variable": output_variable,
        "output_gt": output_gt,
    }


def _normalize_explanation(raw: dict[str, Any], *, item: dict[str, Any]) -> Explanation:
    section_heading = str(raw.get("section_heading", "")).strip() or "NOT_FOUND"
    evidence_quote = str(raw.get("evidence_quote", "")).strip()
    reported_value = _coerce_float(raw.get("reported_value"))
    error_type = _normalize_error_type(str(raw.get("error_type", "ambiguous")))

    failure_reason = str(raw.get("failure_reason", "")).strip()
    if not failure_reason:
        failure_reason = "Model response does not provide enough aligned evidence for this rubric item."

    refs_raw = raw.get("textbook_references", [])
    refs: list[dict[str, str]] = []
    refs_text_fragments: list[str] = []
    if isinstance(refs_raw, list):
        allowed = {entry["source_id"] for entry in TEXTBOOK_CATALOG}
        for entry in refs_raw:
            if not isinstance(entry, dict):
                continue
            source_id = str(entry.get("source_id", "")).strip()
            why = str(entry.get("why_relevant", "")).strip()
            if source_id and source_id in allowed:
                refs.append({"source_id": source_id, "why_relevant": why})
    elif isinstance(refs_raw, str):
        refs_text_fragments.append(refs_raw)

    if not refs:
        refs_text_fragments.append(failure_reason)
        refs.extend(_infer_refs_from_text(" ".join(refs_text_fragments)))

    confidence = _coerce_float(raw.get("confidence"))
    confidence_value = confidence if confidence is not None else 0.0
    confidence_value = max(0.0, min(1.0, confidence_value))

    equation_with_variables = _normalize_equation_with_variables(
        raw.get("equation_with_variables"),
        item=item,
        evidence_quote=evidence_quote,
    )

    return Explanation(
        section_heading=section_heading,
        evidence_quote=evidence_quote,
        reported_value=reported_value,
        error_type=error_type,
        failure_reason=failure_reason,
        equation_with_variables=equation_with_variables,
        textbook_references=refs,
        confidence=confidence_value,
    )


def _dispatch_batch(
    go_url: str,
    jobs: list[dict[str, Any]],
    timeout_s: float,
) -> list[dict[str, Any]]:
    payload = {"jobs": jobs}
    response = requests.post(
        f"{go_url.rstrip('/')}/llm/batch",
        json=payload,
        timeout=timeout_s,
    )
    response.raise_for_status()
    data = response.json()
    results = data.get("results", [])
    if not isinstance(results, list):
        raise ValueError("Go service returned malformed results payload.")
    by_id = {str(r.get("job_id", "")): r for r in results if isinstance(r, dict)}
    ordered: list[dict[str, Any]] = []
    for job in jobs:
        job_id = str(job.get("job_id", ""))
        ordered.append(by_id.get(job_id, {"job_id": job_id, "error": "missing result"}))
    return ordered


def _format_reference_text(refs: list[dict[str, str]]) -> str:
    if not refs:
        return "No textbook reference identified from available catalog."
    rendered = []
    citations = {entry["source_id"]: entry["citation"] for entry in TEXTBOOK_CATALOG}
    for ref in refs:
        sid = ref.get("source_id", "")
        why = ref.get("why_relevant", "")
        citation = citations.get(sid, sid)
        if why:
            rendered.append(f"{citation} — {why}")
        else:
            rendered.append(citation)
    return " | ".join(rendered)


def _update_failed_item(item: dict[str, Any], explanation: Explanation) -> None:
    item["section_anchor"] = explanation.section_heading
    item["evidence_quote"] = explanation.evidence_quote
    item["failure_explanation"] = explanation.failure_reason
    item["error_type"] = explanation.error_type
    item["equation with variables"] = explanation.equation_with_variables
    item["equation_with_variables"] = explanation.equation_with_variables
    item["textbook_references"] = explanation.textbook_references
    item["textbook_reference_summary"] = _format_reference_text(
        explanation.textbook_references
    )
    item["explanation_confidence"] = round(explanation.confidence, 3)

    expected = item.get("expected")
    check_type = str(item.get("check_type", "")).lower()
    section = explanation.section_heading

    if check_type in {"formula", "extraction"} and isinstance(expected, (int, float)):
        if explanation.reported_value is None:
            item["model_value"] = None
            item["absolute_error"] = None
            item["relative_error_pct"] = None
            item["verdict_detail"] = (
                f"WRONG: no explicit value reported in '{section}' for this metric; "
                f"expected={expected}."
            )
            return

        model_value = float(explanation.reported_value)
        abs_error = model_value - float(expected)
        rel_error = abs(abs_error) / max(abs(float(expected)), 1e-10) * 100.0
        item["model_value"] = round(model_value, 8)
        item["absolute_error"] = round(abs_error, 8)
        item["relative_error_pct"] = round(rel_error, 4)
        item["verdict_detail"] = (
            f"WRONG: section '{section}' reports {model_value}, expected {expected} "
            f"(error {rel_error:.4f}%)."
        )
        return

    item["verdict_detail"] = f"WRONG: {explanation.failure_reason}"


def main() -> int:
    args = _parse_args()
    package_path = Path(args.package).expanduser().resolve()
    if not package_path.exists():
        print(f"ERROR: package not found: {package_path}", file=sys.stderr)
        return 1

    package_obj = json.loads(package_path.read_text(encoding="utf-8"))
    rubric_items = package_obj.get("rubric_items")
    if not isinstance(rubric_items, list):
        print("ERROR: package missing 'rubric_items' list.", file=sys.stderr)
        return 1

    response_text = str(package_obj.get("response", ""))
    if not response_text.strip():
        print("ERROR: package missing model response text.", file=sys.stderr)
        return 1

    sections = _extract_sections(response_text)
    failed_items = [item for item in rubric_items if item.get("status") == "fail"]
    if not failed_items:
        print("No failed items found; nothing to enrich.")
        return 0

    print(
        f"Enriching {len(failed_items)} failed items with model {args.model} "
        f"via {args.go_url}..."
    )

    item_to_explanation: dict[str, Explanation] = {}
    batch_size = max(1, int(args.batch_size))

    for offset in range(0, len(failed_items), batch_size):
        chunk = failed_items[offset: offset + batch_size]
        jobs: list[dict[str, Any]] = []
        job_to_item_id: dict[str, str] = {}
        chunk_item_lookup: dict[str, dict[str, Any]] = {}

        for item in chunk:
            item_id = str(item.get("item_id", f"unknown_{uuid.uuid4().hex[:6]}"))
            candidates = _choose_section_candidates(item, sections)
            prompt = _build_user_prompt(item, candidates)
            job_id = f"mistake:{item_id}:{uuid.uuid4().hex[:8]}"
            jobs.append(
                {
                    "job_id": job_id,
                    "node_id": item_id,
                    "field": "mistake_explanation",
                    "messages": [{"role": "user", "content": prompt}],
                    "model": args.model,
                    "temperature": 0.0,
                    "max_tokens": int(args.max_tokens),
                    "json_mode": False,
                    "system": SYSTEM_PROMPT,
                }
            )
            job_to_item_id[job_id] = item_id
            chunk_item_lookup[item_id] = item

        results = _dispatch_batch(args.go_url, jobs, timeout_s=float(args.timeout))
        for result in results:
            job_id = str(result.get("job_id", ""))
            item_id = job_to_item_id.get(job_id)
            if not item_id:
                continue

            error = result.get("error")
            if error:
                fallback = Explanation(
                    section_heading="NOT_FOUND",
                    evidence_quote="",
                    reported_value=None,
                    error_type="ambiguous",
                    failure_reason=f"Explanation model call failed: {error}",
                    equation_with_variables=_normalize_equation_with_variables(
                        None,
                        item=chunk_item_lookup[item_id],
                        evidence_quote="",
                    ),
                    textbook_references=[],
                    confidence=0.0,
                )
                item_to_explanation[item_id] = fallback
                continue

            parsed = _parse_json_object(str(result.get("text", "")))
            if parsed is None:
                fallback = Explanation(
                    section_heading="NOT_FOUND",
                    evidence_quote="",
                    reported_value=None,
                    error_type="ambiguous",
                    failure_reason="Explanation model returned non-JSON output.",
                    equation_with_variables=_normalize_equation_with_variables(
                        None,
                        item=chunk_item_lookup[item_id],
                        evidence_quote="",
                    ),
                    textbook_references=[],
                    confidence=0.0,
                )
                item_to_explanation[item_id] = fallback
                continue

            item_to_explanation[item_id] = _normalize_explanation(
                parsed,
                item=chunk_item_lookup[item_id],
            )

        print(
            f"  processed {min(offset + batch_size, len(failed_items))}/"
            f"{len(failed_items)} fail items"
        )

    for item in failed_items:
        item_id = str(item.get("item_id", ""))
        explanation = item_to_explanation.get(item_id)
        if explanation is None:
            explanation = Explanation(
                section_heading="NOT_FOUND",
                evidence_quote="",
                reported_value=None,
                error_type="ambiguous",
                failure_reason="No explanation generated.",
                equation_with_variables=_normalize_equation_with_variables(
                    None,
                    item=item,
                    evidence_quote="",
                ),
                textbook_references=[],
                confidence=0.0,
            )
        _update_failed_item(item, explanation)

    meta = package_obj.setdefault("meta", {})
    if isinstance(meta, dict):
        if args.response_model:
            meta["model"] = args.response_model
            meta["response_model"] = args.response_model
        meta["mistake_explanation_model"] = args.model
        meta["mistake_explanation_generated_at_utc"] = time.strftime(
            "%Y-%m-%dT%H:%M:%SZ",
            time.gmtime(),
        )
        meta["mistake_explanation_fail_count"] = len(failed_items)
        meta["mistake_explanation_go_url"] = args.go_url
        meta["mistake_explanation_method"] = (
            "Section-grounded LLM analysis with textbook catalog constraints."
        )

    output_path = (
        Path(args.output).expanduser().resolve()
        if args.output
        else package_path
    )

    if args.dry_run:
        print("Dry run complete. No file written.")
        return 0

    output_path.write_text(
        json.dumps(package_obj, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Written: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
