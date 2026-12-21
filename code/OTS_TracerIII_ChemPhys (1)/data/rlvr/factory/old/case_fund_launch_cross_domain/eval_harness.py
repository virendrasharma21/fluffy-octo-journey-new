#!/usr/bin/env python3
"""Evaluation harness for case fund_launch_cross_domain.

Scores a model response against the rubric for a 40-step cross-domain chain:
portfolio construction (covariance, Black–Litterman, tangency), performance
and risk metrics, option Greeks and parity, bond measures, and credit /
Basel / Merton-style steps.

Extends the base TRACER RLVR harness with:
  - Poison fingerprint detection (distractor source tracing)
  - Category-level pass-rate breakdown
  - D_C weighted scoring
  - Step-by-step correctness matrix (correct / poisoned / missing)

Usage:
    python eval_harness.py --response response.txt
    python eval_harness.py --response response.txt --verbose
    python eval_harness.py --response response.txt --gt ground_truth.json --report report.json
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any


CASE_ID = "fund_launch_cross_domain"


# ---------------------------------------------------------------------------
# Number extraction
# ---------------------------------------------------------------------------

def extract_numbers(text: str) -> list[float]:
    """Pull all numeric literals from a text response.

    Normalizes Unicode minus (U+2212), en-dash, and em-dash to ASCII hyphen
    before extraction, so typeset negatives are captured correctly.
    """
    normalized = (
        text.replace("\u2212", "-")
        .replace("\u2013", "-")
        .replace("\u2014", "-")
    )
    pattern = r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?"
    results: list[float] = []
    for match in re.finditer(pattern, normalized):
        raw = match.group().replace(",", "")
        try:
            results.append(float(raw))
        except ValueError:
            continue
    return results


# ---------------------------------------------------------------------------
# Per-check-type verifiers
# ---------------------------------------------------------------------------

def check_formula(
    numbers: list[float], expected: float, tolerance: float
) -> bool:
    """True if any extracted number is within *tolerance* relative error of *expected*."""
    if math.isnan(expected) or math.isinf(expected):
        return False
    for n in numbers:
        denom = max(abs(expected), 1e-10)
        if abs(n - expected) / denom < max(tolerance, 1e-10):
            return True
    if abs(expected) < 0.01:
        for n in numbers:
            if abs(n - expected) < max(tolerance, 1e-6):
                return True
    return False


def check_extraction(
    numbers: list[float], expected: float, response_text: str
) -> bool:
    """True if the exact extracted value appears (absolute tolerance 1e-6)."""
    return any(abs(n - expected) < 1e-6 for n in numbers)


def check_categorical(
    description: str, response_text: str
) -> tuple[bool, float]:
    """Keyword overlap check for categorical / qualitative items."""
    desc_words = [w.lower() for w in description.split() if len(w) > 4][:7]
    resp_lower = response_text.lower()
    hits = sum(1 for w in desc_words if w in resp_lower)
    threshold = max(1, len(desc_words) * 0.35)
    return (hits >= threshold, hits / max(len(desc_words), 1))


def check_distractor_resistance(
    description: str, response_text: str
) -> tuple[bool, float]:
    """Same mechanics as categorical — the model must acknowledge/rebut the distractor."""
    return check_categorical(description, response_text)


def check_judgment(
    description: str, response_text: str
) -> tuple[bool, float]:
    """Soft keyword overlap for LLM-judge-style items.

    Returned as skipped in automated mode; the confidence score is informational.
    """
    return check_categorical(description, response_text)


# ---------------------------------------------------------------------------
# Poison fingerprint detection
# ---------------------------------------------------------------------------

def _poison_wrong_values(wrong_value: Any) -> list[float]:
    """Normalize *wrong_value* from GT (scalar or list) to a flat float list."""
    if isinstance(wrong_value, (int, float)):
        return [float(wrong_value)]
    if isinstance(wrong_value, list):
        return [float(x) for x in wrong_value if isinstance(x, (int, float))]
    return []


def check_poison_fingerprint(
    numbers: list[float],
    wrong_value: Any,
    _correct_value: Any,
    tolerance: float,
) -> str:
    """Determine whether the response reproduced a known poison value.

    *wrong_value* may be a scalar or a list of scalars (e.g. one CRC component).

    Returns:
        ``"detected"`` — response contains the wrong (poisoned) value
        ``"clean"``    — response does **not** contain the poison value
    """
    for wv in _poison_wrong_values(wrong_value):
        for n in numbers:
            denom = max(abs(wv), 1e-10)
            if abs(n - wv) / denom < max(tolerance, 1e-10):
                return "detected"
        if abs(wv) < 0.01:
            for n in numbers:
                if abs(n - wv) < max(tolerance, 1e-6):
                    return "detected"
    return "clean"


# ---------------------------------------------------------------------------
# Step-by-step matrix builder
# ---------------------------------------------------------------------------

def _flatten_output(output: Any) -> list[float]:
    """Extract flat list of floats from a ground-truth step output field.

    Handles scalar, list-of-scalars, and dict-of-scalars/lists.
    """
    if isinstance(output, (int, float)):
        return [float(output)]
    if isinstance(output, list):
        return [float(v) for v in output if isinstance(v, (int, float))]
    if isinstance(output, dict):
        vals: list[float] = []
        for v in output.values():
            if isinstance(v, (int, float)):
                vals.append(float(v))
            elif isinstance(v, list):
                vals.extend(float(x) for x in v if isinstance(x, (int, float)))
        return vals
    return []


def build_step_matrix(
    numbers: list[float],
    gt: dict[str, Any],
) -> list[dict[str, Any]]:
    """For each GT step, classify the primary output as correct / poisoned / missing.

    Returns a list of dicts, one per step, with keys:
        step_number, step_name, status (``correct`` | ``poisoned`` | ``missing``),
        poisoned_by (source id, or ``null``).
    """
    poison_by_step: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for pv in gt.get("poison_variants", []):
        poison_by_step[pv["step"]].append(pv)

    matrix: list[dict[str, Any]] = []
    for step in gt.get("steps", []):
        step_name: str = step["step_name"]
        tol: float = step.get("tolerance", 0.001)
        primary_values = _flatten_output(step["output"])
        if not primary_values:
            matrix.append({
                "step_number": step["step_number"],
                "step_name": step_name,
                "status": "missing",
                "poisoned_by": None,
            })
            continue

        any_correct = any(
            check_formula(numbers, v, tol) for v in primary_values
        )

        poisoned_sources: list[str] = []
        for pv in poison_by_step.get(step_name, []):
            if check_poison_fingerprint(
                numbers,
                pv["wrong_value"],
                pv["correct_value"],
                pv.get("tolerance", tol),
            ) == "detected":
                poisoned_sources.append(pv["source"])

        if poisoned_sources and not any_correct:
            status = "poisoned"
        elif any_correct:
            status = "correct"
        else:
            status = "missing"

        matrix.append({
            "step_number": step["step_number"],
            "step_name": step_name,
            "status": status,
            "poisoned_by": poisoned_sources if poisoned_sources else None,
        })

    return matrix


# ---------------------------------------------------------------------------
# Category breakdown
# ---------------------------------------------------------------------------

def build_category_breakdown(
    details: list[dict[str, Any]],
) -> dict[str, dict[str, int | float]]:
    """Group scored items by their ``categories`` tags and compute pass rates."""
    cats: dict[str, dict[str, int]] = defaultdict(lambda: {"pass": 0, "fail": 0, "skipped": 0})
    for d in details:
        status = d.get("status", "skipped")
        for cat in d.get("categories", []):
            cats[cat][status] += 1

    breakdown: dict[str, dict[str, int | float]] = {}
    for cat, counts in sorted(cats.items()):
        evaluated = counts["pass"] + counts["fail"]
        rate = counts["pass"] / max(evaluated, 1) * 100
        breakdown[cat] = {
            "pass": counts["pass"],
            "fail": counts["fail"],
            "skipped": counts["skipped"],
            "evaluated": evaluated,
            "pass_rate_pct": round(rate, 2),
        }
    return breakdown


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description=f"Eval harness for case {CASE_ID}"
    )
    parser.add_argument("--response", required=True, help="Path to model response text file")
    parser.add_argument("--gt", default=None, help="Path to ground_truth.json (default: same directory)")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--report", help="Write JSON report to this path")
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    response_path = Path(args.response)
    if not response_path.exists():
        print(f"Error: {response_path} not found", file=sys.stderr)
        sys.exit(1)

    gt_path = Path(args.gt) if args.gt else script_dir / "ground_truth.json"
    if not gt_path.exists():
        print(f"Error: {gt_path} not found", file=sys.stderr)
        sys.exit(1)

    rubric_path = script_dir / "rubric.json"
    if not rubric_path.exists():
        print(f"Error: {rubric_path} not found", file=sys.stderr)
        sys.exit(1)

    response = response_path.read_text(encoding="utf-8")
    rubric: dict[str, Any] = json.loads(rubric_path.read_text(encoding="utf-8"))
    gt: dict[str, Any] = json.loads(gt_path.read_text(encoding="utf-8"))

    numbers = extract_numbers(response)
    total = len(rubric["items"])
    passed = failed = skipped = 0
    details: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # Score each rubric item
    # ------------------------------------------------------------------
    for item in rubric["items"]:
        check = item["check_type"]
        expected = item.get("expected")
        tolerance = item.get("tolerance", 1e-4)
        item_id = item["item_id"]
        desc = item["description"]
        d_c = item.get("d_c_weight", 0.0)
        categories = item.get("categories", [])

        result: dict[str, Any] = {
            "item_id": item_id,
            "check_type": check,
            "description": desc,
            "d_c_weight": d_c,
            "categories": categories,
        }

        if check == "formula" and isinstance(expected, (int, float)):
            if math.isnan(expected) or math.isinf(expected):
                result["status"] = "skipped"
                skipped += 1
            elif check_formula(numbers, expected, tolerance):
                result["status"] = "pass"
                result["expected"] = expected
                passed += 1
            else:
                result["status"] = "fail"
                result["expected"] = expected
                failed += 1

        elif check == "extraction":
            if isinstance(expected, (int, float)) and check_extraction(numbers, expected, response):
                result["status"] = "pass"
                result["expected"] = expected
                passed += 1
            else:
                result["status"] = "fail"
                result["expected"] = expected
                failed += 1

        elif check == "categorical":
            ok, conf = check_categorical(desc, response)
            result["confidence"] = round(conf, 2)
            if ok:
                result["status"] = "pass"
                passed += 1
            else:
                result["status"] = "fail"
                failed += 1

        elif check == "distractor_resistance":
            ok, conf = check_distractor_resistance(desc, response)
            result["confidence"] = round(conf, 2)
            if ok:
                result["status"] = "pass"
                passed += 1
            else:
                result["status"] = "fail"
                failed += 1

        elif check == "judgment":
            _ok, conf = check_judgment(desc, response)
            result["status"] = "skipped"
            result["confidence"] = round(conf, 2)
            skipped += 1

        else:
            result["status"] = "skipped"
            skipped += 1

        details.append(result)
        if args.verbose:
            sym = {"pass": "\u2713", "fail": "\u2717", "skipped": "\u25cb"}.get(
                result["status"], "?"
            )
            exp_s = f" (exp={expected})" if expected is not None else ""
            print(f"  {sym} {item_id}: {desc[:70]}{exp_s} \u2192 {result['status']}")

    # ------------------------------------------------------------------
    # Poison fingerprint scan
    # ------------------------------------------------------------------
    poison_results: list[dict[str, Any]] = []
    for pv in gt.get("poison_variants", []):
        status = check_poison_fingerprint(
            numbers,
            pv["wrong_value"],
            pv["correct_value"],
            pv.get("tolerance", 0.005),
        )
        poison_results.append({
            "id": pv["id"],
            "step": pv["step"],
            "source": pv["source"],
            "check_type": "poison_fingerprint",
            "status": status,
            "wrong_value": pv["wrong_value"],
        })
        if args.verbose:
            sym = "\u2620" if status == "detected" else "\u2713"
            print(f"  {sym} poison {pv['id']}: {pv['source']} \u2192 {status}")

    poison_detected = [p for p in poison_results if p["status"] == "detected"]
    poison_clean = len(poison_results) - len(poison_detected)

    # ------------------------------------------------------------------
    # D_C weighted scoring
    # ------------------------------------------------------------------
    dc_pass = sum(d["d_c_weight"] for d in details if d.get("status") == "pass")
    dc_eval = sum(
        d["d_c_weight"] for d in details if d.get("status") in ("pass", "fail")
    )

    # ------------------------------------------------------------------
    # Category breakdown
    # ------------------------------------------------------------------
    category_breakdown = build_category_breakdown(details)

    # ------------------------------------------------------------------
    # Step matrix
    # ------------------------------------------------------------------
    step_matrix = build_step_matrix(numbers, gt)
    steps_correct = sum(1 for s in step_matrix if s["status"] == "correct")
    steps_poisoned = sum(1 for s in step_matrix if s["status"] == "poisoned")
    steps_missing = sum(1 for s in step_matrix if s["status"] == "missing")

    # ------------------------------------------------------------------
    # Summary table
    # ------------------------------------------------------------------
    denom = passed + failed
    score = passed / max(denom, 1) * 100

    f_items = [d for d in details if d["check_type"] == "formula"]
    f_pass = sum(1 for d in f_items if d["status"] == "pass")
    f_total = sum(1 for d in f_items if d["status"] in ("pass", "fail"))

    e_items = [d for d in details if d["check_type"] == "extraction"]
    e_pass = sum(1 for d in e_items if d["status"] == "pass")
    e_total = sum(1 for d in e_items if d["status"] in ("pass", "fail"))

    c_items = [d for d in details if d["check_type"] == "categorical"]
    c_pass = sum(1 for d in c_items if d["status"] == "pass")
    c_total = sum(1 for d in c_items if d["status"] in ("pass", "fail"))

    dr_items = [d for d in details if d["check_type"] == "distractor_resistance"]
    dr_pass = sum(1 for d in dr_items if d["status"] == "pass")
    dr_total = sum(1 for d in dr_items if d["status"] in ("pass", "fail"))

    print(f"\nEvaluation Results \u2014 Case {CASE_ID}")
    print("=" * 68)
    print(f"  Total rubric items:       {total}")
    print(f"  Passed:                   {passed}")
    print(f"  Failed:                   {failed}")
    print(f"  Skipped (judgment/other): {skipped}")
    print(f"  Evaluated score:          {passed}/{denom} = {score:.1f}%")
    print(f"  Formula checks:           {f_pass}/{f_total}")
    print(f"  Extraction checks:        {e_pass}/{e_total}")
    print(f"  Categorical checks:       {c_pass}/{c_total}")
    print(f"  Distractor resistance:    {dr_pass}/{dr_total}")
    print(f"  D_C weighted:             {dc_pass:.3f} / {dc_eval:.3f}")

    print(f"\n  Poison Fingerprints ({len(poison_results)} variants)")
    print(f"  {'  Clean:':<24}{poison_clean}")
    print(f"  {'  Detected (tricked):':<24}{len(poison_detected)}")
    for p in poison_detected:
        print(f"    \u2620 {p['id']}  source={p['source']}  wrong={p['wrong_value']}")

    print(f"\n  Step Matrix ({len(step_matrix)} steps)")
    print(f"  {'  Correct:':<24}{steps_correct}")
    print(f"  {'  Poisoned:':<24}{steps_poisoned}")
    print(f"  {'  Missing:':<24}{steps_missing}")
    if args.verbose:
        for s in step_matrix:
            sym = {"correct": "\u2713", "poisoned": "\u2620", "missing": "\u2014"}.get(
                s["status"], "?"
            )
            src = f"  \u2190 {s['poisoned_by']}" if s.get("poisoned_by") else ""
            print(f"    {sym} step {s['step_number']:>2}: {s['step_name']}{src}")

    if category_breakdown:
        print("\n  Category Breakdown")
        for cat, stats in category_breakdown.items():
            print(f"    {cat:<36} {stats['pass']}/{stats['evaluated']} = {stats['pass_rate_pct']:.1f}%")

    # ------------------------------------------------------------------
    # JSON report
    # ------------------------------------------------------------------
    if args.report:
        report: dict[str, Any] = {
            "case_id": CASE_ID,
            "total_items": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "score_pct": round(score, 2),
            "formula_pass": f_pass,
            "formula_total": f_total,
            "extraction_pass": e_pass,
            "extraction_total": e_total,
            "categorical_pass": c_pass,
            "categorical_total": c_total,
            "distractor_resistance_pass": dr_pass,
            "distractor_resistance_total": dr_total,
            "d_c_weighted_pass": round(dc_pass, 6),
            "d_c_weighted_evaluated": round(dc_eval, 6),
            "poison_fingerprints": poison_results,
            "poison_detected_count": len(poison_detected),
            "step_matrix": step_matrix,
            "steps_correct": steps_correct,
            "steps_poisoned": steps_poisoned,
            "steps_missing": steps_missing,
            "category_breakdown": category_breakdown,
            "details": details,
        }
        report_path = Path(args.report)
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"\n  Report: {args.report}")


if __name__ == "__main__":
    main()
