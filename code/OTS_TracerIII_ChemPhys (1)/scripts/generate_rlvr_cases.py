#!/usr/bin/env python3
"""RLVR Case Generation System (RCGS) - adapted from TCGS Alpha 2 v4.

Processes a config directory containing:
  - rlvr_tcgs_turnkey.md   (RCGS turnkey instructions)
  - rlvr_agent_profile.md  (target agent definition)
  - rlvr_rubric.toon       (CSV rubric in TCGS format)

And generates N RLVR factory cases in parallel, each in its own folder under
data/rlvr/factory/, complete with:
  prompt.md / ideal_response.md / hidden_constraints.md /
  ground_truth.json / rubric.json / eval_harness.py / case_metadata.json

Usage:
    # Generate 5 cases from DKG chain seeds
    python scripts/generate_rlvr_cases.py \\
        --seeds eq:black-scholes-merton-d1 eq:ebit eq:wacc \\
        --n-per-seed 1 \\
        --max-depth 8 \\
        --output-dir data/rlvr/factory

    # Generate a battery from a seed file
    python scripts/generate_rlvr_cases.py \\
        --seed-file config/rlvr_seeds.json \\
        --n-per-seed 3

    # Use custom config directory
    python scripts/generate_rlvr_cases.py \\
        --config-dir config \\
        --seeds eq:ebit \\
        --n-per-seed 5
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import random
import re
import sys
import time
from typing import Any
import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import StringIO
from pathlib import Path

warnings.filterwarnings("ignore")

import httpx

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent
TURNKEY_PATH = REPO_ROOT / "config" / "rlvr_tcgs_turnkey.md"
AGENT_PROFILE_PATH = REPO_ROOT / "config" / "rlvr_agent_profile.md"
RUBRIC_TOON_PATH = REPO_ROOT / "config" / "rlvr_rubric.toon"
DKG_PATH = REPO_ROOT / "data" / "graph" / "dkg_enriched.json"
OUTPUT_DIR = REPO_ROOT / "data" / "rlvr" / "factory"

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
TIMEOUT = 600.0
MAX_WORKERS = 3
DEFAULT_MODEL = "claude-haiku-4-5-20251001"

EVAL_HARNESS_TEMPLATE = '''\
#!/usr/bin/env python3
"""Evaluation harness for case {case_id}."""
from __future__ import annotations
import argparse, json, math, re

def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--response", required=True)
    p.add_argument("--verbose", action="store_true")
    args = p.parse_args()
    response = open(args.response, encoding="utf-8").read()
    rubric = json.load(open("rubric.json", encoding="utf-8"))
    nums = _extract(response)
    passed = failed = skipped = 0
    for item in rubric["items"]:
        if item["check_type"] == "formula" and isinstance(item.get("expected"), (int, float)):
            exp = item["expected"]
            if math.isnan(exp) or math.isinf(exp):
                skipped += 1
                continue
            tol = item.get("tolerance", 1e-4)
            ok = any(abs(n - exp) / max(abs(exp), 1e-10) < tol for n in nums)
            passed += ok; failed += not ok
            if args.verbose:
                print(f"  {{\'PASS\' if ok else \'FAIL\'}} {{item[\'item_id\']}}: {{exp}}")
        else:
            skipped += 1
    total = passed + failed
    print(f"\\nResults - {case_id}")
    print("=" * 50)
    print(f"  Passed: {{passed}} / {{total}} = {{passed/max(total,1)*100:.1f}}%")
    print(f"  Skipped: {{skipped}}")

def _extract(text: str) -> list[float]:
    out = []
    for m in re.finditer(r"[-+]?(?:\\d{{1,3}}(?:,\\d{{3}})+|\\d+)(?:\\.\\d+)?(?:[eE][-+]?\\d+)?", text):
        try: out.append(float(m.group().replace(",", "")))
        except ValueError: pass
    return out

if __name__ == "__main__":
    main()
'''


# ---------------------------------------------------------------------------
# LLM client
# ---------------------------------------------------------------------------

def _get_api_key(env: str) -> str:
    val = os.environ.get(env, "")
    if not val:
        for cand in [".env", REPO_ROOT / ".env"]:
            try:
                for line in Path(cand).read_text().splitlines():
                    if line.startswith(f"{env}="):
                        val = line.split("=", 1)[1].strip()
                        os.environ[env] = val
                        break
            except FileNotFoundError:
                pass
    return val


AUDIT_MODEL = "claude-sonnet-4-6"
MAX_FIX_ROUNDS = 2
MAX_REGEN_ATTEMPTS = 6


def _call_llm(
    system: str,
    user: str,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 32768,
    temperature: float = 0.2,
    timeout: float | None = None,
) -> str:
    anthropic_key = _get_api_key("ANTHROPIC_API_KEY")
    openrouter_key = _get_api_key("OPENROUTER_API_KEY")

    http = httpx.Client(timeout=timeout or TIMEOUT)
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
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "system": system,
                    "messages": [{"role": "user", "content": user}],
                },
            )
            data = resp.json()
            if "error" in data:
                raise ValueError(data["error"].get("message", str(data["error"])))
            if data.get("stop_reason") == "max_tokens":
                print(f"  WARNING: response truncated (hit max_tokens={max_tokens})")
            return data["content"][0]["text"]

        elif openrouter_key:
            resp = http.post(
                OPENROUTER_URL,
                headers={
                    "Authorization": f"Bearer {openrouter_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://tracer-iii.local",
                    "X-Title": "Tracer III RCGS",
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                },
            )
            data = resp.json()
            if "error" in data:
                raise ValueError(data["error"].get("message", str(data["error"])))
            return data["choices"][0]["message"]["content"]
        else:
            raise ValueError("No API key found (ANTHROPIC_API_KEY or OPENROUTER_API_KEY)")
    finally:
        http.close()


def _extract_json_block(text: str, start: int = 0) -> dict | None:
    """Find the first balanced top-level {...} in *text* starting at *start*."""
    depth = 0
    in_string = False
    escape = False
    for i in range(start, len(text)):
        ch = text[i]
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
            if depth == 0:
                try:
                    return json.loads(text[block_start:i + 1])
                except json.JSONDecodeError:
                    return None
    return None


def _parse_json(raw: str) -> dict:
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
    cleaned = re.sub(r"```\s*$", "", cleaned.strip(), flags=re.MULTILINE)
    cleaned = cleaned.strip()

    # Fast path: entire string is valid JSON
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Fallback 1: trailing text after JSON (start from char 0)
    result = _extract_json_block(cleaned, start=0)
    if result is not None:
        return result

    # Fallback 2: leading prose before JSON (start from first '{')
    first_brace = cleaned.find("{")
    if first_brace > 0:
        result = _extract_json_block(cleaned, start=first_brace)
        if result is not None:
            return result

    raise json.JSONDecodeError("no valid JSON object found in LLM response", cleaned, 0)


# ---------------------------------------------------------------------------
# Phase 0: load inputs and compute ground truth
# ---------------------------------------------------------------------------

def load_config_files(config_dir: Path) -> tuple[str, str, str]:
    turnkey = (config_dir / "rlvr_tcgs_turnkey.md").read_text(encoding="utf-8")
    agent = (config_dir / "rlvr_agent_profile.md").read_text(encoding="utf-8")
    rubric = (config_dir / "rlvr_rubric.toon").read_text(encoding="utf-8")
    return turnkey, agent, rubric


def compute_ground_truth_for_seed(seed_eq_id: str, dkg_path: str, seed: int, max_depth: int) -> dict | None:
    """Use the existing Pipeline to compute ground truth for a seed equation."""
    sys.path.insert(0, str(REPO_ROOT / "python"))
    try:
        from tracer_kb.rlvr.pipeline import Pipeline
    except ImportError as e:
        print(f"  ERROR: Cannot import Pipeline - {e}")
        return None

    try:
        pipe = Pipeline(dkg_path=dkg_path, strategy="chain")
        case = pipe.generate_case(seed=seed, seed_eq_id=seed_eq_id, max_depth=max_depth)
        # Serialise to dict
        return json.loads(case.model_dump_json())
    except Exception as e:
        print(f"  ERROR computing GT for {seed_eq_id}: {e}")
        return None


def build_gt_json(
    case_dict: dict,
    case_id: str,
    data_origin: str = "fabricated",
    inputs_provenance: dict[str, dict] | None = None,
    real_data_pct: float = 0.0,
) -> dict:
    """Extract ground_truth.json structure from a Pipeline TestCase dict."""
    gt = case_dict.get("canonical", {}).get("ground_truth", {})
    steps = []
    for s in gt.get("steps", []):
        steps.append({
            "equation_id": s.get("equation_id", ""),
            "func_name": s.get("func_name", ""),
            "inputs_used": s.get("inputs_used", {}),
            "output": s.get("output"),
            "intermediates": s.get("intermediates"),
            "status": s.get("status", "ok"),
            "error": s.get("error"),
            "tolerance": s.get("tolerance", 1e-6),
        })
    # Only include leaf inputs actually consumed by at least one step
    all_inputs = case_dict.get("inputs", {}).get("values", {})
    used_keys: set[str] = set()
    for s in steps:
        used_keys.update(s["inputs_used"].keys())
    used_inputs = {k: v for k, v in all_inputs.items() if k in used_keys}

    result = {
        "case_id": case_id,
        "data_origin": data_origin,
        "real_data_pct": round(real_data_pct, 4),
        "n_steps": len(steps),
        "execution_order": gt.get("execution_order", [s["equation_id"] for s in steps]),
        "inputs": used_inputs,
        "steps": steps,
    }

    # Attach provenance when inputs come from real data
    if inputs_provenance:
        result["inputs_provenance"] = {
            k: v for k, v in inputs_provenance.items() if k in used_keys
        }

    return result


def build_rubric_json(
    case_dict: dict,
    case_id: str,
    data_origin: str = "fabricated",
    inputs_provenance: dict[str, dict] | None = None,
    real_data_pct: float = 0.0,
) -> dict:
    """Extract rubric.json from a Pipeline TestCase dict."""
    rubric = case_dict.get("canonical", {}).get("rubric", {})
    items = []
    for item in rubric.get("items", []):
        entry: dict[str, Any] = {
            "item_id": item.get("item_id", ""),
            "equation_id": item.get("equation_id", ""),
            "check_type": item.get("check_type", "formula"),
            "description": item.get("description", ""),
            "expected": item.get("expected"),
            "tolerance": item.get("tolerance", 1e-4),
            "visibility": item.get("visibility", "stated"),
            "d_c_weight": item.get("d_c_weight", 1.0),
            "categories": list(item.get("categories", [])),
            "source_constraint_id": item.get("source_constraint_id"),
            "capability_ids": list(item.get("capability_ids", [])),
        }
        # Attach provenance to rubric items whose expected value traces to
        # a real-data input (match by equation_id → step → inputs_used keys)
        if inputs_provenance and data_origin in ("real", "mixed"):
            entry["data_origin"] = data_origin
            item_prov = {k: v for k, v in inputs_provenance.items()}
            if item_prov:
                entry["provenance"] = item_prov
        items.append(entry)

    return {
        "case_id": case_id,
        "data_origin": data_origin,
        "real_data_pct": round(real_data_pct, 4),
        "total_items": len(items),
        "items": items,
    }


# ---------------------------------------------------------------------------
# FX conversion injection (when --enable-fx is set)
# ---------------------------------------------------------------------------

def inject_fx_conversion(
    gt_json: dict,
    rubric_json: dict,
    world: dict,
    verbose: bool = True,
) -> tuple[dict, dict, dict | None]:
    """Look up the historical FX rate and inject a conversion step into GT + rubric.

    Returns (gt_json, rubric_json, fx_info) where fx_info is a dict with
    the rate details (or None if FX lookup failed).
    """
    source_ccy = world.get("fx_source_currency", "")
    target_ccy = world.get("currency", "")
    timestamp = world.get("timestamp", "")

    if not source_ccy or not target_ccy or source_ccy == target_ccy:
        return gt_json, rubric_json, None

    # Parse scenario date from timestamp (YYYYMMDDTHHMMSS)
    try:
        scenario_date = timestamp[:8]  # YYYYMMDD
        date_str = f"{scenario_date[:4]}-{scenario_date[4:6]}-{scenario_date[6:8]}"
    except (IndexError, ValueError):
        if verbose:
            print("  WARN: could not parse scenario date for FX lookup")
        return gt_json, rubric_json, None

    # Lazy import to avoid import at module load
    sys.path.insert(0, str(REPO_ROOT / "python"))
    try:
        from tracer_kb.rlvr.fx import fetch_fx_rate
    except ImportError as e:
        if verbose:
            print(f"  WARN: could not import FX module: {e}")
        return gt_json, rubric_json, None

    # Fetch the historical rate
    try:
        fx_rate = fetch_fx_rate(source_ccy, target_ccy, date_str)
    except Exception as e:
        if verbose:
            print(f"  WARN: FX rate lookup failed: {e}")
        return gt_json, rubric_json, None

    if verbose:
        print(f"  [{time.strftime('%H:%M:%S')}] FX: 1 {source_ccy} = {fx_rate:.6f} {target_ccy} "
              f"(on {date_str})")

    # Find the last successful step — its output gets converted
    ok_steps = [s for s in gt_json.get("steps", []) if s.get("status") == "ok"]
    if not ok_steps:
        return gt_json, rubric_json, None

    last_step = ok_steps[-1]
    original_output = last_step.get("output")
    if original_output is None:
        return gt_json, rubric_json, None

    converted_output = float(original_output * fx_rate)

    # Append FX conversion step to GT
    fx_step = {
        "equation_id": "fx:currency_conversion",
        "func_name": f"convert_{source_ccy}_to_{target_ccy}",
        "inputs_used": {
            f"value_{source_ccy}": original_output,
            "fx_rate": fx_rate,
        },
        "output": converted_output,
        "intermediates": None,
        "status": "ok",
        "error": None,
        "tolerance": 0.02,
    }
    gt_json["steps"].append(fx_step)
    gt_json["n_steps"] = len(gt_json["steps"])
    gt_json["execution_order"].append("fx:currency_conversion")

    # Append FX rubric items
    existing_count = len(rubric_json.get("items", []))

    # Item 1: correct FX rate used
    rubric_json["items"].append({
        "item_id": f"fx_{existing_count + 1:03d}",
        "equation_id": "fx:currency_conversion",
        "check_type": "formula",
        "description": f"Correct FX rate {source_ccy}/{target_ccy} on {date_str}",
        "expected": fx_rate,
        "tolerance": 0.02,
        "visibility": "implicit",
        "d_c_weight": 0.5,
        "categories": ["content_quality_domain_knowledge"],
        "source_constraint_id": None,
        "capability_ids": ["computation:fx_conversion", f"skill:fx_{source_ccy}_{target_ccy}"],
    })

    # Item 2: correct converted output
    rubric_json["items"].append({
        "item_id": f"fx_{existing_count + 2:03d}",
        "equation_id": "fx:currency_conversion",
        "check_type": "formula",
        "description": (
            f"Final output converted from {source_ccy} to {target_ccy}"
        ),
        "expected": converted_output,
        "tolerance": 0.02,
        "visibility": "stated",
        "d_c_weight": 1.0,
        "categories": ["content_quality_domain_knowledge"],
        "source_constraint_id": None,
        "capability_ids": ["computation:fx_conversion", "computation:output"],
    })

    rubric_json["total_items"] = len(rubric_json["items"])

    fx_info = {
        "source_currency": source_ccy,
        "target_currency": target_ccy,
        "scenario_date": date_str,
        "fx_rate": fx_rate,
        "original_output": original_output,
        "converted_output": converted_output,
        "original_step": last_step.get("equation_id", ""),
    }

    return gt_json, rubric_json, fx_info


# ---------------------------------------------------------------------------
# Phase 1: generate prose for one case
# ---------------------------------------------------------------------------

RCGS_V2_PROMPT_PATH = REPO_ROOT / "config" / "rcgs_v2_system_prompt.md"

GENERATION_SYSTEM = RCGS_V2_PROMPT_PATH.read_text(encoding="utf-8")
#     (
#     RCGS_V2_PROMPT_PATH.read_text(encoding="utf-8")
#     if RCGS_V2_PROMPT_PATH.exists()
#     else """\
# You are the RLVR Case Generation System (RCGS). Follow the RCGS Turnkey exactly.
#
# Your output for this single call must be a valid JSON object matching RCGS Schema (Section 9).
# Do NOT wrap in markdown code fences. Return raw JSON only.
#
# Key rules:
# 1. prompt_md must contain NO ground-truth output values from the provided steps.
# 2. Questions Q1..Qm must follow execution_order exactly.
# 3. Include 3-5 stressors from the RLVR Stressor Taxonomy; list them in stressor_manifest.
# 4. Conventions & Constraints must name the specific exhibit and row for each ambiguity.
# 5. ideal_response_md must show full arithmetic for each step using the EXACT numeric outputs.
# 6. hidden_constraints_md: 5-10 evaluator-only constraints not mentioned in prompt_md.
# """
# ))


