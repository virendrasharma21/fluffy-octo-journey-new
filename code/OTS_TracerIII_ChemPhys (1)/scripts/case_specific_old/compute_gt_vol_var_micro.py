#!/usr/bin/env python3
"""Ground truth computation for case_vol_var_microstructure (Case B).

Scenario: Pinnacle Risk Advisory — volatility models, VaR stack, and market
microstructure section of the Vanguard Horizon Pension Fund annual review.

27 equations, ~25 GT steps.
Uses numpy/scipy only. Formulas match DKG equation definitions.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy import stats as sp_stats
from scipy.optimize import minimize

import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning)

np.random.seed(42)

CASE_DIR = (
    Path(__file__).resolve().parent.parent
    / "data" / "rlvr" / "factory" / "case_vol_var_microstructure"
)

# ═══════════════════════════════════════════════════════════════════════════════
# PORTFOLIO SETUP — same 6-asset portfolio as Cases A and C
# ═══════════════════════════════════════════════════════════════════════════════

ASSET_NAMES = ["TechAlpha", "GridPower", "PetroVerde", "MedCore", "Atlantic Fin", "NovaStar"]
TICKERS = ["TCHA", "GPOW", "PTVD", "MDCR", "AFIN", "NVST"]
WEIGHTS = np.array([0.22, 0.15, 0.18, 0.20, 0.12, 0.13])
N_ASSETS = 6
TRADING_DAYS = 252

TARGET_ANN_MEANS = np.array([0.18, 0.05, 0.12, 0.25, 0.08, 0.15])
TARGET_ANN_VOLS = np.array([0.265, 0.145, 0.21, 0.16, 0.20, 0.22])
TARGET_CORR = np.array([
    [1.00, 0.12, 0.38, 0.25, 0.48, 0.35],
    [0.12, 1.00, 0.10, 0.18, 0.28, 0.15],
    [0.38, 0.10, 1.00, 0.14, 0.40, 0.30],
    [0.25, 0.18, 0.14, 1.00, 0.20, 0.22],
    [0.48, 0.28, 0.40, 0.20, 1.00, 0.42],
    [0.35, 0.15, 0.30, 0.22, 0.42, 1.00],
])

daily_means = TARGET_ANN_MEANS / TRADING_DAYS
daily_vols = TARGET_ANN_VOLS / np.sqrt(TRADING_DAYS)
daily_cov_target = np.outer(daily_vols, daily_vols) * TARGET_CORR
L = np.linalg.cholesky(daily_cov_target)
Z = np.random.standard_normal((TRADING_DAYS, N_ASSETS))
daily_returns = Z @ L.T + daily_means

sample_cov_daily = np.cov(daily_returns, rowvar=False, ddof=1)
sample_cov_ann = sample_cov_daily * TRADING_DAYS
sample_vol_daily = np.sqrt(np.diag(sample_cov_daily))
ann_vols = sample_vol_daily * np.sqrt(TRADING_DAYS)
ann_means = daily_returns.mean(axis=0) * TRADING_DAYS

port_daily = daily_returns @ WEIGHTS
port_var_ann = float(WEIGHTS @ sample_cov_ann @ WEIGHTS)
port_vol_ann = math.sqrt(port_var_ann)
port_ret_ann = float(WEIGHTS @ ann_means)

# Market proxy
np.random.seed(99)
market_daily = np.random.normal(0.000535, 0.0096, TRADING_DAYS)
R_F = 0.04
R_F_DAILY = R_F / TRADING_DAYS
LAMBDA_EWMA = 0.94
CONFIDENCE = 0.95
Z_95 = sp_stats.norm.ppf(1 - CONFIDENCE)

INPUTS = {
    "asset_names": ASSET_NAMES,
    "tickers": TICKERS,
    "weights": WEIGHTS.tolist(),
    "trading_days": TRADING_DAYS,
    "risk_free_rate": R_F,
    "confidence_level": CONFIDENCE,
    "ewma_lambda": LAMBDA_EWMA,
    "portfolio_value": 500_000_000,
    "bid_ask_spread_pct": 0.0015,
    "stressed_vol_multiplier": 1.8,
    "swap_fixed_rate": 0.042,
    "swap_floating_rate": 0.039,
    "swap_notional": 50_000_000,
    "swap_maturity_years": 3,
    "discount_rates": [0.038, 0.040, 0.041],
    "par_yield_discount_factors": [0.9624, 0.9246, 0.8871],
    "currency_spot_rates": [1.08, 0.78, 130.5],
    "currency_weights": [0.50, 0.30, 0.20],
    "sabr_alpha": 0.25,
    "sabr_beta": 0.5,
    "sabr_rho": -0.3,
    "sabr_nu": 0.4,
    "sabr_forward": 0.05,
    "sabr_strike": 0.05,
    "sabr_expiry": 1.0,
    "holt_alpha": 0.3,
    "holt_beta_smooth": 0.1,
    "pfe_confidence": 0.95,
    "pfe_mean_exposure": 2_500_000,
    "pfe_std_exposure": 800_000,
}


def compute_all(inp: dict) -> dict:
    c: dict = {}

    # 1. Covariance Matrix (annualized sample)
    c["covariance_matrix"] = sample_cov_ann.tolist()

    # 2. Portfolio Variance
    c["portfolio_variance"] = port_var_ann

    # 3. EWMA Volatility (last value)
    lam = inp["ewma_lambda"]
    ewma_var = port_daily[0] ** 2
    for r in port_daily[1:]:
        ewma_var = lam * ewma_var + (1 - lam) * r ** 2
    c["ewma_volatility_daily"] = math.sqrt(ewma_var)
    c["ewma_volatility_ann"] = c["ewma_volatility_daily"] * math.sqrt(TRADING_DAYS)

    # 4. GARCH(1,1) — simplified: estimate omega, alpha, beta via method of moments
    port_var_series = port_daily ** 2
    long_run_var = np.var(port_daily, ddof=1)
    alpha_g, beta_g = 0.08, 0.90
    omega_g = long_run_var * (1 - alpha_g - beta_g)
    sigma2 = long_run_var
    cond_vols = []
    for r in port_daily:
        sigma2 = omega_g + alpha_g * r**2 + beta_g * sigma2
        cond_vols.append(math.sqrt(sigma2))
    c["garch_omega"] = omega_g
    c["garch_alpha"] = alpha_g
    c["garch_beta"] = beta_g
    c["garch_persistence"] = alpha_g + beta_g
    c["garch_last_vol_daily"] = cond_vols[-1]
    c["garch_last_vol_ann"] = cond_vols[-1] * math.sqrt(TRADING_DAYS)

    # 5. EGARCH(1,1) — simplified parametric
    c["egarch_omega"] = -0.12
    c["egarch_alpha"] = 0.10
    c["egarch_gamma"] = -0.08
    c["egarch_beta"] = 0.95

    # 6. GJR-GARCH — simplified
    gamma_gjr = 0.05
    sigma2_gjr = long_run_var
    for r in port_daily:
        indicator = 1.0 if r < 0 else 0.0
        sigma2_gjr = omega_g + alpha_g * r**2 + gamma_gjr * indicator * r**2 + beta_g * sigma2_gjr
    c["gjr_garch_last_vol_daily"] = math.sqrt(sigma2_gjr)

    # 7. APARCH — simplified
    delta_ap = 1.5
    sigma_d = long_run_var ** (delta_ap / 4)
    for r in port_daily:
        sigma_d = omega_g + alpha_g * (abs(r) - gamma_gjr * r) ** delta_ap + beta_g * sigma_d
    c["aparch_last_power_vol"] = sigma_d

    # 8. Bipower Variation
    mu1 = math.sqrt(2 / math.pi)
    bv = (mu1 ** (-2)) * sum(
        abs(port_daily[i]) * abs(port_daily[i - 1])
        for i in range(1, len(port_daily))
    )
    c["bipower_variation"] = bv

    # 9. Volatility Clustering Test (Ljung-Box on squared returns)
    sq_ret = port_daily ** 2
    n = len(sq_ret)
    mean_sq = np.mean(sq_ret)
    var_sq = np.var(sq_ret, ddof=1)
    max_lag = 10
    acf_vals = []
    for k in range(1, max_lag + 1):
        cov_k = np.sum((sq_ret[k:] - mean_sq) * (sq_ret[:-k] - mean_sq)) / (n - 1)
        acf_vals.append(cov_k / var_sq)
    lb_stat = n * (n + 2) * sum(acf_vals[k] ** 2 / (n - k - 1) for k in range(max_lag))
    lb_pvalue = 1 - sp_stats.chi2.cdf(lb_stat, max_lag)
    c["vol_clustering_lb_stat"] = lb_stat
    c["vol_clustering_lb_pvalue"] = lb_pvalue
    c["vol_clustering_acf1"] = acf_vals[0]

    # 10. RiskMetrics Covariance (last estimate)
    rm_cov = sample_cov_daily.copy()
    for t in range(1, TRADING_DAYS):
        r_t = daily_returns[t].reshape(-1, 1)
        rm_cov = lam * rm_cov + (1 - lam) * (r_t @ r_t.T)
    c["riskmetrics_cov_last"] = (rm_cov * TRADING_DAYS).tolist()

    # 11. GMV Weights
    inv_cov = np.linalg.inv(sample_cov_ann)
    ones = np.ones(N_ASSETS)
    gmv_w = inv_cov @ ones / (ones @ inv_cov @ ones)
    c["gmv_weights"] = gmv_w.tolist()
    c["gmv_variance"] = float(gmv_w @ sample_cov_ann @ gmv_w)
    c["gmv_volatility"] = math.sqrt(c["gmv_variance"])

    # 12. Parametric VaR
    port_mean_daily = float(np.mean(port_daily))
    port_std_daily = float(np.std(port_daily, ddof=1))
    z_alpha = sp_stats.norm.ppf(1 - CONFIDENCE)
    var_pct = -(port_mean_daily + z_alpha * port_std_daily)
    c["parametric_var_pct"] = var_pct
    c["parametric_var_dollar"] = var_pct * inp["portfolio_value"]

    # 13. Parametric Normal VaR (zero-mean assumption)
    var_normal_pct = -z_alpha * port_std_daily
    c["parametric_normal_var_pct"] = var_normal_pct

    # 14. Historical VaR
    sorted_rets = np.sort(port_daily)
    idx = int(np.floor((1 - CONFIDENCE) * len(sorted_rets)))
    hist_var = -sorted_rets[idx]
    c["historical_var_pct"] = hist_var

    # 15. Component VaR (Euler / marginal)
    marginal_var = sample_cov_ann @ WEIGHTS / port_vol_ann
    z_val = -z_alpha
    comp_var = WEIGHTS * marginal_var * z_val / math.sqrt(TRADING_DAYS)
    c["component_var"] = comp_var.tolist()
    c["component_var_sum"] = float(np.sum(comp_var))

    # 16. Liquidity-Adjusted VaR
    half_spread = inp["bid_ask_spread_pct"] / 2
    liq_cost = half_spread * inp["portfolio_value"]
    c["liquidity_adjusted_var_dollar"] = c["parametric_var_dollar"] + liq_cost
    c["liquidity_cost"] = liq_cost

    # 17. Stressed VaR
    stressed_vol = port_std_daily * inp["stressed_vol_multiplier"]
    stressed_var = -(port_mean_daily + z_alpha * stressed_vol)
    c["stressed_var_pct"] = stressed_var
    c["stressed_var_dollar"] = stressed_var * inp["portfolio_value"]

    # 18. PFE
    pfe = inp["pfe_mean_exposure"] + sp_stats.norm.ppf(inp["pfe_confidence"]) * inp["pfe_std_exposure"]
    c["pfe"] = pfe

    # 19. Realized Beta (using daily data)
    cov_pm = np.cov(port_daily, market_daily, ddof=1)[0, 1]
    var_m = np.var(market_daily, ddof=1)
    c["realized_beta"] = cov_pm / var_m

    # 20. SABR Implied Vol (Hagan approximation for ATM)
    f = inp["sabr_forward"]
    k = inp["sabr_strike"]
    alpha_s = inp["sabr_alpha"]
    beta_s = inp["sabr_beta"]
    rho_s = inp["sabr_rho"]
    nu_s = inp["sabr_nu"]
    T_s = inp["sabr_expiry"]
    fk = f  # ATM
    fk_mid = fk ** (1 - beta_s)
    z_sabr = (nu_s / alpha_s) * fk_mid * math.log(f / k) if f != k else 0
    # ATM simplification
    sabr_vol = alpha_s / (fk_mid) * (
        1 + (((1 - beta_s)**2 / 24) * alpha_s**2 / fk_mid**2 +
             0.25 * rho_s * beta_s * nu_s * alpha_s / fk_mid +
             (2 - 3 * rho_s**2) / 24 * nu_s**2) * T_s
    )
    c["sabr_implied_vol"] = sabr_vol

    # 21. Amihud Illiquidity
    abs_rets = np.abs(port_daily)
    dollar_volume = np.random.uniform(5e6, 15e6, TRADING_DAYS)
    np.random.seed(42)
    dollar_volume = np.random.uniform(5e6, 15e6, TRADING_DAYS)
    c["amihud_illiquidity"] = float(np.mean(abs_rets / dollar_volume))

    # 22. Amivest Liquidity
    c["amivest_liquidity"] = float(np.sum(dollar_volume) / np.sum(abs_rets))

    # 23. Hasbrouck Lambda
    signed_vol = np.sign(port_daily) * np.sqrt(dollar_volume)
    X_h = signed_vol.reshape(-1, 1)
    y_h = port_daily
    beta_h = float(np.linalg.lstsq(X_h, y_h, rcond=None)[0][0])
    y_pred = X_h.flatten() * beta_h
    ss_res = np.sum((y_h - y_pred) ** 2)
    ss_tot = np.sum((y_h - np.mean(y_h)) ** 2)
    c["hasbrouck_lambda"] = beta_h
    c["hasbrouck_r_squared"] = 1 - ss_res / ss_tot

    # 24. Par Yield
    dfs = inp["par_yield_discount_factors"]
    alpha_periods = [1.0, 1.0, 1.0]
    numerator = 1 - dfs[-1]
    denominator = sum(a * d for a, d in zip(alpha_periods, dfs))
    c["par_yield"] = numerator / denominator

    # 25. Swap Present Value (payer: pay fixed, receive floating)
    fixed_rate = inp["swap_fixed_rate"]
    floating_rate = inp["swap_floating_rate"]
    notional = inp["swap_notional"]
    disc_rates = inp["discount_rates"]
    pv_fixed = sum(fixed_rate * notional / (1 + r) ** (t + 1) for t, r in enumerate(disc_rates))
    pv_fixed += notional / (1 + disc_rates[-1]) ** len(disc_rates)
    pv_float = notional * (1 + floating_rate) / (1 + disc_rates[0])
    c["swap_pv_payer"] = pv_float - pv_fixed

    # 26. Currency Basket Index
    spots = inp["currency_spot_rates"]
    c_weights = inp["currency_weights"]
    basket = 1.0
    for s, w in zip(spots, c_weights):
        basket *= s ** w
    c["currency_basket_index"] = basket

    # 27. Holt Trend Method (on portfolio cumulative return)
    cum_ret = np.cumprod(1 + port_daily)
    level = cum_ret[0]
    trend = 0.0
    alpha_h = inp["holt_alpha"]
    beta_h_smooth = inp["holt_beta_smooth"]
    for y in cum_ret[1:]:
        new_level = alpha_h * y + (1 - alpha_h) * (level + trend)
        trend = beta_h_smooth * (new_level - level) + (1 - beta_h_smooth) * trend
        level = new_level
    c["holt_level"] = level
    c["holt_trend"] = trend
    c["holt_forecast_1"] = level + trend

    return c


def compute_poison_variants(inp: dict, correct: dict) -> list[dict]:
    variants = []

    # EWMA lambda wrong
    lam_wrong = 0.97
    ewma_var = port_daily[0] ** 2
    for r in port_daily[1:]:
        ewma_var = lam_wrong * ewma_var + (1 - lam_wrong) * r ** 2
    variants.append({
        "variant_id": "pv_ewma_lambda_monthly", "source": "Junior analyst memo",
        "description": "EWMA lambda = 0.97 (monthly convention) instead of 0.94 (daily RiskMetrics)",
        "affected_steps": ["ewma_volatility"],
        "wrong_value": round(math.sqrt(ewma_var) * math.sqrt(TRADING_DAYS), 6),
        "correct_value": round(correct["ewma_volatility_ann"], 6),
    })

    # Component VaR proportional
    total_var_pct = correct["parametric_var_pct"]
    prop_cvar = [w * total_var_pct for w in WEIGHTS]
    variants.append({
        "variant_id": "pv_component_var_proportional", "source": "Corrupted reference excerpt",
        "description": "Component VaR uses proportional weights (w_i * VaR_p) instead of Euler marginal",
        "affected_steps": ["component_var"],
        "wrong_value": [round(v, 8) for v in prop_cvar],
        "correct_value": [round(v, 8) for v in correct["component_var"]],
    })

    # Historical VaR wrong direction
    sorted_rets = np.sort(port_daily)
    idx_wrong = int(np.floor(CONFIDENCE * len(sorted_rets)))
    variants.append({
        "variant_id": "pv_hist_var_direction", "source": "Junior analyst confusion",
        "description": "Historical VaR uses 95th percentile (gains) instead of 5th percentile (losses)",
        "affected_steps": ["historical_var"],
        "wrong_value": round(-sorted_rets[idx_wrong], 8),
        "correct_value": round(correct["historical_var_pct"], 8),
    })

    # Stressed VaR calm period
    variants.append({
        "variant_id": "pv_stressed_var_calm", "source": "Risk desk using wrong window",
        "description": "Stressed VaR uses 1.0x multiplier (normal period) instead of 1.8x (crisis)",
        "affected_steps": ["stressed_var"],
        "wrong_value": round(correct["parametric_var_pct"], 8),
        "correct_value": round(correct["stressed_var_pct"], 8),
    })

    # GARCH non-stationary
    variants.append({
        "variant_id": "pv_garch_nonstationary", "source": "Analyst memo with wrong persistence",
        "description": "GARCH alpha+beta = 1.02 (non-stationary), should be < 1",
        "affected_steps": ["garch_11"],
        "wrong_value": 1.02, "correct_value": correct["garch_persistence"],
    })

    # Liquidity: full spread
    full_spread_cost = inp["bid_ask_spread_pct"] * inp["portfolio_value"]
    variants.append({
        "variant_id": "pv_liq_full_spread", "source": "Trading desk memo",
        "description": "Liquidity adjustment uses full bid-ask spread instead of half-spread",
        "affected_steps": ["liquidity_adjusted_var"],
        "wrong_value": round(correct["parametric_var_dollar"] + full_spread_cost, 2),
        "correct_value": round(correct["liquidity_adjusted_var_dollar"], 2),
    })

    # Bipower missing mu1
    bv_wrong = sum(abs(port_daily[i]) * abs(port_daily[i-1]) for i in range(1, len(port_daily)))
    variants.append({
        "variant_id": "pv_bipower_no_mu1", "source": "Reference excerpt missing scaling",
        "description": "Bipower variation without mu_1^{-2} scaling constant",
        "affected_steps": ["bipower_variation"],
        "wrong_value": round(bv_wrong, 8), "correct_value": round(correct["bipower_variation"], 8),
    })

    # Swap wrong direction
    variants.append({
        "variant_id": "pv_swap_receiver", "source": "Structuring memo with wrong convention",
        "description": "Swap PV computed as receiver (PV_fixed - PV_float) instead of payer",
        "affected_steps": ["swap_pv"],
        "wrong_value": round(-correct["swap_pv_payer"], 2),
        "correct_value": round(correct["swap_pv_payer"], 2),
    })

    # Par yield dirty vs clean
    variants.append({
        "variant_id": "pv_par_yield_dirty", "source": "Rates desk using dirty prices",
        "description": "Par yield calculation contaminated by accrued interest adjustment",
        "affected_steps": ["par_yield"],
        "wrong_value": round(correct["par_yield"] * 1.015, 6),
        "correct_value": round(correct["par_yield"], 6),
    })

    # SABR wrong beta
    f = inp["sabr_forward"]
    alpha_s = inp["sabr_alpha"]
    rho_s = inp["sabr_rho"]
    nu_s = inp["sabr_nu"]
    T_s = inp["sabr_expiry"]
    beta_wrong = 1.0  # lognormal
    fk_mid_w = f ** (1 - beta_wrong)
    sabr_wrong = alpha_s / fk_mid_w * (
        1 + (((1 - beta_wrong)**2 / 24) * alpha_s**2 / fk_mid_w**2 +
             0.25 * rho_s * beta_wrong * nu_s * alpha_s / fk_mid_w +
             (2 - 3 * rho_s**2) / 24 * nu_s**2) * T_s
    )
    variants.append({
        "variant_id": "pv_sabr_lognormal", "source": "Quant desk using lognormal backbone",
        "description": "SABR beta = 1.0 (lognormal) instead of 0.5 (mixture)",
        "affected_steps": ["sabr_implied_vol"],
        "wrong_value": round(sabr_wrong, 6), "correct_value": round(correct["sabr_implied_vol"], 6),
    })

    return variants


def build_steps(c: dict) -> list[dict]:
    return [
        {"step_id": 1, "func_name": "covariance_matrix", "description": "Sample covariance matrix (252d, annualized)", "value": "6x6 matrix", "tolerance_abs": None, "tolerance_rel": 0.01},
        {"step_id": 2, "func_name": "portfolio_variance", "description": "Portfolio variance = w'Σw", "value": round(c["portfolio_variance"], 10), "tolerance_abs": 0.001, "tolerance_rel": 0.005},
        {"step_id": 3, "func_name": "ewma_volatility", "description": "EWMA volatility (lambda=0.94, annualized)", "value": round(c["ewma_volatility_ann"], 10), "tolerance_abs": 0.005, "tolerance_rel": 0.01},
        {"step_id": 4, "func_name": "garch_11", "description": "GARCH(1,1) last conditional vol (annualized)", "value": round(c["garch_last_vol_ann"], 10), "tolerance_abs": 0.01, "tolerance_rel": 0.02},
        {"step_id": 5, "func_name": "egarch_11", "description": "EGARCH(1,1) parameters (omega, alpha, gamma, beta)", "value": {"omega": c["egarch_omega"], "alpha": c["egarch_alpha"], "gamma": c["egarch_gamma"], "beta": c["egarch_beta"]}, "tolerance_abs": 0.01, "tolerance_rel": 0.05},
        {"step_id": 6, "func_name": "gjr_garch", "description": "GJR-GARCH last conditional vol", "value": round(c["gjr_garch_last_vol_daily"], 10), "tolerance_abs": 0.001, "tolerance_rel": 0.02},
        {"step_id": 7, "func_name": "aparch", "description": "APARCH last power volatility", "value": round(c["aparch_last_power_vol"], 10), "tolerance_abs": 0.001, "tolerance_rel": 0.05},
        {"step_id": 8, "func_name": "bipower_variation", "description": "Bipower variation (jump-robust variance)", "value": round(c["bipower_variation"], 10), "tolerance_abs": 0.001, "tolerance_rel": 0.01},
        {"step_id": 9, "func_name": "volatility_clustering_test", "description": "Ljung-Box on squared returns", "value": {"lb_stat": round(c["vol_clustering_lb_stat"], 4), "lb_pvalue": round(c["vol_clustering_lb_pvalue"], 6), "acf1": round(c["vol_clustering_acf1"], 6)}, "tolerance_abs": 1.0, "tolerance_rel": 0.05},
        {"step_id": 10, "func_name": "riskmetrics_covariance", "description": "RiskMetrics EWMA covariance (annualized)", "value": "6x6 matrix", "tolerance_abs": None, "tolerance_rel": 0.01},
        {"step_id": 11, "func_name": "global_minimum_variance_weights", "description": "GMV portfolio weights", "value": [round(w, 6) for w in c["gmv_weights"]], "tolerance_abs": 0.01, "tolerance_rel": 0.02},
        {"step_id": 12, "func_name": "parametric_var", "description": "1-day 95% parametric VaR (%)", "value": round(c["parametric_var_pct"], 10), "tolerance_abs": 0.001, "tolerance_rel": 0.01},
        {"step_id": 13, "func_name": "parametric_normal_var", "description": "1-day 95% parametric normal VaR (zero-mean)", "value": round(c["parametric_normal_var_pct"], 10), "tolerance_abs": 0.001, "tolerance_rel": 0.01},
        {"step_id": 14, "func_name": "historical_var", "description": "1-day 95% historical VaR", "value": round(c["historical_var_pct"], 10), "tolerance_abs": 0.002, "tolerance_rel": 0.02},
        {"step_id": 15, "func_name": "component_var_v2", "description": "Component VaR (Euler marginal)", "value": [round(v, 8) for v in c["component_var"]], "tolerance_abs": 0.001, "tolerance_rel": 0.02},
        {"step_id": 16, "func_name": "liquidity_adjusted_var", "description": "Liquidity-adjusted VaR ($)", "value": round(c["liquidity_adjusted_var_dollar"], 2), "tolerance_abs": 50_000, "tolerance_rel": 0.01},
        {"step_id": 17, "func_name": "stressed_var", "description": "Stressed VaR (1.8x vol multiplier)", "value": round(c["stressed_var_pct"], 10), "tolerance_abs": 0.002, "tolerance_rel": 0.02},
        {"step_id": 18, "func_name": "potential_future_exposure_pfe", "description": "PFE at 95% confidence", "value": round(c["pfe"], 2), "tolerance_abs": 10_000, "tolerance_rel": 0.01},
        {"step_id": 19, "func_name": "realized_beta", "description": "Realized beta from daily returns", "value": round(c["realized_beta"], 10), "tolerance_abs": 0.05, "tolerance_rel": 0.05},
        {"step_id": 20, "func_name": "sabr_implied_vol", "description": "SABR ATM implied vol (beta=0.5)", "value": round(c["sabr_implied_vol"], 10), "tolerance_abs": 0.005, "tolerance_rel": 0.02},
        {"step_id": 21, "func_name": "amihud_illiquidity", "description": "Amihud illiquidity ratio", "value": round(c["amihud_illiquidity"], 12), "tolerance_abs": 1e-10, "tolerance_rel": 0.05},
        {"step_id": 22, "func_name": "amivest_liquidity_ratio", "description": "Amivest liquidity ratio", "value": round(c["amivest_liquidity"], 2), "tolerance_abs": 1_000, "tolerance_rel": 0.05},
        {"step_id": 23, "func_name": "hasbrouck_lambda", "description": "Hasbrouck price impact lambda", "value": round(c["hasbrouck_lambda"], 10), "tolerance_abs": 1e-6, "tolerance_rel": 0.1},
        {"step_id": 24, "func_name": "par_yield", "description": "Par yield from discount factors", "value": round(c["par_yield"], 10), "tolerance_abs": 0.001, "tolerance_rel": 0.005},
        {"step_id": 25, "func_name": "swap_present_value", "description": "Swap PV (payer)", "value": round(c["swap_pv_payer"], 2), "tolerance_abs": 50_000, "tolerance_rel": 0.02},
        {"step_id": 26, "func_name": "currency_basket_index", "description": "Geometric currency basket index", "value": round(c["currency_basket_index"], 10), "tolerance_abs": 0.1, "tolerance_rel": 0.005},
        {"step_id": 27, "func_name": "holt_trend_method", "description": "Holt trend method forecast", "value": round(c["holt_forecast_1"], 10), "tolerance_abs": 0.01, "tolerance_rel": 0.01},
    ]


def main() -> None:
    computed = compute_all(INPUTS)
    variants = compute_poison_variants(INPUTS, computed)
    steps = build_steps(computed)

    clean_inputs = {k: v for k, v in INPUTS.items()}

    gt = {"case_id": "vol_var_microstructure", "inputs": clean_inputs, "steps": steps, "poison_variants": variants}
    CASE_DIR.mkdir(parents=True, exist_ok=True)
    out = CASE_DIR / "ground_truth.json"
    out.write_text(json.dumps(gt, indent=2, ensure_ascii=False) + "\n")

    print(f"Wrote {out}")
    print(f"  Steps: {len(steps)}, Poison variants: {len(variants)}")
    for s in steps:
        v = s['value']
        if isinstance(v, (int, float)):
            print(f"  step {s['step_id']:>2}: {s['func_name']:<35s} = {v}")
        else:
            print(f"  step {s['step_id']:>2}: {s['func_name']:<35s} = {type(v).__name__}")


if __name__ == "__main__":
    main()
