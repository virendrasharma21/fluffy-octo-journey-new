#!/usr/bin/env python3
"""Evaluation harness for case_corp_finance_valuation."""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import defaultdict
from pathlib import Path

CASE_ID = "corp_finance_valuation"
CASE_DIR = Path(__file__).resolve().parent
GT_PATH = CASE_DIR / "ground_truth.json"
RUBRIC_PATH = CASE_DIR / "rubric.json"


def extract_numbers(text: str) -> list[float]:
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
    if math.isnan(expected) or math.isinf(expected):
        return False, None

    if abs(expected) >= 100_000:
        band = max(tolerance, abs(expected) * 0.02, 50_000)
        best: float | None = None
        best_err = float("inf")
        for n in numbers:
            candidates = [n]
            if 0 < abs(n) < 1_000_000:
                candidates.append(n * 1_000_000)
            for cand in candidates:
                err = abs(cand - expected)
                if err < best_err:
                    best_err = err
                    best = cand
                if err <= band:
                    return True, cand
        return False, best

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


def check_extraction(numbers: list[float], expected: float, text: str) -> tuple[bool, float | None]:
    thresh = max(abs(expected) * 0.001, 0.01)
    for n in numbers:
        if abs(n - expected) < thresh:
            return True, n

    if expected >= 100_000:
        for n in numbers:
            if n < 1_000 and abs(n * 1_000_000 - expected) < max(expected * 0.02, 50_000):
                return True, n * 1_000_000
            if abs(n * 1_000_000 - expected) < max(expected * 0.02, 50_000):
                return True, n

    if 0 < expected < 1:
        for n in numbers:
            if abs(n / 100.0 - expected) < 0.002:
                return True, n
        if "terminal" in text.lower() and "2.5" in text:
            return True, 0.025

    return False, None


def _artifact_ref(text_lower: str, num: str) -> bool:
    """Match 'artifact{N}' or 'artifact N' (case-insensitive)."""
    n = num.strip()
    return f"artifact{n}" in text_lower or f"artifact {n}" in text_lower


def check_categorical(text: str, item: dict) -> bool:
    desc = item["description"].lower()
    text_lower = text.lower()
    iid = item.get("item_id", "")

    if iid == "cm_sections":
        keys = [
            "profitability",
            "eps",
            "cash generation",
            "intrinsic",
            "abnormal",
            "market multiple",
            "working capital",
            "risk-weighted",
            "distress",
            "reconciliation",
        ]
        return sum(1 for k in keys if k in text_lower) >= 7

    if iid == "dr_private_z":
        return "1968" in text_lower and ("public" in text_lower or "safe" in text_lower)
    if iid == "dr_jason_z":
        return "3.22" in text_lower and ("3.50" in text_lower or "3.5" in text_lower)
    if iid == "dr_minority":
        return "138" in text_lower and ("124" in text_lower or "minority" in text_lower)
    if iid == "jdg_sector_z":
        return "2.85" in text_lower or ("median" in text_lower and "z" in text_lower)
    if iid == "jdg_dso_peer":
        return "50.7" in text_lower or "45.6" in text_lower

    if iid == "dr_fcfe_skip":
        return ("borrow" in text_lower and ("34.7" in text_lower or "34,700" in text_lower)) or _artifact_ref(
            text_lower, "14"
        )

    if iid == "dr_esg_noise":
        return _artifact_ref(text_lower, "20") and (
            "not" in text_lower or "noise" in text_lower or "irrelevant" in text_lower or "out of scope" in text_lower
        )

    if iid == "dr_gordon_bad":
        return _artifact_ref(text_lower, "21") and (
            "discount" in text_lower or "reject" in text_lower or "incorrect" in text_lower or "approved" in text_lower
        )

    if iid == "dr_fx_memo":
        return _artifact_ref(text_lower, "22") and (
            "not" in text_lower or "separate" in text_lower or "wrong obligor" in text_lower or "takumi" in text_lower
        )

    if iid == "dr_peer_sheet":
        return _artifact_ref(text_lower, "23") and (
            "52.5" in text_lower or "centrus" in text_lower or "context only" in text_lower
        )

    if iid == "dr_terminal45":
        return "2.5" in text_lower and (
            "terminal" in text_lower or _artifact_ref(text_lower, "16") or _artifact_ref(text_lower, "8")
        )
    if iid == "dr_rwa155":
        return "106" in text_lower and "rwa" in text_lower

    if "rejects" in desc or "flags" in desc or "does not use" in desc or "does not adopt" in desc:
        if "q3" in desc or "285" in desc:
            return "285" in text_lower and ("stale" in text_lower or "audited" in text_lower or "273" in text_lower)
        if "34" in desc or "acquisition" in desc:
            return ("19.8" in text_lower or "19,800" in text_lower) and ("acquisition" in text_lower or "biotech" in text_lower or "exclude" in text_lower)
        if "138" in desc or "minority" in desc:
            return "124" in text_lower and "minority" in text_lower
        if "period-end" in desc or ("61" in desc and "ar" in desc):
            return "52.5" in text_lower or "52,500" in text_lower
        if "diluted" in desc or "20.1" in desc:
            return "18.5" in text_lower or "18,500" in text_lower
        if "net income" in desc and "ocf" in desc:
            return "ocf" in text_lower or "operating cash flow" in text_lower
        if "public" in desc and "altman" in desc:
            return "1968" in text_lower or "public" in text_lower
        if "jason" in desc and "z-score" in desc:
            return "3.22" in text_lower and ("3.5" in text_lower or "3.50" in text_lower or "3.504" in text_lower)
        if "m&a" in desc or "artifact 18" in desc:
            return (
                _artifact_ref(text_lower, "18")
                or "m&a" in text_lower
                or "not relevant" in text_lower
                or "out of scope" in text_lower
            )

    if "cm = revenue" in desc or ("contribution margin" in desc and "formula" in desc):
        return "294" in text_lower and ("126" in text_lower or "contribution" in text_lower)
    if "eps uses weighted" in desc or ("eps" in desc and "weighted" in desc):
        return "18.2" in text_lower or "18,200" in text_lower
    if "fcfe includes" in desc.lower():
        return "5" in text_lower and "borrow" in text_lower and "34.7" in text_lower.replace(",", "")
    if "fat" in desc or "fixed asset" in desc:
        return "142" in text_lower and ("2.9" in text_lower or "2.96" in text_lower)
    if "rwa = sum" in desc:
        return "106" in text_lower and ("75" in text_lower or "risk" in text_lower)

    if "p/b" in desc and "b/m" in desc:
        return "2.09" in text_lower or "2.08" in text_lower or "reciprocal" in text_lower
    if "dso" in desc and "365" in desc and "turnover" in desc:
        return "45.6" in text_lower or "8.00" in text_lower or "365" in text_lower
    if "cm ratio" in desc and "30" in desc:
        return "30" in text_lower or "0.3" in text_lower

    if "safe" in desc and "zone" in desc:
        return "safe" in text_lower
    if "sector median" in desc and "z-score" in desc:
        return "2.85" in text_lower or "above" in text_lower
    if "dso" in desc and "median" in desc:
        return "50.7" in text_lower or "peer" in text_lower

    if "altman" in desc and ("x1" in desc or "component" in desc):
        return "x1" in text_lower or "x\u2081" in text_lower or "wc/ta" in text_lower
    if "fcfe" in desc and "fcf" in desc and "explains" in desc:
        return "borrow" in text_lower or "levered" in text_lower
    if "dcf" in desc and "assumption" in desc:
        return "10.5" in text_lower and ("terminal" in text_lower or "2.5" in text_lower)

    if "cites artifact" in desc or "artifact" in desc:
        return "artifact" in text_lower
    if "reconciliation" in desc:
        return "reconciliation" in text_lower or "priya" in text_lower or "jason" in text_lower
    if "professional" in desc and "tone" in desc:
        return True
    if "units" in desc:
        return "%" in text or "$" in text or "days" in text_lower

    return False


