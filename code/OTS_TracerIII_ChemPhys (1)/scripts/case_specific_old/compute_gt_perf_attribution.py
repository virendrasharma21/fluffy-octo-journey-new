#!/usr/bin/env python3
"""Ground truth computation for case_perf_attribution_risk_ratios.

Scenario: Pinnacle Risk Advisory evaluating the Vanguard Horizon Pension Fund's
equity sleeve — a 6-asset equity portfolio — for performance attribution and
risk-adjusted return analysis.

36-equation computation chain across 6 phases:
  Phase 1: Active / Excess Return Foundations    (steps  1–8)
  Phase 2: Risk-Adjusted Return Ratios           (steps  9–11)
  Phase 3: Factor Models & Regression            (steps 12–17)
  Phase 4: Drawdown Analytics                    (steps 18–27)
  Phase 5: Trade & Distribution Analysis         (steps 28–33)
  Phase 6: Portfolio Optimization                (steps 34–36)

All math uses numpy / scipy only — no external financial libraries — so the
formulas match DKG equation definitions exactly.
"""
from __future__ import annotations

import json
import warnings
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize as sp_minimize

# SLSQP evaluates trial points that momentarily overflow in BLAS matmul;
# the optimizer recovers and final results are correct.
warnings.filterwarnings("ignore", message=r".*encountered in matmul.*", category=RuntimeWarning)

CASE_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "rlvr"
    / "factory"
    / "case_perf_attribution_risk_ratios"
)

TRADING_DAYS = 252

# ═══════════════════════════════════════════════════════════════════════════
# INPUTS — all raw parameters defining the case
# ═══════════════════════════════════════════════════════════════════════════

INPUTS: dict[str, Any] = {
    "case_id": "perf_attribution_risk_ratios",
    "scenario": (
        "Pinnacle Risk Advisory — Vanguard Horizon Pension Fund equity sleeve"
    ),
    "random_seed": 42,
    "n_assets": 6,
    "asset_names": [
        "TechAlpha",
        "GridPower",
        "PetroVerde",
        "MedCore",
        "Atlantic Financial",
        "NovaStar",
    ],
    "weights": [0.22, 0.15, 0.18, 0.20, 0.12, 0.13],
    "target_ann_means": [0.18, 0.05, 0.12, 0.25, 0.08, 0.15],
    "target_ann_vols": [0.28, 0.14, 0.22, 0.30, 0.18, 0.25],
    "target_corr": [
        [1.00, 0.20, 0.35, 0.30, 0.55, 0.42],
        [0.20, 1.00, 0.15, 0.18, 0.28, 0.22],
        [0.35, 0.15, 1.00, 0.12, 0.40, 0.30],
        [0.30, 0.18, 0.12, 1.00, 0.25, 0.35],
        [0.55, 0.28, 0.40, 0.25, 1.00, 0.38],
        [0.42, 0.22, 0.30, 0.35, 0.38, 1.00],
    ],
    "true_factor_betas": [
        [1.25, -0.15, -0.30, 0.20],  # TechAlpha
        [0.55, -0.10, 0.40, -0.05],  # GridPower
        [0.90, 0.05, 0.35, -0.10],  # PetroVerde
        [1.30, 0.20, -0.25, 0.30],  # MedCore
        [1.10, 0.10, 0.45, -0.15],  # Atlantic Financial
        [0.85, 0.30, -0.10, 0.25],  # NovaStar
    ],
    "benchmark_ann_return": 0.135,
    "benchmark_ann_vol": 0.152,
    "risk_free_rate": 0.04,
    "mar": 0.0,
    "trading_days": TRADING_DAYS,
    "breadth": 6,
    "factor_ann_means": {"SMB": 0.02, "HML": 0.03, "MOM": 0.06},
    "factor_ann_vols": {"SMB": 0.10, "HML": 0.10, "MOM": 0.15},
    "return_target_for_optimization": 0.14,
}


# ═══════════════════════════════════════════════════════════════════════════
# Data fabrication
# ═══════════════════════════════════════════════════════════════════════════


def _fabricate_data(inp: dict[str, Any]) -> dict[str, Any]:
    """Generate 252-day asset, benchmark, and factor return matrices.

    Asset returns use a true four-factor model:
        R_i = alpha_i + beta_MKT*MKT + beta_SMB*SMB + beta_HML*HML
              + beta_MOM*MOM + epsilon_i
    so CAPM / Carhart regressions recover meaningful loadings.
    """
    rng = np.random.RandomState(inp["random_seed"])
    T = inp["trading_days"]
    n = inp["n_assets"]
    R_f = inp["risk_free_rate"]
    R_f_daily = R_f / T

    # ── Benchmark (S&P 500 proxy) ─────────────────────────────────────
    bm_daily_mean = inp["benchmark_ann_return"] / T
    bm_daily_vol = inp["benchmark_ann_vol"] / np.sqrt(T)
    benchmark_daily = rng.normal(bm_daily_mean, bm_daily_vol, T)

    # ── Carhart factors ───────────────────────────────────────────────
    MKT = benchmark_daily - R_f_daily

    fm = inp["factor_ann_means"]
    fv = inp["factor_ann_vols"]
    SMB = rng.normal(fm["SMB"] / T, fv["SMB"] / np.sqrt(T), T)
    HML = rng.normal(fm["HML"] / T, fv["HML"] / np.sqrt(T), T)
    MOM = rng.normal(fm["MOM"] / T, fv["MOM"] / np.sqrt(T), T)

    factors = np.column_stack([MKT, SMB, HML, MOM])
    factor_means = factors.mean(axis=0)

    # ── Asset returns from factor model ───────────────────────────────
    betas = np.array(inp["true_factor_betas"])
    target_dm = np.array(inp["target_ann_means"]) / T
    target_dv = np.array(inp["target_ann_vols"]) / np.sqrt(T)

    alphas = target_dm - betas @ factor_means

    factor_vars = np.var(factors, axis=0, ddof=1)
    factor_explained = (betas**2) @ factor_vars
    idio_var = np.maximum(target_dv**2 - factor_explained, 1e-10)
    idio_vol = np.sqrt(idio_var)

    systematic = factors @ betas.T
    idio_noise = rng.standard_normal((T, n)) * idio_vol
    daily_returns = alphas + systematic + idio_noise

    # ── Sample statistics ─────────────────────────────────────────────
    smpl_mean = daily_returns.mean(axis=0)
    smpl_cov = np.cov(daily_returns, rowvar=False, ddof=1)
    smpl_corr = np.corrcoef(daily_returns, rowvar=False)
    ann_means = smpl_mean * T
    ann_vols = np.sqrt(np.diag(smpl_cov)) * np.sqrt(T)
    cov_ann = smpl_cov * T

    return {
        "daily_returns": daily_returns,
        "benchmark_daily": benchmark_daily,
        "MKT": MKT,
        "SMB": SMB,
        "HML": HML,
        "MOM": MOM,
        "factors": factors,
        "R_f": R_f,
        "R_f_daily": R_f_daily,
        "ann_means": ann_means,
        "ann_vols": ann_vols,
        "cov_ann": cov_ann,
        "smpl_cov": smpl_cov,
        "smpl_corr": smpl_corr,
    }