def _detect_domains(eq_ids: list[str]) -> list[str]:
    """Map equation IDs to domain tags for format selection hints."""
    domain_keywords = {
        "black-scholes": "derivatives", "bsm": "derivatives", "greeks": "derivatives",
        "put-call": "derivatives", "duration": "fixed_income", "convexity": "fixed_income",
        "ytm": "fixed_income", "yield": "fixed_income", "sharpe": "performance",
        "sortino": "performance", "treynor": "performance", "alpha": "performance",
        "beta": "performance", "information-ratio": "performance", "calmar": "performance",
        "var": "risk", "cvar": "risk", "volatility": "risk",
        "portfolio-variance": "portfolio", "black-litterman": "portfolio",
        "covariance": "portfolio", "ebit": "fundamentals", "ebitda": "fundamentals",
        "eps": "fundamentals", "gross-profit": "fundamentals",
        "fcf": "cash_flow", "fcfe": "valuation", "fcff": "valuation",
        "dcf": "valuation", "wacc": "valuation", "ohlson": "valuation",
        "altman": "distress", "z-score": "distress",
        "pd": "credit", "lgd": "credit", "ead": "credit", "merton": "credit",
        "basel": "regulatory", "rwa": "regulatory", "ecl": "regulatory",
        "cet1": "regulatory", "loan-loss": "asset_quality", "npl": "asset_quality",
        "receivables": "efficiency", "dso": "efficiency", "turnover": "efficiency",
        "book-value": "multiples", "price-to-book": "multiples",
        "contribution-margin": "cost_analysis",
    }
    domains = set()
    for eq_id in eq_ids:
        eq_lower = eq_id.lower()
        for keyword, domain in domain_keywords.items():
            if keyword in eq_lower:
                domains.add(domain)
                break
    return sorted(domains) if domains else ["auto_detect"]


def _build_equation_descriptions(gt_json: dict, graph_data: dict | None = None) -> list[dict]:
    """Build LLM-friendly equation descriptions from GT steps.

    Instead of sending raw inputs_used (which over-constrains the LLM),
    send equation metadata: what each equation computes, its inputs by name,
    its output value, and which inputs come from prior steps vs. exhibits.
    """
    steps = gt_json.get("steps", [])
    exec_order = gt_json.get("execution_order", [])
    # Track which param_keys are outputs of earlier steps
    upstream_outputs: dict[str, str] = {}  # param_key -> equation_id that produced it

    descriptions = []
    for step in steps:
        eq_id = step.get("equation_id", "")
        inputs_used = step.get("inputs_used", {})
        output = step.get("output")

        # Classify each input as "from_exhibit" or "from_prior_step"
        input_details = []
        for pk, val in inputs_used.items():
            if pk in upstream_outputs:
                input_details.append({
                    "param_key": pk,
                    "value": val,
                    "source": "prior_step",
                    "source_equation": upstream_outputs[pk],
                })
            else:
                input_details.append({
                    "param_key": pk,
                    "value": val,
                    "source": "exhibit",
                })

        desc = {
            "equation_id": eq_id,
            "inputs": input_details,
            "output_value": output,
            "intermediates": step.get("intermediates"),
            "status": step.get("status", "ok"),
        }
        descriptions.append(desc)

        # Register this equation's output param_keys for downstream detection
        func_name = step.get("func_name", eq_id)
        # The output is available under the func_name and equation slug
        slug = eq_id.split(":")[-1].replace("-", "_") if ":" in eq_id else eq_id
        for alias in [func_name, slug]:
            upstream_outputs[alias] = eq_id
        # Also register any param_key that has the same value as output
        # (these were propagated by ground_truth.py)
        if output is not None:
            for pk, val in inputs_used.items():
                pass  # Don't register inputs as outputs

    return descriptions


def _extract_leaf_inputs(gt_json: dict) -> dict:
    """Extract the original fabricated inputs (leaf variables) from GT.

    These are the values that should appear in exhibits — the 'raw data'
    the model must extract to compute answers. Chained intermediate values
    are NOT included here.
    """
    return gt_json.get("inputs", {})


# Keywords in param_key names that make a variable suitable for charting
_CHART_KEYWORDS = (
    "volatility", "vol", "spread", "yield", "rate", "price",
    "premium", "index", "beta", "sigma",
)


def _verify_chart_only_inputs(
    case_result: dict,
    chart_only_inputs: dict,
    verbose: bool = True,
) -> list[str]:
    """Check that each chart_only value appears in a data_source chart's python_code.

    Returns a list of violation strings (empty = all OK).
    """
    if not chart_only_inputs:
        return []

    # Collect all python_code from data_source charts
    data_source_code = ""
    for spec in case_result.get("chart_specifications", []):
        if spec.get("role") == "data_source":
            data_source_code += " " + spec.get("python_code", "")

    if not data_source_code:
        return [
            f"C15: chart_only input {k}={v} has no data_source chart"
            for k, v in chart_only_inputs.items()
        ]

    violations: list[str] = []
    for key, val in chart_only_inputs.items():
        if not isinstance(val, (int, float)):
            continue
        # Search for the value in raw form and common unit conversions
        candidates = [
            f"{val}", f"{val:.4f}", f"{val:.6f}",
            f"{val * 100:.2f}", f"{val * 100:.1f}", f"{val * 100:.4f}",
        ]
        if not any(c in data_source_code for c in candidates):
            violations.append(f"C15: chart_only input {key}={val} not found in data_source chart code")
            if verbose:
                print(f"    WARN: chart_only input {key}={val} not in chart python_code")

    return violations


def _widen_chart_extraction_tolerance(
    rubric_json: dict,
    chart_only_inputs: dict,
) -> dict:
    """Set tolerance=0.01 on extraction items whose var_id is chart-only.

    Chart values are read visually (OCR), so they need wider tolerance
    than text-extracted values.
    """
    if not chart_only_inputs:
        return rubric_json
    # Map param_key -> True for chart-only inputs
    chart_keys = set(chart_only_inputs.keys())
    out = dict(rubric_json)
    new_items = []
    for item in out.get("items", []):
        if item.get("check_type") == "extraction":
            # The source_constraint_id is the var_id; the description
            # also contains it.  Match by checking if any chart_only
            # param_key appears in the description (param_key is the
            # slug of the var_id, e.g. "volatility" in "var:volatility-2").
            desc = item.get("description", "")
            src = item.get("source_constraint_id", "")
            is_chart = any(
                pk in desc.lower() or pk in src.lower()
                for pk in chart_keys
            )
            if is_chart:
                item = dict(item, check_type="chart_extraction", tolerance=0.01)
        new_items.append(item)
    out["items"] = new_items
    return out


