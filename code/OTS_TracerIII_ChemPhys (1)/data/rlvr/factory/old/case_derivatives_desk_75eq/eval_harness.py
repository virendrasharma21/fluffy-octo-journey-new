#!/usr/bin/env python3
"""Evaluation harness for case_derivatives_desk_75eq."""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

CASE_ID = "derivatives_desk_75eq"
CASE_DIR = Path(__file__).resolve().parent
GT_PATH = CASE_DIR / "ground_truth.json"
RUBRIC_PATH = CASE_DIR / "rubric.json"


def load_gt_value(gt_computed: dict[str, Any], gt_key: str) -> float | None:
    if gt_key == "hull_white_model.terminal_rate":
        v = gt_computed.get("hull_white_model")
        if isinstance(v, dict) and v.get("rates"):
            return float(v["rates"][-1])
        return None
    if "." in gt_key:
        base, sub = gt_key.split(".", 1)
        v = gt_computed.get(base)
        if isinstance(v, dict) and sub in v:
            return float(v[sub])
        return None
    if "[" in gt_key and gt_key.endswith("]"):
        name, rest = gt_key.split("[", 1)
        idx = int(rest.rstrip("]"))
        v = gt_computed.get(name)
        if isinstance(v, list) and 0 <= idx < len(v):
            return float(v[idx])
        return None
    v = gt_computed.get(gt_key)
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    return None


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


def check_formula(
    numbers: list[float], expected: float, tolerance: float
) -> tuple[bool, float | None]:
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
    if abs(expected) > 1e6:
        for n in numbers:
            if abs(n - expected) / max(abs(expected), 1e-10) < max(tolerance, 1e-6):
                return True, n
    return False, best_match


def check_categorical(text: str, item: dict) -> bool:
    desc = item["description"].lower()
    tl = text.lower()

    if "reject" in desc and "37" in desc and "0.153" in desc:
        return "0.153" in tl and "reject" in tl and ("0.18" in tl or "sigma=0.18" in tl.replace(" ", ""))
    if "artifact 38" in desc or ("simple" in desc and "continuous" in desc):
        return "simple" in tl and "continuous" in tl and "reject" in tl
    if "artifact 39" in desc or ("forward" in desc and "spot" in desc and "cip" in desc):
        return "cip" in tl or "covered interest" in tl
    if "artifact 40" in desc or ("r=0" in desc and "merton" in desc):
        return "exp(-r" in tl or "discount" in tl
    if "garman" in desc or "kohlhagen" in desc:
        return "garman" in tl or "kohlhagen" in tl
    if "black-76" in desc or "black 76" in desc:
        return "black-76" in tl or "black 76" in tl or "forward model" in tl
    if "bachelier" in desc:
        return "bachelier" in tl
    if "theta" in desc and "charm" in desc and "per year" in desc:
        return "per year" in tl or "per-year" in tl
    if "vasicek" in desc and "affine" in desc:
        return "affine" in tl and "vasicek" in tl
    if "put-call" in desc or "put call parity" in desc:
        return "put-call" in tl or "put call parity" in tl or "parity" in tl
    if "forward points" in desc:
        return "forward" in tl and "points" in tl
    if "implied vol" in desc:
        return "implied" in tl and "vol" in tl
    if "carry" in desc and "convenience" in desc:
        return "convenience" in tl or "carry" in tl
    if "monthly" in desc and "annual/12" in desc:
        return "annual/12" in tl or ("12" in tl and "monthly" in tl)
    if "margrabe" in desc and "correlation" in desc:
        return "margrabe" in tl and "rho" in tl
    if "digital put" in desc and "n(-d2)" in desc:
        return "d2" in tl or "digital" in tl
    if "straddle" in desc and "premiums" in desc:
        return "straddle" in tl and "premium" in tl
    if "survival" in desc and "exp(-lambda" in desc:
        return "exp(-" in tl and "lambda" in tl
    if "epe" in desc and "(1/t)" in desc:
        return "epe" in tl and ("1/t" in tl or "normalized" in tl or "horizon" in tl)
    if "libor market" in desc and "seeded" in desc:
        return "libor" in tl and "seeded" in tl
    if "jump-diffusion" in desc or "jump diffusion" in desc:
        return "jump" in tl and "diffusion" in tl
    if "rho" in desc and "call" in desc and "put" in desc:
        return "rho" in tl
    if "trinomial" in desc:
        return "trinomial" in tl and "european" in tl
    if "uip" in desc and "simple interest" in desc:
        return "uip" in tl and "simple" in tl
    if "growing annuity" in desc and "r != g" in desc:
        return "growing annuity" in tl or ("r" in tl and "g" in tl and "annuity" in tl)
    if "amortization factor" in desc:
        return "amortization" in tl
    if "asset-or-nothing" in desc and "exp(-qt" in desc:
        return "asset-or-nothing" in tl or ("exp(-q" in tl and "binary" in tl)
    if "vanna" in desc and "vomma" in desc:
        return "vanna" in tl and "vomma" in tl
    if "delta-hedged" in desc:
        return "delta-hedged" in tl or "gamma" in tl
    if "uneven cash" in desc:
        return "present value" in tl or "cash flow" in tl
    if "cva" in desc:
        return "cva" in tl
    if "escalation" in desc and "limits" in desc:
        return "escalation" in tl and ("limit" in tl or "theta" in tl or "vega" in tl)
    if "cir" in desc and "vasicek" in desc and "conflated" in desc:
        return "cir" in tl and "vasicek" in tl and "not" in tl
    if "heston" in desc:
        return "heston" in tl
    if "exp((rd-rf)" in desc or "forward fx" in desc:
        return "forward" in tl
    if "caplet" in desc and "tau" in desc:
        return "caplet" in tl and ("tau" in tl or "accrual" in tl)
    if "swaption" in desc and "annuity" in desc:
        return "swaption" in tl and "annuity" in tl
    if "pmt" in desc and "negative" in desc:
        return "pmt" in tl or "outflow" in tl
    if "ppmt" in desc and "beginning" in desc:
        return "ppmt" in tl or "principal" in tl
    if "phi(z_alpha)" in desc or "parametric es" in desc:
        return "phi" in tl and "es" in tl
    if "hjm" in desc and "integral" in desc:
        return "hjm" in tl and "integral" in tl
    if "bachelier" in desc and "lognormal" in desc:
        return "bachelier" in tl and "lognormal" in tl
    if "executive summary" in desc and "75" in desc:
        return "75" in tl or "feeds_into" in tl or "equation" in tl
    if "artifacts 37" in desc or "37-40" in desc:
        return "37" in tl and "40" in tl
    if "seed" in desc and "path" in desc:
        return "seed" in tl
    if "numerical stability" in desc:
        return "seed" in tl or "stable" in tl

    return "reject" in tl or "official" in tl