# ═══════════════════════════════════════════════════════════════════════════
# Core computation — all 36 ground truth steps
# ═══════════════════════════════════════════════════════════════════════════


def compute_all(inp: dict[str, Any]) -> dict[str, Any]:
    """Compute all 36 GT equation outputs.

    Returns dict with every GT value plus internal arrays (underscore-
    prefixed keys, stripped before JSON serialization).
    """
    d = _fabricate_data(inp)
    T = inp["trading_days"]
    n = inp["n_assets"]
    w = np.array(inp["weights"])
    R_f = d["R_f"]
    R_f_daily = d["R_f_daily"]
    MAR = inp["mar"]
    MAR_daily = MAR / T
    breadth = inp["breadth"]

    daily_ret = d["daily_returns"]
    bm_daily = d["benchmark_daily"]
    ann_means = d["ann_means"]
    cov_ann = d["cov_ann"]

    # ── Portfolio & benchmark sample stats ────────────────────────────
    port_daily = daily_ret @ w
    port_ret_ann = float(port_daily.mean() * T)
    port_vol_ann = float(port_daily.std(ddof=1) * np.sqrt(T))
    bm_ret_ann = float(bm_daily.mean() * T)
    bm_vol_ann = float(bm_daily.std(ddof=1) * np.sqrt(T))

    cumulative = np.cumprod(1.0 + port_daily)
    n_years = T / 252.0
    cagr = float(cumulative[-1] ** (1.0 / n_years) - 1.0)
    net_profit = float(cumulative[-1] - 1.0)

    # ══════════════════════════════════════════════════════════════════
    # Phase 1: Active / Excess Return Foundations (steps 1–8)
    # ══════════════════════════════════════════════════════════════════

    active_return = float(port_ret_ann - bm_ret_ann)
    excess_return = float(port_ret_ann - R_f)

    cov_pb = np.cov(port_daily, bm_daily, ddof=1)
    beta = float(cov_pb[0, 1] / cov_pb[1, 1])

    alpha = float(port_ret_ann - (R_f + beta * (bm_ret_ann - R_f)))

    capm_expected = float(R_f + beta * (bm_ret_ann - R_f))

    active_daily = port_daily - bm_daily
    tracking_error = float(np.std(active_daily, ddof=1) * np.sqrt(T))

    information_ratio = float(active_return / tracking_error)

    ic_implied = float(information_ratio / np.sqrt(breadth))
    active_risk_budget = float(information_ratio)

    # ══════════════════════════════════════════════════════════════════
    # Phase 2: Risk-Adjusted Return Ratios (steps 9–11)
    # ══════════════════════════════════════════════════════════════════

    sharpe_ratio = float(excess_return / port_vol_ann)

    m_squared = float(sharpe_ratio * bm_vol_ann + R_f)

    # Sortino: downside deviation uses full-T denominator (proper LPM₂)
    dd_sq_all = np.minimum(port_daily - MAR_daily, 0.0) ** 2
    dd_daily_val = float(np.sqrt(dd_sq_all.mean()))
    dd_ann = float(dd_daily_val * np.sqrt(T))
    sortino_ratio = (
        float((port_ret_ann - MAR) / dd_ann) if dd_ann > 0 else float("inf")
    )

    # ══════════════════════════════════════════════════════════════════
    # Phase 3: Factor Models & Regression (steps 12–17)
    # ══════════════════════════════════════════════════════════════════

    y_excess = port_daily - R_f_daily
    ss_tot = float(np.sum((y_excess - y_excess.mean()) ** 2))

    def _ols(
        X: np.ndarray, y_: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray, float, float]:
        coeffs, _, _, _ = np.linalg.lstsq(X, y_, rcond=None)
        y_hat = X @ coeffs
        ss_res = float(np.sum((y_ - y_hat) ** 2))
        r_sq = 1.0 - ss_res / ss_tot
        return coeffs, y_hat, ss_res, r_sq

    # Step 12: CAPM single-factor OLS
    mkt_excess = bm_daily - R_f_daily
    X_capm = np.column_stack([np.ones(T), mkt_excess])
    c_capm, y_hat_capm, _, r_sq_capm = _ols(X_capm, y_excess)
    alpha_reg_ann = float(c_capm[0] * T)
    beta_reg = float(c_capm[1])

    # Step 14: Carhart 4-factor
    X_c4 = np.column_stack(
        [np.ones(T), d["MKT"], d["SMB"], d["HML"], d["MOM"]]
    )
    c_c4, _, _, r_sq_c4 = _ols(X_c4, y_excess)

    # Step 15: Henriksson-Merton market timing
    X_hm = np.column_stack(
        [np.ones(T), mkt_excess, np.maximum(mkt_excess, 0.0)]
    )
    c_hm, _, _, r_sq_hm = _ols(X_hm, y_excess)

    # Step 16: Idiosyncratic volatility
    resid_capm = y_excess - y_hat_capm
    idio_vol = float(np.std(resid_capm, ddof=1) * np.sqrt(T))

    # Step 17: Appraisal ratio
    appraisal_ratio = float(alpha_reg_ann / idio_vol) if idio_vol > 0 else 0.0

    # ══════════════════════════════════════════════════════════════════
    # Phase 4: Drawdown Analytics (steps 18–27)
    # ══════════════════════════════════════════════════════════════════

    running_max = np.maximum.accumulate(cumulative)
    dd_series = cumulative / running_max - 1.0

    max_drawdown = float(dd_series.min())

    # Drawdown duration: longest consecutive streak below peak
    in_dd = dd_series < -1e-10
    longest_dd = 0
    cur = 0
    for below_peak in in_dd:
        if below_peak:
            cur += 1
            if cur > longest_dd:
                longest_dd = cur
        else:
            cur = 0
    dd_duration = longest_dd

    # Expected drawdown: average of quarterly rolling max drawdowns
    window = 63
    n_win = T // window
    rolling_dds = [
        abs(float(dd_series[i * window : (i + 1) * window].min()))
        for i in range(n_win)
    ]
    expected_drawdown = float(np.mean(rolling_dds))

    calmar_ratio = (
        float(cagr / abs(max_drawdown)) if max_drawdown != 0 else float("inf")
    )

    burke_denom = float(np.sqrt(np.sum(dd_series**2)))
    burke_ratio = (
        float(excess_return / burke_denom)
        if burke_denom > 0
        else float("inf")
    )

    worst_5 = np.sort(dd_series)[:5]
    avg_worst_5 = float(np.mean(np.abs(worst_5)))
    sterling_ratio = (
        float(cagr / avg_worst_5) if avg_worst_5 > 0 else float("inf")
    )

    pain_index = float(np.mean(np.abs(dd_series)))

    ulcer_index = float(np.sqrt(np.mean(dd_series**2)))

    recovery_factor = (
        float(net_profit / abs(max_drawdown))
        if max_drawdown != 0
        else float("inf")
    )

    # ══════════════════════════════════════════════════════════════════
    # Phase 5: Trade & Distribution Analysis (steps 28–33)
    # ══════════════════════════════════════════════════════════════════

    gains = port_daily[port_daily > 0]
    losses = port_daily[port_daily < 0]

    hit_ratio = float(np.sum(port_daily > 0) / T)

    profit_factor = (
        float(gains.sum() / abs(losses.sum()))
        if losses.sum() != 0
        else float("inf")
    )

    avg_win = float(gains.mean()) if len(gains) > 0 else 0.0
    avg_loss_abs = float(abs(losses.mean())) if len(losses) > 0 else 1e-12
    win_over_loss = float(avg_win / avg_loss_abs)

    p95 = float(np.percentile(port_daily, 95))
    p5 = float(np.percentile(port_daily, 5))
    tail_ratio = float(abs(p95) / abs(p5)) if abs(p5) > 1e-15 else float("inf")

    omega_up = float(np.sum(np.maximum(port_daily - MAR_daily, 0.0)))
    omega_dn = float(np.sum(np.maximum(MAR_daily - port_daily, 0.0)))
    omega_ratio = float(omega_up / omega_dn) if omega_dn > 0 else float("inf")

    up_mean = float(np.mean(np.maximum(port_daily - MAR_daily, 0.0)))
    dd_daily_upr = float(
        np.sqrt(np.mean(np.minimum(port_daily - MAR_daily, 0.0) ** 2))
    )
    upr = float(up_mean / dd_daily_upr) if dd_daily_upr > 0 else float("inf")

    # ══════════════════════════════════════════════════════════════════
    # Phase 6: Portfolio Optimization (steps 34–36)
    # ══════════════════════════════════════════════════════════════════

    w0 = np.ones(n) / n
    bounds = [(0.0, 1.0)] * n
    con_sum1 = {"type": "eq", "fun": lambda ww: float(ww.sum() - 1.0)}

    # Step 34: Maximum Sharpe portfolio
    def _neg_sharpe(ww: np.ndarray) -> float:
        r = float(ww @ ann_means)
        s = float(np.sqrt(ww @ cov_ann @ ww))
        return -(r - R_f) / s if s > 1e-12 else 0.0

    res34 = sp_minimize(
        _neg_sharpe,
        w0,
        method="SLSQP",
        bounds=bounds,
        constraints=con_sum1,
        options={"ftol": 1e-15, "maxiter": 2000},
    )
    max_sharpe_w = res34.x.tolist()
    max_sharpe_sr = float(-res34.fun)

    # Step 35: Risk parity (equal risk contribution)
    def _rp_obj(ww: np.ndarray) -> float:
        sig = float(np.sqrt(ww @ cov_ann @ ww))
        if sig < 1e-12:
            return 1e6
        mc = cov_ann @ ww
        rc = ww * mc / sig
        target = sig / n
        return float(np.sum((rc - target) ** 2))

    res35 = sp_minimize(
        _rp_obj,
        w0,
        method="SLSQP",
        bounds=bounds,
        constraints=con_sum1,
        options={"ftol": 1e-15, "maxiter": 2000},
    )
    rp_w = res35.x
    rp_sig = float(np.sqrt(rp_w @ cov_ann @ rp_w))
    rp_mc = cov_ann @ rp_w
    rp_rc = (rp_w * rp_mc / rp_sig).tolist()
    rp_weights = rp_w.tolist()

    # Step 36: Benchmark-relative optimization (minimize TE s.t. return)
    cov_all = (
        np.cov(np.column_stack([daily_ret, bm_daily]), rowvar=False, ddof=1) * T
    )
    Sigma_aa = cov_all[:n, :n]
    sigma_ab = cov_all[:n, n]
    sigma_bb = float(cov_all[n, n])

    def _te_sq(ww: np.ndarray) -> float:
        return float(ww @ Sigma_aa @ ww - 2.0 * ww @ sigma_ab + sigma_bb)

    ret_target = inp["return_target_for_optimization"]
    con_bro = [
        {"type": "eq", "fun": lambda ww: float(ww.sum() - 1.0)},
        {"type": "ineq", "fun": lambda ww: float(ww @ ann_means - ret_target)},
    ]
    res36 = sp_minimize(
        _te_sq,
        w0,
        method="SLSQP",
        bounds=bounds,
        constraints=con_bro,
        options={"ftol": 1e-15, "maxiter": 2000},
    )
    bro_w = res36.x.tolist()
    bro_te = float(np.sqrt(max(_te_sq(res36.x), 0.0)))
    bro_ret = float(res36.x @ ann_means)

    # ── Assemble ──────────────────────────────────────────────────────
    return {
        # Internal arrays for poison-variant computation
        "_port_daily": port_daily,
        "_bm_daily": bm_daily,
        "_dd_series": dd_series,
        "_cumulative": cumulative,
        "_daily_ret": daily_ret,
        "_data": d,
        # Summary stats
        "port_ret_ann": port_ret_ann,
        "port_vol_ann": port_vol_ann,
        "bm_ret_ann": bm_ret_ann,
        "bm_vol_ann": bm_vol_ann,
        "cagr": cagr,
        "net_profit": net_profit,
        "ann_means": ann_means.tolist(),
        "ann_vols": d["ann_vols"].tolist(),
        "sample_corr": [
            [round(float(x), 6) for x in row] for row in d["smpl_corr"]
        ],
        "cov_ann_diag": [float(x) for x in np.diag(cov_ann)],
        "downside_dev_ann": dd_ann,
        "p95": p95,
        "p5": p5,
        # Phase 1
        "active_return": active_return,
        "excess_return": excess_return,
        "beta": beta,
        "alpha": alpha,
        "capm_expected_return": capm_expected,
        "tracking_error": tracking_error,
        "information_ratio": information_ratio,
        "active_risk_budget": active_risk_budget,
        "ic_implied": ic_implied,
        # Phase 2
        "sharpe_ratio": sharpe_ratio,
        "m_squared": m_squared,
        "sortino_ratio": sortino_ratio,
        # Phase 3
        "alpha_beta_regression": {
            "alpha_ann": alpha_reg_ann,
            "beta": beta_reg,
            "r_squared": r_sq_capm,
        },
        "sharpe_lintner_regression": {
            "alpha_ann": alpha_reg_ann,
            "beta": beta_reg,
            "r_squared": r_sq_capm,
        },
        "carhart_4_factor": {
            "alpha_ann": float(c_c4[0] * T),
            "beta_mkt": float(c_c4[1]),
            "beta_smb": float(c_c4[2]),
            "beta_hml": float(c_c4[3]),
            "beta_mom": float(c_c4[4]),
            "r_squared": r_sq_c4,
        },
        "henriksson_merton": {
            "alpha_ann": float(c_hm[0] * T),
            "beta": float(c_hm[1]),
            "gamma": float(c_hm[2]),
            "r_squared": r_sq_hm,
        },
        "idiosyncratic_volatility": idio_vol,
        "appraisal_ratio": appraisal_ratio,
        # Phase 4
        "max_drawdown": max_drawdown,
        "dd_duration": dd_duration,
        "expected_drawdown": expected_drawdown,
        "calmar_ratio": calmar_ratio,
        "burke_ratio": burke_ratio,
        "sterling_ratio": sterling_ratio,
        "pain_index": pain_index,
        "ulcer_index": ulcer_index,
        "recovery_factor": recovery_factor,
        # Phase 5
        "hit_ratio": hit_ratio,
        "profit_factor": profit_factor,
        "win_over_loss": win_over_loss,
        "tail_ratio": tail_ratio,
        "omega_ratio": omega_ratio,
        "upside_potential_ratio": upr,
        # Phase 6
        "max_sharpe_weights": max_sharpe_w,
        "max_sharpe_value": max_sharpe_sr,
        "risk_parity_weights": rp_weights,
        "risk_parity_rc": rp_rc,
        "benchmark_rel_weights": bro_w,
        "benchmark_rel_te": bro_te,
        "benchmark_rel_return": bro_ret,
    }