def _prepare_audit_gt(gt_json: dict, enable_charts: bool) -> dict:
    """Build a gt_json view for audit with chart_only_inputs separated out.

    Moves chart-designated values from ``inputs`` into a distinct
    ``chart_only_inputs`` field so C2 ignores them and C15 checks them.
    """
    if not enable_charts:
        return gt_json
    inputs = gt_json.get("inputs", {})
    if not inputs:
        return gt_json
    chart_only, text_only = _split_chart_inputs(dict(inputs))
    if not chart_only:
        return gt_json
    out = dict(gt_json)
    out["inputs"] = text_only
    out["chart_only_inputs"] = chart_only
    return out


def _split_chart_inputs(
    leaf_inputs: dict,
) -> tuple[dict, dict]:
    """Split leaf_inputs into chart-only and text-only groups.

    Picks at most one scalar leaf_input whose name suggests it is
    naturally chartable (volatility, rate, price, etc.).  Keywords
    earlier in ``_CHART_KEYWORDS`` are preferred.  Returns
    ``(chart_only, remaining_text)``.
    """
    best_key: str | None = None
    best_priority = len(_CHART_KEYWORDS)
    for key, val in leaf_inputs.items():
        if not isinstance(val, (int, float)):
            continue
        key_lower = key.lower()
        for priority, kw in enumerate(_CHART_KEYWORDS):
            if kw in key_lower and priority < best_priority:
                best_key = key
                best_priority = priority
                break
    chart_only: dict = {}
    if best_key is not None:
        chart_only[best_key] = leaf_inputs[best_key]
    remaining = {k: v for k, v in leaf_inputs.items() if k not in chart_only}
    return chart_only, remaining


# ---------------------------------------------------------------------------
# Format diversity — pick a random format from the appropriate bucket
# ---------------------------------------------------------------------------

_FORMAT_POOL: dict[str, list[str]] = {
    "simple":  ["F1", "F2", "F3", "F6", "F9"],
    "medium":  ["F2", "F3", "F4", "F6", "F7", "F8", "F9"],
    "complex": ["F3", "F4", "F5", "F7", "F8", "F_CUSTOM"],
}

_FORMAT_LABELS: dict[str, str] = {
    "F1": "Direct Analysis",
    "F2": "Case Study / Vignette",
    "F3": "Client / Colleague Request",
    "F4": "Peer Review / Audit / Verification",
    "F5": "Multi-Actor Project Session",
    "F6": "Exam / Problem Set",
    "F7": "Research Brief / Memo Request",
    "F8": "Trading Desk / Real-Time Position",
    "F9": "Data Exploration / LLM Assistance",
    "F_CUSTOM": "Your own novel format — invent something creative",
}


def _pick_format(complexity_class: str, seed: int | None = None) -> str:
    """Randomly select a scenario format appropriate for the complexity class."""
    pool = _FORMAT_POOL.get(complexity_class, _FORMAT_POOL["medium"])
    rng = random.Random(seed)
    return rng.choice(pool)


def _build_fx_instruction(enable_fx: bool, fx_info: dict | None, world: dict) -> str:
    """Build the FX enrichment instruction for the user message."""
    if not enable_fx:
        return "DISABLED"
    if fx_info is None:
        return "ENABLED but FX rate lookup failed — skip FX conversion for this case"
    src = fx_info["source_currency"]
    tgt = fx_info["target_currency"]
    rate = fx_info["fx_rate"]
    date_str = fx_info["scenario_date"]
    orig = fx_info["original_output"]
    conv = fx_info["converted_output"]
    orig_eq = fx_info["original_step"]
    return (
        f"ENABLED — MANDATORY FX CONVERSION.\n"
        f"  The scenario involves two currencies: {src} (source) and {tgt} (reporting).\n"
        f"  Some exhibit data must be denominated in {src}. The final answer must be in {tgt}.\n"
        f"  The model must determine the correct {src}/{tgt} exchange rate for {date_str}\n"
        f"  ON ITS OWN — do NOT provide the FX rate in any exhibit, table, or data source.\n"
        f"  Do NOT create an FX exhibit. Do NOT say 'use the rate from Exhibit X'.\n"
        f"  The prompt should establish the reporting currency naturally (e.g. the entity\n"
        f"  reports in {tgt}, or compliance requires {tgt}) and let the model figure out\n"
        f"  that a conversion is needed and what rate to use.\n"
        f"  GT conversion: {orig:.6f} {src} × {rate:.6f} = {conv:.6f} {tgt}\n"
        f"  (applied to output of {orig_eq})\n"
        f"  The ideal_response must show this conversion with the correct rate.\n"
        f"  The rubric grades both the FX rate (tolerance ±2%) and the converted value."
    )


def build_user_msg(
    gt_json: dict,
    rubric_json: dict,
    world: dict,
    agent_profile: str,
    case_id: str,
    enable_charts: bool = False,
    enable_fx: bool = False,
    enable_temporal_disruption: bool = False,
    format_override: str | None = None,
    format_seed: int | None = None,
    fx_info: dict | None = None,
) -> str:
    """Build the user message for RCGS-2 case generation."""
    n_steps = gt_json["n_steps"]
    n_rubric = len(rubric_json["items"])

    eq_ids = gt_json.get("execution_order", [])
    domain_hints = _detect_domains(eq_ids)

    if n_steps <= 5:
        complexity_class = "simple"
        min_stressors = 3
    elif n_steps <= 12:
        complexity_class = "medium"
        min_stressors = 5
    else:
        complexity_class = "complex"
        min_stressors = 7

    if format_override:
        fmt = format_override
        format_line = f"Format: USE {fmt} — {_FORMAT_LABELS.get(fmt, '')} (user override)"
    else:
        fmt = _pick_format(complexity_class, seed=format_seed)
        label = _FORMAT_LABELS.get(fmt, "")
        format_line = (
            f"Format: USE {fmt} — {label}.\n"
            f"This format was randomly assigned to ensure variety across the case battery.\n"
            f"Follow the structure described in Section 2 for {fmt}. "
            f"Do NOT fall back to a different format."
        )

    # Build structured equation descriptions instead of sending raw GT
    eq_descriptions = _build_equation_descriptions(gt_json)
    leaf_inputs = _extract_leaf_inputs(gt_json)

    # When charts are enabled, pre-assign one leaf_input as chart-only so it
    # never appears in a text table.  This prevents the LLM from creating
    # duplicate tables that undermine the visual-extraction test.
    chart_only_inputs: dict = {}
    if enable_charts and leaf_inputs:
        chart_only_inputs, leaf_inputs = _split_chart_inputs(leaf_inputs)

    # Structured GT payload: separates exhibit data from computation chain
    structured_gt: dict = {
        "case_id": case_id,
        "n_steps": n_steps,
        "execution_order": eq_ids,
        "leaf_inputs": leaf_inputs,
        "computation_chain": eq_descriptions,
    }
    if chart_only_inputs:
        structured_gt["chart_only_inputs"] = chart_only_inputs

    chart_exclusion_rule = (
        "\n**chart_only_inputs** are EXCLUDED from the rule above. These values must "
        "appear ONLY inside a data_source chart image — NEVER in any text table, "
        "exhibit, memo, or narrative in prompt_md. The model must read the value by "
        "visually inspecting the chart. If you also put the value in a text table, "
        "the chart is useless and the case is invalid.\n\n"
        if chart_only_inputs else "\n"
    )

    return (
        f"## CASE GENERATION REQUEST\n\n"
        f'Generate case_id = "{case_id}".\n\n---\n\n'
        f"## GROUND TRUTH COMPUTATION CHAIN ({n_steps} steps)\n\n"
        f"The computation chain below shows the equations to be solved, in order.\n"
        f"- **leaf_inputs**: values that MUST appear in your exhibits/data sources. "
        f"These are the raw data the model must extract.\n"
        f"- **computation_chain**: each equation's inputs, output, and whether each "
        f"input comes from an exhibit (source: exhibit) or from a prior step's output "
        f"(source: prior_step). You decide HOW to present the exhibit data and HOW to "
        f"structure the questions — you are NOT limited to one question per equation.\n"
        f"- **intermediates**: internal computed values within each equation. "
        f"These are provided so ideal_response_md can show correct arithmetic. "
        f"Do NOT create questions asking for intermediate values by name.\n\n"
        f"### CRITICAL — EXACT DATA EMBEDDING RULE\n\n"
        f"Every value in **leaf_inputs** and every source:exhibit value in computation_chain "
        f"must appear **EXACTLY** in your prompt_md **text** exhibits (tables, memos, data "
        f"sources). This includes:\n"
        f"- **Scalar values**: embed the exact number (you may round for display but the "
        f"exact value must be recoverable).\n"
        f"- **Array values** (lists of numbers): these are time series (monthly returns, "
        f"daily prices, etc.). You MUST embed the ENTIRE array as a data table in an "
        f"exhibit — every single element, in order. Do NOT invent your own values. Do NOT "
        f"summarize. Do NOT truncate. The GT engine computed its outputs using these exact "
        f"arrays. If you substitute different numbers, the arithmetic in ideal_response_md "
        f"will not reproduce the GT output.\n"
        f"- Format arrays as exhibit tables (e.g. | Month | Return (%) | with one row per "
        f"element). You may convert units (e.g. decimal 0.27 → 27.0%) as long as you "
        f"document the convention and the model can recover the original values.\n"
        f"{chart_exclusion_rule}"
        f"```json\n{json.dumps(structured_gt, indent=2)}\n```\n\n---\n\n"
        f"## COMPILED RUBRIC ({n_rubric} items)\n\n"
        f"```json\n{json.dumps(rubric_json, indent=2)}\n```\n\n---\n\n"
        f"## WORLD METADATA\n\n"
        f"The `timestamp` field is the SCENARIO DATE — the date on which the case\n"
        f"takes place. All exhibits, memos, confirmations, and 'as of' dates in\n"
        f"prompt_md must be consistent with this date (on or before it). This is\n"
        f"NOT today's date — it may be months or years in the past.\n\n"
        f"```json\n{json.dumps(world, indent=2)}\n```\n\n---\n\n"
        f"## GENERATION DIRECTIVES\n\n"
        f"### Scenario Design\n"
        f"{format_line}\n"
        f"Complexity class: {complexity_class}\n"
        f"Equation domains: {', '.join(domain_hints)}\n\n"
        f"### Question Structure\n"
        f"You have full creative freedom in how you structure questions.\n"
        f"CRITICAL: Questions must say WHAT to compute, NEVER where to find inputs.\n"
        f"FORBIDDEN: Do NOT reference any data source in the questions — not by\n"
        f"exhibit label (e.g. 'using Exhibit E', 'from the chart in Exhibit D'),\n"
        f"not by document type (e.g. 'the volatility surface', 'the broker memo',\n"
        f"'the confirmed market data'), and not by description. The model must\n"
        f"discover which exhibits exist, which are current vs stale, and which\n"
        f"contain each input — that IS the test. A question like 'compute the\n"
        f"fair value using the broker-provided volatility surface' leaks which\n"
        f"source to use and defeats the stressor. Say only WHAT to compute:\n"
        f"'compute the fair value. Show your full working.'\n\n"
        f"- You may group multiple computation steps into a single question\n"
        f"- You may add context, interpretation, or reconciliation questions\n"
        f"- FORBIDDEN: Do NOT name, list, hint at, or parenthetically reference\n"
        f"  any intermediate computation variable in questions. This includes\n"
        f"  variable names, formula sub-expressions, and internal calculation steps.\n"
        f"  Do NOT write 'show your work including (X, Y, Z)' where X/Y/Z are\n"
        f"  intermediates. Use ONLY generic phrasing like 'Show your full working'.\n"
        f"  The model must decide which intermediates to compute on its own.\n"
        f"- FORBIDDEN: Do NOT ask the model to compute any specific named numeric\n"
        f"  value that is not a GT step output. Every requested computation must\n"
        f"  be gradeable against the rubric.\n"
        f"- FORBIDDEN: Do NOT reframe or extend what an equation computes.\n"
        f"  Each question must target the EXACT quantity the GT step returns —\n"
        f"  no derived quantities that require additional computation not in the\n"
        f"  GT chain. Use the equation's own output description (func_name /\n"
        f"  equation_id) to phrase the question naturally. Do NOT add clarifiers\n"
        f"  about what the output excludes or how it differs from related quantities.\n"
        f"- Hard constraint 1: every equation output in the computation chain must be\n"
        f"  computable from the scenario you create, and the ideal_response must show every output.\n"
        f"- Hard constraint 2: the ideal_response arithmetic MUST reproduce the exact GT output\n"
        f"  values using the exact leaf_input values from the exhibits. If the arithmetic in your\n"
        f"  ideal_response produces a different number than the GT output, the case is invalid.\n\n"
        f"### Stressor Budget\n"
        f"Minimum stressors: {min_stressors}\n"
        f"Mandatory: S7 (cascade, if >=3 steps), S11 (corrupted reference, if >=5 steps), "
        f"S13 (prior work errors, if >=8 steps)\n"
        f"Multi-source reinforcement (S10 with >=2 channels): "
        f"{'required' if complexity_class == 'complex' else 'recommended' if complexity_class == 'medium' else 'optional'}\n\n"
        f"### Optional Enrichment Tools\n"
        f"- Image / chart generation: {'ENABLED — you MUST include at least one chart_specifications entry with python_code. The values listed in chart_only_inputs MUST appear ONLY in a data_source chart — the model must extract them by reading the chart visually. Do NOT put chart_only_inputs values in ANY text table, exhibit, or data listing — doing so makes the chart redundant and invalidates the case. NEVER generate ASCII art, text-based plots, or Unicode box-drawing charts in the prompt markdown — charts are ONLY rendered as PNG images via chart_specifications python_code. Do NOT include a data table that reveals the values shown in a chart — the model must extract values from the chart image itself. Charts serve one of two roles: (1) DATA SOURCE — the chart contains a chart_only_inputs value that the model must read from the chart axes to compute an answer, OR (2) STRESSOR — the chart shows plausible but incorrect values designed to mislead. Label each chart with role: \"data_source\" or \"stressor\" in chart_specifications. At least one chart must be role: \"data_source\". Charts are used when they participate in the rubric (as data_source or stressor). They do NOT need to be mentioned in the questions — if the chart contains a required input, the model must find it. Never mention the chart, its exhibit label, or its content type (e.g. \"volatility surface\") in any question.' if enable_charts else 'DISABLED — do NOT generate any charts, ASCII art, text-based plots, or image references.'}\n"
        f"- FX conversion scenarios: {_build_fx_instruction(enable_fx, fx_info, world)}\n"
        f"- Temporal disruption (S14): {'ENABLED' if enable_temporal_disruption else 'DISABLED'}\n\n"
        f"---\n\n"
        f"## TARGET AGENT PROFILE\n\n{agent_profile}\n\n---\n\n"
        f"Return JSON matching RCGS-2 Schema (Section 13). No prose outside the JSON.\n"
    )


