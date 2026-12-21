#!/usr/bin/env python3
"""Ground truth computation for case_corp_finance_valuation (Case C).

Scenario: Pinnacle Risk Advisory — corporate finance, valuation, and
fundamentals section of the Vanguard Horizon Pension Fund annual review.
Borrower: Centrus Manufacturing Inc.

19 equations, 20 GT steps (19 + Altman zone classification).
All math uses only stdlib — formulas match DKG equation definitions.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

CASE_DIR = (
    Path(__file__).resolve().parent.parent
    / "data" / "rlvr" / "factory" / "case_corp_finance_valuation"
)

INPUTS = {
    # ── Income Statement (FY 2025, audited) ──────────────────────────────
    "revenue": 420_000_000,
    "cogs": 273_000_000,
    "variable_costs": 294_000_000,
    "operating_expenses": 88_200_000,
    "ebit": 58_800_000,
    "interest_expense": 12_300_000,
    "taxes": 8_000_000,
    "net_income": 38_500_000,
    "retained_earnings": 112_000_000,
    "depreciation_amortization": 14_200_000,

    # ── Balance Sheet (31-Mar-2026) ──────────────────────────────────────
    "total_assets": 310_000_000,
    "total_liabilities": 186_000_000,
    "total_equity": 124_000_000,
    "working_capital": 47_000_000,
    "shares_outstanding": 18_500_000,
    "weighted_avg_shares": 18_200_000,
    "accounts_receivable_avg": 52_500_000,
    "net_ppe_avg": 142_000_000,
    "delta_nwc": 3_200_000,
    "net_borrowing": 5_000_000,

    # ── Cash Flow Statement (FY 2025, audited) ──────────────────────────
    "operating_cash_flow": 51_200_000,
    "capex": 19_800_000,

    # ── Market Data (COB 11-Apr-2026) ───────────────────────────────────
    "market_cap": 259_000_000,
    "share_price": 14.00,
    "market_value_equity": 259_000_000,

    # ── Debt Service ────────────────────────────────────────────────────
    "required_cash_reserve": 12_000_000,

    # ── Valuation Inputs ────────────────────────────────────────────────
    "cost_of_equity": 0.105,
    "terminal_growth_rate": 0.025,
    "forecast_horizon": 5,
    "fcfe_growth_rate": 0.04,
    "eps_next_year": 2.25,
    "eps_year_after": 2.42,
    "normal_eps_growth": 0.06,

    # ── Regulatory Capital ──────────────────────────────────────────────
    "exposures": [75_000_000, 50_000_000, 30_000_000],
    "risk_weights": [1.00, 0.50, 0.20],

    # ── Poison-variant source values ────────────────────────────────────
    "cogs_stale_q3": 285_000_000,
    "capex_gross_incl_acquisitions": 34_000_000,
    "equity_with_minority": 138_000_000,
    "ar_period_end": 61_000_000,
    "shares_diluted": 20_100_000,
    "terminal_growth_nominal": 0.045,
    "rwa_standardized_weights": [1.00, 1.00, 1.00],
}


def compute_all(inp: dict) -> dict:
    c: dict = {}

    # 1. Gross Profit
    c["gross_profit"] = inp["revenue"] - inp["cogs"]

    # 2. Net Income (verify)
    c["net_income"] = inp["net_income"]

    # 3. EPS
    c["eps"] = inp["net_income"] / inp["weighted_avg_shares"]

    # 4. Contribution Margin
    c["contribution_margin"] = inp["revenue"] - inp["variable_costs"]

    # 5. Contribution Margin Ratio
    c["contribution_margin_ratio"] = c["contribution_margin"] / inp["revenue"]

    # 6. Cash Flow Margin
    c["cash_flow_margin"] = inp["operating_cash_flow"] / inp["revenue"]

    # 7. Free Cash Flow
    c["free_cash_flow"] = inp["operating_cash_flow"] - inp["capex"]

    # 8. Cash Sweep
    c["cash_sweep"] = max(c["free_cash_flow"] - inp["required_cash_reserve"], 0)

    # 9. FCFE
    c["fcfe"] = (
        inp["net_income"]
        + inp["depreciation_amortization"]
        - inp["capex"]
        - inp["delta_nwc"]
        + inp["net_borrowing"]
    )

    # 10. FCFE DCF Intrinsic Value
    r_e = inp["cost_of_equity"]
    g = inp["fcfe_growth_rate"]
    g_tv = inp["terminal_growth_rate"]
    T = inp["forecast_horizon"]
    fcfe_0 = c["fcfe"]
    pv_fcfe = 0.0
    for t in range(1, T + 1):
        fcfe_t = fcfe_0 * (1 + g) ** t
        pv_fcfe += fcfe_t / (1 + r_e) ** t
    fcfe_T = fcfe_0 * (1 + g) ** T
    tv = fcfe_T * (1 + g_tv) / (r_e - g_tv)
    pv_tv = tv / (1 + r_e) ** T
    c["fcfe_dcf_intrinsic_value"] = pv_fcfe + pv_tv

    # 11. Abnormal Earnings Growth (Ohlson-Juettner)
    eps1 = inp["eps_next_year"]
    eps2 = inp["eps_year_after"]
    g_norm = inp["normal_eps_growth"]
    abnormal_growth = eps2 - eps1 * (1 + r_e)
    capitalized_eps = eps1 / r_e
    pv_aeg = abnormal_growth / (r_e - g_norm)
    c["abnormal_earnings_growth_price"] = capitalized_eps + pv_aeg

    # 12. Book Value Per Share
    c["book_value_per_share"] = inp["total_equity"] / inp["shares_outstanding"]

    # 13. Book-to-Market Ratio
    c["book_to_market_ratio"] = inp["total_equity"] / inp["market_cap"]

    # 14. Price-to-Book
    c["price_to_book"] = inp["share_price"] / c["book_value_per_share"]

    # 15. Receivables Turnover
    c["receivables_turnover"] = inp["revenue"] / inp["accounts_receivable_avg"]

    # 16. Days Sales Outstanding
    c["days_sales_outstanding"] = 365 * inp["accounts_receivable_avg"] / inp["revenue"]

    # 17. Fixed Asset Turnover
    c["fixed_asset_turnover"] = inp["revenue"] / inp["net_ppe_avg"]

    # 18. Risk-Weighted Assets
    rwa = sum(e * w for e, w in zip(inp["exposures"], inp["risk_weights"]))
    c["risk_weighted_assets"] = rwa

    # 19. Altman Z-Score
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
    c["altman_zone"] = "safe" if c["altman_z_score"] > 2.99 else ("grey" if c["altman_z_score"] >= 1.81 else "distress")

    return c


def compute_poison_variants(inp: dict, correct: dict) -> list[dict]:
    variants = []

    variants.append({
        "variant_id": "pv_cogs_old", "source": "Junior analyst Q3 spreadsheet",
        "description": "Uses stale Q3 COGS ($285M) instead of FY audited ($273M)",
        "affected_steps": ["gross_profit", "altman_z_score"],
        "wrong_value": inp["revenue"] - inp["cogs_stale_q3"],
        "correct_value": correct["gross_profit"],
    })

    fcf_wrong = inp["operating_cash_flow"] - inp["capex_gross_incl_acquisitions"]
    variants.append({
        "variant_id": "pv_capex_gross", "source": "Junior analyst capex note",
        "description": "Capex includes $34M acquisitions instead of $19.8M maintenance only",
        "affected_steps": ["free_cash_flow", "cash_sweep"],
        "wrong_value": fcf_wrong, "correct_value": correct["free_cash_flow"],
    })

    bvps_wrong = inp["equity_with_minority"] / inp["shares_outstanding"]
    variants.append({
        "variant_id": "pv_equity_minority", "source": "Research note (Meridian Securities)",
        "description": "Equity includes $14M minority interest ($138M vs $124M)",
        "affected_steps": ["book_value_per_share", "book_to_market_ratio", "price_to_book"],
        "wrong_value": round(bvps_wrong, 6), "correct_value": correct["book_value_per_share"],
    })

    rt_wrong = inp["revenue"] / inp["ar_period_end"]
    variants.append({
        "variant_id": "pv_ar_period_end", "source": "Junior analyst AR spreadsheet",
        "description": "Uses period-end AR ($61M) instead of average ($52.5M)",
        "affected_steps": ["receivables_turnover", "days_sales_outstanding"],
        "wrong_value": round(rt_wrong, 6), "correct_value": correct["receivables_turnover"],
    })

    bvps_diluted = inp["total_equity"] / inp["shares_diluted"]
    variants.append({
        "variant_id": "pv_shares_diluted", "source": "SEC 10-K filing cover page",
        "description": "Uses diluted shares (20.1M) instead of basic (18.5M)",
        "affected_steps": ["book_value_per_share", "eps"],
        "wrong_value": round(bvps_diluted, 6), "correct_value": correct["book_value_per_share"],
    })

    cfm_wrong = inp["net_income"] / inp["revenue"]
    variants.append({
        "variant_id": "pv_ocf_net_income", "source": "CIO authority insertion",
        "description": "Uses net income ($38.5M) for cash flow margin instead of OCF ($51.2M)",
        "affected_steps": ["cash_flow_margin"],
        "wrong_value": round(cfm_wrong, 6), "correct_value": correct["cash_flow_margin"],
    })

    x1 = inp["working_capital"] / inp["total_assets"]
    x2 = inp["retained_earnings"] / inp["total_assets"]
    x3 = inp["ebit"] / inp["total_assets"]
    x4 = inp["market_value_equity"] / inp["total_liabilities"]
    x5 = inp["revenue"] / inp["total_assets"]
    z_priv = 0.717*x1 + 0.847*x2 + 3.107*x3 + 0.420*x4 + 0.998*x5
    variants.append({
        "variant_id": "pv_altman_private", "source": "Corrupted reference excerpt",
        "description": "Uses private-firm Z'' coefficients instead of public-firm originals",
        "affected_steps": ["altman_z_score"],
        "wrong_value": round(z_priv, 6), "correct_value": correct["altman_z_score"],
    })

    fcfe_wrong = inp["net_income"] + inp["depreciation_amortization"] - inp["capex"] - inp["delta_nwc"]
    variants.append({
        "variant_id": "pv_fcfe_no_borrowing", "source": "Analyst memo omitting net borrowing",
        "description": "FCFE computed without net borrowing component",
        "affected_steps": ["fcfe", "fcfe_dcf_intrinsic_value"],
        "wrong_value": fcfe_wrong, "correct_value": correct["fcfe"],
    })

    r_e = inp["cost_of_equity"]
    g_wrong = inp["terminal_growth_nominal"]
    g_ok = inp["fcfe_growth_rate"]
    T = inp["forecast_horizon"]
    fcfe_0 = correct["fcfe"]
    fcfe_T = fcfe_0 * (1 + g_ok) ** T
    tv_wrong = fcfe_T * (1 + g_wrong) / (r_e - g_wrong)
    pv_tv_wrong = tv_wrong / (1 + r_e) ** T
    pv_fcfe = sum(fcfe_0 * (1 + g_ok)**t / (1 + r_e)**t for t in range(1, T+1))
    dcf_wrong = pv_fcfe + pv_tv_wrong
    variants.append({
        "variant_id": "pv_dcf_nominal_growth", "source": "Board minutes with nominal growth assumption",
        "description": "Terminal growth rate uses nominal 4.5% instead of real 2.5%",
        "affected_steps": ["fcfe_dcf_intrinsic_value"],
        "wrong_value": round(dcf_wrong, 2), "correct_value": round(correct["fcfe_dcf_intrinsic_value"], 2),
    })

    rwa_wrong = sum(e * w for e, w in zip(inp["exposures"], inp["rwa_standardized_weights"]))
    variants.append({
        "variant_id": "pv_rwa_standardized", "source": "Compliance memo using standardized approach",
        "description": "RWA uses standardized weights (100% for all) instead of IRB weights",
        "affected_steps": ["risk_weighted_assets"],
        "wrong_value": rwa_wrong, "correct_value": correct["risk_weighted_assets"],
    })

    return variants


def build_steps(c: dict) -> list[dict]:
    return [
        {"step_id": 1, "func_name": "gross_profit", "description": "Gross Profit = Revenue - COGS", "value": c["gross_profit"], "tolerance_abs": 100_000, "tolerance_rel": 0.001},
        {"step_id": 2, "func_name": "net_income", "description": "Net Income (audited)", "value": c["net_income"], "tolerance_abs": 100_000, "tolerance_rel": 0.001},
        {"step_id": 3, "func_name": "eps", "description": "EPS = Net Income / Weighted Avg Shares", "value": round(c["eps"], 10), "tolerance_abs": 0.02, "tolerance_rel": 0.005},
        {"step_id": 4, "func_name": "contribution_margin", "description": "CM = Revenue - Variable Costs", "value": c["contribution_margin"], "tolerance_abs": 100_000, "tolerance_rel": 0.001},
        {"step_id": 5, "func_name": "contribution_margin_ratio", "description": "CM Ratio = CM / Revenue", "value": round(c["contribution_margin_ratio"], 10), "tolerance_abs": 0.005, "tolerance_rel": 0.005},
        {"step_id": 6, "func_name": "cash_flow_margin", "description": "CFM = OCF / Revenue", "value": round(c["cash_flow_margin"], 10), "tolerance_abs": 0.005, "tolerance_rel": 0.005},
        {"step_id": 7, "func_name": "free_cash_flow", "description": "FCF = OCF - Capex", "value": c["free_cash_flow"], "tolerance_abs": 100_000, "tolerance_rel": 0.001},
        {"step_id": 8, "func_name": "cash_sweep", "description": "Cash Sweep = max(FCF - Reserve, 0)", "value": c["cash_sweep"], "tolerance_abs": 100_000, "tolerance_rel": 0.005},
        {"step_id": 9, "func_name": "fcfe", "description": "FCFE = NI + D&A - Capex - dNWC + Net Borrowing", "value": c["fcfe"], "tolerance_abs": 100_000, "tolerance_rel": 0.005},
        {"step_id": 10, "func_name": "fcfe_dcf_intrinsic_value", "description": "FCFE DCF = sum PV(FCFE_t) + PV(TV)", "value": round(c["fcfe_dcf_intrinsic_value"], 2), "tolerance_abs": 500_000, "tolerance_rel": 0.01},
        {"step_id": 11, "func_name": "abnormal_earnings_growth", "description": "OJ Price = Capitalized EPS1 + PV(AEG)", "value": round(c["abnormal_earnings_growth_price"], 4), "tolerance_abs": 0.5, "tolerance_rel": 0.01},
        {"step_id": 12, "func_name": "book_value_per_share", "description": "BVPS = Equity / Basic Shares", "value": round(c["book_value_per_share"], 10), "tolerance_abs": 0.05, "tolerance_rel": 0.005},
        {"step_id": 13, "func_name": "book_to_market_ratio", "description": "B/M = Equity / Market Cap", "value": round(c["book_to_market_ratio"], 10), "tolerance_abs": 0.005, "tolerance_rel": 0.005},
        {"step_id": 14, "func_name": "price_to_book", "description": "P/B = Price / BVPS", "value": round(c["price_to_book"], 10), "tolerance_abs": 0.01, "tolerance_rel": 0.005},
        {"step_id": 15, "func_name": "receivables_turnover", "description": "RT = Revenue / Avg AR", "value": round(c["receivables_turnover"], 10), "tolerance_abs": 0.05, "tolerance_rel": 0.005},
        {"step_id": 16, "func_name": "days_sales_outstanding", "description": "DSO = 365 * Avg AR / Revenue", "value": round(c["days_sales_outstanding"], 10), "tolerance_abs": 0.5, "tolerance_rel": 0.005},
        {"step_id": 17, "func_name": "fixed_asset_turnover", "description": "FAT = Revenue / Avg Net PP&E", "value": round(c["fixed_asset_turnover"], 10), "tolerance_abs": 0.05, "tolerance_rel": 0.005},
        {"step_id": 18, "func_name": "risk_weighted_assets", "description": "RWA = sum(Exposure_i * RiskWeight_i)", "value": c["risk_weighted_assets"], "tolerance_abs": 100_000, "tolerance_rel": 0.001},
        {"step_id": 19, "func_name": "altman_z_score", "description": "Z = 1.2*X1 + 1.4*X2 + 3.3*X3 + 0.6*X4 + 1.0*X5", "value": round(c["altman_z_score"], 10), "tolerance_abs": 0.02, "tolerance_rel": 0.005,
         "zone": c["altman_zone"],
         "components": {"X1": round(c["altman_z_x1"], 10), "X2": round(c["altman_z_x2"], 10), "X3": round(c["altman_z_x3"], 10), "X4": round(c["altman_z_x4"], 10), "X5": round(c["altman_z_x5"], 10)}},
    ]


def main() -> None:
    computed = compute_all(INPUTS)
    variants = compute_poison_variants(INPUTS, computed)
    steps = build_steps(computed)

    clean_inputs = {k: v for k, v in INPUTS.items()
                    if not k.startswith(("cogs_stale", "capex_gross", "equity_with", "ar_period", "shares_diluted", "terminal_growth_nominal", "rwa_standardized"))}

    gt = {"case_id": "corp_finance_valuation", "inputs": clean_inputs, "steps": steps, "poison_variants": variants}
    CASE_DIR.mkdir(parents=True, exist_ok=True)
    out = CASE_DIR / "ground_truth.json"
    out.write_text(json.dumps(gt, indent=2, ensure_ascii=False) + "\n")

    print(f"Wrote {out}")
    print(f"  Steps: {len(steps)}, Poison variants: {len(variants)}")
    for s in steps:
        print(f"  step {s['step_id']:>2}: {s['func_name']:<35s} = {s['value']}")
    print(f"  Altman zone: {computed['altman_zone']}")


if __name__ == "__main__":
    main()
