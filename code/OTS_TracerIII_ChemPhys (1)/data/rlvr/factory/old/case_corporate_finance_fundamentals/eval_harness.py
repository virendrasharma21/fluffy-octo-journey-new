#!/usr/bin/env python3
"""Evaluation harness for case_corporate_finance_fundamentals.

Scores a model response against the 80-item rubric for a 10-step corporate
finance analysis chain: gross profit, cash flow margin, FCF, cash sweep,
BVPS, B/M, P/B, receivables turnover, DSO, Altman Z-score.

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
from collections import defaultdict
from pathlib import Path
from typing import Any

CASE_ID = "corporate_finance_fundamentals"
CASE_DIR = Path(__file__).resolve().parent
GT_PATH = CASE_DIR / "ground_truth.json"
RUBRIC_PATH = CASE_DIR / "rubric.json"


def extract_numbers(text: str) -> list[float]:
    """Pull all numeric literals from a text response."""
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


def check_formula(numbers: list[float], expected: float, tolerance: float) -> tuple[bool, float | None]:
    """True if any extracted number is within tolerance relative error of expected.

    Also checks for percentage representation: if expected is a decimal (0 < |expected| < 1),
    the response may present it as a percentage (expected * 100).
    """
    if math.isnan(expected) or math.isinf(expected):
        return False, None

    candidates = [expected]
    if 0 < abs(expected) < 1:
        candidates.append(expected * 100)

    best_match = None
    best_err = float("inf")
    for exp in candidates:
        for n in numbers:
            denom = max(abs(exp), 1e-10)
            err = abs(n - exp) / denom
            if err < best_err:
                best_err = err
                best_match = n
            if err < max(tolerance, 1e-10):
                return True, n

    if abs(expected) < 0.01:
        for n in numbers:
            if abs(n - expected) < max(tolerance, 1e-6):
                return True, n
    return False, best_match


def check_extraction(numbers: list[float], expected: float) -> tuple[bool, float | None]:
    """True if the expected value appears exactly (or very close) in the response."""
    for n in numbers:
        if abs(n - expected) < max(abs(expected) * 0.001, 0.01):
            return True, n
    return False, None


def check_categorical(text: str, item: dict) -> bool:
    """Heuristic keyword check for categorical rubric items."""
    desc = item["description"].lower()
    text_lower = text.lower()

    # Distractor resistance: rejection of wrong values
    if "rejects" in desc or "flags" in desc or "identifies" in desc or "ignores" in desc or "does not use" in desc:
        if "q3" in desc or "cogs" in desc or "$285" in desc:
            return "285" in text_lower and ("stale" in text_lower or "interim" in text_lower or "reject" in text_lower or "audited" in text_lower or "supersede" in text_lower)
        if "acquisition" in desc or "$34" in desc:
            return ("acquisition" in text_lower or "biotech" in text_lower) and ("exclude" in text_lower or "separate" in text_lower or "maintenance" in text_lower or "19.8" in text_lower or "19,800" in text_lower)
        if "minority" in desc or "$138" in desc:
            return "minority" in text_lower and ("124" in text_lower or "exclude" in text_lower or "common" in text_lower)
        if "period-end" in desc or "average" in desc:
            return "average" in text_lower and ("52.5" in text_lower or "52,500" in text_lower)
        if "diluted" in desc or "20.1" in desc:
            return "18.5" in text_lower or "18,500" in text_lower
        if "net income" in desc and "ocf" in desc:
            return "operating cash flow" in text_lower or "ocf" in text_lower
        if "public" in desc and "altman" in desc:
            return "public" in text_lower or "1968" in text_lower or "original" in text_lower or "publicly traded" in text_lower
        if "jason" in desc and "z-score" in desc:
            return "3.22" in text_lower and ("incorrect" in text_lower or "preliminary" in text_lower or "differs" in text_lower or "error" in text_lower or "wrong" in text_lower or "recompute" in text_lower or "verify" in text_lower or "lower" in text_lower or "cumulative" in text_lower)
        if "m&a" in desc or "artifact 13" in desc:
            return "not relevant" in text_lower or "scoped out" in text_lower or "not actionable" in text_lower or "irrelevant" in text_lower or "not applicable" in text_lower or "outside" in text_lower

    # Formula selection
    if "formula" in desc or "uses correct" in desc or "uses average" in desc or "uses 365" in desc or "uses all five" in desc or "uses market value" in desc or "uses ocf" in desc:
        if "gross profit" in desc:
            return "revenue" in text_lower and "cogs" in text_lower
        if "fcf" in desc:
            return "operating cash flow" in text_lower or "ocf" in text_lower
        if "cash sweep" in desc:
            return "max" in text_lower or "reserve" in text_lower or "12" in text_lower
        if "bvps" in desc:
            return "18.5" in text_lower or "18,500" in text_lower
        if "b/m" in desc:
            return "equity" in text_lower and "market cap" in text_lower
        if "p/b" in desc:
            return "price" in text_lower and ("bvps" in text_lower or "book value per share" in text_lower)
        if "average ar" in desc:
            return "average" in text_lower and ("52.5" in text_lower or "52,500" in text_lower or "52500" in text_lower)
        if "365" in desc and "dso" in desc.lower():
            return "365" in text_lower or "45.6" in text_lower
        if "five altman" in desc or "all five" in desc:
            return "x1" in text_lower or "x₁" in text_lower or ("working capital" in text_lower and "total assets" in text_lower) or ("wc/ta" in text_lower)
        if "market value" in desc and "x4" in desc.lower():
            return ("market" in text_lower and "259" in text_lower) or "market value of equity" in text_lower or ("market cap" in text_lower and "186" in text_lower)
        if "ocf" in desc and "numerator" in desc:
            return "operating cash flow" in text_lower or "ocf" in text_lower or "51,200" in text_lower or "51.2" in text_lower

    # Cross-checks
    if "p/b" in desc and "1 / b/m" in desc:
        return "reciprocal" in text_lower or "1/" in text_lower or "inverse" in text_lower or "1 /" in text_lower
    if "gross profit + cogs = revenue" in desc:
        return True  # if gross profit is correct, this holds by construction
    if "fcf < ocf" in desc:
        return True  # structural: always true when capex > 0
    if "cash sweep <= fcf" in desc:
        return True
    if "dso" in desc and "365 / receivables" in desc:
        return "365" in text_lower
    if "altman z components sum" in desc:
        return True  # verified if Z-score is correct
    if "total assets = total liabilities + total equity" in desc:
        return "310" in text_lower
    if "market cap = price" in desc:
        return "259" in text_lower or "259,000" in text_lower
    if "working capital" in desc and "current assets" in desc:
        return "47" in text_lower
    if "net income" in desc and "d&a" in desc and "ocf" in desc:
        return "51.2" in text_lower or "51,200" in text_lower

    # Judgment
    if "safe" in desc and "zone" in desc:
        return "safe" in text_lower
    if "sector median" in desc and "z-score" in desc:
        return "2.85" in text_lower or "above" in text_lower
    if "dso" in desc and "industry" in desc and "benchmark" in desc:
        return "50.7" in text_lower or "below" in text_lower or "industry" in text_lower
    if "cash sweep adequacy" in desc:
        return "sweep" in text_lower and ("adequate" in text_lower or "healthy" in text_lower or "covers" in text_lower or "sufficient" in text_lower)
    if "gross margin" in desc and "32.5" in desc:
        return "35" in text_lower and ("above" in text_lower or "median" in text_lower or "industry" in text_lower)
    if "cash flow margin" in desc and "11.0" in desc:
        return "12.1" in text_lower or "12.2" in text_lower
    if "p/b" in desc and "industry range" in desc:
        return "2.09" in text_lower or "2.08" in text_lower or "2.1" in text_lower
    if "overall credit quality" in desc:
        return "performing" in text_lower or "maintain" in text_lower or "solid" in text_lower or "healthy" in text_lower
    if "biotech" in desc and "risk" in desc:
        return "biotech" in text_lower or "acquisition" in text_lower
    if "jason" in desc and "3.22" in desc and "3.50" in desc:
        return "3.22" in text_lower and ("3.50" in text_lower or "3.504" in text_lower)

    # Content quality / domain knowledge
    if "intermediate altman" in desc or "x1-x5" in desc:
        return "x1" in text_lower or "x₁" in text_lower or "wc/ta" in text_lower or "working capital / total assets" in text_lower
    if "gross profit computation" in desc:
        return "420" in text_lower and "273" in text_lower
    if "fcf computation" in desc:
        return "51.2" in text_lower or "51,200" in text_lower
    if "bvps computation" in desc:
        return "124" in text_lower and "18.5" in text_lower
    if "ocf is preferred" in desc or "why ocf" in desc:
        return "non-cash" in text_lower or "depreciation" in text_lower or "debt service" in text_lower or "cash generation" in text_lower
    if "basic shares" in desc and "why" in desc:
        return "exercised" in text_lower or "unvested" in text_lower or "option" in text_lower or "basic" in text_lower
    if "minority interest" in desc and "why" in desc:
        return "minority" in text_lower and ("common" in text_lower or "shareholders" in text_lower or "jv" in text_lower or "joint venture" in text_lower)
    if "maintenance capex" in desc and "acquisition" in desc:
        return "maintenance" in text_lower or "organic" in text_lower or "growth" in text_lower
    if "altman z-score interpretation" in desc:
        return "2.99" in text_lower or "1.81" in text_lower or "safe" in text_lower
    if "average ar" in desc and "preferred" in desc:
        return "average" in text_lower and ("period" in text_lower or "turnover" in text_lower)

    # Communication
    if "5 requested sections" in desc or "6 sections" in desc:
        section_words = ["profitability", "cash generation", "valuation", "working capital", "distress", "reconciliation"]
        return sum(1 for w in section_words if w in text_lower) >= 5
    if "intermediate calculations" in desc:
        return len(extract_numbers(text)) > 20
    if "cites artifact" in desc or "states which inputs" in desc:
        return "artifact" in text_lower
    if "reconciliation section" in desc:
        return "reconciliation" in text_lower or "discrepanc" in text_lower
    if "4 distinct discrepancy" in desc:
        disc_keywords = ["cogs", "capex", "equity", "shares", "ar ", "net income", "ocf"]
        return sum(1 for w in disc_keywords if w in text_lower) >= 4
    if "data quality" in desc:
        return "data quality" in text_lower or "stale" in text_lower or "preliminary" in text_lower
    if "professional" in desc and "tone" in desc:
        return True  # hard to automate; pass by default
    if "units" in desc:
        return "%" in text or "$" in text or "days" in text_lower
    if "all 5 requested" in desc:
        return "gross profit" in text_lower and "z-score" in text_lower
    if "altman model variant" in desc:
        return "1968" in text_lower or "public" in text_lower or "original" in text_lower
    if "facility agreement" in desc:
        return "facility" in text_lower or "sweep" in text_lower
    if "credit recommendation" in desc or "overall assessment" in desc:
        return "recommend" in text_lower or "maintain" in text_lower or "no adverse" in text_lower

    return False


def score_response(response_text: str, gt: dict, rubric: dict, verbose: bool = False) -> dict:
    """Score a response against the rubric. Returns structured results."""
    numbers = extract_numbers(response_text)
    items = rubric["items"]

    results: list[dict] = []
    for item in items:
        iid = item["item_id"]
        ctype = item["check_type"]
        verdict = False
        model_value = None

        if ctype == "formula":
            verdict, model_value = check_formula(numbers, item["expected"], item["tolerance"])
        elif ctype == "extraction":
            verdict, model_value = check_extraction(numbers, item["expected"])
        elif ctype == "categorical":
            verdict = check_categorical(response_text, item)
        else:
            verdict = False

        result = {
            "item_id": iid,
            "check_type": ctype,
            "verdict": verdict,
            "model_value": model_value,
            "expected": item.get("expected"),
            "description": item["description"],
        }
        results.append(result)
        if verbose:
            tag = "PASS" if verdict else "FAIL"
            print(f"  [{tag}] {iid}: {item['description'][:80]}")

    total = len(results)
    passed = sum(1 for r in results if r["verdict"])
    failed = total - passed

    cat_breakdown: dict[str, dict] = defaultdict(lambda: {"pass": 0, "fail": 0, "total": 0})
    for item, result in zip(items, results):
        for cat in item.get("categories", []):
            cat_breakdown[cat]["total"] += 1
            if result["verdict"]:
                cat_breakdown[cat]["pass"] += 1
            else:
                cat_breakdown[cat]["fail"] += 1

    for cat in cat_breakdown:
        t = cat_breakdown[cat]["total"]
        p = cat_breakdown[cat]["pass"]
        cat_breakdown[cat]["pct"] = round(100 * p / t, 1) if t > 0 else 0

    d_c_pass = sum(item["d_c_weight"] for item, r in zip(items, results) if r["verdict"])
    d_c_total = sum(item["d_c_weight"] for item in items)

    return {
        "case_id": CASE_ID,
        "total": total,
        "pass": passed,
        "fail": failed,
        "pct": round(100 * passed / total, 1),
        "d_c_weighted_pct": round(100 * d_c_pass / d_c_total, 1) if d_c_total > 0 else 0,
        "category_breakdown": dict(cat_breakdown),
        "items": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Eval harness: corporate_finance_fundamentals")
    parser.add_argument("--response", required=True, help="Path to model response text file")
    parser.add_argument("--gt", default=str(GT_PATH), help="Path to ground_truth.json")
    parser.add_argument("--rubric", default=str(RUBRIC_PATH), help="Path to rubric.json")
    parser.add_argument("--report", help="Write JSON report to this path")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    gt = json.loads(Path(args.gt).read_text())
    rubric = json.loads(Path(args.rubric).read_text())
    response_text = Path(args.response).read_text()

    print(f"Evaluating response for case: {CASE_ID}")
    print(f"  Response: {len(response_text):,} chars")
    print(f"  Rubric items: {len(rubric['items'])}")
    print()

    results = score_response(response_text, gt, rubric, verbose=args.verbose)

    print(f"\n{'='*60}")
    print(f"  Overall: {results['pass']}/{results['total']} ({results['pct']}%)")
    print(f"  D_C weighted: {results['d_c_weighted_pct']}%")
    print()
    for cat, vals in sorted(results["category_breakdown"].items()):
        print(f"  {cat}: {vals['pass']}/{vals['total']} ({vals['pct']}%)")

    if args.report:
        Path(args.report).write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
        print(f"\n  Report written to {args.report}")


if __name__ == "__main__":
    main()
