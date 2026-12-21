#!/usr/bin/env python3
"""Evaluation harness for case grand_financial_chain_01."""

from __future__ import annotations

import argparse
import json
import math
import re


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
            denom = max(abs(expected), 1e-10)
            match = any(abs(n - expected) / denom < tolerance for n in numbers)
            if match:
                passed += 1
                if args.verbose:
                    print(f"  PASS {item['item_id']}: matched {expected}")
            else:
                failed += 1
                if args.verbose:
                    print(f"  FAIL {item['item_id']}: expected {expected} not found")

        elif check in ("extraction", "llm_judge"):
            skipped += 1

        elif check == "categorical":
            skipped += 1

    print(f"\nEvaluation Results — Case grand_financial_chain_01")
    print(f"{'=' * 50}")
    print(f"  Total rubric items: {total}")
    print(f"  Passed:  {passed}")
    print(f"  Failed:  {failed}")
    print(f"  Skipped: {skipped}")
    denom = passed + failed
    pct = passed / max(denom, 1) * 100
    print(f"  Formula score: {passed}/{denom} = {pct:.1f}%")


def extract_numbers(text: str) -> list[float]:
    # Require comma grouping only when thousands separators appear; else use full \d+.
    pattern = r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?"
    out: list[float] = []
    for m in re.finditer(pattern, text):
        raw = m.group().replace(",", "")
        try:
            out.append(float(raw))
        except ValueError:
            continue
    return out


if __name__ == "__main__":
    main()