def score_response(response_text: str, verbose: bool = False) -> dict[str, Any]:
    gt = json.loads(GT_PATH.read_text(encoding="utf-8"))
    rubric = json.loads(RUBRIC_PATH.read_text(encoding="utf-8"))
    computed = gt["computed"]
    numbers = extract_numbers(response_text)
    results: list[dict[str, Any]] = []
    pass_n = 0
    for item in rubric["items"]:
        cid = item["item_id"]
        ctype = item["check_type"]
        ok = False
        detail: Any = None
        if ctype == "formula":
            gk = item.get("gt_key")
            if not gk:
                raise ValueError(f"Missing gt_key for {cid}")
            exp = load_gt_value(computed, gk)
            if exp is None:
                ok = False
                detail = "missing_gt"
            else:
                ok, detail = check_formula(numbers, exp, float(item["tolerance"]))
        elif ctype == "categorical":
            ok = check_categorical(response_text, item)
            detail = None
        else:
            ok = False
            detail = "unknown_type"
        if ok:
            pass_n += 1
        results.append(
            {
                "item_id": cid,
                "check_type": ctype,
                "pass": ok,
                "detail": detail,
                "description": item["description"][:120],
            }
        )
        if verbose and not ok:
            print(f"FAIL {cid} {ctype}: {item['description'][:80]}", file=sys.stderr)

    total = len(results)
    by_cat: dict[str, dict[str, int]] = defaultdict(lambda: {"pass": 0, "total": 0})
    for item, res in zip(rubric["items"], results, strict=True):
        for cat in item.get("categories", ["uncategorized"]):
            by_cat[cat]["total"] += 1
            if res["pass"]:
                by_cat[cat]["pass"] += 1

    return {
        "case_id": CASE_ID,
        "overall_pass": pass_n,
        "overall_total": total,
        "overall_pct": round(100.0 * pass_n / total, 2) if total else 0.0,
        "by_category": {k: dict(v) for k, v in by_cat.items()},
        "results": results,
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--response", required=True)
    p.add_argument("--report", default="")
    p.add_argument("--verbose", action="store_true")
    args = p.parse_args()
    text = Path(args.response).read_text(encoding="utf-8")
    rep = score_response(text, verbose=args.verbose)
    print(json.dumps(rep, indent=2))
    if args.report:
        Path(args.report).write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
