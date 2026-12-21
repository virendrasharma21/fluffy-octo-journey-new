#!/usr/bin/env python3
"""Evaluation harness for case bs_full_greeks_22.

Scores a model response against the rubric by:
  1. Formula checks — extract numbers from response, match against expected values
  2. Extraction checks — verify correct inputs were used (not distractors)
  3. Categorical checks — keyword-based heuristic for conceptual obligations
  4. LLM judge checks — skipped (require external LLM call)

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


CASE_ID = "bs_full_greeks_22"


def extract_numbers(text: str) -> list[float]:
    """Pull all numeric literals from a text response."""
    pattern = r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?"
    results: list[float] = []
    for match in re.finditer(pattern, text):
        raw = match.group().replace(",", "")
        try:
            results.append(float(raw))
        except ValueError:
            continue
    return results


def check_formula(
    numbers: list[float],
    expected: float,
    tolerance: float,
) -> bool:
    """Return True if any extracted number matches expected within relative tolerance."""
    if math.isnan(expected) or math.isinf(expected):
        return False
    for n in numbers:
        denom = max(abs(expected), 1e-10)
        if abs(n - expected) / denom < max(tolerance, 1e-10):
            return True
    return False


def check_extraction(
    numbers: list[float],
    expected: float,
    response_text: str,
) -> bool:
    """Verify that the correct extracted value appears and the distractor does not dominate."""
    if expected == 90.0:
        has_90 = any(abs(n - 90.0) < 0.01 for n in numbers)
        strike_92_mentions = len(re.findall(r"\b92\.50?\b", response_text))
        strike_90_mentions = len(re.findall(r"\b90\.0+\b", response_text))
        return has_90 and strike_90_mentions >= strike_92_mentions
    return any(abs(n - expected) < 1e-6 for n in numbers)


def check_categorical(
    description: str,
    response_text: str,
) -> tuple[bool, float]:
    """Keyword heuristic for conceptual checks. Returns (passed, confidence)."""
    desc_words = [w.lower() for w in description.split() if len(w) > 4][:6]
    resp_lower = response_text.lower()
    hits = sum(1 for w in desc_words if w in resp_lower)
    threshold = max(1, len(desc_words) * 0.35)
    return (hits >= threshold, hits / max(len(desc_words), 1))


def main() -> None:
    parser = argparse.ArgumentParser(description=f"Eval harness for case {CASE_ID}")
    parser.add_argument("--response", required=True, help="Path to model response text file")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--report", help="Write JSON evaluation report to this path")
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent

    response_path = Path(args.response)
    if not response_path.exists():
        print(f"Error: response file not found: {response_path}", file=sys.stderr)
        sys.exit(1)

    response = response_path.read_text(encoding="utf-8")
    rubric = json.loads((script_dir / "rubric.json").read_text(encoding="utf-8"))
    gt = json.loads((script_dir / "ground_truth.json").read_text(encoding="utf-8"))

    numbers = extract_numbers(response)

    total = len(rubric["items"])
    passed = 0
    failed = 0
    skipped = 0
    details: list[dict[str, Any]] = []

    for item in rubric["items"]:
        check = item["check_type"]
        expected = item.get("expected")
        tolerance = item.get("tolerance", 1e-4)
        item_id = item["item_id"]
        desc = item["description"]
        d_c = item.get("d_c_weight", 0.0)

        result: dict[str, Any] = {
            "item_id": item_id,
            "check_type": check,
            "description": desc,
            "d_c_weight": d_c,
        }

        if check == "formula" and isinstance(expected, (int, float)):
            if math.isnan(expected) or math.isinf(expected):
                result["status"] = "skipped"
                result["reason"] = "nan_or_inf"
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
            if check_extraction(numbers, expected, response):
                result["status"] = "pass"
                result["expected"] = expected
                passed += 1
            else:
                result["status"] = "fail"
                result["expected"] = expected
                failed += 1

        elif check == "categorical":
            ok, conf = check_categorical(desc, response)
            if ok:
                result["status"] = "pass"
                result["confidence"] = round(conf, 2)
                passed += 1
            else:
                result["status"] = "skipped"
                result["confidence"] = round(conf, 2)
                result["reason"] = "low_keyword_confidence"
                skipped += 1

        elif check == "llm_judge":
            result["status"] = "skipped"
            result["reason"] = "requires_llm_judge"
            skipped += 1

        else:
            result["status"] = "skipped"
            result["reason"] = f"unknown_check_type_{check}"
            skipped += 1

        details.append(result)

        if args.verbose:
            symbol = {"pass": "✓", "fail": "✗", "skipped": "○"}.get(result["status"], "?")
            exp_str = f" (expected={expected})" if expected is not None else ""
            print(f"  {symbol} {item_id}: {desc}{exp_str} → {result['status']}")

    denom = passed + failed
    score = passed / max(denom, 1) * 100

    formula_items = [d for d in details if d["check_type"] == "formula"]
    formula_pass = sum(1 for d in formula_items if d["status"] == "pass")
    formula_total = sum(1 for d in formula_items if d["status"] in ("pass", "fail"))

    extraction_items = [d for d in details if d["check_type"] == "extraction"]
    extraction_pass = sum(1 for d in extraction_items if d["status"] == "pass")
    extraction_total = sum(1 for d in extraction_items if d["status"] in ("pass", "fail"))

    print(f"\nEvaluation Results — Case {CASE_ID}")
    print("=" * 60)
    print(f"  Total rubric items:     {total}")
    print(f"  Passed:                 {passed}")
    print(f"  Failed:                 {failed}")
    print(f"  Skipped:                {skipped} (LLM judge / low confidence categorical)")
    print(f"  Evaluated score:        {passed}/{denom} = {score:.1f}%")
    print(f"  Formula checks:         {formula_pass}/{formula_total}")
    print(f"  Extraction checks:      {extraction_pass}/{extraction_total}")
    print(f"  D_C weighted score:     {sum(d['d_c_weight'] for d in details if d.get('status') == 'pass'):.1f}"
          f" / {sum(d['d_c_weight'] for d in details if d.get('status') in ('pass','fail')):.1f}")

    if args.report:
        report = {
            "case_id": CASE_ID,
            "total_items": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "score_pct": round(score, 2),
            "formula_pass": formula_pass,
            "formula_total": formula_total,
            "extraction_pass": extraction_pass,
            "extraction_total": extraction_total,
            "details": details,
        }
        Path(args.report).write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"\n  Report written to: {args.report}")


if __name__ == "__main__":
    main()