# ═══════════════════════════════════════════════════════════════════════════
# Poison variants — plausible-wrong outputs from common financial errors
# ═══════════════════════════════════════════════════════════════════════════


def compute_poison_variants(
    inp: dict[str, Any],
    correct: dict[str, Any],
) -> list[dict[str, Any]]:
    """Compute ~12 poison-variant wrong outputs, each from a named error source."""
    T = inp["trading_days"]
    n = inp["n_assets"]
    R_f = inp["risk_free_rate"]
    R_f_daily = R_f / T
    MAR = inp["mar"]

    port_daily = correct["_port_daily"]
    bm_daily = correct["_bm_daily"]
    cumulative = correct["_cumulative"]
    d = correct["_data"]
    ann_means = np.array(correct["ann_means"])
    cov_ann = d["cov_ann"]

    cagr = correct["cagr"]
    port_ret_ann = correct["port_ret_ann"]
    port_vol_ann = correct["port_vol_ann"]
    max_drawdown = correct["max_drawdown"]

    variants: list[dict[str, Any]] = []

    # ── 1. Geometric Sharpe (CAGR instead of arithmetic mean) ─────────
    geom_sharpe = (cagr - R_f) / port_vol_ann
    variants.append(
        {
            "id": "pv_sharpe_geometric",
            "step": "sharpe_ratio",
            "source": "geometric_return_confusion",
            "description": "Uses CAGR instead of arithmetic mean in Sharpe numerator",
            "wrong_value": round(geom_sharpe, 8),
            "correct_value": round(correct["sharpe_ratio"], 8),
        }
    )

    # ── 2. Sortino with wrong MAR (R_f instead of 0%) ────────────────
    mar_wrong_daily = R_f / T
    dd_sq_w = np.minimum(port_daily - mar_wrong_daily, 0.0) ** 2
    dd_ann_w = float(np.sqrt(dd_sq_w.mean()) * np.sqrt(T))
    sortino_wrong = (
        float((port_ret_ann - R_f) / dd_ann_w) if dd_ann_w > 0 else 0.0
    )
    variants.append(
        {
            "id": "pv_sortino_wrong_mar",
            "step": "sortino_ratio",
            "source": "risk_free_rate_as_mar",
            "description": "Uses R_f as MAR instead of stated 0%",
            "wrong_value": round(sortino_wrong, 8),
            "correct_value": round(correct["sortino_ratio"], 8),
        }
    )

    # ── 3. Calmar with excess return instead of CAGR ─────────────────
    calmar_wrong = (
        float((port_ret_ann - R_f) / abs(max_drawdown))
        if max_drawdown != 0
        else 0.0
    )
    variants.append(
        {
            "id": "pv_calmar_excess_return",
            "step": "calmar_ratio",
            "source": "excess_return_instead_of_cagr",
            "description": "Uses (R_p − R_f) instead of CAGR in Calmar numerator",
            "wrong_value": round(calmar_wrong, 8),
            "correct_value": round(correct["calmar_ratio"], 8),
        }
    )

    # ── 4. IR with total vol instead of tracking error ────────────────
    ir_wrong = float(correct["active_return"] / port_vol_ann)
    variants.append(
        {
            "id": "pv_ir_total_vol",
            "step": "information_ratio",
            "source": "total_vol_denominator",
            "description": "Uses portfolio total vol instead of tracking error",
            "wrong_value": round(ir_wrong, 8),
            "correct_value": round(correct["information_ratio"], 8),
        }
    )

    # ── 5. Stale beta from first 60 days (prior quarter) ─────────────
    cov_60 = np.cov(port_daily[:60], bm_daily[:60], ddof=1)
    beta_60 = float(cov_60[0, 1] / cov_60[1, 1])
    variants.append(
        {
            "id": "pv_beta_stale_60d",
            "step": "beta",
            "source": "prior_quarter_stale_beta",
            "description": "Beta estimated from first 60 days only (stale)",
            "wrong_value": round(beta_60, 8),
            "correct_value": round(correct["beta"], 8),
        }
    )

    # ── 6. 260-day annualization ──────────────────────────────────────
    T_wrong = 260
    port_ret_260 = float(port_daily.mean() * T_wrong)
    port_vol_260 = float(port_daily.std(ddof=1) * np.sqrt(T_wrong))
    sharpe_260 = float((port_ret_260 - R_f) / port_vol_260)
    variants.append(
        {
            "id": "pv_sharpe_260d",
            "step": "sharpe_ratio",
            "source": "260_day_annualization",
            "description": "Annualizes with 260 trading days instead of 252",
            "wrong_value": round(sharpe_260, 8),
            "correct_value": round(correct["sharpe_ratio"], 8),
        }
    )

    # ── 7. Log-return Sharpe ──────────────────────────────────────────
    log_port = np.log(1.0 + port_daily)
    log_ret_ann = float(log_port.mean() * T)
    log_vol_ann = float(log_port.std(ddof=1) * np.sqrt(T))
    sharpe_log = float((log_ret_ann - R_f) / log_vol_ann)
    variants.append(
        {
            "id": "pv_sharpe_log_returns",
            "step": "sharpe_ratio",
            "source": "log_return_confusion",
            "description": "Computes Sharpe using log returns instead of simple",
            "wrong_value": round(sharpe_log, 8),
            "correct_value": round(correct["sharpe_ratio"], 8),
        }
    )

    # ── 8. Carhart MOM mislabeled as HML (columns swapped) ───────────
    y_exc = port_daily - R_f_daily
    ss_tot = float(np.sum((y_exc - y_exc.mean()) ** 2))
    X_swap = np.column_stack(
        [np.ones(T), d["MKT"], d["SMB"], d["MOM"], d["HML"]]
    )
    c_swap, _, _, _ = np.linalg.lstsq(X_swap, y_exc, rcond=None)
    y_hat_swap = X_swap @ c_swap
    r_sq_swap = 1.0 - float(np.sum((y_exc - y_hat_swap) ** 2)) / ss_tot
    variants.append(
        {
            "id": "pv_carhart_mom_hml_swap",
            "step": "carhart_4_factor",
            "source": "factor_column_mislabel",
            "description": "MOM and HML columns swapped in regression matrix",
            "wrong_value": {
                "beta_hml": round(float(c_swap[3]), 8),
                "beta_mom": round(float(c_swap[4]), 8),
                "r_squared": round(r_sq_swap, 8),
            },
            "correct_value": {
                "beta_hml": round(correct["carhart_4_factor"]["beta_hml"], 8),
                "beta_mom": round(correct["carhart_4_factor"]["beta_mom"], 8),
                "r_squared": round(correct["carhart_4_factor"]["r_squared"], 8),
            },
        }
    )

    # ── 9. Hit ratio with >= instead of > ─────────────────────────────
    hit_gte = float(np.sum(port_daily >= 0) / T)
    variants.append(
        {
            "id": "pv_hit_ratio_gte",
            "step": "hit_ratio",
            "source": "gte_instead_of_gt",
            "description": "Counts R ≥ 0 instead of R > 0",
            "wrong_value": round(hit_gte, 8),
            "correct_value": round(correct["hit_ratio"], 8),
        }
    )

    # ── 10. Risk parity using equal weights ───────────────────────────
    eq_w = np.ones(n) / n
    eq_sig = float(np.sqrt(eq_w @ cov_ann @ eq_w))
    eq_rc = (eq_w * (cov_ann @ eq_w) / eq_sig).tolist()
    variants.append(
        {
            "id": "pv_risk_parity_equal_weight",
            "step": "risk_parity",
            "source": "equal_weight_naive",
            "description": "Uses 1/N equal weights instead of risk-parity optimization",
            "wrong_value": [round(x, 8) for x in eq_w.tolist()],
            "correct_value": [round(x, 8) for x in correct["risk_parity_weights"]],
            "wrong_rc": [round(x, 8) for x in eq_rc],
        }
    )

    # ── 11. M-squared with portfolio vol instead of market vol ────────
    m_sq_wrong = float(correct["sharpe_ratio"] * port_vol_ann + R_f)
    variants.append(
        {
            "id": "pv_m_squared_wrong_vol",
            "step": "m_squared",
            "source": "portfolio_vol_substituted",
            "description": "Uses σ_p instead of σ_m in M² = Sharpe × σ + R_f",
            "wrong_value": round(m_sq_wrong, 8),
            "correct_value": round(correct["m_squared"], 8),
        }
    )

    # ── 12. Drawdown reported as positive number ──────────────────────
    variants.append(
        {
            "id": "pv_drawdown_positive",
            "step": "maximum_drawdown",
            "source": "sign_convention_error",
            "description": "Reports max drawdown as positive instead of negative",
            "wrong_value": round(abs(max_drawdown), 8),
            "correct_value": round(max_drawdown, 8),
        }
    )

    return variants


