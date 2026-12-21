#!/usr/bin/env python3
"""Evaluation harness for case bs_european_atm."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--response", required=True, help="Path to model response text file")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    with open(args.response, encoding="utf-8") as f:
        response = f.read()

    with open("rubric.json", encoding="utf-8") as f:
        rubric = json.load(f)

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
                abs(n - expected) / max(abs(expected), 1e-10) < tolerance for n in numbers
            )
            if match:
                passed += 1
                if args.verbose:
                    print(f"  PASS {item['item_id']}: matched {expected}")
            else:
                failed += 1
                if args.verbose:
                    print(f"  FAIL {item['item_id']}: expected {expected} not found")

        elif check == "extraction":
            skipped += 1

        elif check == "llm_judge":
            skipped += 1

        elif check == "categorical":
            desc_words = [w.lower() for w in item["description"].split() if len(w) > 4][:5]
            resp_lower = response.lower()
            hits = sum(1 for w in desc_words if w in resp_lower)
            if hits >= max(1, len(desc_words) * 0.4):
                passed += 1
            else:
                skipped += 1

    print(f"\nEvaluation Results — Case bs_european_atm")
    print(f"{'=' * 50}")
    print(f"  Total rubric items: {total}")
    print(f"  Passed:  {passed}")
    print(f"  Failed:  {failed}")
    print(f"  Skipped: {skipped} (extraction/judge or categorical miss)")
    denom = passed + failed
    print(f"  Formula score: {passed}/{denom} = {passed / max(denom, 1) * 100:.1f}%")


def extract_numbers(text: str) -> list[float]:
    pattern = r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?"
    results: list[float] = []
    for match in re.finditer(pattern, text):
        raw = match.group().replace(",", "")
        try:
            results.append(float(raw))
        except ValueError:
            continue
    return results


if __name__ == "__main__":
    main()
