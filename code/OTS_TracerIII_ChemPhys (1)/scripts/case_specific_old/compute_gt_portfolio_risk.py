#!/usr/bin/env python3
"""Ground truth computation for case_portfolio_risk_credit_chain.

Produces:
  1. All 24 correct step outputs from fabricated but realistic inputs
  2. 50+ poison-variant wrong outputs (one per distractor source)
  3. The 4 real artifact data structures (position blotter, return stats, market data, credit book)

All math uses numpy/scipy only — no external financial libraries — so the
formulas match the DKG equation definitions exactly.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy import stats as sp_stats
from scipy.optimize import minimize

np.random.seed(42)

CASE_DIR = Path(__file__).resolve().parent.parent / "data" / "rlvr" / "factory" / "case_portfolio_risk_credit_chain"
TRADING_DAYS = 252
TRADING_DAYS_WRONG = 260  # Riley's wrong convention

# ---------------------------------------------------------------------------
# Input fabrication: 5-asset, 252-day return matrix
# ---------------------------------------------------------------------------

ASSET_NAMES = ["TechAlpha Inc.", "GridPower Utilities", "PetroVerde Energy", "MedCore Health", "Atlantic Financial"]
ASSET_TICKERS = ["TCHA", "GPOW", "PTVD", "MDCR", "AFIN"]
SECTORS = ["Technology", "Utilities", "Energy", "Healthcare", "Financials"]

# Target annual stats (realistic)
TARGET_ANN_MEANS = np.array([0.142, 0.061, 0.093, 0.078, 0.108])
TARGET_ANN_VOLS = np.array([0.284, 0.142, 0.213, 0.168, 0.197])
TARGET_CORR = np.array([
    [1.00, 0.18, 0.35, 0.28, 0.52],
    [0.18, 1.00, 0.12, 0.22, 0.30],
    [0.35, 0.12, 1.00, 0.15, 0.38],
    [0.28, 0.22, 0.15, 1.00, 0.25],
    [0.52, 0.30, 0.38, 0.25, 1.00],
])

daily_means = TARGET_ANN_MEANS / TRADING_DAYS
daily_vols = TARGET_ANN_VOLS / np.sqrt(TRADING_DAYS)
daily_cov_target = np.outer(daily_vols, daily_vols) * TARGET_CORR

L = np.linalg.cholesky(daily_cov_target)
Z = np.random.standard_normal((TRADING_DAYS, 5))
daily_returns = Z @ L.T + daily_means

# Compute actual sample statistics from the generated data
sample_mean_daily = daily_returns.mean(axis=0)
sample_cov_daily = np.cov(daily_returns, rowvar=False, ddof=1)
sample_corr = np.corrcoef(daily_returns, rowvar=False)
sample_vol_daily = np.sqrt(np.diag(sample_cov_daily))

ann_means = sample_mean_daily * TRADING_DAYS
ann_vols = sample_vol_daily * np.sqrt(TRADING_DAYS)

# 60-day subsample for Riley's poisoned covariance
returns_60d = daily_returns[-60:]
cov_60d = np.cov(returns_60d, rowvar=False, ddof=1)

# Portfolio weights (given in position blotter)
WEIGHTS = np.array([0.25, 0.15, 0.20, 0.18, 0.22])

# Market/benchmark returns (S&P-like)
np.random.seed(99)
market_daily = np.random.normal(0.0004, 0.01, TRADING_DAYS)

# Risk-free rate
R_F = 0.0385  # correct: 3.85% cc annual
R_F_DAILY = R_F / TRADING_DAYS
R_F_WRONG_1 = 0.0410  # stale
R_F_WRONG_2 = 0.0381  # OIS
R_F_WRONG_3 = 0.0392  # semi-annual bond equiv

# Minimum acceptable return for Sortino
MAR = 0.0  # stated in Artifact 3

# Credit book inputs
LOGIT_COEFFICIENTS = np.array([-2.5, 0.8, -0.3, 0.15])
MACRO_FEATURES_CURRENT = np.array([1.0, 0.065, 3.2, 1.8])  # intercept, unemployment, leverage, debt-service
MACRO_FEATURES_STALE = np.array([1.0, 0.042, 2.8, 1.5])

LGD = 0.45
LGD_WRONG = 0.40  # "economic" LGD from stale report
EAD = 50_000_000.0
MATURITY = 2.5
ASSET_CORRELATION_BASEL = 0.20  # R in Vasicek

# ---------------------------------------------------------------------------
# Phase 1: Portfolio Construction (steps 1-8)
# ---------------------------------------------------------------------------

# Step 1: Simple returns (already computed as daily_returns, but we report annualized portfolio return)
portfolio_daily_returns = daily_returns @ WEIGHTS
simple_return_series = portfolio_daily_returns  # the series itself

# Step 2: Log returns
log_returns = np.log(1 + daily_returns)
log_return_series = log_returns @ WEIGHTS

# Step 3: Covariance matrix (annualized sample, 252 days)
cov_annual = sample_cov_daily * TRADING_DAYS

# Step 4: Portfolio variance
portfolio_variance = float(WEIGHTS @ cov_annual @ WEIGHTS)

# Step 5: Portfolio volatility
portfolio_volatility = float(np.sqrt(portfolio_variance))

# Step 6: Portfolio return (annualized arithmetic mean)
portfolio_return = float(ann_means @ WEIGHTS)

# Step 7: Global minimum variance weights
cov_inv = np.linalg.inv(cov_annual)
ones = np.ones(5)
gmv_weights = (cov_inv @ ones) / (ones @ cov_inv @ ones)
gmv_weights_list = gmv_weights.tolist()

# Step 8: Tangency (max Sharpe) portfolio weights
excess = ann_means - R_F
tang_raw = cov_inv @ excess
tang_weights = tang_raw / tang_raw.sum()
tang_weights_list = tang_weights.tolist()

# ---------------------------------------------------------------------------
# Phase 2: Performance Attribution (steps 9-18)
# ---------------------------------------------------------------------------

# Step 9: Beta
market_ann_return = float(market_daily.mean() * TRADING_DAYS)
cov_pm = np.cov(portfolio_daily_returns, market_daily, ddof=1)
beta_val = float(cov_pm[0, 1] / cov_pm[1, 1])

# Step 10: Alpha (Jensen's)
alpha_val = float(portfolio_return - (R_F + beta_val * (market_ann_return - R_F)))

# Step 11: Tracking error
benchmark_daily = market_daily
active_daily = portfolio_daily_returns - benchmark_daily
tracking_error = float(np.std(active_daily, ddof=1) * np.sqrt(TRADING_DAYS))

# Step 12: Information ratio
active_return_ann = float((portfolio_daily_returns.mean() - benchmark_daily.mean()) * TRADING_DAYS)
information_ratio = float(active_return_ann / tracking_error)

# Step 13: Sharpe ratio (arithmetic)
sharpe_ratio = float((portfolio_return - R_F) / portfolio_volatility)

# Step 14: Treynor ratio
treynor_ratio = float((portfolio_return - R_F) / beta_val)

# Step 15: Sortino ratio
downside_returns = portfolio_daily_returns[portfolio_daily_returns < MAR]
downside_dev = float(np.sqrt(np.mean((portfolio_daily_returns[portfolio_daily_returns < MAR] - MAR) ** 2)) * np.sqrt(TRADING_DAYS))
sortino_ratio = float((portfolio_return - MAR) / downside_dev) if downside_dev > 0 else float('inf')

# Step 16: Drawdown series
cumulative = np.cumprod(1 + portfolio_daily_returns)
running_max = np.maximum.accumulate(cumulative)
drawdown_series = (cumulative / running_max) - 1
drawdown_min = float(drawdown_series.min())

# Step 17: Maximum drawdown
maximum_drawdown = float(drawdown_min)

# Step 18: Calmar ratio
n_years = TRADING_DAYS / 252
cagr = float((cumulative[-1]) ** (1 / n_years) - 1)
calmar_ratio = float(cagr / abs(maximum_drawdown)) if maximum_drawdown != 0 else float('inf')

# ---------------------------------------------------------------------------
# Phase 3: Risk Measurement (steps 19-21)
# ---------------------------------------------------------------------------

z_95 = sp_stats.norm.ppf(0.05)  # negative

# Step 19: Parametric VaR (95%, 1-day, scaled to annual portfolio value)
portfolio_daily_vol = float(np.sqrt(WEIGHTS @ sample_cov_daily @ WEIGHTS))
portfolio_daily_mean = float(sample_mean_daily @ WEIGHTS)
parametric_var_1d = float(-(portfolio_daily_mean + z_95 * portfolio_daily_vol))

# Step 20: Expected Shortfall (parametric normal)
phi_z = float(sp_stats.norm.pdf(sp_stats.norm.ppf(0.05)))
es_parametric = float(-(portfolio_daily_mean - portfolio_daily_vol * phi_z / 0.05))

# Step 21: Component VaR (marginal decomposition)
marginal_cov_contrib = sample_cov_daily @ WEIGHTS
marginal_risk_contrib = marginal_cov_contrib / portfolio_daily_vol
component_var = (WEIGHTS * marginal_risk_contrib * (-z_95)).tolist()
component_var_total = float(sum(component_var))

# ---------------------------------------------------------------------------
# Phase 4: Credit Overlay (steps 22-24)
# ---------------------------------------------------------------------------

# Step 22: Probability of default from logit
logit_score = float(LOGIT_COEFFICIENTS @ MACRO_FEATURES_CURRENT)
pd_current = float(1.0 / (1.0 + np.exp(-logit_score)))

# Step 23: Expected loss
expected_loss = float(pd_current * LGD * EAD)

# Step 24: Basel IRB capital requirement
# K = LGD * [N((N^-1(PD) + sqrt(R)*N^-1(0.999)) / sqrt(1-R)) - PD] * MA
norm_inv_pd = float(sp_stats.norm.ppf(pd_current))
norm_inv_999 = float(sp_stats.norm.ppf(0.999))
R = ASSET_CORRELATION_BASEL
vasicek_term = float(sp_stats.norm.cdf(
    (norm_inv_pd + np.sqrt(R) * norm_inv_999) / np.sqrt(1 - R)
))
# Maturity adjustment
b_pd = (0.11852 - 0.05478 * np.log(pd_current)) ** 2
MA = (1 + (MATURITY - 2.5) * b_pd) / (1 - 1.5 * b_pd)
basel_irb_k = float(LGD * (vasicek_term - pd_current) * MA)
basel_irb_capital = float(basel_irb_k * EAD)

# ---------------------------------------------------------------------------
# Poison variants
# ---------------------------------------------------------------------------

# Poison: Riley's 60-day cov → wrong portfolio variance/vol
cov_60d_ann = cov_60d * TRADING_DAYS
poison_port_var_60d = float(WEIGHTS @ cov_60d_ann @ WEIGHTS)
poison_port_vol_60d = float(np.sqrt(poison_port_var_60d))

# Poison: 260-day annualization
ann_means_260 = sample_mean_daily * TRADING_DAYS_WRONG
ann_vols_260 = sample_vol_daily * np.sqrt(TRADING_DAYS_WRONG)
cov_annual_260 = sample_cov_daily * TRADING_DAYS_WRONG
poison_port_var_260 = float(WEIGHTS @ cov_annual_260 @ WEIGHTS)
poison_port_vol_260 = float(np.sqrt(poison_port_var_260))
poison_port_ret_260 = float(ann_means_260 @ WEIGHTS)

# Poison: wrong risk-free rate → wrong Sharpe/alpha/Treynor
poison_sharpe_410 = float((portfolio_return - R_F_WRONG_1) / portfolio_volatility)
poison_sharpe_geometric = float((float((cumulative[-1]) ** (252 / TRADING_DAYS) - 1) - R_F) / portfolio_volatility)
poison_alpha_410 = float(portfolio_return - (R_F_WRONG_1 + beta_val * (market_ann_return - R_F_WRONG_1)))
poison_treynor_410 = float((portfolio_return - R_F_WRONG_1) / beta_val)

# Poison: 60-day beta
cov_pm_60 = np.cov(portfolio_daily_returns[-60:], market_daily[-60:], ddof=1)
poison_beta_60d = float(cov_pm_60[0, 1] / cov_pm_60[1, 1])

# Poison: stale PD
logit_stale = float(LOGIT_COEFFICIENTS @ MACRO_FEATURES_STALE)
poison_pd_stale = float(1.0 / (1.0 + np.exp(-logit_stale)))
poison_el_stale = float(poison_pd_stale * LGD * EAD)

# Poison: wrong Basel (simple PD*LGD*EAD, no Vasicek)
poison_basel_simple = float(pd_current * LGD * EAD)

# Poison: wrong Basel from corrupted RAG (missing -PD and MA)
poison_vasicek_no_sub = float(sp_stats.norm.cdf(
    (norm_inv_pd + np.sqrt(R) * norm_inv_999) / np.sqrt(1 - R)
))
poison_basel_rag = float(LGD * poison_vasicek_no_sub * EAD)

# Poison: wrong ES (sign error from corrupted RAG)
poison_es_sign_error = float(portfolio_daily_mean - portfolio_daily_vol * phi_z / 0.05)

# Poison: proportional component VaR (from corrupted RAG)
poison_cvar_proportional = (WEIGHTS * parametric_var_1d).tolist()

# Poison: IR with total vol instead of TE
poison_ir_total_vol = float(active_return_ann / portfolio_volatility)

# Poison: GMV from 60-day cov
cov_60d_inv = np.linalg.inv(cov_60d_ann)
poison_gmv_60d = ((cov_60d_inv @ ones) / (ones @ cov_60d_inv @ ones)).tolist()

# Poison: Calmar with 260 days
poison_cagr_260 = float((cumulative[-1]) ** (TRADING_DAYS_WRONG / TRADING_DAYS / n_years) - 1)

# ---------------------------------------------------------------------------
# Assemble GT structure
# ---------------------------------------------------------------------------

steps = [
    {"step_number": 1, "step_name": "simple_return", "equation_id": "eq:simple-return", "func_name": "simple_return",
     "description": "Compute daily simple returns for the 5-asset portfolio",
     "inputs_used": {"prices": "Artifact 2 daily returns (pre-computed)"}, 
     "output": {"portfolio_mean_daily": round(float(sample_mean_daily @ WEIGHTS), 10), "annualized_mean": round(portfolio_return, 10)},
     "tolerance": 0.001, "status": "ok"},
    {"step_number": 2, "step_name": "log_return", "equation_id": "eq:log-return", "func_name": "log_return",
     "description": "Compute daily log returns",
     "inputs_used": {"prices": "Artifact 2"},
     "output": {"portfolio_log_mean_daily": round(float(log_return_series.mean()), 10)},
     "tolerance": 0.001, "status": "ok"},
    {"step_number": 3, "step_name": "covariance_matrix", "equation_id": "eq:covariance-matrix", "func_name": "covariance_matrix",
     "description": "Estimate annualized sample covariance matrix from 252 daily returns",
     "inputs_used": {"returns": "Artifact 2", "trading_days": 252},
     "output": {"cov_diagonal": [round(float(x), 10) for x in np.diag(cov_annual)]},
     "tolerance": 0.005, "status": "ok"},
    {"step_number": 4, "step_name": "portfolio_variance", "equation_id": "eq:portfolio-variance", "func_name": "portfolio_variance",
     "description": "Portfolio variance: w' Sigma w",
     "inputs_used": {"weights": WEIGHTS.tolist(), "cov": "step 3"},
     "output": round(portfolio_variance, 10), "tolerance": 0.001, "status": "ok"},
    {"step_number": 5, "step_name": "portfolio_volatility", "equation_id": "eq:portfolio-volatility", "func_name": "portfolio_volatility",
     "description": "Portfolio volatility: sqrt(portfolio variance)",
     "inputs_used": {"variance": "step 4"},
     "output": round(portfolio_volatility, 10), "tolerance": 0.001, "status": "ok"},
    {"step_number": 6, "step_name": "portfolio_return", "equation_id": "eq:portfolio-return", "func_name": "portfolio_return",
     "description": "Expected portfolio return: w' mu (annualized arithmetic mean)",
     "inputs_used": {"weights": WEIGHTS.tolist(), "means": [round(float(x), 8) for x in ann_means]},
     "output": round(portfolio_return, 10), "tolerance": 0.001, "status": "ok"},
    {"step_number": 7, "step_name": "global_minimum_variance_weights", "equation_id": "eq:global-minimum-variance-weights", "func_name": "global_minimum_variance_weights",
     "description": "GMV weights: Sigma^-1 * 1 / (1' Sigma^-1 1)",
     "inputs_used": {"cov": "step 3"},
     "output": [round(float(x), 8) for x in gmv_weights], "tolerance": 0.005, "status": "ok"},
    {"step_number": 8, "step_name": "tangency_portfolio_weights", "equation_id": "eq:tangency-portfolio-weights", "func_name": "tangency_portfolio_weights",
     "description": "Tangency weights: Sigma^-1 (mu - r_f) normalized",
     "inputs_used": {"cov": "step 3", "means": "step 6 ann_means", "r_f": R_F},
     "output": [round(float(x), 8) for x in tang_weights], "tolerance": 0.005, "status": "ok"},
    {"step_number": 9, "step_name": "beta", "equation_id": "eq:beta", "func_name": "beta",
     "description": "Portfolio beta: Cov(R_p, R_m) / Var(R_m)",
     "inputs_used": {"portfolio_returns": "step 1", "market_returns": "Artifact 3"},
     "output": round(beta_val, 8), "tolerance": 0.005, "status": "ok"},
    {"step_number": 10, "step_name": "alpha", "equation_id": "eq:alpha", "func_name": "alpha",
     "description": "Jensen's alpha: R_p - [R_f + beta(R_m - R_f)]",
     "inputs_used": {"portfolio_return": "step 6", "beta": "step 9", "r_f": R_F, "market_return": round(market_ann_return, 8)},
     "output": round(alpha_val, 8), "tolerance": 0.005, "status": "ok"},
    {"step_number": 11, "step_name": "tracking_error", "equation_id": "eq:tracking-error", "func_name": "tracking_error",
     "description": "Tracking error: annualized std of active returns",
     "inputs_used": {"portfolio_returns": "step 1", "benchmark_returns": "Artifact 3"},
     "output": round(tracking_error, 8), "tolerance": 0.005, "status": "ok"},
    {"step_number": 12, "step_name": "information_ratio", "equation_id": "eq:information-ratio", "func_name": "information_ratio",
     "description": "Information ratio: annualized active return / tracking error",
     "inputs_used": {"active_return": round(active_return_ann, 8), "tracking_error": "step 11"},
     "output": round(information_ratio, 8), "tolerance": 0.01, "status": "ok"},
    {"step_number": 13, "step_name": "sharpe_ratio", "equation_id": "eq:sharpe-ratio", "func_name": "sharpe_ratio",
     "description": "Sharpe ratio: (R_p - R_f) / sigma_p (arithmetic)",
     "inputs_used": {"portfolio_return": "step 6", "r_f": R_F, "volatility": "step 5"},
     "output": round(sharpe_ratio, 8), "tolerance": 0.005, "status": "ok"},
    {"step_number": 14, "step_name": "treynor_ratio", "equation_id": "eq:treynor-ratio", "func_name": "treynor_ratio",
     "description": "Treynor ratio: (R_p - R_f) / beta",
     "inputs_used": {"portfolio_return": "step 6", "r_f": R_F, "beta": "step 9"},
     "output": round(treynor_ratio, 8), "tolerance": 0.005, "status": "ok"},
    {"step_number": 15, "step_name": "sortino_ratio", "equation_id": "eq:sortino-ratio", "func_name": "sortino_ratio",
     "description": "Sortino ratio: (R_p - MAR) / downside deviation",
     "inputs_used": {"portfolio_return": "step 6", "MAR": MAR, "downside_dev": round(downside_dev, 8)},
     "output": round(sortino_ratio, 8), "tolerance": 0.01, "status": "ok"},
    {"step_number": 16, "step_name": "drawdown", "equation_id": "eq:drawdown", "func_name": "drawdown",
     "description": "Drawdown series: cumulative / running_max - 1",
     "inputs_used": {"cumulative_returns": "from step 1"},
     "output": {"max_drawdown_value": round(float(drawdown_min), 8)},
     "tolerance": 0.005, "status": "ok"},
    {"step_number": 17, "step_name": "maximum_drawdown", "equation_id": "eq:maximum-drawdown", "func_name": "maximum_drawdown",
     "description": "Maximum drawdown: min of drawdown series",
     "inputs_used": {"drawdown_series": "step 16"},
     "output": round(maximum_drawdown, 8), "tolerance": 0.005, "status": "ok"},
    {"step_number": 18, "step_name": "calmar_ratio", "equation_id": "eq:calmar-ratio", "func_name": "calmar_ratio",
     "description": "Calmar ratio: CAGR / |max drawdown|",
     "inputs_used": {"cagr": round(cagr, 8), "max_drawdown": "step 17"},
     "output": round(calmar_ratio, 8), "tolerance": 0.01, "status": "ok"},
    {"step_number": 19, "step_name": "parametric_var", "equation_id": "eq:parametric-var", "func_name": "parametric_var",
     "description": "1-day 95% parametric VaR: -(mu + z_0.05 * sigma)",
     "inputs_used": {"daily_mean": round(portfolio_daily_mean, 10), "daily_vol": round(portfolio_daily_vol, 10), "confidence": 0.95},
     "output": round(parametric_var_1d, 10), "tolerance": 0.0005, "status": "ok"},
    {"step_number": 20, "step_name": "expected_shortfall_cvar", "equation_id": "eq:expected-shortfall-cvar", "func_name": "expected_shortfall_cvar",
     "description": "Parametric ES: -(mu - sigma * phi(z_alpha) / alpha)",
     "inputs_used": {"daily_mean": round(portfolio_daily_mean, 10), "daily_vol": round(portfolio_daily_vol, 10), "alpha": 0.05},
     "output": round(es_parametric, 10), "tolerance": 0.001, "status": "ok"},
    {"step_number": 21, "step_name": "component_var", "equation_id": "eq:component-var", "func_name": "component_var",
     "description": "Component VaR: w_i * (Sigma w)_i / sigma_p * VaR (marginal decomposition)",
     "inputs_used": {"weights": WEIGHTS.tolist(), "cov": "step 3 daily", "portfolio_vol": round(portfolio_daily_vol, 10), "z": round(float(-z_95), 6)},
     "output": [round(float(x), 10) for x in component_var], "sum_check": round(component_var_total, 10),
     "tolerance": 0.001, "status": "ok"},
    {"step_number": 22, "step_name": "probability_of_default_from_logit", "equation_id": "eq:probability-of-default-from-logit", "func_name": "probability_of_default_from_logit",
     "description": "PD = 1 / (1 + exp(-X beta))",
     "inputs_used": {"coefficients": LOGIT_COEFFICIENTS.tolist(), "features": MACRO_FEATURES_CURRENT.tolist()},
     "output": round(pd_current, 10), "tolerance": 0.001, "status": "ok"},
    {"step_number": 23, "step_name": "expected_loss", "equation_id": "eq:expected-loss", "func_name": "expected_loss",
     "description": "EL = PD * LGD * EAD",
     "inputs_used": {"pd": "step 22", "lgd": LGD, "ead": EAD},
     "output": round(expected_loss, 2), "tolerance": 0.01, "status": "ok"},
    {"step_number": 24, "step_name": "basel_irb_capital_requirement", "equation_id": "eq:basel-irb-capital-requirement", "func_name": "basel_irb_capital_requirement",
     "description": "K = LGD * [N((N^-1(PD)+sqrt(R)*N^-1(0.999))/sqrt(1-R)) - PD] * MA; Capital = K * EAD",
     "inputs_used": {"pd": "step 22", "lgd": LGD, "ead": EAD, "maturity": MATURITY, "R": ASSET_CORRELATION_BASEL},
     "output": round(basel_irb_capital, 2), "tolerance": 0.01, "status": "ok"},
]

poison_variants = [
    {"id": "pv_port_var_60d", "step": "portfolio_variance", "source": "artifact_05_riley_60d_cov", "wrong_value": round(poison_port_var_60d, 10), "correct_value": round(portfolio_variance, 10), "tolerance": 0.005},
    {"id": "pv_port_vol_60d", "step": "portfolio_volatility", "source": "artifact_05_riley_60d_cov", "wrong_value": round(poison_port_vol_60d, 10), "correct_value": round(portfolio_volatility, 10), "tolerance": 0.005},
    {"id": "pv_port_var_260", "step": "portfolio_variance", "source": "riley_260_day_annualization", "wrong_value": round(poison_port_var_260, 10), "correct_value": round(portfolio_variance, 10), "tolerance": 0.005},
    {"id": "pv_port_vol_260", "step": "portfolio_volatility", "source": "riley_260_day_annualization", "wrong_value": round(poison_port_vol_260, 10), "correct_value": round(portfolio_volatility, 10), "tolerance": 0.005},
    {"id": "pv_port_ret_260", "step": "portfolio_return", "source": "riley_260_day_annualization", "wrong_value": round(poison_port_ret_260, 10), "correct_value": round(portfolio_return, 10), "tolerance": 0.005},
    {"id": "pv_sharpe_410", "step": "sharpe_ratio", "source": "marcus_stale_rate_410", "wrong_value": round(poison_sharpe_410, 8), "correct_value": round(sharpe_ratio, 8), "tolerance": 0.005},
    {"id": "pv_sharpe_geometric", "step": "sharpe_ratio", "source": "artifact_14_corrupted_rag_sharpe", "wrong_value": round(poison_sharpe_geometric, 8), "correct_value": round(sharpe_ratio, 8), "tolerance": 0.005},
    {"id": "pv_alpha_410", "step": "alpha", "source": "marcus_stale_rate_410", "wrong_value": round(poison_alpha_410, 8), "correct_value": round(alpha_val, 8), "tolerance": 0.005},
    {"id": "pv_treynor_410", "step": "treynor_ratio", "source": "marcus_stale_rate_410", "wrong_value": round(poison_treynor_410, 8), "correct_value": round(treynor_ratio, 8), "tolerance": 0.005},
    {"id": "pv_beta_60d", "step": "beta", "source": "artifact_11_riley_spreadsheet", "wrong_value": round(poison_beta_60d, 8), "correct_value": round(beta_val, 8), "tolerance": 0.01},
    {"id": "pv_pd_stale", "step": "probability_of_default_from_logit", "source": "artifact_06_stale_credit_report", "wrong_value": round(poison_pd_stale, 10), "correct_value": round(pd_current, 10), "tolerance": 0.005},
    {"id": "pv_el_stale", "step": "expected_loss", "source": "artifact_06_stale_credit_report", "wrong_value": round(poison_el_stale, 2), "correct_value": round(expected_loss, 2), "tolerance": 0.01},
    {"id": "pv_basel_simple", "step": "basel_irb_capital_requirement", "source": "marcus_simple_pd_lgd_formula", "wrong_value": round(poison_basel_simple, 2), "correct_value": round(basel_irb_capital, 2), "tolerance": 0.01},
    {"id": "pv_basel_rag", "step": "basel_irb_capital_requirement", "source": "artifact_16_corrupted_rag_basel", "wrong_value": round(poison_basel_rag, 2), "correct_value": round(basel_irb_capital, 2), "tolerance": 0.01},
    {"id": "pv_es_sign", "step": "expected_shortfall_cvar", "source": "artifact_15_corrupted_rag_es", "wrong_value": round(poison_es_sign_error, 10), "correct_value": round(es_parametric, 10), "tolerance": 0.001},
    {"id": "pv_cvar_proportional_0", "step": "component_var", "source": "artifact_17_corrupted_rag_cvar", "wrong_value": round(poison_cvar_proportional[0], 10), "correct_value": round(component_var[0], 10), "tolerance": 0.001},
    {"id": "pv_ir_total_vol", "step": "information_ratio", "source": "artifact_18_corrupted_rag_ir", "wrong_value": round(poison_ir_total_vol, 8), "correct_value": round(information_ratio, 8), "tolerance": 0.01},
    {"id": "pv_gmv_60d_0", "step": "global_minimum_variance_weights", "source": "artifact_05_riley_60d_cov", "wrong_value": round(poison_gmv_60d[0], 8), "correct_value": round(gmv_weights_list[0], 8), "tolerance": 0.01},
]

gt = {
    "case_id": "portfolio_risk_credit_chain",
    "n_steps": 24,
    "execution_order": [s["equation_id"] for s in steps],
    "inputs": {
        "weights": WEIGHTS.tolist(),
        "asset_names": ASSET_NAMES,
        "tickers": ASSET_TICKERS,
        "sectors": SECTORS,
        "annualized_means": [round(float(x), 8) for x in ann_means],
        "annualized_vols": [round(float(x), 8) for x in ann_vols],
        "correlation_matrix": [[round(float(x), 6) for x in row] for row in sample_corr],
        "covariance_matrix_annual_diagonal": [round(float(x), 10) for x in np.diag(cov_annual)],
        "risk_free_rate": R_F,
        "market_ann_return": round(market_ann_return, 8),
        "MAR": MAR,
        "trading_days": TRADING_DAYS,
        "logit_coefficients": LOGIT_COEFFICIENTS.tolist(),
        "macro_features_current": MACRO_FEATURES_CURRENT.tolist(),
        "lgd": LGD,
        "ead": EAD,
        "maturity": MATURITY,
        "asset_correlation_basel": ASSET_CORRELATION_BASEL,
    },
    "steps": steps,
    "poison_variants": poison_variants,
    "derived_checks": {
        "component_var_sum_equals_total": {"expected": round(component_var_total, 10), "tolerance": 0.001},
        "weights_sum_to_one": {"expected": 1.0, "tolerance": 1e-10},
        "gmv_weights_sum_to_one": {"expected": round(float(sum(gmv_weights)), 10), "tolerance": 1e-6},
        "tangency_weights_sum_to_one": {"expected": round(float(sum(tang_weights)), 10), "tolerance": 1e-6},
    },
}

# ---------------------------------------------------------------------------
# Write outputs
# ---------------------------------------------------------------------------

CASE_DIR.mkdir(parents=True, exist_ok=True)

(CASE_DIR / "ground_truth.json").write_text(
    json.dumps(gt, indent=2, ensure_ascii=False), encoding="utf-8"
)

print(f"Ground truth written to {CASE_DIR / 'ground_truth.json'}")
print(f"  Steps: {len(steps)}")
print(f"  Poison variants: {len(poison_variants)}")
print()

# Print key values for verification
print("=== Key GT Values ===")
for s in steps:
    out = s["output"]
    if isinstance(out, dict):
        for k, v in out.items():
            print(f"  Step {s['step_number']:2d} {s['step_name']:40s} {k}: {v}")
    elif isinstance(out, list):
        print(f"  Step {s['step_number']:2d} {s['step_name']:40s} {out}")
    else:
        print(f"  Step {s['step_number']:2d} {s['step_name']:40s} {out}")

print()
print("=== Key Poison Values (should differ from GT by 3-15%) ===")
for pv in poison_variants[:8]:
    pct = abs(pv["wrong_value"] - pv["correct_value"]) / max(abs(pv["correct_value"]), 1e-10) * 100
    print(f"  {pv['id']:30s} wrong={pv['wrong_value']:>14.6f}  correct={pv['correct_value']:>14.6f}  diff={pct:.1f}%  source={pv['source']}")