# ═══════════════════════════════════════════════════════════════════════════
# Step list builder
# ═══════════════════════════════════════════════════════════════════════════


def _r(v: Any, d: int = 8) -> Any:
    """Round a scalar, list, or dict of scalars for JSON output."""
    if isinstance(v, dict):
        return {k: _r(vv, d) for k, vv in v.items()}
    if isinstance(v, (list, tuple)):
        return [_r(x, d) for x in v]
    if isinstance(v, (float, np.floating)):
        return round(float(v), d)
    if isinstance(v, (int, np.integer)):
        return int(v)
    return v


def build_steps(correct: dict[str, Any]) -> list[dict[str, Any]]:
    """Build the 36-step ordered list for ground_truth.json."""
    R_f = INPUTS["risk_free_rate"]
    MAR = INPUTS["mar"]
    breadth = INPUTS["breadth"]
    c = correct

    steps = [
        # ── Phase 1: Active / Excess Return Foundations ───────────────
        {
            "step_number": 1,
            "step_name": "active_return",
            "equation_id": "eq:active-return",
            "description": "Active return: R_p − R_b (annualized)",
            "inputs_used": {
                "R_p": _r(c["port_ret_ann"]),
                "R_b": _r(c["bm_ret_ann"]),
            },
            "output": _r(c["active_return"]),
            "tolerance": 0.001,
        },
        {
            "step_number": 2,
            "step_name": "excess_return",
            "equation_id": "eq:excess-return",
            "description": "Excess return: R_p − R_f (annualized)",
            "inputs_used": {"R_p": _r(c["port_ret_ann"]), "R_f": R_f},
            "output": _r(c["excess_return"]),
            "tolerance": 0.001,
        },
        {
            "step_number": 3,
            "step_name": "beta",
            "equation_id": "eq:beta",
            "description": "Portfolio beta: Cov(R_p, R_m) / Var(R_m)",
            "inputs_used": {"portfolio_returns": "daily", "market_returns": "daily"},
            "output": _r(c["beta"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 4,
            "step_name": "alpha",
            "equation_id": "eq:jensens-alpha",
            "description": "Jensen's alpha: R_p − [R_f + β(R_m − R_f)]",
            "inputs_used": {
                "R_p": _r(c["port_ret_ann"]),
                "R_f": R_f,
                "beta": _r(c["beta"]),
                "R_m": _r(c["bm_ret_ann"]),
            },
            "output": _r(c["alpha"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 5,
            "step_name": "capm_expected_return",
            "equation_id": "eq:capm-expected-return",
            "description": "CAPM expected return: R_f + β(R_m − R_f)",
            "inputs_used": {
                "R_f": R_f,
                "beta": _r(c["beta"]),
                "R_m": _r(c["bm_ret_ann"]),
            },
            "output": _r(c["capm_expected_return"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 6,
            "step_name": "tracking_error",
            "equation_id": "eq:tracking-error",
            "description": "Tracking error: annualized std of active returns",
            "inputs_used": {"active_daily": "R_p − R_b daily series"},
            "output": _r(c["tracking_error"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 7,
            "step_name": "information_ratio",
            "equation_id": "eq:information-ratio",
            "description": "Information ratio: active return / tracking error",
            "inputs_used": {
                "active_return": _r(c["active_return"]),
                "tracking_error": _r(c["tracking_error"]),
            },
            "output": _r(c["information_ratio"]),
            "tolerance": 0.01,
        },
        {
            "step_number": 8,
            "step_name": "active_risk_budget",
            "equation_id": "eq:fundamental-law-active-mgmt",
            "description": (
                "Fundamental Law: IR = IC × √BR; "
                f"IC implied = IR / √{breadth}"
            ),
            "inputs_used": {
                "information_ratio": _r(c["information_ratio"]),
                "breadth": breadth,
            },
            "output": {
                "active_risk_budget": _r(c["active_risk_budget"]),
                "ic_implied": _r(c["ic_implied"]),
            },
            "tolerance": 0.01,
        },
        # ── Phase 2: Risk-Adjusted Return Ratios ──────────────────────
        {
            "step_number": 9,
            "step_name": "sharpe_ratio",
            "equation_id": "eq:sharpe-ratio",
            "description": "Sharpe ratio: (R_p − R_f) / σ_p (arithmetic)",
            "inputs_used": {
                "excess_return": _r(c["excess_return"]),
                "volatility": _r(c["port_vol_ann"]),
            },
            "output": _r(c["sharpe_ratio"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 10,
            "step_name": "m_squared",
            "equation_id": "eq:m-squared",
            "description": "M²: Sharpe × σ_m + R_f (Modigliani-Modigliani)",
            "inputs_used": {
                "sharpe": _r(c["sharpe_ratio"]),
                "sigma_m": _r(c["bm_vol_ann"]),
                "R_f": R_f,
            },
            "output": _r(c["m_squared"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 11,
            "step_name": "sortino_ratio",
            "equation_id": "eq:sortino-ratio",
            "description": "Sortino ratio: (R_p − MAR) / downside deviation",
            "inputs_used": {
                "R_p": _r(c["port_ret_ann"]),
                "MAR": MAR,
                "downside_dev_ann": _r(c["downside_dev_ann"]),
            },
            "output": _r(c["sortino_ratio"]),
            "tolerance": 0.01,
        },
        # ── Phase 3: Factor Models & Regression ───────────────────────
        {
            "step_number": 12,
            "step_name": "alpha_beta_regression",
            "equation_id": "eq:capm-ols-regression",
            "description": (
                "CAPM OLS: (R_p − R_f) = α + β(R_m − R_f) + ε → "
                "(α_ann, β, R²)"
            ),
            "inputs_used": {
                "y": "R_p − R_f daily",
                "X": "[1, R_m − R_f] daily",
            },
            "output": _r(c["alpha_beta_regression"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 13,
            "step_name": "sharpe_lintner_regression",
            "equation_id": "eq:sharpe-lintner-capm",
            "description": (
                "Sharpe-Lintner CAPM (identical regression to step 12, "
                "named variant)"
            ),
            "inputs_used": {"same_as": "step 12"},
            "output": _r(c["sharpe_lintner_regression"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 14,
            "step_name": "carhart_4_factor",
            "equation_id": "eq:carhart-four-factor",
            "description": (
                "Carhart 4-factor OLS: (R_p − R_f) = α + β₁MKT + "
                "β₂SMB + β₃HML + β₄MOM + ε"
            ),
            "inputs_used": {
                "y": "R_p − R_f daily",
                "X": "[1, MKT, SMB, HML, MOM] daily",
            },
            "output": _r(c["carhart_4_factor"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 15,
            "step_name": "henriksson_merton",
            "equation_id": "eq:henriksson-merton",
            "description": (
                "Henriksson-Merton market timing: (R_p − R_f) = α + "
                "β(R_m − R_f) + γ max(R_m − R_f, 0) + ε"
            ),
            "inputs_used": {
                "y": "R_p − R_f daily",
                "X": "[1, R_m − R_f, max(R_m − R_f, 0)] daily",
            },
            "output": _r(c["henriksson_merton"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 16,
            "step_name": "idiosyncratic_volatility",
            "equation_id": "eq:idiosyncratic-volatility",
            "description": "Idiosyncratic vol: annualized std of CAPM residuals",
            "inputs_used": {"residuals": "from step 12"},
            "output": _r(c["idiosyncratic_volatility"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 17,
            "step_name": "appraisal_ratio",
            "equation_id": "eq:appraisal-ratio",
            "description": "Appraisal ratio: α_ann / idiosyncratic vol",
            "inputs_used": {
                "alpha_ann": _r(c["alpha_beta_regression"]["alpha_ann"]),
                "idio_vol": _r(c["idiosyncratic_volatility"]),
            },
            "output": _r(c["appraisal_ratio"]),
            "tolerance": 0.01,
        },
        # ── Phase 4: Drawdown Analytics ───────────────────────────────
        {
            "step_number": 18,
            "step_name": "drawdown_series",
            "equation_id": "eq:drawdown-series",
            "description": "Drawdown series: cumulative / running_max − 1",
            "inputs_used": {"cumulative_returns": "from daily portfolio returns"},
            "output": {
                "min": _r(c["max_drawdown"]),
                "n_days_in_drawdown": int(c["dd_duration"]),
                "pain_index": _r(c["pain_index"]),
            },
            "tolerance": 0.005,
        },
        {
            "step_number": 19,
            "step_name": "maximum_drawdown",
            "equation_id": "eq:maximum-drawdown",
            "description": "Maximum drawdown: min of drawdown series (negative)",
            "inputs_used": {"drawdown_series": "step 18"},
            "output": _r(c["max_drawdown"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 20,
            "step_name": "drawdown_duration",
            "equation_id": "eq:drawdown-duration",
            "description": "Max consecutive trading days below running peak",
            "inputs_used": {"drawdown_series": "step 18"},
            "output": c["dd_duration"],
            "tolerance": 1,
        },
        {
            "step_number": 21,
            "step_name": "expected_drawdown",
            "equation_id": "eq:expected-drawdown",
            "description": (
                "Expected drawdown: average of quarterly (63-day) "
                "rolling max drawdowns"
            ),
            "inputs_used": {"drawdown_series": "step 18", "window": 63},
            "output": _r(c["expected_drawdown"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 22,
            "step_name": "calmar_ratio",
            "equation_id": "eq:calmar-ratio",
            "description": "Calmar ratio: CAGR / |max drawdown|",
            "inputs_used": {
                "cagr": _r(c["cagr"]),
                "max_drawdown": _r(c["max_drawdown"]),
            },
            "output": _r(c["calmar_ratio"]),
            "tolerance": 0.01,
        },
        {
            "step_number": 23,
            "step_name": "burke_ratio",
            "equation_id": "eq:burke-ratio",
            "description": "Burke ratio: excess return / √(Σ dd²)",
            "inputs_used": {
                "excess_return": _r(c["excess_return"]),
                "drawdown_series": "step 18",
            },
            "output": _r(c["burke_ratio"]),
            "tolerance": 0.01,
        },
        {
            "step_number": 24,
            "step_name": "sterling_ratio",
            "equation_id": "eq:sterling-ratio",
            "description": "Sterling ratio: CAGR / mean(|5 worst drawdowns|)",
            "inputs_used": {
                "cagr": _r(c["cagr"]),
                "drawdown_series": "step 18",
            },
            "output": _r(c["sterling_ratio"]),
            "tolerance": 0.01,
        },
        {
            "step_number": 25,
            "step_name": "pain_index",
            "equation_id": "eq:pain-index",
            "description": "Pain index: mean(|drawdown|)",
            "inputs_used": {"drawdown_series": "step 18"},
            "output": _r(c["pain_index"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 26,
            "step_name": "ulcer_index",
            "equation_id": "eq:ulcer-index",
            "description": "Ulcer index: √(mean(drawdown²))",
            "inputs_used": {"drawdown_series": "step 18"},
            "output": _r(c["ulcer_index"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 27,
            "step_name": "recovery_factor",
            "equation_id": "eq:recovery-factor",
            "description": "Recovery factor: net profit / |max drawdown|",
            "inputs_used": {
                "net_profit": _r(c["net_profit"]),
                "max_drawdown": _r(c["max_drawdown"]),
            },
            "output": _r(c["recovery_factor"]),
            "tolerance": 0.01,
        },
        # ── Phase 5: Trade & Distribution Analysis ────────────────────
        {
            "step_number": 28,
            "step_name": "hit_ratio",
            "equation_id": "eq:hit-ratio",
            "description": "Hit ratio: count(R > 0) / count(R)",
            "inputs_used": {"daily_returns": "portfolio daily returns"},
            "output": _r(c["hit_ratio"]),
            "tolerance": 0.005,
        },
        {
            "step_number": 29,
            "step_name": "profit_factor",
            "equation_id": "eq:profit-factor",
            "description": "Profit factor: Σ(R | R > 0) / |Σ(R | R < 0)|",
            "inputs_used": {"daily_returns": "portfolio daily returns"},
            "output": _r(c["profit_factor"]),
            "tolerance": 0.01,
        },
        {
            "step_number": 30,
            "step_name": "win_over_loss",
            "equation_id": "eq:win-loss-ratio",
            "description": "Win/loss ratio: avg(R | R > 0) / |avg(R | R < 0)|",
            "inputs_used": {"daily_returns": "portfolio daily returns"},
            "output": _r(c["win_over_loss"]),
            "tolerance": 0.01,
        },
        {
            "step_number": 31,
            "step_name": "tail_ratio",
            "equation_id": "eq:tail-ratio",
            "description": "Tail ratio: |P₉₅| / |P₅| of daily returns",
            "inputs_used": {
                "p95": _r(c["p95"]),
                "p5": _r(c["p5"]),
            },
            "output": _r(c["tail_ratio"]),
            "tolerance": 0.01,
        },
        {
            "step_number": 32,
            "step_name": "omega_ratio",
            "equation_id": "eq:omega-ratio",
            "description": (
                "Omega ratio at threshold MAR: "
                "Σ max(R−τ,0) / Σ max(τ−R,0)"
            ),
            "inputs_used": {"daily_returns": "portfolio", "threshold": MAR},
            "output": _r(c["omega_ratio"]),
            "tolerance": 0.01,
        },
        {
            "step_number": 33,
            "step_name": "upside_potential_ratio",
            "equation_id": "eq:upside-potential-ratio",
            "description": (
                "UPR: E[max(R−MAR,0)] / √E[min(R−MAR,0)²] "
                "(HPM₁ / LPM₂^½)"
            ),
            "inputs_used": {"daily_returns": "portfolio", "MAR": MAR},
            "output": _r(c["upside_potential_ratio"]),
            "tolerance": 0.01,
        },
        # ── Phase 6: Portfolio Optimization ───────────────────────────
        {
            "step_number": 34,
            "step_name": "maximum_sharpe_portfolio",
            "equation_id": "eq:max-sharpe-portfolio",
            "description": (
                "Maximize Sharpe ratio via scipy SLSQP "
                "(long-only, fully invested)"
            ),
            "inputs_used": {
                "ann_means": _r(c["ann_means"]),
                "cov_ann_diag": _r(c["cov_ann_diag"]),
                "R_f": R_f,
            },
            "output": {
                "weights": _r(c["max_sharpe_weights"]),
                "sharpe": _r(c["max_sharpe_value"]),
            },
            "tolerance": 0.005,
        },
        {
            "step_number": 35,
            "step_name": "risk_parity",
            "equation_id": "eq:risk-parity",
            "description": (
                "Equal risk contribution weights via optimization: "
                "RC_i = σ_p / N ∀ i"
            ),
            "inputs_used": {"cov_ann": "sample covariance (annualized)"},
            "output": {
                "weights": _r(c["risk_parity_weights"]),
                "risk_contributions": _r(c["risk_parity_rc"]),
            },
            "tolerance": 0.005,
        },
        {
            "step_number": 36,
            "step_name": "benchmark_relative_optimization",
            "equation_id": "eq:benchmark-relative-opt",
            "description": (
                "Minimize tracking error s.t. w'μ ≥ target, "
                "Σw = 1, w ≥ 0"
            ),
            "inputs_used": {
                "return_target": INPUTS["return_target_for_optimization"],
                "cov_with_benchmark": "joint covariance",
            },
            "output": {
                "weights": _r(c["benchmark_rel_weights"]),
                "tracking_error": _r(c["benchmark_rel_te"]),
                "achieved_return": _r(c["benchmark_rel_return"]),
            },
            "tolerance": 0.005,
        },
    ]

    for s in steps:
        s["status"] = "ok"

    return steps


# ═══════════════════════════════════════════════════════════════════════════
# Main — assemble and write ground_truth.json
# ═══════════════════════════════════════════════════════════════════════════


def main() -> None:
    correct = compute_all(INPUTS)
    poisons = compute_poison_variants(INPUTS, correct)
    steps = build_steps(correct)

    gt = {
        "case_id": INPUTS["case_id"],
        "scenario": INPUTS["scenario"],
        "n_steps": len(steps),
        "execution_order": [s["equation_id"] for s in steps],
        "inputs": {
            "weights": INPUTS["weights"],
            "asset_names": INPUTS["asset_names"],
            "true_factor_betas": INPUTS["true_factor_betas"],
            "annualized_means": _r(correct["ann_means"]),
            "annualized_vols": _r(correct["ann_vols"]),
            "sample_correlation": correct["sample_corr"],
            "risk_free_rate": INPUTS["risk_free_rate"],
            "benchmark_ann_return": _r(correct["bm_ret_ann"]),
            "benchmark_ann_vol": _r(correct["bm_vol_ann"]),
            "MAR": INPUTS["mar"],
            "trading_days": TRADING_DAYS,
            "breadth": INPUTS["breadth"],
            "portfolio_ann_return": _r(correct["port_ret_ann"]),
            "portfolio_ann_vol": _r(correct["port_vol_ann"]),
            "cagr": _r(correct["cagr"]),
        },
        "steps": steps,
        "poison_variants": poisons,
        "derived_checks": {
            "weights_sum_to_one": {
                "expected": 1.0,
                "actual": round(sum(INPUTS["weights"]), 10),
            },
            "max_sharpe_weights_sum": {
                "expected": 1.0,
                "actual": round(sum(correct["max_sharpe_weights"]), 10),
            },
            "risk_parity_weights_sum": {
                "expected": 1.0,
                "actual": round(sum(correct["risk_parity_weights"]), 10),
            },
            "bro_weights_sum": {
                "expected": 1.0,
                "actual": round(sum(correct["benchmark_rel_weights"]), 10),
            },
            "omega_equals_profit_factor_at_mar_zero": {
                "omega": _r(correct["omega_ratio"]),
                "profit_factor": _r(correct["profit_factor"]),
                "note": "Omega(τ=0) = profit factor by construction",
            },
        },
    }

    CASE_DIR.mkdir(parents=True, exist_ok=True)
    out_path = CASE_DIR / "ground_truth.json"
    out_path.write_text(json.dumps(gt, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Ground truth written to {out_path}")
    print(f"  Steps:           {len(steps)}")
    print(f"  Poison variants: {len(poisons)}")
    print()

    print("=== Key GT Values ===")
    for s in steps:
        out = s["output"]
        num = s["step_number"]
        name = s["step_name"]
        if isinstance(out, dict):
            for k, v in out.items():
                print(f"  Step {num:2d}  {name:35s}  {k}: {v}")
        else:
            print(f"  Step {num:2d}  {name:35s}  {out}")

    print()
    print("=== Poison Variants (should differ from GT) ===")
    for pv in poisons:
        wv = pv["wrong_value"]
        cv = pv["correct_value"]
        if isinstance(wv, (int, float)) and isinstance(cv, (int, float)):
            denom = max(abs(cv), 1e-10)
            pct = abs(wv - cv) / denom * 100
            print(
                f"  {pv['id']:35s}  wrong={wv:>12.6f}  "
                f"correct={cv:>12.6f}  diff={pct:.1f}%"
            )
        else:
            print(f"  {pv['id']:35s}  wrong={wv}  correct={cv}")


if __name__ == "__main__":
    main()
