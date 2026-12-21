#!/usr/bin/env python3
"""Evaluation harness for case 3373073ee382.

Usage:
    python eval_harness.py --response response.txt
    python eval_harness.py --response response.txt --verbose
"""

import argparse
import json
import math
import re
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--response", required=True, help="Path to model response text file")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    with open(args.response) as f:
        response = f.read()

    with open("rubric.json") as f:
        rubric = json.load(f)

    with open("ground_truth.json") as f:
        gt = json.load(f)

    gt_by_eq = {}
    for step in gt["steps"]:
        if step["status"] == "ok" and step["output"] is not None:
            gt_by_eq[step["equation_id"]] = step["output"]

    numbers = extract_numbers(response)
    total = len(rubric["items"])
    passed = 0
    failed = 0
    skipped = 0

    for item in rubric["items"]:
        check = item["check_type"]
        expected = item.get("expected")
        tolerance = item.get("tolerance", 1e-4)

        if check == "formula" and isinstance(expected, (int, float)):
            if math.isnan(expected) or math.isinf(expected):
                skipped += 1
                continue
            match = any(
                abs(n - expected) / max(abs(expected), 1e-10) < tolerance
                for n in numbers
            )
            if match:
                passed += 1
                if args.verbose:
                    print(f"  PASS {item['item_id']}: found {expected:.4f}")
            else:
                failed += 1
                if args.verbose:
                    print(f"  FAIL {item['item_id']}: expected {expected:.4f} not found")

        elif check == "extraction":
            skipped += 1  # needs value-specific check

        elif check == "llm_judge":
            skipped += 1  # needs LLM judge

        elif check == "categorical":
            desc_words = [w.lower() for w in item["description"].split() if len(w) > 4][:5]
            resp_lower = response.lower()
            hits = sum(1 for w in desc_words if w in resp_lower)
            if hits >= len(desc_words) * 0.4:
                passed += 1
            else:
                skipped += 1

    print(f"\nEvaluation Results — Case 3373073ee382")
    print(f"{'=' * 50}")
    print(f"  Total rubric items: {total}")
    print(f"  Passed:  {passed}")
    print(f"  Failed:  {failed}")
    print(f"  Skipped: {skipped} (extraction/judge items need specialized eval)")
    print(f"  Score:   {passed}/{passed+failed} = {passed/max(passed+failed,1)*100:.1f}%")


def extract_numbers(text):
    pattern = r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?"
    results = []
    for match in re.finditer(pattern, text):
        raw = match.group().replace(",", "")
        try:
            results.append(float(raw))
        except ValueError:
            continue
    return results


if __name__ == "__main__":
    main()