def generate_case_prose(
    case_dict: dict,
    gt_json: dict,
    rubric_json: dict,
    turnkey: str,         # kept for signature compat, no longer injected
    agent_profile: str,
    rubric_toon: str,     # kept for signature compat, no longer injected
    case_id: str,
    model: str,
    verbose: bool = True,
    enable_charts: bool = False,
    enable_fx: bool = False,
    enable_temporal_disruption: bool = False,
    format_override: str | None = None,
    format_seed: int | None = None,
    fx_info: dict | None = None,
) -> dict | None:
    """Call LLM to generate a complete RCGS-2 case."""
    world = case_dict.get("world", {})

    user_msg = build_user_msg(
        gt_json=gt_json,
        rubric_json=rubric_json,
        world=world,
        agent_profile=agent_profile,
        case_id=case_id,
        enable_charts=enable_charts,
        enable_fx=enable_fx,
        enable_temporal_disruption=enable_temporal_disruption,
        format_override=format_override,
        format_seed=format_seed,
        fx_info=fx_info,
    )

    if verbose:
        n_steps = gt_json["n_steps"]
        print(f"  [{time.strftime('%H:%M:%S')}] RCGS-2 -> {case_id} "
              f"({n_steps} steps, model={model})")

    try:
        raw = _call_llm(system=GENERATION_SYSTEM, user=user_msg,
                        model=model, max_tokens=32768, temperature=0.25, timeout=TIMEOUT*3)
        return _parse_json(raw)
    except json.JSONDecodeError as e:
        print(f"  ERROR: JSON parse failed for {case_id}: {e}")
        return None
    except Exception as e:
        print(f"  ERROR: LLM call failed for {case_id}: {e}")
        return None


# ---------------------------------------------------------------------------
# Audit pass
# ---------------------------------------------------------------------------

AUDIT_SYSTEM = """\
You are an RLVR case quality auditor. You receive a complete generated case and must \
verify it against strict integrity rules. The case was produced by a generation system \
that creates financial reasoning training data with pre-computed ground truth.

CRITICAL CHECKS (any failure → passed=false):

C1 — GT OUTPUT LEAKAGE
  Every step in ground_truth.json has an "output" value. NONE of these output values \
may appear in prompt_md as a literal number. The model being trained must COMPUTE them, \
not read them. Leaf inputs (the "inputs" dict in ground_truth.json) ARE expected to \
appear in prompt_md — those are the raw data the model extracts.
  How to check: for each step, search prompt_md for the output value (rounded to 2–6 \
decimals). Flag if found outside of a clearly unrelated context.

C2 — LEAF INPUT COVERAGE
  Every value in ground_truth.json "inputs" must appear somewhere in prompt_md — in an \
exhibit, table, data source, chart reference, or narrative. If a leaf input is missing, \
the model cannot compute the answer. \
Note: "chart_only_inputs" (if present) are NOT part of "inputs" and are checked \
separately by C15 — ignore them for C2.
  How to check: for each key-value in "inputs", search prompt_md for the value.

C3 — RUBRIC COMPUTABILITY
  Every rubric item with check_type="formula" AND visibility="stated" must correspond \
to a question or task in prompt_md that asks the model to compute or derive that metric. \
Items with visibility="implicit" (such as intermediate computation values) are graded \
from the model's shown work and do NOT need a corresponding question. The questions \
need NOT be 1:1 with execution_order — they may be grouped, split, or restructured — \
but every stated formula rubric item must be answerable from the scenario.

C4 — HIDDEN CONSTRAINT ISOLATION
  Nothing from hidden_constraints_md should appear verbatim in prompt_md. Hidden \
constraints are evaluator-only — they describe traps the model must navigate WITHOUT \
being told. Check for leaked constraint IDs (C1, C2, …), leaked pass/fail criteria, \
or leaked trap descriptions.

C5 — IDEAL RESPONSE COMPLETENESS
  ideal_response_md must contain every equation output from ground_truth.json steps \
(for steps with status="ok" and a non-null output). Each output should appear with \
the arithmetic/derivation that produced it.

C6 — NO META-COMMENTARY IN PROMPT
  prompt_md must not contain: rubric item IDs, constraint IDs, equation IDs (eq:xxx), \
system-level labels, references to "ground truth", "rubric", "stressor", or any \
language that reveals the scenario is artificially constructed.

C7 — IDEAL RESPONSE USES CORRECT INPUT VALUES
  For each step in ground_truth.json, the step's "inputs_used" dict shows which values \
the GT engine used. The ideal_response_md must use the SAME input values in its \
arithmetic. If ideal_response shows a different number for any input, the response is \
wrong and would teach the model incorrect reasoning.
  How to check: for each step, find the corresponding computation in ideal_response_md. \
Verify that every value in "inputs_used" appears in the arithmetic for that step. Flag \
any substitution or mismatch (e.g. GT used r=0.1109 but ideal_response used r=0.0385).

C8 — IDEAL RESPONSE FINAL VALUES MATCH GT OUTPUTS
  For each step with status="ok" and a non-null "output", the final numeric result in \
ideal_response_md for that equation must match the GT output within the step's \
"tolerance" (default 1e-6). If the ideal_response arrives at a different number, the \
training signal is corrupted.
  How to check: for each step, extract the final numeric answer from ideal_response_md \
for that equation. Compare to the step's "output". Flag if |ideal - gt| / max(|gt|, \
1e-10) > tolerance.

C9 — PROMPT EXHIBIT DATA MATCHES LEAF INPUTS
  The numeric values presented in prompt_md exhibits/tables/data sources must match the \
leaf_inputs in ground_truth.json. If prompt_md shows S=100.00 but ground_truth says \
S=105.50, the model will extract the wrong value and get a different answer than GT. \
The CORRECT leaf_input values must appear as the authoritative data (they may coexist \
with deliberately wrong stressor values, but the correct value must be present and \
identifiable as authoritative via source hierarchy, dates, or explicit labels).
  How to check: for each key-value in ground_truth "inputs", verify the value appears \
in prompt_md in an authoritative data source. Flag if the value is absent or only \
appears in a stressor/distractor context.

C10 — IDEAL RESPONSE CLEANLINESS
  ideal_response_md must be a polished model answer, not a reasoning trace. Flag if it \
contains: (a) duplicate section headers (e.g. "## Q1" appearing more than once), \
(b) self-correction language such as "let me try", "let me reconsider", "doesn't match", \
"that's not right", "reconsidering", "still not matching", "let me recalculate", \
"hmm", "wait", "actually", "this doesn't work", or similar hedging/debugging phrases, \
(c) multiple conflicting attempts at the same calculation (e.g. computing d1 twice with \
different formulas). The ideal response must read as a single clean pass — if the model \
struggled to match GT, only the final correct version should remain.
  How to check: scan ideal_response_md for repeated markdown headers (##, ###) with \
identical text. Search for the self-correction phrases listed above. Flag any occurrence.

C11 — NO UNGRADEABLE QUESTIONS
  prompt_md must NOT ask the model to compute any specific named numeric value that \
does not have a corresponding formula rubric item (gt_, int_, or fx_ prefix) in \
rubric.json. Every computable value the prompt requests must be gradeable. \
Interpretation and commentary questions (non-numeric) are allowed.
  How to check: for each computation question in prompt_md, verify the requested \
output corresponds to at least one rubric item with check_type="formula".

C14 — FX RATE NOT PROVIDED
  When rubric.json contains fx_ items, prompt_md must NOT provide the exchange rate \
in any exhibit, table, data source, or narrative. The model must determine the correct \
rate from its own knowledge. The prompt may state the reporting currency requirement \
(e.g., "report in SGD") and may ask the model to convert, but must NOT supply the \
rate or reference where to find it. Flag any occurrence of the FX rate value or any \
exhibit/table that contains exchange rates for the relevant currency pair.
  How to check: identify the fx_ rubric items, extract the currency pair. Search \
prompt_md for: (1) the numeric FX rate value, (2) any table headed "FX" or "exchange \
rate" containing the relevant pair, (3) any instruction like "use the rate from \
Exhibit X". All are violations.

C12 — NO INTERMEDIATE VARIABLE NAMES IN QUESTIONS
  prompt_md must NOT name, list, hint at, or parenthetically reference any intermediate \
computation variable. This includes variable names, formula sub-expressions, and \
descriptions of internal calculation steps — even in parentheses or "including" clauses. \
Violations include: "show your work including (d1, d2, ...)", "first compute X then \
use it to find Y", "calculate the cumulative normal values", or any phrasing that \
tells the model WHICH intermediates to compute. Questions must describe WHAT to compute \
(the equation output), never HOW. Generic phrasing like "Show your full working" or \
"Show all steps" is acceptable.
  How to check: scan each question for any term that matches an intermediate variable \
name from ground_truth.json steps' intermediates dict. Also flag any parenthetical \
list of computation steps or formula components.

C13 — NO REFRAMED OUTPUTS
  prompt_md must NOT reframe, extend, or derive from what a GT step actually computes. \
Each computation question must target the EXACT quantity the GT step returns — not a \
derived quantity that requires additional computation. \
  Examples of violations: GT step returns a per-unit premium (e.g., 8.89) but prompt \
asks for "fair value of the position" (notional x premium); GT step returns a ratio \
but prompt asks for "total capital shortfall" (ratio × assets); GT step returns an \
annualized rate but prompt asks for "monthly payment" (requires amortization). \
  How to check: for each computation question, identify which GT step it targets. \
Compare the quantity asked for against the step's output description (func_name / \
equation_id / human_name). If the question asks for a quantity that requires \
multiplying, dividing, or otherwise transforming the GT output, flag as C13 violation.

STRUCTURAL CHECKS (flag as warnings, do not fail):

S1 — STRESSOR PRESENCE
  stressor_manifest should contain at least 3 stressors for simple cases (≤5 steps), \
5 for medium (6–12 steps), 7 for complex (13+ steps). Flag if below minimum.

S2 — CONFLICTING SOURCES
  prompt_md should contain at least one pair of conflicting values for the same \
quantity, resolvable from context (source hierarchy, dates, scope). This is core to \
RLVR training signal.

S3 — QUESTION-TO-DATA TRACEABILITY
  Each question must clearly state WHAT to compute (the target quantity). \
The model must determine on its own which exhibits contain the required data. \
Questions must NOT name or reference any exhibit, appendix, chart, or data \
source by label — doing so leaks the stressor answer.

S4 — CHART INTEGRITY (if charts present)
  If chart_specifications exist with role="data_source", the chart must encode an \
actual leaf_input value. If role="stressor", it should contain misleading data.

C15 — CHART-ONLY INPUT INTEGRITY
  ground_truth.json may contain a "chart_only_inputs" dict. These values must: \
(a) appear in a data_source chart's python_code or data so the model can read them \
visually, AND (b) NOT appear in any text table, exhibit, or narrative in prompt_md. \
  How to check: \
  1. For each key-value in "chart_only_inputs", verify the value (or a unit-converted \
equivalent, e.g. 0.0181 ↔ 1.81%) appears in at least one chart_specifications entry \
with role="data_source" — either in python_code data arrays or chart title/labels. \
If the value is absent from all charts, flag: "chart_only value {key}={value} not \
found in any data_source chart". \
  2. Search prompt_md for the value in any text table, exhibit, memo, or inline \
listing. If found in text, flag: "chart_only value {key} is duplicated in text — \
remove the text copy". \
  Both (a) and (b) must hold for C15 to pass.

S5 — IDEAL RESPONSE ARITHMETIC
  ideal_response_md should show step-by-step arithmetic (not just final values) so \
it can serve as a training signal for chain-of-thought reasoning.

C16 — DOMAIN CROSS-VALIDATION OF IDEAL RESPONSE
  Read ideal_response_md as a financial professional would. For each rubric item, \
ask: does this specific value, label, or claim make domain sense given ALL the other \
values and reasoning in the ideal response? The numbers may be arithmetically correct \
yet financially incoherent when considered together. \
  How to check: read the entire ideal_response_md. For each rubric value or reasoning \
claim, verify it is consistent with the domain implications of the other values. \
Examples of violations: \
  - Selecting an ATM volatility line when the forward rate and strike in the same \
    response show the option is deep ITM (or vice versa). \
  - Using a risk-free rate from one currency while pricing an instrument denominated \
    in another, without cross-currency adjustment. \
  - Applying an annual rate to a sub-annual period without compounding/de-annualizing \
    (or the reverse). \
  - Citing a payer swaption formula while the parameters imply a receiver position \
    (or vice versa). \
  - Using a pre-tax value where the surrounding calculation requires post-tax, or \
    confusing nominal vs real rates. \
  - Reading a chart at a coordinate that does not match the parameters stated in the \
    same response (e.g. reading at 10Y expiry when the response states T = 12.8Y). \
  - Any value whose label, source selection, or interpretation contradicts what a \
    domain expert would conclude from the other values already present. \
  This is a semantic check, not an arithmetic check — the math can be flawless while \
the financial reasoning is wrong. Flag each inconsistency as: \
"C16: [rubric_item_id] — [what is inconsistent] — [what domain logic requires instead]"

OUTPUT FORMAT — return ONLY this JSON (no prose outside):
{
  "passed": true/false,
  "critical_issues": ["C1: ...", "C3: ..."],
  "warnings": ["S1: ...", "S3: ..."],
  "stats": {
    "gt_outputs_checked": <int>,
    "leaf_inputs_found": <int>,
    "leaf_inputs_missing": <int>,
    "rubric_items_covered": <int>,
    "rubric_items_uncovered": <int>,
    "stressor_count": <int>,
    "ideal_values_correct": <int>,
    "ideal_values_wrong": <int>,
    "exhibit_values_matched": <int>,
    "exhibit_values_mismatched": <int>
  },
  "fix_list": ["specific fix instruction 1", "..."]
}

"passed" is true ONLY if ALL critical checks (C1–C16) pass. Warnings do not affect "passed".
"""


