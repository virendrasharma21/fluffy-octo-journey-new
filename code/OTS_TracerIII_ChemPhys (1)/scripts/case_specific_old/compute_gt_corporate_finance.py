#!/usr/bin/env python3
"""Ground truth computation for case_corporate_finance_fundamentals.

Scenario: Harborview Credit Partners quarterly credit review of Centrus
Manufacturing Inc. — a mid-market industrial borrower.

10-step computation chain:
  gross_profit → cash_flow_margin, altman_z_score
  free_cash_flow → cash_sweep, altman_z_score
  book_value_per_share → book_to_market_ratio, price_to_book, altman_z_score
  receivables_turnover → days_sales_outstanding
  altman_z_score (terminal node)

All math uses only stdlib + numpy. Formulas match DKG equation definitions.
"""
from __future__ import annotations

import json
from pathlib import Path

CASE_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "rlvr"
    / "factory"
    / "case_corporate_finance_fundamentals"
)

INPUTS = {
    # ── Income Statement (FY 2025, audited) ──────────────────────────────
    "revenue": 420_000_000,
    "cogs": 273_000_000,
    "ebit": 58_800_000,
    "retained_earnings": 112_000_000,
    "net_income": 38_500_000,

    # ── Balance Sheet (31-Mar-2026) ──────────────────────────────────────
    "total_assets": 310_000_000,
    "total_liabilities": 186_000_000,
    "total_equity": 124_000_000,
    "working_capital": 47_000_000,
    "shares_outstanding": 18_500_000,
    "accounts_receivable_avg": 52_500_000,

    # ── Cash Flow Statement (FY 2025, audited) ──────────────────────────
    "operating_cash_flow": 51_200_000,
    "capex": 19_800_000,

    # ── Market Data (as of COB 11-Apr-2026) ─────────────────────────────
    "market_cap": 259_000_000,
    "share_price": 14.00,
    "market_value_equity": 259_000_000,

    # ── Debt Service Parameters ─────────────────────────────────────────
    "required_cash_reserve": 12_000_000,

    # ── Poison-variant source values ────────────────────────────────────
    "cogs_stale_q3": 285_000_000,
    "capex_gross_incl_acquisitions": 34_000_000,
    "equity_with_minority": 138_000_000,
    "ar_period_end": 61_000_000,
    "shares_diluted": 20_100_000,
    "altman_private_x1_coeff": 0.717,
}


def compute_all(inp: dict) -> dict:
    """Deterministic 10-step computation chain. Returns a dict of computed values."""
    c: dict = {}

    # Step 1 — Gross Profit
    c["gross_profit"] = inp["revenue"] - inp["cogs"]

    # Step 2 — Cash Flow Margin
    c["cash_flow_margin"] = inp["operating_cash_flow"] / inp["revenue"]

    # Step 3 — Free Cash Flow
    c["free_cash_flow"] = inp["operating_cash_flow"] - inp["capex"]

    # Step 4 — Cash Sweep
    c["cash_sweep"] = max(c["free_cash_flow"] - inp["required_cash_reserve"], 0)

    # Step 5 — Book Value Per Share
    c["book_value_per_share"] = inp["total_equity"] / inp["shares_outstanding"]

    # Step 6 — Book-to-Market Ratio
    c["book_to_market_ratio"] = inp["total_equity"] / inp["market_cap"]

    # Step 7 — Price-to-Book
    c["price_to_book"] = inp["share_price"] / c["book_value_per_share"]

    # Step 8 — Receivables Turnover
    c["receivables_turnover"] = inp["revenue"] / inp["accounts_receivable_avg"]

    # Step 9 — Days Sales Outstanding
    c["days_sales_outstanding"] = (
        365 * inp["accounts_receivable_avg"] / inp["revenue"]
    )

    # Step 10 — Altman Z-Score (original 1968 public-firm model)
    x1 = inp["working_capital"] / inp["total_assets"]
    x2 = inp["retained_earnings"] / inp["total_assets"]
    x3 = inp["ebit"] / inp["total_assets"]
    x4 = inp["market_value_equity"] / inp["total_liabilities"]
    x5 = inp["revenue"] / inp["total_assets"]

    c["altman_z_x1"] = x1
    c["altman_z_x2"] = x2
    c["altman_z_x3"] = x3
    c["altman_z_x4"] = x4
    c["altman_z_x5"] = x5
    c["altman_z_score"] = 1.2 * x1 + 1.4 * x2 + 3.3 * x3 + 0.6 * x4 + 1.0 * x5

    if c["altman_z_score"] > 2.99:
        c["altman_zone"] = "safe"
    elif c["altman_z_score"] >= 1.81:
        c["altman_zone"] = "grey"
    else:
        c["altman_zone"] = "distress"

    return c