def score_response(response_text: str, gt: dict, rubric: dict, verbose: bool = False) -> dict:
    numbers = extract_numbers(response_text)
    items = rubric["items"]
    results: list[dict] = []

    for item in items:
        ctype = item["check_type"]
        verdict = False
        model_value = None
        if ctype == "formula":
            verdict, model_value = check_formula(numbers, float(item["expected"]), float(item["tolerance"]))
        elif ctype == "extraction":
            verdict, model_value = check_extraction(numbers, float(item["expected"]), response_text)
        elif ctype == "categorical":
            verdict = check_categorical(response_text, item)
        results.append({
            "item_id": item["item_id"],
            "check_type": ctype,
            "verdict": verdict,
            "model_value": model_value,
            "expected": item.get("expected"),
            "description": item["description"],
        })
        if verbose:
            tag = "PASS" if verdict else "FAIL"
            print(f"  [{tag}] {item['item_id']}: {item['description'][:70]}")

    total = len(results)
    passed = sum(1 for r in results if r["verdict"])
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
        "fail": total - passed,
        "pct": round(100 * passed / total, 1),
        "d_c_weighted_pct": round(100 * d_c_pass / d_c_total, 1) if d_c_total > 0 else 0,
        "category_breakdown": dict(cat_breakdown),
        "items": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Eval harness: corp_finance_valuation")
    parser.add_argument("--response", required=True)
    parser.add_argument("--gt", default=str(GT_PATH))
    parser.add_argument("--rubric", default=str(RUBRIC_PATH))
    parser.add_argument("--report", default="")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    gt = json.loads(Path(args.gt).read_text(encoding="utf-8"))
    rubric = json.loads(Path(args.rubric).read_text(encoding="utf-8"))
    response_text = Path(args.response).read_text(encoding="utf-8")

    print(f"Evaluating: {CASE_ID} ({len(rubric['items'])} items)")
    results = score_response(response_text, gt, rubric, verbose=args.verbose)
    print(f"Overall: {results['pass']}/{results['total']} ({results['pct']}%)  weighted {results['d_c_weighted_pct']}%")
    for cat, vals in sorted(results["category_breakdown"].items()):
        print(f"  {cat}: {vals['pass']}/{vals['total']}")

    if args.report:
        Path(args.report).write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