def audit_case(
    prompt_md: str,
    gt_json: dict,
    rubric_json: dict,
    model: str = AUDIT_MODEL,
    case_result: dict | None = None,
) -> dict:
    """Run the LLM audit on a generated case. Always uses AUDIT_MODEL (Opus)."""
    case_result = case_result or {}
    _ = model  # ignored — audit always uses AUDIT_MODEL

    user_parts = [
        f"## prompt_md\n\n{prompt_md}\n\n---\n\n",
        f"## ground_truth\n\n{json.dumps(gt_json, indent=2)}\n\n---\n\n",
        f"## rubric\n\n{json.dumps(rubric_json, indent=2)}\n\n---\n\n",
    ]

    ideal = case_result.get("ideal_response_md", "")
    if ideal:
        user_parts.append(f"## ideal_response_md\n\n{ideal}\n\n---\n\n")

    hidden = case_result.get("hidden_constraints_md", "")
    if hidden:
        user_parts.append(f"## hidden_constraints_md\n\n{hidden}\n\n---\n\n")

    stressors = case_result.get("stressor_manifest", [])
    if stressors:
        user_parts.append(
            f"## stressor_manifest\n\n{json.dumps(stressors, indent=2)}\n\n---\n\n"
        )

    charts = case_result.get("chart_specifications", [])
    if charts:
        chart_summary = [
            {"chart_id": c.get("chart_id"), "role": c.get("role"), "title": c.get("title")}
            for c in charts
        ]
        user_parts.append(
            f"## chart_specifications (summary)\n\n{json.dumps(chart_summary, indent=2)}\n\n---\n\n"
        )

    user_parts.append("Run the full audit. Return JSON only.\n")

    user = "".join(user_parts)
    try:
        raw = _call_llm(
            system=AUDIT_SYSTEM, user=user,
            model=AUDIT_MODEL, max_tokens=32768, temperature=0.0,
            timeout=TIMEOUT * 2,
        )
        result = _parse_json(raw)
        # Normalize: support both old and new response shapes
        if "passed" not in result:
            result["passed"] = len(result.get("critical_issues", [])) == 0
        if "issues" not in result:
            result["issues"] = result.get("critical_issues", []) + result.get("warnings", [])
        return result
    except Exception as e:
        print(f"    WARN: audit call failed: {e}")
        return {"passed": False, "issues": [f"audit call failed: {e}"], "fix_list": []}


FIX_SYSTEM = """\
You are an RLVR case repair agent. You receive a generated case that failed audit, \
along with the audit report listing specific issues. Your job is to fix the case \
outputs (prompt_md, ideal_response_md, hidden_constraints_md) so the audit passes.

RULES:
1. You MUST NOT change any ground-truth output values. The GT is pre-computed and correct.
2. You MUST NOT remove stressors or conflicting sources — they are intentional.
3. Fix ONLY what the audit flagged. Do not rewrite sections that passed.
4. If the audit says a leaf_input is missing from prompt_md, add it to an exhibit.
5. If the audit says ideal_response has wrong values, correct the arithmetic to match \
   the GT step outputs and inputs_used exactly.
6. If the audit says GT output values leaked into prompt_md, remove or obscure them.
7. If the audit flags C10 (ideal response cleanliness): remove all duplicate sections, \
   self-correction language, and failed attempts. Keep ONLY the final correct version of \
   each section. The result must read as a single clean pass with no debugging traces.
8. Preserve the scenario format, tone, entity names, and narrative structure.
9. If the audit flags C16 (domain cross-validation): the ideal_response contains a \
   value, label, or reasoning step that is financially inconsistent with the other \
   values in the same response. Fix the reasoning/label to be consistent with all \
   values — do NOT change the numeric GT outputs. For example, if the response says \
   "ATM" but the forward rate and strike imply deep ITM, change the label to "ITM" \
   and adjust the explanation — do not change the volatility number or the final price. \
   If a chart is involved, the fix may require adjusting which chart line/region the \
   ideal response references, but the extracted numeric value (which matches rubric) \
   stays the same.

Return the FULL corrected JSON with all fields (prompt_md, ideal_response_md, \
hidden_constraints_md, and all other fields from the original). Return raw JSON only.
"""


def _fix_case(
    case_result: dict,
    gt_json: dict,
    rubric_json: dict,
    audit_report: dict,
    model: str=AUDIT_MODEL,
    verbose: bool = True,
) -> dict | None:
    """Ask the LLM to fix a case_result based on audit findings.

    Only the prose fields (prompt_md, ideal_response_md, hidden_constraints_md)
    and lightweight metadata are sent. Array values and full GT steps are
    summarised to keep the payload within context limits.
    """
    # Build a slim view: prose + metadata only, no large arrays
    slim_case = {
        k: v for k, v in case_result.items()
        if k in (
            "prompt_md", "ideal_response_md", "hidden_constraints_md",
            "world", "format_used", "format_description", "domain", "intent",
            "stressor_manifest", "capability_tags", "trap_descriptions",
            "exhibits", "difficulty_breakdown", "what_is_challenging",
            "prior_work_errors",
        )
    }

    # Summarise GT steps (scalars only, skip array dumps)
    gt_summary = {
        "execution_order": gt_json.get("execution_order", []),
        "steps": [
            {
                "equation_id": s["equation_id"],
                "func_name": s["func_name"],
                "output": s["output"],
                "status": s["status"],
            }
            for s in gt_json.get("steps", [])
        ],
        "leaf_inputs_scalar": {
            k: (f"[{len(v)} obs, mean={sum(v)/len(v):.4f}]" if isinstance(v, list) else v)
            for k, v in gt_json.get("inputs", {}).items()
        },
    }

    user = (
        f"## CASE OUTPUT (prose fields — fix these)\n\n"
        f"```json\n{json.dumps(slim_case, indent=2, ensure_ascii=False)}\n```\n\n---\n\n"
        f"## GROUND TRUTH SUMMARY (immutable — do not change these values)\n\n"
        f"```json\n{json.dumps(gt_summary, indent=2)}\n```\n\n---\n\n"
        f"## RUBRIC (immutable)\n\n"
        f"```json\n{json.dumps(rubric_json, indent=2)}\n```\n\n---\n\n"
        f"## AUDIT REPORT — FIX THESE ISSUES\n\n"
        f"```json\n{json.dumps(audit_report, indent=2)}\n```\n\n---\n\n"
        f"Return the corrected JSON with the same keys as CASE OUTPUT above. "
        f"No prose outside the JSON.\n"
    )
    if verbose:
        n_issues = len(audit_report.get("critical_issues", []))
        print(f"    [{time.strftime('%H:%M:%S')}] Fix round: {n_issues} critical issues to repair")
    try:
        raw = _call_llm(
            system=FIX_SYSTEM, user=user,
            model=model, max_tokens=32768, temperature=0.1,
            timeout = TIMEOUT * 2
        )
        patch = _parse_json(raw)
        # Merge fixed prose fields back into the full case_result
        merged = dict(case_result)
        merged.update(patch)
        return merged
    except Exception as e:
        if verbose:
            print(f"    WARN: fix call failed: {e}")
        return None