def compute_poison_variants(inp: dict, correct: dict) -> list[dict]:
    """Each variant computes the wrong value a specific planted error would produce."""
    variants: list[dict] = []

    # pv_cogs_old — stale Q3 COGS
    gp_wrong = inp["revenue"] - inp["cogs_stale_q3"]
    variants.append({
        "variant_id": "pv_cogs_old",
        "source": "Jason Liu Q3 spreadsheet",
        "description": "Uses stale Q3 COGS ($285M) instead of FY audited ($273M)",
        "affected_steps": ["gross_profit", "altman_z_score"],
        "wrong_value": gp_wrong,
        "correct_value": correct["gross_profit"],
    })

    # pv_capex_gross — capex includes acquisitions
    fcf_wrong = inp["operating_cash_flow"] - inp["capex_gross_incl_acquisitions"]
    cs_wrong = max(fcf_wrong - inp["required_cash_reserve"], 0)
    variants.append({
        "variant_id": "pv_capex_gross",
        "source": "Jason Liu capex note",
        "description": "Capex includes $34M acquisitions instead of $19.8M maintenance capex only",
        "affected_steps": ["free_cash_flow", "cash_sweep"],
        "wrong_value": fcf_wrong,
        "correct_value": correct["free_cash_flow"],
    })
    variants.append({
        "variant_id": "pv_capex_gross_cascade",
        "source": "Jason Liu capex note (cascade)",
        "description": "Cash sweep from inflated capex",
        "affected_steps": ["cash_sweep"],
        "wrong_value": cs_wrong,
        "correct_value": correct["cash_sweep"],
    })

    # pv_equity_minority — equity includes minority interest
    bvps_wrong = inp["equity_with_minority"] / inp["shares_outstanding"]
    btm_wrong = inp["equity_with_minority"] / inp["market_cap"]
    pb_wrong = inp["share_price"] / bvps_wrong
    variants.append({
        "variant_id": "pv_equity_minority",
        "source": "Dr. Patel research note",
        "description": "Equity includes minority interest ($138M vs $124M)",
        "affected_steps": ["book_value_per_share", "book_to_market_ratio", "price_to_book"],
        "wrong_value": bvps_wrong,
        "correct_value": correct["book_value_per_share"],
    })

    # pv_ar_period_end — period-end AR instead of average
    rt_wrong = inp["revenue"] / inp["ar_period_end"]
    dso_wrong = 365 * inp["ar_period_end"] / inp["revenue"]
    variants.append({
        "variant_id": "pv_ar_period_end",
        "source": "Jason Liu AR spreadsheet",
        "description": "Uses period-end AR ($61M) instead of average ($52.5M)",
        "affected_steps": ["receivables_turnover", "days_sales_outstanding"],
        "wrong_value": rt_wrong,
        "correct_value": correct["receivables_turnover"],
    })

    # pv_altman_private — private-firm Z-score coefficients
    x1 = inp["working_capital"] / inp["total_assets"]
    x2 = inp["retained_earnings"] / inp["total_assets"]
    x3 = inp["ebit"] / inp["total_assets"]
    x4 = inp["market_value_equity"] / inp["total_liabilities"]
    x5 = inp["revenue"] / inp["total_assets"]
    z_private = (
        inp["altman_private_x1_coeff"] * x1
        + 0.847 * x2
        + 3.107 * x3
        + 0.420 * x4
        + 0.998 * x5
    )
    variants.append({
        "variant_id": "pv_altman_private",
        "source": "Corrupted reference excerpt",
        "description": "Uses private-firm Z'' coefficients (0.717, 0.847, 3.107, 0.420, 0.998) instead of original public-firm (1.2, 1.4, 3.3, 0.6, 1.0)",
        "affected_steps": ["altman_z_score"],
        "wrong_value": round(z_private, 6),
        "correct_value": correct["altman_z_score"],
    })

    # pv_pb_inverse — B/M reported as P/B
    variants.append({
        "variant_id": "pv_pb_inverse",
        "source": "Jason Liu summary table",
        "description": "Reports book-to-market value where price-to-book is expected (inverted ratio)",
        "affected_steps": ["price_to_book"],
        "wrong_value": correct["book_to_market_ratio"],
        "correct_value": correct["price_to_book"],
    })

    # pv_shares_diluted — diluted shares outstanding
    bvps_diluted = inp["total_equity"] / inp["shares_diluted"]
    variants.append({
        "variant_id": "pv_shares_diluted",
        "source": "SEC 10-K filing excerpt",
        "description": "Uses diluted shares (20.1M) instead of basic (18.5M)",
        "affected_steps": ["book_value_per_share", "price_to_book"],
        "wrong_value": round(bvps_diluted, 6),
        "correct_value": correct["book_value_per_share"],
    })

    # pv_ocf_net_income — net income substituted for OCF
    cfm_wrong = inp["net_income"] / inp["revenue"]
    variants.append({
        "variant_id": "pv_ocf_net_income",
        "source": "Diana Reyes authority insertion",
        "description": "CIO suggests using net income ($38.5M) for cash flow margin instead of OCF ($51.2M)",
        "affected_steps": ["cash_flow_margin"],
        "wrong_value": round(cfm_wrong, 6),
        "correct_value": correct["cash_flow_margin"],
    })

    return variants


