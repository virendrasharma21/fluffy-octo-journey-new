#!/usr/bin/env python3
"""Evaluation harness for case case_10_seeds_case_1."""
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
                print(f"  {'PASS' if ok else 'FAIL'} {item['item_id']}: {exp}")
        else:
            skipped += 1
    total = passed + failed
    print(f"\nResults - case_10_seeds_case_1")
    print("=" * 50)
    print(f"  Passed: {passed} / {total} = {passed/max(total,1)*100:.1f}%")
    print(f"  Skipped: {skipped}")

def _extract(text: str) -> list[float]:
    out = []
    for m in re.finditer(r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?", text):
        try: out.append(float(m.group().replace(",", "")))
        except ValueError: pass
    return out

if __name__ == "__main__":
    main()