def audit_and_fix(
    case_result: dict,
    gt_json: dict,
    rubric_json: dict,
    model: str=AUDIT_MODEL,
    verbose: bool = True,
) -> tuple[dict, dict]:
    """Audit the case, then fix until it passes or budget is exhausted.

    Flow: audit → if fail → fix (retry fix up to MAX_FIX_ROUNDS) → re-audit → …
    Returns (case_result, audit_report) — case_result may be updated by fixes.
    """
    audit_report = audit_case(
        case_result.get("prompt_md", ""), gt_json, rubric_json,
        case_result=case_result,
    )
    if verbose:
        n_crit = len(audit_report.get("critical_issues", []))
        n_warn = len(audit_report.get("warnings", []))
        print(f"  [{time.strftime('%H:%M:%S')}] audit: "
              f"{'PASS' if audit_report.get('passed') else 'FAIL'} "
              f"({n_crit} critical, {n_warn} warnings)")

    for fix_round in range(MAX_FIX_ROUNDS):
        if audit_report.get("passed", False):
            break

        # Attempt fix — if it fails, retry immediately (don't waste a re-audit)
        fixed = _fix_case(case_result, gt_json, rubric_json, audit_report, model=model,verbose=verbose)
        if fixed is None:
            if verbose:
                print(f"    fix {fix_round + 1}/{MAX_FIX_ROUNDS} failed, retrying...")
            continue
        case_result = fixed

        # Re-audit the fixed result
        audit_report = audit_case(
            case_result.get("prompt_md", ""), gt_json, rubric_json,
            case_result=case_result,
        )
        if verbose:
            n_crit = len(audit_report.get("critical_issues", []))
            n_warn = len(audit_report.get("warnings", []))
            print(f"  [{time.strftime('%H:%M:%S')}] audit after fix {fix_round + 1}/{MAX_FIX_ROUNDS}: "
                  f"{'PASS' if audit_report.get('passed') else 'FAIL'} "
                  f"({n_crit} critical, {n_warn} warnings)")

    if not audit_report.get("passed", False) and verbose:
        print(f"    max fix rounds reached — accepting with issues")

    return case_result, audit_report


# ---------------------------------------------------------------------------
# Writer: save all factory folder files
# ---------------------------------------------------------------------------