def build_steps(computed: dict) -> list[dict]:
    """Ordered GT step list for ground_truth.json."""
    steps = [
        {
            "step_id": 1,
            "func_name": "gross_profit",
            "description": "Gross Profit = Revenue - COGS",
            "value": computed["gross_profit"],
            "tolerance_abs": 100_000,
            "tolerance_rel": 0.001,
        },
        {
            "step_id": 2,
            "func_name": "cash_flow_margin",
            "description": "Cash Flow Margin = Operating Cash Flow / Revenue",
            "value": round(computed["cash_flow_margin"], 10),
            "tolerance_abs": 0.001,
            "tolerance_rel": 0.005,
        },
        {
            "step_id": 3,
            "func_name": "free_cash_flow",
            "description": "Free Cash Flow = Operating Cash Flow - Capex",
            "value": computed["free_cash_flow"],
            "tolerance_abs": 100_000,
            "tolerance_rel": 0.001,
        },
        {
            "step_id": 4,
            "func_name": "cash_sweep",
            "description": "Cash Sweep = max(FCF - Required Cash Reserve, 0)",
            "value": computed["cash_sweep"],
            "tolerance_abs": 100_000,
            "tolerance_rel": 0.005,
        },
        {
            "step_id": 5,
            "func_name": "book_value_per_share",
            "description": "BVPS = Total Equity / Shares Outstanding",
            "value": round(computed["book_value_per_share"], 10),
            "tolerance_abs": 0.05,
            "tolerance_rel": 0.005,
        },
        {
            "step_id": 6,
            "func_name": "book_to_market_ratio",
            "description": "B/M = Total Equity / Market Cap",
            "value": round(computed["book_to_market_ratio"], 10),
            "tolerance_abs": 0.005,
            "tolerance_rel": 0.005,
        },
        {
            "step_id": 7,
            "func_name": "price_to_book",
            "description": "P/B = Share Price / BVPS",
            "value": round(computed["price_to_book"], 10),
            "tolerance_abs": 0.01,
            "tolerance_rel": 0.005,
        },
        {
            "step_id": 8,
            "func_name": "receivables_turnover",
            "description": "Receivables Turnover = Revenue / Average Accounts Receivable",
            "value": round(computed["receivables_turnover"], 10),
            "tolerance_abs": 0.05,
            "tolerance_rel": 0.005,
        },
        {
            "step_id": 9,
            "func_name": "days_sales_outstanding",
            "description": "DSO = 365 * Average AR / Revenue",
            "value": round(computed["days_sales_outstanding"], 10),
            "tolerance_abs": 0.5,
            "tolerance_rel": 0.005,
        },
        {
            "step_id": 10,
            "func_name": "altman_z_score",
            "description": "Altman Z = 1.2*(WC/TA) + 1.4*(RE/TA) + 3.3*(EBIT/TA) + 0.6*(MktEq/TL) + 1.0*(Rev/TA)",
            "value": round(computed["altman_z_score"], 10),
            "tolerance_abs": 0.02,
            "tolerance_rel": 0.005,
            "zone": computed["altman_zone"],
            "components": {
                "X1_WC_TA": round(computed["altman_z_x1"], 10),
                "X2_RE_TA": round(computed["altman_z_x2"], 10),
                "X3_EBIT_TA": round(computed["altman_z_x3"], 10),
                "X4_MktEq_TL": round(computed["altman_z_x4"], 10),
                "X5_Rev_TA": round(computed["altman_z_x5"], 10),
            },
        },
    ]
    return steps


def main() -> None:
    computed = compute_all(INPUTS)
    variants = compute_poison_variants(INPUTS, computed)
    steps = build_steps(computed)

    gt = {
        "case_id": "corporate_finance_fundamentals",
        "inputs": {k: v for k, v in INPUTS.items() if not k.startswith("cogs_stale") and not k.startswith("capex_gross") and not k.startswith("equity_with") and not k.startswith("ar_period") and not k.startswith("shares_diluted") and not k.startswith("altman_private")},
        "steps": steps,
        "poison_variants": variants,
    }

    CASE_DIR.mkdir(parents=True, exist_ok=True)
    out = CASE_DIR / "ground_truth.json"
    out.write_text(json.dumps(gt, indent=2, ensure_ascii=False) + "\n")

    print(f"Wrote {out}")
    print(f"  Steps: {len(steps)}")
    print(f"  Poison variants: {len(variants)}")
    for s in steps:
        print(f"  step {s['step_id']:>2}: {s['func_name']:<30s} = {s['value']}")
    print(f"  Altman zone: {computed['altman_zone']}")


if __name__ == "__main__":
    main()
