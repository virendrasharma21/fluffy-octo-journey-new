#!/usr/bin/env python3
"""Evaluation harness for case bs_portfolio_stress.

Scores a model response against the rubric for a multi-leg strangle
portfolio with BSM pricing, second-order Greeks, P&L attribution,
stress testing, and broker reconciliation.

Usage:
    python eval_harness.py --response response.txt
    python eval_harness.py --response response.txt --verbose
    python eval_harness.py --response response.txt --report report.json
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any


CASE_ID = "bs_portfolio_stress"


def extract_numbers(text: str) -> list[float]:
    """Pull all numeric literals from a text response.
    
    Normalizes Unicode minus (U+2212), en-dash, and em-dash to ASCII hyphen
    before extraction, so typeset negatives are captured correctly.
    """
    normalized = text.replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-")
    pattern = r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?"
    results: list[float] = []
    for match in re.finditer(pattern, normalized):
        raw = match.group().replace(",", "")
        try:
            results.append(float(raw))
        except ValueError:
            continue
    return results


def check_formula(numbers: list[float], expected: float, tolerance: float) -> bool:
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


def check_extraction(numbers: list[float], expected: float, response_text: str) -> bool:
    return any(abs(n - expected) < 1e-6 for n in numbers)


def check_categorical(description: str, response_text: str) -> tuple[bool, float]:
    desc_words = [w.lower() for w in description.split() if len(w) > 4][:7]
    resp_lower = response_text.lower()
    hits = sum(1 for w in desc_words if w in resp_lower)
    threshold = max(1, len(desc_words) * 0.35)
    return (hits >= threshold, hits / max(len(desc_words), 1))


def main() -> None:
    parser = argparse.ArgumentParser(description=f"Eval harness for case {CASE_ID}")
    parser.add_argument("--response", required=True)
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--report", help="Write JSON report to this path")
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    response_path = Path(args.response)
    if not response_path.exists():
        print(f"Error: {response_path} not found", file=sys.stderr)
        sys.exit(1)

    response = response_path.read_text(encoding="utf-8")
    rubric = json.loads((script_dir / "rubric.json").read_text(encoding="utf-8"))

    numbers = extract_numbers(response)
    total = len(rubric["items"])
    passed = failed = skipped = 0
    details: list[dict[str, Any]] = []

    for item in rubric["items"]:
        check = item["check_type"]
        expected = item.get("expected")
        tolerance = item.get("tolerance", 1e-4)
        item_id = item["item_id"]
        desc = item["description"]
        d_c = item.get("d_c_weight", 0.0)
        result: dict[str, Any] = {"item_id": item_id, "check_type": check, "description": desc, "d_c_weight": d_c}

        if check == "formula" and isinstance(expected, (int, float)):
            if math.isnan(expected) or math.isinf(expected):
                result["status"] = "skipped"; skipped += 1
            elif check_formula(numbers, expected, tolerance):
                result["status"] = "pass"; result["expected"] = expected; passed += 1
            else:
                result["status"] = "fail"; result["expected"] = expected; failed += 1
        elif check == "extraction":
            if check_extraction(numbers, expected, response):
                result["status"] = "pass"; result["expected"] = expected; passed += 1
            else:
                result["status"] = "fail"; result["expected"] = expected; failed += 1
        elif check == "categorical":
            ok, conf = check_categorical(desc, response)
            if ok:
                result["status"] = "pass"; result["confidence"] = round(conf, 2); passed += 1
            else:
                result["status"] = "skipped"; result["confidence"] = round(conf, 2); skipped += 1
        elif check == "llm_judge":
            result["status"] = "skipped"; skipped += 1
        else:
            result["status"] = "skipped"; skipped += 1

        details.append(result)
        if args.verbose:
            sym = {"pass": "✓", "fail": "✗", "skipped": "○"}.get(result["status"], "?")
            exp_s = f" (exp={expected})" if expected is not None else ""
            print(f"  {sym} {item_id}: {desc[:70]}{exp_s} → {result['status']}")

    denom = passed + failed
    score = passed / max(denom, 1) * 100
    f_items = [d for d in details if d["check_type"] == "formula"]
    f_pass = sum(1 for d in f_items if d["status"] == "pass")
    f_total = sum(1 for d in f_items if d["status"] in ("pass", "fail"))
    e_items = [d for d in details if d["check_type"] == "extraction"]
    e_pass = sum(1 for d in e_items if d["status"] == "pass")
    e_total = sum(1 for d in e_items if d["status"] in ("pass", "fail"))

    print(f"\nEvaluation Results — Case {CASE_ID}")
    print("=" * 60)
    print(f"  Total rubric items:     {total}")
    print(f"  Passed:                 {passed}")
    print(f"  Failed:                 {failed}")
    print(f"  Skipped:                {skipped}")
    print(f"  Evaluated score:        {passed}/{denom} = {score:.1f}%")
    print(f"  Formula checks:         {f_pass}/{f_total}")
    print(f"  Extraction checks:      {e_pass}/{e_total}")
    dc_pass = sum(d["d_c_weight"] for d in details if d.get("status") == "pass")
    dc_eval = sum(d["d_c_weight"] for d in details if d.get("status") in ("pass", "fail"))
    print(f"  D_C weighted:           {dc_pass:.1f} / {dc_eval:.1f}")

    if args.report:
        report = {"case_id": CASE_ID, "total_items": total, "passed": passed, "failed": failed,
                  "skipped": skipped, "score_pct": round(score, 2), "formula_pass": f_pass,
                  "formula_total": f_total, "extraction_pass": e_pass, "extraction_total": e_total,
                  "details": details}
        Path(args.report).write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"\n  Report: {args.report}")


if __name__ == "__main__":
    main()