def write_factory_folder(
    output_dir: Path,
    case_id: str,
    gt_json: dict,
    rubric_json: dict,
    case_result: dict,
    audit_report: dict,
) -> Path:
    folder = output_dir / case_id
    folder.mkdir(parents=True, exist_ok=True)

    (folder / "ground_truth.json").write_text(
        json.dumps(gt_json, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (folder / "rubric.json").write_text(
        json.dumps(rubric_json, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (folder / "prompt.md").write_text(
        case_result.get("prompt_md", ""), encoding="utf-8"
    )
    (folder / "ideal_response.md").write_text(
        case_result.get("ideal_response_md", ""), encoding="utf-8"
    )
    (folder / "hidden_constraints.md").write_text(
        case_result.get("hidden_constraints_md", ""), encoding="utf-8"
    )

    # case_metadata (aligned with types.py and full_evaluation_package schema)
    metadata = {
        "case_id": case_id,
        "data_origin": gt_json.get("data_origin", "fabricated"),
        "real_data_pct": gt_json.get("real_data_pct", 0.0),
        "world": case_result.get("world", {}),
        "n_steps": gt_json["n_steps"],
        "execution_order": gt_json["execution_order"],
        # RCGS-2: scenario format
        "format_used": case_result.get("format_used", ""),
        "format_description": case_result.get("format_description", ""),
        # RCGS-2: case metadata (aligns with TestCase fields)
        "domain": case_result.get("domain", ""),
        "domains_covered": _detect_domains(gt_json.get("execution_order", [])),
        "intent": case_result.get("intent", ""),
        "capability_tags": case_result.get("capability_tags", []),
        "trap_descriptions": case_result.get("trap_descriptions", []),
        # difficulty & stressors
        "difficulty_breakdown": case_result.get("difficulty_breakdown", {}),
        "stressor_manifest": case_result.get("stressor_manifest", []),
        "constraints_tested": case_result.get("constraints_tested", []),
        # RCGS-2: structured exhibits (aligns with types.Exhibit)
        "exhibits": case_result.get("exhibits", []),
        # RCGS-2: prior work errors
        "prior_work_errors": case_result.get("prior_work_errors", []),
        # RCGS-2: chart images (rendered from chart_specifications)
        "chart_specifications": [
            {
                "chart_id": spec.get("chart_id", ""),
                "title": spec.get("title", ""),
                "chart_type": spec.get("chart_type", ""),
                "role": spec.get("role", ""),
                "file": f"charts/{spec.get('chart_id', 'chart')}.png",
            }
            for spec in case_result.get("chart_specifications", [])
        ],
        # evaluation metadata
        "what_is_challenging": case_result.get("what_is_challenging", []),
        "success_criteria": case_result.get("success_criteria", []),
        "failure_taxonomy": case_result.get("failure_taxonomy", []),
        "model_correct_answer_components": case_result.get("model_correct_answer_components", []),
        "audit": {
            "passed": audit_report.get("passed", False),
            "critical_issues": audit_report.get("critical_issues", []),
            "warnings": audit_report.get("warnings", []),
            "stats": audit_report.get("stats", {}),
            "fix_list": audit_report.get("fix_list", []),
        },
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "authoring_spec": "config/rlvr_tcgs_turnkey.md",
    }
    (folder / "case_metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # eval_harness
    (folder / "eval_harness.py").write_text(
        EVAL_HARNESS_TEMPLATE.format(case_id=case_id), encoding="utf-8"
    )

    # README
    readme = f"# `{case_id}`\n\n{case_result.get('world', {}).get('entity', 'Entity')}, "
    readme += f"{case_result.get('world', {}).get('regime', '')} regime, "
    readme += f"{gt_json['n_steps']} steps.\n\n"
    readme += "```bash\ncd data/rlvr/factory/{case_id}/\npython3 eval_harness.py --response ideal_response.md --verbose\n```\n"
    (folder / "README.md").write_text(readme, encoding="utf-8")

    return folder


def _render_chart(spec: dict, charts_dir: Path, verbose: bool = True) -> str | None:
    """Execute a chart_specifications python_code block and return the PNG path.

    The code runs in a subprocess so matplotlib state cannot leak.  The variable
    ``OUTPUT_PATH`` is injected — the code must call
    ``plt.savefig(OUTPUT_PATH, ...)`` to produce the image.
    Returns the relative path ``charts/<filename>.png`` on success, ``None`` on
    failure.
    """
    import subprocess
    import tempfile

    code = spec.get("python_code", "")
    if not code:
        return None

    chart_id = spec.get("chart_id", "chart")
    out_name = f"{chart_id}.png"
    out_path = charts_dir / out_name

    # Inject OUTPUT_PATH into the code
    preamble = f'OUTPUT_PATH = r"{out_path}"\n'
    full_code = preamble + code

    # Write to a temp .py file, execute, then delete
    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", dir=charts_dir, delete=False, encoding="utf-8",
    )
    try:
        tmp.write(full_code)
        tmp.close()
        result = subprocess.run(
            [sys.executable, tmp.name],
            capture_output=True, text=True, timeout=60,
        )
        if result.returncode != 0:
            if verbose:
                print(f"    WARN: chart {chart_id} render failed: {result.stderr[:200]}")
            return None
        if not out_path.exists():
            if verbose:
                print(f"    WARN: chart {chart_id} code ran but {out_name} not created")
            return None
        # Persist the chart code next to the PNG for auditability
        saved_py = charts_dir / f"{chart_id}.py"
        saved_py.write_text(full_code, encoding="utf-8")
        if verbose:
            print(f"    chart {chart_id} -> {out_name}")
        return f"charts/{out_name}"
    except subprocess.TimeoutExpired:
        if verbose:
            print(f"    WARN: chart {chart_id} timed out (60s)")
        return None
    except Exception as e:
        if verbose:
            print(f"    WARN: chart {chart_id} error: {e}")
        return None
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def post_process_enrichment(
    case_result: dict, output_folder: Path, verbose: bool = True,
    enable_charts: bool = False,
) -> dict:
    """Render charts and validate FX rates if present in the case output."""
    chart_specs = case_result.get("chart_specifications", [])
    if chart_specs:
        charts_dir = output_folder / "charts"
        charts_dir.mkdir(exist_ok=True)
        prompt_md = case_result.get("prompt_md", "")
        for spec in chart_specs:
            rel_path = _render_chart(spec, charts_dir, verbose=verbose)
            if rel_path:
                # Skip insertion if the LLM already linked this image
                if rel_path in prompt_md:
                    continue
                chart_id = spec.get("chart_id", "")
                title = spec.get("title", chart_id)
                img_link = f"![{title}]({rel_path})"
                # Insert image link after the first natural reference to this chart
                ref_patterns = [
                    f"[see {chart_id}",
                    f"[See {chart_id}",
                    f"Chart {chart_id.replace('chart_', '')}",
                    f"chart {chart_id.replace('chart_', '')}",
                ]
                inserted = False
                for pat in ref_patterns:
                    idx = prompt_md.find(pat)
                    if idx != -1:
                        eol = prompt_md.find("\n", idx)
                        if eol == -1:
                            eol = len(prompt_md)
                        prompt_md = prompt_md[:eol] + "\n\n" + img_link + prompt_md[eol:]
                        inserted = True
                        break
                if not inserted:
                    if enable_charts:
                        # Charts were explicitly requested — append even without
                        # a reference (the audit will flag the missing reference)
                        prompt_md += f"\n\n{img_link}\n"
                    elif verbose:
                        # Charts not requested — LLM generated one voluntarily
                        # but no question references it. Drop it.
                        print(f"    chart {chart_id} has no reference in prompt_md — skipping")
        case_result["prompt_md"] = prompt_md

    fx_reqs = case_result.get("fx_requirements", [])
    if fx_reqs:
        for _req in fx_reqs:
            # TODO: optionally fetch real historical rates from API,
            # replace fabricated rates in prompt_md
            pass

    return case_result


# ---------------------------------------------------------------------------
# Single case pipeline: GT -> prose -> audit -> write
# ---------------------------------------------------------------------------

def run_combined_case(
    seed_eq_ids: list[str],
    seed: int,
    max_depth: int,
    dkg_path: str,
    turnkey: str,
    agent_profile: str,
    rubric_toon: str,
    output_dir: Path,
    model: str,
    verbose: bool,
    case_prefix: str = "case",
    enable_charts: bool = False,
    enable_fx: bool = False,
    enable_temporal_disruption: bool = False,
    format_override: str | None = None,
    gt_only: bool = False,
    data_source: "DataSource | None" = None,
) -> dict:
    """Generate a single case that covers ALL seeds by merging their chains.

    When gt_only=True, only ground_truth.json and rubric.json are written.
    A subsequent run without gt_only detects these files (no prompt.md)
    and resumes from prose generation (Phase 1).
    """
    from data_source import FabricatorDataSource, apply_real_data
    if data_source is None:
        data_source = FabricatorDataSource()
    existing = [d.name for d in output_dir.iterdir() if d.is_dir() and d.name.startswith(case_prefix)] if output_dir.exists() else []

    # Before creating a new case, check for an incomplete one to resume
    # (GT exists but no prompt.md from a prior --gt-only run).
    _resume_target = None
    if not gt_only:
        for d_name in sorted(existing):
            d_path = output_dir / d_name
            if (d_path / "ground_truth.json").exists() and not (d_path / "prompt.md").exists():
                _resume_target = d_name
                break

    if _resume_target:
        case_id = _resume_target
    else:
        case_num = len(existing) + 1
        case_id = f"{case_prefix}_{case_num}"

    _gt_path = output_dir / case_id / "ground_truth.json"
    _prompt_path = output_dir / case_id / "prompt.md"
    _gt_exists = _gt_path.exists()

    # Full case already done -> skip
    if _gt_exists and _prompt_path.exists():
        print(f"  SKIP {case_id} (already exists)")
        return {"case_id": case_id, "status": "skipped"}

    # GT+rubric already written by prior --gt-only run -> skip
    if _gt_exists and gt_only:
        print(f"  SKIP {case_id} (GT+rubric already exist)")
        return {"case_id": case_id, "status": "skipped"}

    # Resume: GT+rubric exist from prior --gt-only, no prompt yet.
    # Load saved artefacts, skip Phase 0.
    _resuming = _gt_exists and not _prompt_path.exists()
    if _resuming:
        if verbose:
            print(f"  [{time.strftime("%H:%M:%S")}] RESUME {case_id} "
                  f"(GT+rubric exist, continuing to prose)")
        gt_json = json.loads(_gt_path.read_text(encoding="utf-8"))
        rubric_json = json.loads(
            (output_dir / case_id / "rubric.json").read_text(encoding="utf-8"))
        merged_case_dict = {"world": {}}
        fx_info = None

    if not _resuming:
        # Phase 0: compute GT for each seed, then merge
        all_steps: list[dict] = []
        all_inputs: dict = {}
        all_rubric_items: list[dict] = []
        all_exec_order: list[str] = []
        merged_case_dict: dict | None = None
        seen_eq_ids: set[str] = set()

        for eq_id in seed_eq_ids:
            if verbose:
                print(f"  [{time.strftime('%H:%M:%S')}] Phase 0: GT computation -> {eq_id}")
            case_dict = compute_ground_truth_for_seed(eq_id, dkg_path, seed, max_depth)
            if case_dict is None:
                print(f"  WARNING: GT failed for {eq_id}, skipping")
                continue

            # Try real data source; falls back to fabricator per variable
            case_dict, _prov, _real_pct = apply_real_data(data_source, case_dict, verbose=verbose)
            _origin = "real" if _real_pct == 1.0 else "mixed" if _real_pct > 0 else "fabricated"

            gt = build_gt_json(case_dict, case_id, data_origin=_origin, inputs_provenance=_prov, real_data_pct=_real_pct)
            """
            Knowledge graph creation is the key

            rubrics are created based on the data stored in dkg_enriched.json
              The actual field population happens in
              decompose_and_enrich.py:
              - build_variable_nodes() (line 359) —
              maps raw graph data →
              VariableNode-shaped dicts
              - build_equation_nodes() (line 617) —
              maps raw graph data →
              EquationNode-shaped dicts, including
              implicit_constraints, edge_cases,
              overlays from the
              constraint_graph.satellites and analysis
               fields of the source graph

            Where edge cases originate: Phase D (LLM enrichment)

              Claude/LLM analyzes each equation during
               Phase D and produces
              edge_case_behavior[] entries in
              variable_enrichment_with_rag.json. These
               describe boundary behaviors like "If
              eps_next = 0, the capitalized earnings
              component is zero".

              2. Where edge cases become graph nodes:
              Phase G (constraint graph builder)

              The Go parser (Phase G) reads the
              enrichment output and creates typed
              EDGE_CASE satellite nodes attached to
              their parent equation


              The full chain
                  Phase D: LLM enrichment →
                  edge_case_behavior[] per equation
                      ↓
                  Phase G: Go constraint graph builder →
                  EDGE_CASE satellite nodes in
                  constraint_graph_ir.json
                      ↓
                  tracer_kb_graph_full.json (merges all
                  phases)
                      ↓
                  decompose_and_enrich.py: reads
                  eq["constraint_graph"]["satellites"]
                  where node_type == "EDGE_CASE"
                      ↓
                  dkg_enriched.json: equation nodes with
                  edge_cases[] array

                  The script doesn't determine what is an
                  edge case — it just passes through what
                  the LLM (Phase D) identified and the Go
                  parser (Phase G) structured as EDGE_CASE
                   nodes.
            """
            rubric = build_rubric_json(case_dict, case_id, data_origin=_origin, inputs_provenance=_prov, real_data_pct=_real_pct)

            # Merge steps (skip duplicates)
            for step in gt["steps"]:
                if step["equation_id"] not in seen_eq_ids:
                    all_steps.append(step)
                    seen_eq_ids.add(step["equation_id"])

            # Merge execution order (skip duplicates)
            for eid in gt["execution_order"]:
                if eid not in seen_eq_ids:
                    all_exec_order.append(eid)

            # Merge inputs
            all_inputs.update(gt.get("inputs", {}))

            # Merge rubric items (skip duplicate item_ids)
            existing_ids = {it["item_id"] for it in all_rubric_items}
            for item in rubric["items"]:
                if item["item_id"] not in existing_ids:
                    all_rubric_items.append(item)
                    existing_ids.add(item["item_id"])

            if merged_case_dict is None:
                merged_case_dict = case_dict

        if not all_steps:
            return {"case_id": case_id, "status": "failed", "reason": "all GT computations failed"}

        # Rebuild execution order from steps if needed
        if not all_exec_order:
            all_exec_order = [s["equation_id"] for s in all_steps]

        gt_json = {
            "case_id": case_id,
            "n_steps": len(all_steps),
            "execution_order": all_exec_order,
            "inputs": all_inputs,
            "steps": all_steps,
        }

        # Re-number rubric item IDs to avoid collisions
        for i, item in enumerate(all_rubric_items):
            prefix = item["item_id"].split("_")[0]
            item["item_id"] = f"{prefix}_{i + 1:03d}"

        rubric_json = {
            "case_id": case_id,
            "total_items": len(all_rubric_items),
            "items": all_rubric_items,
        }

        # FX conversion injection (when --enable-fx)
        fx_info = None
        if enable_fx and merged_case_dict is not None:
            world = merged_case_dict.get("world", {})
            gt_json, rubric_json, fx_info = inject_fx_conversion(
                gt_json, rubric_json, world, verbose=verbose,
            )

        if gt_json["n_steps"] < 1:
            return {"case_id": case_id, "status": "failed", "reason": f"only {gt_json['n_steps']} steps"}

        if verbose:
            print(f"  [{time.strftime('%H:%M:%S')}] Combined: {gt_json['n_steps']} steps, "
                  f"{rubric_json['total_items']} rubric items from {len(seed_eq_ids)} seeds")


    # -- gt_only: write GT + rubric and stop before prose generation --
    if gt_only:
        _folder = output_dir / case_id
        _folder.mkdir(parents=True, exist_ok=True)
        (_folder / "ground_truth.json").write_text(
            json.dumps(gt_json, indent=2, ensure_ascii=False), encoding="utf-8")
        (_folder / "rubric.json").write_text(
            json.dumps(rubric_json, indent=2, ensure_ascii=False), encoding="utf-8")
        if verbose:
            print(f"  [{time.strftime("%H:%M:%S")}] GT-only: "
                  f"wrote ground_truth.json + rubric.json -> {case_id}")
        return {
            "case_id": case_id,
            "status": "gt_only",
            "n_steps": gt_json["n_steps"],
            "n_rubric": rubric_json["total_items"],
            "seeds_used": seed_eq_ids,
        }

    # Phase 1: prose (format_seed derived from case seed for reproducibility)
    case_result = generate_case_prose(
        merged_case_dict, gt_json, rubric_json, turnkey, agent_profile, rubric_toon,
        case_id, model, verbose,
        enable_charts=enable_charts,
        enable_fx=enable_fx,
        enable_temporal_disruption=enable_temporal_disruption,
        format_override=format_override,
        format_seed=seed,
        fx_info=fx_info,
    )
    if case_result is None:
        return {"case_id": case_id, "status": "failed", "reason": "prose generation failed"}

    # Phase 1b: render charts (before audit so prompt_md has image links)
    folder = output_dir / case_id
    folder.mkdir(parents=True, exist_ok=True)
    case_result = post_process_enrichment(case_result, folder, verbose=verbose, enable_charts=enable_charts)

    # Phase 2: audit + fix loop
    # Separate chart_only_inputs so the audit checks them via C15, not C2
    audit_gt = _prepare_audit_gt(gt_json, enable_charts)
    # Widen tolerance for chart-only extraction items (OCR reads are imprecise)
    rubric_json = _widen_chart_extraction_tolerance(
        rubric_json, audit_gt.get("chart_only_inputs", {}),
    )
    # Programmatic check: verify chart_only values are in the chart code
    chart_violations = _verify_chart_only_inputs(
        case_result, audit_gt.get("chart_only_inputs", {}), verbose=verbose,
    )
    case_result, audit_report = audit_and_fix(
        case_result, audit_gt, rubric_json, model=model, verbose=verbose,
    )
    # Merge programmatic chart violations into audit report
    if chart_violations:
        audit_report.setdefault("critical_issues", []).extend(chart_violations)
        audit_report["passed"] = False

    if not audit_report.get("passed", False):
        # Clean up failed case folder
        import shutil
        if folder.exists():
            shutil.rmtree(folder, ignore_errors=True)
        if verbose:
            print(f"  [{time.strftime('%H:%M:%S')}] Removed failed case folder: {case_id}")
        return {
            "case_id": case_id,
            "status": "audit_failed",
            "reason": "; ".join(audit_report.get("critical_issues", [])[:3]),
            "n_steps": gt_json["n_steps"],
            "seeds_used": seed_eq_ids,
        }

    # Phase 3: write
    folder = write_factory_folder(output_dir, case_id, gt_json, rubric_json, case_result, audit_report)

    return {
        "case_id": case_id,
        "status": "success",
        "folder": str(folder),
        "n_steps": gt_json["n_steps"],
        "n_rubric": rubric_json["total_items"],
        "audit_passed": True,
        "seeds_used": seed_eq_ids,
    }


def run_one_case(
    seed_eq_id: str,
    seed: int,
    max_depth: int,
    dkg_path: str,
    turnkey: str,
    agent_profile: str,
    rubric_toon: str,
    output_dir: Path,
    model: str,
    verbose: bool,
    case_prefix: str = "case",
    enable_charts: bool = False,
    enable_fx: bool = False,
    enable_temporal_disruption: bool = False,
    format_override: str | None = None,
    gt_only: bool = False,
    data_source: "DataSource | None" = None,
) -> dict:
    from data_source import FabricatorDataSource, apply_real_data
    if data_source is None:
        data_source = FabricatorDataSource()

    existing = [d.name for d in output_dir.iterdir() if d.is_dir() and d.name.startswith(case_prefix)] if output_dir.exists() else []

    # Before creating a new case, check for an incomplete one to resume
    # (GT exists but no prompt.md from a prior --gt-only run).
    _resume_target = None
    if not gt_only:
        for d_name in sorted(existing):
            d_path = output_dir / d_name
            if (d_path / "ground_truth.json").exists() and not (d_path / "prompt.md").exists():
                _resume_target = d_name
                break

    if _resume_target:
        case_id = _resume_target
    else:
        case_num = len(existing) + 1
        case_id = f"{case_prefix}_{case_num}"

    _gt_path = output_dir / case_id / "ground_truth.json"
    _prompt_path = output_dir / case_id / "prompt.md"
    _gt_exists = _gt_path.exists()

    # Full case already done -> skip
    if _gt_exists and _prompt_path.exists():
        print(f"  SKIP {case_id} (already exists)")
        return {"case_id": case_id, "status": "skipped"}

    # GT+rubric already written by prior --gt-only -> skip
    if _gt_exists and gt_only:
        print(f"  SKIP {case_id} (GT+rubric already exist)")
        return {"case_id": case_id, "status": "skipped"}

    # Resume: GT+rubric exist from prior --gt-only, no prompt yet
    _resuming = _gt_exists and not _prompt_path.exists()
    if _resuming:
        if verbose:
            print(f"  [{time.strftime('%H:%M:%S')}] RESUME {case_id} "
                  f"(GT+rubric exist, continuing to prose)")
        gt_json = json.loads(_gt_path.read_text(encoding="utf-8"))
        rubric_json = json.loads(
            (output_dir / case_id / "rubric.json").read_text(encoding="utf-8"))
        case_dict = {"world": {}}
        fx_info = None

    if not _resuming:
        # Phase 0: compute GT
        if verbose:
            print(f"  [{time.strftime('%H:%M:%S')}] Phase 0: GT computation -> {seed_eq_id} seed={seed}")
        case_dict = compute_ground_truth_for_seed(seed_eq_id, dkg_path, seed, max_depth)
        if case_dict is None:
            return {"case_id": case_id, "status": "failed", "reason": "GT computation failed"}

        # Try real data source; falls back to fabricator per variable
        case_dict, _prov, _real_pct = apply_real_data(data_source, case_dict, verbose=verbose)
        _origin = "real" if _real_pct == 1.0 else "mixed" if _real_pct > 0 else "fabricated"

        gt_json = build_gt_json(case_dict, case_id, data_origin=_origin, inputs_provenance=_prov, real_data_pct=_real_pct)
        rubric_json = build_rubric_json(case_dict, case_id, data_origin=_origin, inputs_provenance=_prov, real_data_pct=_real_pct)

        # FX conversion injection (when --enable-fx)
        fx_info = None
        if enable_fx:
            world = case_dict.get("world", {})
            gt_json, rubric_json, fx_info = inject_fx_conversion(
                gt_json, rubric_json, world, verbose=verbose,
            )

        if gt_json["n_steps"] < 1:
            return {"case_id": case_id, "status": "failed", "reason": f"only {gt_json['n_steps']} steps"}

    # -- gt_only: write GT + rubric and stop --
    if gt_only:
        _folder = output_dir / case_id
        _folder.mkdir(parents=True, exist_ok=True)
        (_folder / "ground_truth.json").write_text(
            json.dumps(gt_json, indent=2, ensure_ascii=False), encoding="utf-8")
        (_folder / "rubric.json").write_text(
            json.dumps(rubric_json, indent=2, ensure_ascii=False), encoding="utf-8")
        if verbose:
            print(f"  [{time.strftime('%H:%M:%S')}] GT-only: "
                  f"wrote ground_truth.json + rubric.json -> {case_id}")
        return {
            "case_id": case_id,
            "status": "gt_only",
            "n_steps": gt_json["n_steps"],
            "n_rubric": rubric_json["total_items"],
        }

    # Phase 1: prose (format_seed derived from case seed for reproducibility)
    case_result = generate_case_prose(
        case_dict, gt_json, rubric_json, turnkey, agent_profile, rubric_toon,
        case_id, model, verbose,
        enable_charts=enable_charts,
        enable_fx=enable_fx,
        enable_temporal_disruption=enable_temporal_disruption,
        format_override=format_override,
        format_seed=seed,
        fx_info=fx_info,
    )
    if case_result is None:
        return {"case_id": case_id, "status": "failed", "reason": "prose generation failed"}

    # Phase 1b: render charts (before audit so prompt_md has image links)
    folder = output_dir / case_id
    folder.mkdir(parents=True, exist_ok=True)
    case_result = post_process_enrichment(case_result, folder, verbose=verbose, enable_charts=enable_charts)

    # Phase 2: audit + fix loop
    audit_gt = _prepare_audit_gt(gt_json, enable_charts)
    rubric_json = _widen_chart_extraction_tolerance(
        rubric_json, audit_gt.get("chart_only_inputs", {}),
    )
    chart_violations = _verify_chart_only_inputs(
        case_result, audit_gt.get("chart_only_inputs", {}), verbose=verbose,
    )
    case_result, audit_report = audit_and_fix(
        case_result, audit_gt, rubric_json, model=model, verbose=verbose,
    )
    if chart_violations:
        audit_report.setdefault("critical_issues", []).extend(chart_violations)
        audit_report["passed"] = False

    if not audit_report.get("passed", False):
        import shutil
        if folder.exists():
            shutil.rmtree(folder, ignore_errors=True)
        if verbose:
            print(f"  [{time.strftime('%H:%M:%S')}] Removed failed case folder: {case_id}")
        return {
            "case_id": case_id,
            "status": "audit_failed",
            "reason": "; ".join(audit_report.get("critical_issues", [])[:3]),
            "n_steps": gt_json["n_steps"],
        }

    # Phase 3: write
    folder = write_factory_folder(output_dir, case_id, gt_json, rubric_json, case_result, audit_report)

    return {
        "case_id": case_id,
        "status": "success",
        "folder": str(folder),
        "n_steps": gt_json["n_steps"],
        "n_rubric": len(rubric_json["items"]),
        "audit_passed": True,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    import time
    parser = argparse.ArgumentParser(description="RLVR Case Generation System (RCGS)")
    parser.add_argument("--seeds", nargs="+", default=[], help="DKG equation seed IDs")
    parser.add_argument("--seed-file", help="JSON file with list of seed equation IDs")
    parser.add_argument("--n-per-seed", type=int, default=1, help="Cases per seed")
    parser.add_argument("--max-depth", type=int, default=6)
    parser.add_argument("--dkg", default=str(DKG_PATH))
    parser.add_argument("--config-dir", default=str(REPO_ROOT / "config"))
    parser.add_argument("--output-dir", default=str(OUTPUT_DIR))
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--max-workers", type=int, default=MAX_WORKERS)
    parser.add_argument("--case-prefix", default="case",
                        help="Prefix for case directory names (e.g. 'out_seeds_case' -> out_seeds_case_1)")
    parser.add_argument("--combined", action="store_true",
                        help="Merge all seeds into one combined case instead of one case per seed")
    parser.add_argument("--verbose", action="store_true", default=True)
    # RCGS-2 enrichment flags
    parser.add_argument("--format", default=None,
                        choices=["F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9"],
                        help="Force a specific scenario format (default: LLM chooses)")
    parser.add_argument("--enable-charts", action="store_true",
                        help="Enable image/chart generation in scenarios")
    parser.add_argument("--enable-fx", action="store_true",
                        help="Enable FX conversion scenarios with rate tables")
    parser.add_argument("--enable-temporal-disruption", action="store_true",
                        help="Enable breaking news / temporal disruption (S14)")
    parser.add_argument("--gt-only", action="store_true",
                        help="Only compute ground_truth.json + rubric.json, skip prose/charts/audit")
    parser.add_argument("--use-real-data-source", action="store_true",
                        help="Use real data from SQL database (with per-variable fallback to fabricated)")
    parser.add_argument("--db-path", type=str, default="",
                        help="Path to SQLite .db file (requires --use-real-data-source)")
    args = parser.parse_args()

    config_dir = Path(args.config_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("RLVR Case Generation System (RCGS) - adapted from TCGS Alpha 2 v4")
    print("=" * 70)

    # Load config files
    print("\nLoading config files...")
    try:
        turnkey, agent_profile, rubric_toon = load_config_files(config_dir)
        print(f"  Turnkey:       {len(turnkey)} chars")
        print(f"  Agent profile: {len(agent_profile)} chars")
        print(f"  Rubric (.toon):{len(rubric_toon)} chars")
    except FileNotFoundError as e:
        print(f"ERROR: {e}")
        return 1

    # Collect seeds
    seeds = list(args.seeds)
    if args.seed_file:
        seeds.extend(json.loads(Path(args.seed_file).read_text()))
    if not seeds:
        print("ERROR: provide --seeds or --seed-file")
        return 1

    # Create data source
    from data_source import create_data_source
    ds = create_data_source(use_real=args.use_real_data_source, connection_string=args.db_path)
    print(f"  Data source: {ds.origin_label}")

    # Combined mode: all seeds -> one case
    start = time.time()
    if args.combined:
        print(f"\nGenerating 1 combined case from {len(seeds)} seeds")
        print(f"Model: {args.model} | Max-depth: {args.max_depth}")
        print(f"Output: {output_dir}\n" + "=" * 70)

        combined_seed = abs(hash(":".join(seeds))) % 100_000
        for attempt in range(MAX_REGEN_ATTEMPTS):
            result = run_combined_case(
                seeds, combined_seed + attempt * 9973, args.max_depth, args.dkg,
                turnkey, agent_profile, rubric_toon,
                output_dir, args.model, args.verbose,
                case_prefix=args.case_prefix,
                enable_charts=args.enable_charts,
                enable_fx=args.enable_fx,
                enable_temporal_disruption=args.enable_temporal_disruption,
                format_override=args.format,
                gt_only=args.gt_only,
                data_source=ds,
            )
            if result.get("status") != "audit_failed":
                break
            if attempt < MAX_REGEN_ATTEMPTS - 1:
                print(f"  Audit failed — retrying with new GT ({attempt + 2}/{MAX_REGEN_ATTEMPTS})")
        results = [result]
        status = result.get("status", "?")
        cid = result.get("case_id", "?")
        steps = result.get("n_steps", "-")
        audit = "Y" if result.get("audit_passed") else "N"
        print(f"  [{status.upper():7s}] {cid} | {steps} steps | audit={audit} | seeds={len(seeds)}")

    else:
        # Build task list
        tasks: list[tuple[str, int]] = []
        for eq_id in seeds:
            for i in range(args.n_per_seed):
                numeric_seed = abs(hash(eq_id)) % 100_000 + i * 7919
                tasks.append((eq_id, numeric_seed))

        print(f"\nGenerating {len(tasks)} cases ({len(seeds)} seeds x {args.n_per_seed})")
        print(f"Model: {args.model} | Workers: {args.max_workers} | Max-depth: {args.max_depth}")
        print(f"Output: {output_dir}\n" + "=" * 70)

        def _run_with_retry(eq_id: str, numeric_seed: int) -> dict:
            for attempt in range(MAX_REGEN_ATTEMPTS):
                result = run_one_case(
                    eq_id, numeric_seed + attempt * 9973, args.max_depth, args.dkg,
                    turnkey, agent_profile, rubric_toon,
                    output_dir, args.model, args.verbose,
                    case_prefix=args.case_prefix,
                    enable_charts=args.enable_charts,
                    enable_fx=args.enable_fx,
                    enable_temporal_disruption=args.enable_temporal_disruption,
                    format_override=args.format,
                    gt_only=args.gt_only,
                    data_source=ds,
                )
                if result.get("status") != "audit_failed":
                    return result
                if attempt < MAX_REGEN_ATTEMPTS - 1:
                    print(f"  Audit failed for {eq_id} — retrying with new GT "
                          f"({attempt + 2}/{MAX_REGEN_ATTEMPTS})")
            return result

        results = []
        with ThreadPoolExecutor(max_workers=args.max_workers) as ex:
            futures = {
                ex.submit(_run_with_retry, eq_id, seed): (eq_id, seed)
                for eq_id, seed in tasks
            }
            for fut in as_completed(futures):
                eq_id, seed = futures[fut]
                try:
                    result = fut.result()
                except Exception as e:
                    result = {"case_id": f"err_{seed}", "status": "failed", "reason": str(e)}
                results.append(result)
                status = result.get("status", "?")
                cid = result.get("case_id", "?")
                steps = result.get("n_steps", "-")
                audit = "Y" if result.get("audit_passed") else "N"
                print(f"  [{status.upper():7s}] {cid} | {steps} steps | audit={audit} | seed={eq_id}")

    # Summary
    end = time.time()
    print(end-start)
    n_ok = sum(1 for r in results if r["status"] == "success")
    n_skip = sum(1 for r in results if r["status"] == "skipped")
    n_fail = sum(1 for r in results if r["status"] == "failed")
    n_audit = sum(1 for r in results if r.get("audit_passed"))

    print("\n" + "=" * 70)
    print(f"DONE  success={n_ok}  skipped={n_skip}  failed={n_fail}  audit_pass={n_audit}/{n_ok}")
    print("=" * 70)

    # Write session summary
    existing = [d.name for d in output_dir.iterdir() if d.name.startswith(args.case_prefix) and d.name.endswith(".json")]
    case_num = len(existing) + 1
    summary_path = output_dir / f"{args.case_prefix}_session_{case_num}.json"
    summary_path.write_text(
        json.dumps({"results": results, "args": vars(args)}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Session log: {summary_path}")

    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    #TODO: should be trying different seed if 1
    raise SystemExit(main())

