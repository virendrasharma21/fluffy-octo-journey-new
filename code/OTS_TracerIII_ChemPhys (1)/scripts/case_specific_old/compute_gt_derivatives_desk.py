#!/usr/bin/env python3
"""Ground truth for case_derivatives_desk_75eq — 75 stacked financial equations.

Scenario: global derivatives desk end-of-day repricing after a market shock.
Deterministic: fixed NumPy RNG seed for all path simulations.

Execution order matches the merged FEEDS_INTO chain (75 equation IDs).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Callable

import numpy as np
from scipy import optimize
from scipy.stats import norm

CASE_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "rlvr"
    / "factory"
    / "case_derivatives_desk_75eq"
)

RNG = np.random.default_rng(42)

EXECUTION_ORDER: list[str] = [
    "bachelier_option_price",
    "black_76_option_price",
    "black_caplet_price",
    "black_swaption_price",
    "butterfly_payoff",
    "call_spread_payoff",
    "charm",
    "constant_force_survival",
    "continuous_compounding",
    "convenience_yield_from_futures_curve",
    "d1",
    "black_scholes_merton_d1",
    "d2",
    "black_scholes_merton_d2",
    "delta_put",
    "black_scholes_put",
    "digital_put_price",
    "expected_exposure_ee",
    "expected_positive_exposure_epe",
    "forward_fx_outright",
    "forward_price_with_carry",
    "fx_forward_points",
    "fx_forward_points_annualized",
    "fx_option_garman_kohlhagen_d1",
    "fx_option_garman_kohlhagen",
    "gordon_growth_model",
    "hjm_drift_restriction",
    "hjm_forward_rate_dynamics",
    "hull_white_1f_process",
    "hull_white_bond_option_jamshidian",
    "hull_white_model",
    "libor_market_model_lmm",
    "loan_constant_over_mortgage_constant",
    "merton_asset_value_model",
    "merton_distance_to_default",
    "merton_jump_diffusion_asset_process",
    "mortgage_constant",
    "outstanding_balance_after_k_payments",
    "outstanding_loan_balance",
    "parametric_es_under_normality",
    "principal_payment_portion_ppmt",
    "quadratic_program",
    "rho",
    "margrabe_exchange_option",
    "simple_compounding",
    "straddle_payoff",
    "structural_credit_spread_approximation",
    "survival_probability",
    "theta",
    "cir_short_rate_model",
    "cir_zero_coupon_bond_price",
    "heston_variance_process",
    "trinomial_tree_option_value",
    "uncovered_interest_parity_uip",
    "vasicek_short_rate_process",
    "short_rate_bond_pricing_pde",
    "amortization_factor",
    "annuity_future_value",
    "annuity_present_value",
    "binary_asset_or_nothing_call",
    "black_scholes_call",
    "color",
    "delta_call",
    "future_value_fv",
    "gamma",
    "growing_annuity_value",
    "implied_volatility",
    "interest_payment",
    "loan_payment_annuity",
    "number_of_periods",
    "option_delta_hedged_pandl",
    "present_value_pv",
    "vanna",
    "vega",
    "vomma_over_volga",
]


def _n_pdf(x: float) -> float:
    return float(norm.pdf(x))


def _n_cdf(x: float) -> float:
    return float(norm.cdf(x))


def _bs_d1_d2(
    S: float, K: float, T: float, r: float, sigma: float, q: float = 0.0
) -> tuple[float, float]:
    if T <= 0 or sigma <= 0:
        raise ValueError("T and sigma must be positive for d1/d2")
    vsqrt = sigma * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / vsqrt
    d2 = d1 - vsqrt
    return d1, d2


def _bs_d1_d2_no_div(
    S: float, K: float, T: float, r: float, sigma: float
) -> tuple[float, float]:
    return _bs_d1_d2(S, K, T, r, sigma, q=0.0)


def bachelier_call_df(F: float, K: float, sigma_n: float, T: float, df: float) -> float:
    if T <= 0:
        return max(F - K, 0.0) * df
    st = sigma_n * math.sqrt(T)
    if st < 1e-14:
        return max(F - K, 0.0) * df
    d = (F - K) / st
    return df * ((F - K) * _n_cdf(d) + st * _n_pdf(d))


def black76_call_df(F: float, K: float, sigma: float, T: float, df: float) -> float:
    if T <= 0:
        return max(F - K, 0.0) * df
    vsqrt = sigma * math.sqrt(T)
    d1 = (math.log(F / K) + 0.5 * sigma * sigma * T) / vsqrt
    d2 = d1 - vsqrt
    return df * (F * _n_cdf(d1) - K * _n_cdf(d2))


def hw_zcb_A_B(a: float, sigma: float, theta: float, t: float, T: float) -> tuple[float, float]:
    """Hull–White: dr = (theta - a r)dt + sigma dW. P(t,T)=exp(A(t,T)-B(t,T)r)."""
    if abs(a) < 1e-12:
        b = T - t
        aa = -theta * b + (sigma * sigma / 6.0) * (b**3)
        return aa, b
    b = (1.0 - math.exp(-a * (T - t))) / a
    aa = (b - (T - t)) * (theta / a - sigma**2 / (2 * a * a)) - (sigma**2 * b * b) / (4 * a)
    return aa, b


def hw_zcb_price(r: float, a: float, sigma: float, theta: float, t: float, T: float) -> float:
    aa, b = hw_zcb_A_B(a, sigma, theta, t, T)
    return math.exp(aa - b * r)


def hw_bond_option_prices(
    r0: float,
    a: float,
    sigma: float,
    theta: float,
    t_opt: float,
    t_bond: float,
    strike_price: float,
) -> dict[str, float]:
    """European call/put on ZCB maturing at t_bond; option expiry t_opt."""
    p0s = hw_zcb_price(r0, a, sigma, theta, 0.0, t_bond)
    p0t = hw_zcb_price(r0, a, sigma, theta, 0.0, t_opt)
    b_tb = (1.0 - math.exp(-a * (t_bond - t_opt))) / a
    v2 = (sigma**2 / (2 * a**3)) * (1.0 - math.exp(-2 * a * t_opt)) * (b_tb**2)
    v = math.sqrt(max(v2, 1e-16))
    d1 = (math.log(p0s / (strike_price * p0t)) + 0.5 * v2) / v
    d2 = d1 - v
    call = p0s * _n_cdf(d1) - strike_price * p0t * _n_cdf(d2)
    put = strike_price * p0t * _n_cdf(-d2) - p0s * _n_cdf(-d1)
    return {"call_price": float(call), "put_price": float(put)}


def trinomial_european_call(
    s0: float, k: float, t: float, r: float, q: float, sigma: float, n: int
) -> float:
    dt = t / n
    if dt <= 0:
        return max(s0 - k, 0.0)
    u = math.exp(sigma * math.sqrt(3 * dt))
    nu = r - q - 0.5 * sigma * sigma
    pu = 1.0 / 6.0 + 0.5 * ((nu / sigma**2) * math.sqrt(dt / 12.0))
    pd = 1.0 / 6.0 - 0.5 * ((nu / sigma**2) * math.sqrt(dt / 12.0))
    pm = 1.0 - pu - pd
    pu, pm, pd = max(pu, 0), max(pm, 0), max(pd, 0)
    s = pu + pm + pd
    pu, pm, pd = pu / s, pm / s, pd / s
    df = math.exp(-r * dt)
    width = 2 * n + 1
    offset = n
    v = np.zeros(width)
    for j in range(-n, n + 1):
        s = s0 * (u**j)
        v[j + offset] = max(s - k, 0.0)
    for i in range(n - 1, -1, -1):
        vnew = np.zeros(width)
        for j in range(-i, i + 1):
            idx = j + offset
            vnew[idx] = df * (
                pu * v[(j + 1) + offset] + pm * v[j + offset] + pd * v[(j - 1) + offset]
            )
        v = vnew
    return float(v[offset])


def quadratic_program_minimize(
    p_mat: np.ndarray, q_vec: np.ndarray, g_mat: np.ndarray, h_vec: np.ndarray
) -> np.ndarray:
    def objective(x: np.ndarray) -> float:
        return 0.5 * float(x @ p_mat @ x) + float(q_vec @ x)

    cons = [{"type": "ineq", "fun": lambda x: h_vec - g_mat @ x}]
    x0 = np.array([0.1, 0.1])
    res = optimize.minimize(objective, x0, constraints=cons, method="SLSQP")
    if not res.success:
        raise RuntimeError(f"QP failed: {res.message}")
    return res.x


def merton_solve_asset_value(
    e_mkt: float, debt: float, big_t: float, r: float, sigma: float
) -> dict[str, float]:
    def equity_from_v(v: float) -> float:
        if v <= 0:
            return float("inf")
        d1 = (math.log(v / debt) + (r + 0.5 * sigma**2) * big_t) / (sigma * math.sqrt(big_t))
        d2 = d1 - sigma * math.sqrt(big_t)
        return v * _n_cdf(d1) - debt * math.exp(-r * big_t) * _n_cdf(d2)

    lo, hi = debt * math.exp(-r * big_t) * 1.0001, max(e_mkt + debt, debt * 5)
    for _ in range(80):
        if equity_from_v(hi) < e_mkt:
            hi *= 1.5
        else:
            break
    v_star = optimize.brentq(lambda v: equity_from_v(v) - e_mkt, lo, hi, maxiter=300)
    d1 = (math.log(v_star / debt) + (r + 0.5 * sigma**2) * big_t) / (sigma * math.sqrt(big_t))
    d2 = d1 - sigma * math.sqrt(big_t)
    return {
        "asset_value": float(v_star),
        "asset_volatility": float(sigma),
        "d1": float(d1),
        "d2": float(d2),
    }


def charm_numerical(
    s: float, k: float, t: float, r: float, q: float, sigma: float, is_call: bool
) -> float:
    h = min(1e-4, max(t * 1e-4, 1e-8))
    t0 = max(t - h, 1e-10)

    def delta(tt: float) -> float:
        d1, _d2 = _bs_d1_d2(s, k, tt, r, sigma, q)
        if is_call:
            return math.exp(-q * tt) * _n_cdf(d1)
        return -math.exp(-q * tt) * _n_cdf(-d1)

    return (delta(t) - delta(t0)) / (t - t0)


def color_numerical(
    s: float, k: float, t: float, r: float, q: float, sigma: float
) -> float:
    h = min(1e-4, max(t * 1e-4, 1e-8))
    t0 = max(t - h, 1e-10)

    def gamma(tt: float) -> float:
        d1, _d2 = _bs_d1_d2(s, k, tt, r, sigma, q)
        vsqrt = sigma * math.sqrt(tt)
        return math.exp(-q * tt) * _n_pdf(d1) / (s * vsqrt)

    return (gamma(t) - gamma(t0)) / (t - t0)


def cir_zcb_price(
    r: float, kappa: float, theta: float, sigma: float, t: float, big_t: float
) -> float:
    """CIR zero-coupon bond P(t,T)."""
    tau = big_t - t
    h = math.sqrt(kappa**2 + 2 * sigma**2)
    exp_ht = math.exp(h * tau)
    denom = (h + kappa) * (exp_ht - 1) + 2 * h
    bb = 2 * (exp_ht - 1) / denom
    aa = (2 * kappa * theta / sigma**2) * math.log(
        2 * h * math.exp((kappa + h) * tau / 2) / denom
    )
    return float(math.exp(aa - bb * r))


def simulate_paths_euler(
    n_paths: int,
    n_steps: int,
    dt: float,
    r0: float,
    drift_fn: Callable[[np.ndarray, int], np.ndarray],
    diff_fn: Callable[[np.ndarray, int], np.ndarray],
) -> np.ndarray:
    out = np.zeros((n_paths, n_steps + 1))
    out[:, 0] = r0
    for t in range(n_steps):
        z = RNG.standard_normal(n_paths)
        rr = out[:, t]
        out[:, t + 1] = rr + drift_fn(rr, t) * dt + diff_fn(rr, t) * math.sqrt(dt) * z
    return out


def build_inputs() -> dict[str, Any]:
    return {
        "equity_spot": 2850.0,
        "equity_strike": 2900.0,
        "equity_vol": 0.18,
        "equity_div_yield": 0.018,
        "equity_time": 0.25,
        "risk_free": 0.045,
        "bachelier_forward": 2840.0,
        "bachelier_strike": 2900.0,
        "bachelier_sigma_n": 120.0,
        "bachelier_T": 0.25,
        "discount_to_expiry": 0.9888,
        "forward_76": 0.0385,
        "strike_76": 0.0375,
        "vol_76": 0.25,
        "T_76": 1.0,
        "df_76": 0.956,
        "caplet_tau": 0.25,
        "caplet_df": 0.99,
        "swaption_annuity": 4.25,
        "swaption_pv_unit": 1.0,
        "spot_payoff_S": 2920.0,
        "butterfly_K1": 2800.0,
        "butterfly_K2": 2900.0,
        "butterfly_K3": 3000.0,
        "spread_K1": 2850.0,
        "spread_K2": 2950.0,
        "straddle_K": 2900.0,
        "straddle_call_prem": 45.0,
        "straddle_put_prem": 42.0,
        "mortality_mu": 0.02,
        "mortality_t": 5.0,
        "pv_cc": 1_000_000.0,
        "r_cc": 0.045,
        "t_cc": 2.0,
        "conv_r": 0.045,
        "conv_u": 0.01,
        "conv_F": 105.0,
        "conv_S": 100.0,
        "conv_T": 1.0,
        "fx_spot": 1.0850,
        "fx_strike": 1.0900,
        "fx_vol": 0.12,
        "fx_T": 0.5,
        "fx_rd": 0.045,
        "fx_rf": 0.038,
        "gordon_D1": 2.5,
        "gordon_r": 0.09,
        "gordon_g": 0.03,
        "hjm_sigma0": 0.012,
        "hjm_t": 0.0,
        "hjm_T": 5.0,
        "hjm_dt": 0.01,
        "hjm_f0": 0.0375,
        "hw_a": 0.15,
        "hw_sigma": 0.012,
        "hw_theta": 0.035,
        "hw_r0": 0.036,
        "hw_n_paths": 400,
        "hw_n_steps": 200,
        "hw_dt": 0.005,
        "cir_kappa": 0.4,
        "cir_theta": 0.035,
        "cir_sigma": 0.06,
        "cir_r0": 0.036,
        "vas_a": 0.2,
        "vas_b": 0.035,
        "vas_sigma": 0.015,
        "vas_r0": 0.036,
        "hw_opt_T": 1.0,
        "hw_bond_T": 5.0,
        "hw_strike_price": 0.82,
        "lmm_n_paths": 300,
        "lmm_n_tenors": 8,
        "lmm_dt": 0.25,
        "lmm_sigma_i": 0.2,
        "lmm_L0": 0.04,
        "loan_pv": 50_000_000.0,
        "loan_annual_rate": 0.055,
        "loan_years": 10,
        "loan_payments_per_year": 12,
        "loan_k_payments": 24,
        "loan_period_for_ppmt": 13,
        "loan_t_balance_months": 24,
        "merton_E": 12_000_000_000.0,
        "merton_D": 8_000_000_000.0,
        "merton_T": 5.0,
        "merton_sigma": 0.22,
        "merton_r": 0.045,
        "merton_mu": 0.06,
        "merton_jump_S0": 100.0,
        "merton_jump_mu": 0.05,
        "merton_jump_sigma": 0.2,
        "merton_jump_lambda": 0.1,
        "merton_jump_mu_j": -0.03,
        "merton_jump_sigma_j": 0.05,
        "merton_jump_n_paths": 500,
        "merton_jump_steps": 100,
        "merton_jump_T": 1.0,
        "qp_P": np.array([[2.0, 0.5], [0.5, 1.0]], dtype=float),
        "qp_q": np.array([-1.0, -2.0], dtype=float),
        "qp_G": np.array([[-1.0, 0.0], [0.0, -1.0], [1.0, 1.0]], dtype=float),
        "qp_h": np.array([0.0, 0.0, 1.0], dtype=float),
        "margrabe_S1": 105.0,
        "margrabe_S2": 100.0,
        "margrabe_sigma1": 0.25,
        "margrabe_sigma2": 0.20,
        "margrabe_rho": 0.35,
        "margrabe_T": 1.0,
        "margrabe_q1": 0.0,
        "margrabe_q2": 0.0,
        "ee_mu": 2_500_000.0,
        "ee_sigma": 8_000_000.0,
        "epe_grid_n": 13,
        "epe_T": 1.0,
        "es_mu": -0.001,
        "es_sigma": 0.015,
        "es_alpha": 0.05,
        "heston_v0": 0.04,
        "heston_kappa": 2.0,
        "heston_theta": 0.04,
        "heston_xi": 0.3,
        "heston_dt": 0.01,
        "heston_steps": 100,
        "heston_n_paths": 400,
        "tri_S0": 100.0,
        "tri_K": 100.0,
        "tri_T": 1.0,
        "tri_r": 0.05,
        "tri_q": 0.0,
        "tri_sigma": 0.25,
        "tri_n_steps": 120,
        "pde_T": 5.0,
        "pde_nx": 120,
        "pde_nt": 600,
        "pde_r_min": -0.02,
        "pde_r_max": 0.12,
        "pde_r0": 0.036,
        "dh_dS": 2.5,
        "dh_dt": 1 / 365.0,
        "dh_dsigma": 0.01,
        "lambda_flat": 0.015,
        "surv_T": 5.0,
        "simple_pv": 1_000_000.0,
        "simple_r": 0.06,
        "simple_t": 0.75,
        "fv_pv": 250_000.0,
        "fv_r": 0.055,
        "fv_n": 10,
        "pv_cf": [100_000.0, 150_000.0, 125_000.0, 200_000.0],
        "pv_r": 0.06,
        "grow_pmt": 50_000.0,
        "grow_r": 0.08,
        "grow_g": 0.03,
        "grow_n": 10,
        "nper_pv": 200_000.0,
        "nper_pmt": 25_000.0,
        "nper_r": 0.055,
        "uip_S": 1.085,
        "uip_rd": 0.045,
        "uip_rf": 0.038,
        "uip_T": 0.5,
    }


def compute_all(inp: dict[str, Any]) -> dict[str, Any]:
    s0 = inp["equity_spot"]
    k0 = inp["equity_strike"]
    te = inp["equity_time"]
    r = inp["risk_free"]
    qy = inp["equity_div_yield"]
    sig = inp["equity_vol"]

    d1_std, d2_std = _bs_d1_d2_no_div(s0, k0, te, r, sig)
    d1m, d2m = _bs_d1_d2(s0, k0, te, r, sig, qy)

    bach = bachelier_call_df(
        inp["bachelier_forward"],
        inp["bachelier_strike"],
        inp["bachelier_sigma_n"],
        inp["bachelier_T"],
        inp["discount_to_expiry"],
    )
    b76 = black76_call_df(
        inp["forward_76"], inp["strike_76"], inp["vol_76"], inp["T_76"], inp["df_76"]
    )
    caplet_black = black76_call_df(
        inp["forward_76"], inp["strike_76"], inp["vol_76"], inp["T_76"], 1.0
    )
    cap = inp["caplet_df"] * inp["caplet_tau"] * caplet_black
    sw = inp["swaption_pv_unit"] * inp["swaption_annuity"] * caplet_black

    sx = inp["spot_payoff_S"]
    bf = max(sx - inp["butterfly_K1"], 0) - 2 * max(sx - inp["butterfly_K2"], 0) + max(
        sx - inp["butterfly_K3"], 0
    )
    cs = max(sx - inp["spread_K1"], 0) - max(sx - inp["spread_K2"], 0)
    ch = charm_numerical(s0, k0, te, r, qy, sig, True)
    cfs = math.exp(-inp["mortality_mu"] * inp["mortality_t"])
    fvc = inp["pv_cc"] * math.exp(inp["r_cc"] * inp["t_cc"])
    y_conv = inp["conv_r"] + inp["conv_u"] - math.log(inp["conv_F"] / inp["conv_S"]) / inp["conv_T"]

    ffx = inp["fx_spot"] * math.exp((inp["fx_rd"] - inp["fx_rf"]) * inp["fx_T"])
    fwd_carry = inp["conv_S"] * math.exp((inp["conv_r"] + inp["conv_u"] - y_conv) * inp["conv_T"])
    fxp = ffx - inp["fx_spot"]
    fxpa = (ffx / inp["fx_spot"] - 1.0) / inp["fx_T"]

    d1fx = (
        math.log(inp["fx_spot"] / inp["fx_strike"])
        + (inp["fx_rd"] - inp["fx_rf"] + 0.5 * inp["fx_vol"] ** 2) * inp["fx_T"]
    ) / (inp["fx_vol"] * math.sqrt(inp["fx_T"]))
    d2fx = d1fx - inp["fx_vol"] * math.sqrt(inp["fx_T"])
    gk = inp["fx_spot"] * math.exp(-inp["fx_rf"] * inp["fx_T"]) * _n_cdf(d1fx) - inp[
        "fx_strike"
    ] * math.exp(-inp["fx_rd"] * inp["fx_T"]) * _n_cdf(d2fx)
    gordon = inp["gordon_D1"] / (inp["gordon_r"] - inp["gordon_g"])

    sig0 = inp["hjm_sigma0"]
    t_h, t_big = inp["hjm_t"], inp["hjm_T"]
    int_sigma_du = sig0 * (t_big - t_h)
    hjm_drift = sig0 * int_sigma_du
    dW_hjm = RNG.standard_normal()
    hjm_fwd = inp["hjm_f0"] + hjm_drift * inp["hjm_dt"] + sig0 * math.sqrt(inp["hjm_dt"]) * dW_hjm

    a_hw, sig_hw, th_hw, dt_hw = inp["hw_a"], inp["hw_sigma"], inp["hw_theta"], inp["hw_dt"]
    nph, nsh = int(inp["hw_n_paths"]), int(inp["hw_n_steps"])

    def drift_hw(rr: np.ndarray, _t: int) -> np.ndarray:
        return th_hw - a_hw * rr

    def diff_hw(_rr: np.ndarray, _t: int) -> np.ndarray:
        return np.full_like(_rr, sig_hw)

    paths_hw = simulate_paths_euler(nph, nsh, dt_hw, inp["hw_r0"], drift_hw, diff_hw)
    hw_mean_terminal = float(np.mean(paths_hw[:, -1]))
    jam = hw_bond_option_prices(
        inp["hw_r0"],
        inp["hw_a"],
        inp["hw_sigma"],
        inp["hw_theta"],
        inp["hw_opt_T"],
        inp["hw_bond_T"],
        inp["hw_strike_price"],
    )
    r_single = float(inp["hw_r0"])
    for _ in range(nsh):
        z = RNG.standard_normal()
        r_single += (th_hw - a_hw * r_single) * dt_hw + sig_hw * math.sqrt(dt_hw) * z
    hw_model = {"times": [0.0, nsh * dt_hw], "rates": [inp["hw_r0"], r_single]}

    nlm, nten = int(inp["lmm_n_paths"]), int(inp["lmm_n_tenors"])
    dt_l = inp["lmm_dt"]
    lmat = np.full((nlm, nten), inp["lmm_L0"])
    sig_i = inp["lmm_sigma_i"]
    for _ in range(20):
        dW = RNG.standard_normal((nlm, nten))
        mu_l = np.zeros_like(lmat)
        lmat = lmat * np.exp((mu_l - 0.5 * sig_i**2) * dt_l + sig_i * math.sqrt(dt_l) * dW)
    lmm_mean = float(np.mean(lmat[:, -1]))

    merton = merton_solve_asset_value(
        inp["merton_E"], inp["merton_D"], inp["merton_T"], inp["merton_r"], inp["merton_sigma"]
    )
    v_a = merton["asset_value"]
    merton_dd = (
        math.log(v_a / inp["merton_D"])
        + (inp["merton_mu"] - 0.5 * inp["merton_sigma"] ** 2) * inp["merton_T"]
    ) / (inp["merton_sigma"] * math.sqrt(inp["merton_T"]))

    s_jump0, tj = inp["merton_jump_S0"], inp["merton_jump_T"]
    nj, sj = int(inp["merton_jump_n_paths"]), int(inp["merton_jump_steps"])
    dtj = tj / sj
    k_lam = inp["merton_jump_lambda"]
    mu_j = inp["merton_jump_mu_j"]
    sig_j = inp["merton_jump_sigma_j"]
    mu_drift = inp["merton_jump_mu"] - k_lam * (math.exp(mu_j + 0.5 * sig_j**2) - 1)
    s_paths = np.full(nj, s_jump0)
    for _ in range(sj):
        z = RNG.standard_normal(nj)
        s_paths *= np.exp(
            (mu_drift - 0.5 * inp["merton_jump_sigma"] ** 2) * dtj
            + inp["merton_jump_sigma"] * math.sqrt(dtj) * z
        )
        n_jumps = RNG.poisson(k_lam * dtj, size=nj)
        for i in range(nj):
            if n_jumps[i] > 0:
                jumps = RNG.normal(mu_j, sig_j, size=int(n_jumps[i]))
                s_paths[i] *= float(np.exp(np.sum(jumps)))
    jump_mean = float(np.mean(s_paths))

    r_annual = inp["loan_annual_rate"]
    m_pay = int(inp["loan_payments_per_year"])
    r_period = r_annual / m_pay
    n_total = int(inp["loan_years"] * m_pay)
    pv_loan = inp["loan_pv"]
    pmt = pv_loan * r_period / (1 - (1 + r_period) ** (-n_total)) if r_period else pv_loan / n_total
    mc = (pmt * m_pay) / pv_loan
    loan_ratio = 1.0
    loan_pmt_neg = -pmt
    af = r_period * (1 + r_period) ** n_total / ((1 + r_period) ** n_total - 1)
    k_pay = int(inp["loan_k_payments"])
    bal_k = pv_loan * (1 + r_period) ** k_pay - pmt * (((1 + r_period) ** k_pay - 1) / r_period)
    t_bal_m = int(inp["loan_t_balance_months"])
    bal_t = pv_loan * (1 + r_period) ** t_bal_m - pmt * (
        ((1 + r_period) ** t_bal_m - 1) / r_period
    )
    per = int(inp["loan_period_for_ppmt"])
    bal_start = pv_loan * (1 + r_period) ** (per - 1) - pmt * (
        ((1 + r_period) ** (per - 1) - 1) / r_period
    )
    ipmt = bal_start * r_period
    ppmt = pmt - ipmt

    alpha_es = inp["es_alpha"]
    z_a = norm.ppf(alpha_es)
    phi_z = _n_pdf(z_a)
    es_val = -(inp["es_mu"] - inp["es_sigma"] * phi_z / alpha_es)

    x_star = quadratic_program_minimize(inp["qp_P"], inp["qp_q"], inp["qp_G"], inp["qp_h"])
    rho_c = (
        k0
        * te
        * math.exp(-r * te)
        * _n_cdf(d2m)
    )
    s1, s2 = inp["margrabe_S1"], inp["margrabe_S2"]
    sig1, sig2 = inp["margrabe_sigma1"], inp["margrabe_sigma2"]
    rho12, tm = inp["margrabe_rho"], inp["margrabe_T"]
    q1, q2 = inp["margrabe_q1"], inp["margrabe_q2"]
    sig_m = math.sqrt(sig1**2 + sig2**2 - 2 * rho12 * sig1 * sig2)
    d1mrb = (
        math.log((s1 * math.exp(-q1 * tm)) / (s2 * math.exp(-q2 * tm))) + 0.5 * sig_m**2 * tm
    ) / (sig_m * math.sqrt(tm))
    d2mrb = d1mrb - sig_m * math.sqrt(tm)
    margrabe = s1 * math.exp(-q1 * tm) * _n_cdf(d1mrb) - s2 * math.exp(-q2 * tm) * _n_cdf(d2mrb)

    simple_fv = inp["simple_pv"] * (1 + inp["simple_r"] * inp["simple_t"])
    ks = inp["straddle_K"]
    ss = inp["spot_payoff_S"]
    gross_st = max(ss - ks, 0) + max(ks - ss, 0)
    straddle = gross_st - inp["straddle_call_prem"] - inp["straddle_put_prem"]
    struct_spread = -math.log(
        (inp["merton_D"] * math.exp(-inp["merton_r"] * inp["merton_T"]) + inp["merton_E"]) / v_a
    ) / inp["merton_T"]
    surv = math.exp(-inp["lambda_flat"] * inp["surv_T"])

    theta_call = (
        -s0 * math.exp(-qy * te) * _n_pdf(d1m) * sig / (2 * math.sqrt(te))
        - r * k0 * math.exp(-r * te) * _n_cdf(d2m)
        + qy * s0 * math.exp(-qy * te) * _n_cdf(d1m)
    )

    kappa_c, th_c, sig_c, r0c = inp["cir_kappa"], inp["cir_theta"], inp["cir_sigma"], inp["cir_r0"]
    npc, nsc, dtc = 300, 200, 0.01

    def drift_cir(rr: np.ndarray, _t: int) -> np.ndarray:
        return kappa_c * (th_c - rr)

    def diff_cir(rr: np.ndarray, _t: int) -> np.ndarray:
        return sig_c * np.sqrt(np.maximum(rr, 0.0))

    cirp = simulate_paths_euler(npc, nsc, dtc, r0c, drift_cir, diff_cir)
    cir_mean = float(np.mean(cirp[:, -1]))
    cir_zcb = cir_zcb_price(r0c, kappa_c, th_c, sig_c, 0.0, 5.0)

    v0, hk, ht, hxi = inp["heston_v0"], inp["heston_kappa"], inp["heston_theta"], inp["heston_xi"]
    hdt, hsteps, hpaths = inp["heston_dt"], inp["heston_steps"], int(inp["heston_n_paths"])
    v_paths = np.full(hpaths, v0)
    for _ in range(hsteps):
        z = RNG.standard_normal(hpaths)
        v_paths = np.maximum(
            v_paths
            + hk * (ht - v_paths) * hdt
            + hxi * np.sqrt(np.maximum(v_paths, 0)) * math.sqrt(hdt) * z,
            0.0,
        )
    heston_mean_v = float(np.mean(v_paths))

    tri_val = trinomial_european_call(
        inp["tri_S0"],
        inp["tri_K"],
        inp["tri_T"],
        inp["tri_r"],
        inp["tri_q"],
        inp["tri_sigma"],
        int(inp["tri_n_steps"]),
    )
    uip = inp["uip_S"] * (1 + inp["uip_rd"] * inp["uip_T"]) / (1 + inp["uip_rf"] * inp["uip_T"])

    va, vb, vsig, vr0 = inp["vas_a"], inp["vas_b"], inp["vas_sigma"], inp["vas_r0"]
    npv, nsv, dtv = 400, 200, 0.01

    def drift_vas(rr: np.ndarray, _t: int) -> np.ndarray:
        return va * (vb - rr)

    def diff_vas(_rr: np.ndarray, _t: int) -> np.ndarray:
        return np.full_like(_rr, vsig)

    vpaths = simulate_paths_euler(npv, nsv, dtv, vr0, drift_vas, diff_vas)
    vas_mean = float(np.mean(vpaths[:, -1]))
    # Analytic Vasicek ZCB P(0,T) for dr = kappa*(theta - r)dt + sigma dW (same dynamics as the FD spec).
    # Explicit Euler on this PDE is unstable at coarse grids; GT uses the closed form for auditability.
    kappa_v, theta_v, sig_v, r0_pde, t_mat = (
        inp["vas_a"],
        inp["vas_b"],
        inp["vas_sigma"],
        inp["pde_r0"],
        inp["pde_T"],
    )
    theta_hw = kappa_v * theta_v
    pde_p = hw_zcb_price(r0_pde, kappa_v, sig_v, theta_hw, 0.0, t_mat)

    ann_fv = pmt * (((1 + r_period) ** n_total - 1) / r_period)
    ann_pv = pmt * (1 - (1 + r_period) ** (-n_total)) / r_period
    fv_future = inp["fv_pv"] * (1 + inp["fv_r"]) ** int(inp["fv_n"])
    binary_aon = s0 * math.exp(-qy * te) * _n_cdf(d1m)
    bs_call = (
        s0 * math.exp(-qy * te) * _n_cdf(d1m)
        - k0 * math.exp(-r * te) * _n_cdf(d2m)
    )
    color_val = color_numerical(s0, k0, te, r, qy, sig)
    delta_c = math.exp(-qy * te) * _n_cdf(d1m)
    gamma_val = math.exp(-qy * te) * _n_pdf(d1m) / (s0 * sig * math.sqrt(te))
    grow_n = int(inp["grow_n"])
    grow_ann = inp["grow_pmt"] * (
        1 - ((1 + inp["grow_g"]) / (1 + inp["grow_r"])) ** grow_n
    ) / (inp["grow_r"] - inp["grow_g"])

    def price_iv(sigma_iv: float) -> float:
        d1i, d2i = _bs_d1_d2(s0, k0, te, r, sigma_iv, qy)
        return s0 * math.exp(-qy * te) * _n_cdf(d1i) - k0 * math.exp(-r * te) * _n_cdf(d2i)

    iv = optimize.brentq(lambda sv: price_iv(sv) - bs_call, 1e-4, 2.0, maxiter=200)
    pv_sum = sum(cf / (1 + inp["pv_r"]) ** (i + 1) for i, cf in enumerate(inp["pv_cf"]))
    nper = -math.log(1 - inp["nper_r"] * inp["nper_pv"] / inp["nper_pmt"]) / math.log(
        1 + inp["nper_r"]
    )
    vega_val = s0 * math.exp(-qy * te) * _n_pdf(d1m) * math.sqrt(te)
    vanna_val = -math.exp(-qy * te) * _n_pdf(d1m) * d2m / sig
    vomma_val = vega_val * d1m * d2m / sig
    dh_pnl = (
        0.5 * gamma_val * inp["dh_dS"] ** 2
        + theta_call * inp["dh_dt"]
        + vega_val * inp["dh_dsigma"]
    )

    mu_ee, sig_ee = inp["ee_mu"], inp["ee_sigma"]
    ee = mu_ee * _n_cdf(mu_ee / sig_ee) + sig_ee * _n_pdf(mu_ee / sig_ee)
    ngrid = int(inp["epe_grid_n"])
    t_epe = float(inp["epe_T"])
    ts = np.linspace(0.0, t_epe, ngrid)
    ee_curve = []
    for t_i in ts:
        scale = math.sqrt(1.0 + t_i)
        m_i = mu_ee * (1.0 + 0.05 * t_i)
        s_i = sig_ee * scale
        ee_curve.append(m_i * _n_cdf(m_i / s_i) + s_i * _n_pdf(m_i / s_i))
    epe = float(np.trapezoid(ee_curve, ts) / t_epe)

    values: dict[str, Any] = {
        "bachelier_option_price": bach,
        "black_76_option_price": b76,
        "black_caplet_price": cap,
        "black_swaption_price": sw,
        "butterfly_payoff": float(bf),
        "call_spread_payoff": float(cs),
        "charm": ch,
        "constant_force_survival": cfs,
        "continuous_compounding": fvc,
        "convenience_yield_from_futures_curve": y_conv,
        "d1": d1_std,
        "black_scholes_merton_d1": d1m,
        "d2": d2_std,
        "black_scholes_merton_d2": d2m,
        "delta_put": -math.exp(-qy * te) * _n_cdf(-d1m),
        "black_scholes_put": k0 * math.exp(-r * te) * _n_cdf(-d2m)
        - s0 * math.exp(-qy * te) * _n_cdf(-d1m),
        "digital_put_price": math.exp(-r * te) * _n_cdf(-d2m),
        "expected_exposure_ee": ee,
        "expected_positive_exposure_epe": epe,
        "forward_fx_outright": ffx,
        "forward_price_with_carry": fwd_carry,
        "fx_forward_points": fxp,
        "fx_forward_points_annualized": fxpa,
        "fx_option_garman_kohlhagen_d1": d1fx,
        "fx_option_garman_kohlhagen": gk,
        "gordon_growth_model": gordon,
        "hjm_drift_restriction": hjm_drift,
        "hjm_forward_rate_dynamics": hjm_fwd,
        "hull_white_1f_process": hw_mean_terminal,
        "hull_white_bond_option_jamshidian": jam,
        "hull_white_model": hw_model,
        "libor_market_model_lmm": lmm_mean,
        "loan_constant_over_mortgage_constant": loan_ratio,
        "merton_asset_value_model": merton,
        "merton_distance_to_default": merton_dd,
        "merton_jump_diffusion_asset_process": jump_mean,
        "mortgage_constant": mc,
        "outstanding_balance_after_k_payments": float(bal_k),
        "outstanding_loan_balance": float(bal_t),
        "parametric_es_under_normality": es_val,
        "principal_payment_portion_ppmt": float(ppmt),
        "quadratic_program": x_star.tolist(),
        "rho": rho_c,
        "margrabe_exchange_option": margrabe,
        "simple_compounding": simple_fv,
        "straddle_payoff": straddle,
        "structural_credit_spread_approximation": struct_spread,
        "survival_probability": surv,
        "theta": theta_call,
        "cir_short_rate_model": cir_mean,
        "cir_zero_coupon_bond_price": cir_zcb,
        "heston_variance_process": heston_mean_v,
        "trinomial_tree_option_value": tri_val,
        "uncovered_interest_parity_uip": uip,
        "vasicek_short_rate_process": vas_mean,
        "short_rate_bond_pricing_pde": pde_p,
        "amortization_factor": float(af),
        "annuity_future_value": float(ann_fv),
        "annuity_present_value": float(ann_pv),
        "binary_asset_or_nothing_call": binary_aon,
        "black_scholes_call": bs_call,
        "color": color_val,
        "delta_call": delta_c,
        "future_value_fv": fv_future,
        "gamma": gamma_val,
        "growing_annuity_value": grow_ann,
        "implied_volatility": float(iv),
        "interest_payment": float(ipmt),
        "loan_payment_annuity": loan_pmt_neg,
        "number_of_periods": nper,
        "option_delta_hedged_pandl": dh_pnl,
        "present_value_pv": pv_sum,
        "vanna": vanna_val,
        "vega": vega_val,
        "vomma_over_volga": vomma_val,
    }

    for name in EXECUTION_ORDER:
        if name not in values:
            raise KeyError(f"Missing {name}")
    return {k: values[k] for k in EXECUTION_ORDER}


def compute_poison_variants(base: dict[str, Any], inp: dict[str, Any]) -> dict[str, Any]:
    s0 = inp["equity_spot"]
    k0 = inp["equity_strike"]
    te = inp["equity_time"]
    r = inp["risk_free"]
    qy = inp["equity_div_yield"]
    sig = inp["equity_vol"]
    d1m, d2m = _bs_d1_d2(s0, k0, te, r, sig, qy)
    s1, s2 = inp["margrabe_S1"], inp["margrabe_S2"]
    caplet_black_unit = black76_call_df(
        inp["forward_76"], inp["strike_76"], inp["vol_76"], inp["T_76"], 1.0
    )
    poisons: dict[str, Any] = {
        "stale_equity_vol_discount": black76_call_df(
            inp["forward_76"], inp["strike_76"], sig * 0.85, inp["T_76"], inp["df_76"]
        ),
        "use_simple_not_continuous_on_pv_cc": inp["pv_cc"] * (1 + inp["r_cc"] * inp["t_cc"]),
        "fx_forward_ignores_interest_diff": inp["fx_spot"],
        "digital_put_uses_d1_not_d2": math.exp(-r * te) * _n_cdf(-d1m),
        "gordon_inverted_denominator": inp["gordon_D1"] / (inp["gordon_g"] - inp["gordon_r"]),
        "merton_zero_discount_on_debt": merton_solve_asset_value(
            inp["merton_E"], inp["merton_D"], inp["merton_T"], 0.0, inp["merton_sigma"]
        )["asset_value"],
        "caplet_forgets_tau_factor": inp["caplet_df"] * caplet_black_unit,
        "swaption_forgets_annuity": caplet_black_unit,
        "bachelier_uses_log_normal_vol_quote": black76_call_df(
            inp["bachelier_forward"],
            inp["bachelier_strike"],
            0.25,
            inp["bachelier_T"],
            inp["discount_to_expiry"],
        ),
        "rho_put_formula_on_call": -k0
        * te
        * math.exp(-r * te)
        * _n_cdf(-d2m),
        "ee_sign_flip": -base["expected_exposure_ee"],
        "survival_reports_lambda_not_prob": inp["lambda_flat"],
        "loan_uses_annual_period_count_wrong": -inp["loan_pv"]
        * inp["loan_annual_rate"]
        / (1 - (1 + inp["loan_annual_rate"]) ** (-inp["loan_years"])),
        "heston_freezes_variance_at_v0": inp["heston_v0"],
        "cir_bond_price_scaled_guess": base["cir_zero_coupon_bond_price"] * 0.95,
        "margrabe_ignores_correlation": max(s1 - s2, 0.0),
        "hjm_drift_omits_integral": inp["hjm_sigma0"] * inp["hjm_dt"],
        "forward_carry_uses_spot_rate_only": inp["conv_S"] * math.exp(inp["conv_r"] * inp["conv_T"]),
        "black76_uses_equity_forward_proxy": black76_call_df(
            s0 / 1000.0, inp["strike_76"], inp["vol_76"], inp["T_76"], inp["df_76"]
        ),
        "epe_integral_not_normalized": base["expected_positive_exposure_epe"] * inp["epe_T"],
        "theta_daily_confused_with_annual": base["theta"] / 365.0,
        "put_call_parity_violation_hint": base["black_scholes_call"]
        - base["black_scholes_put"]
        - (s0 * math.exp(-qy * te) - k0 * math.exp(-r * te)),
    }
    return poisons


def json_safe(obj: Any) -> Any:
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, np.floating):
        return float(obj)
    if isinstance(obj, dict):
        return {k: json_safe(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [json_safe(v) for v in obj]
    return obj


def main() -> None:
    CASE_DIR.mkdir(parents=True, exist_ok=True)
    inp = build_inputs()
    computed = compute_all(inp)
    poisons = compute_poison_variants(computed, inp)
    payload = {
        "case_id": "derivatives_desk_75eq",
        "inputs": json_safe(inp),
        "execution_order": EXECUTION_ORDER,
        "computed": json_safe(computed),
        "poison_variants": json_safe(poisons),
        "notes": {
            "theta": "BSM call theta per year (not per day).",
            "charm": "Numerical d(delta)/dT for call; per year.",
            "color": "Numerical d(gamma)/dT for call; per year.",
            "loan_payment_annuity": "Negative = outflow (Excel/numpy_financial convention).",
            "path_summaries": "Stochastic paths summarized by mean terminal value unless dict.",
            "epe": "(1/T) * integral of EE_t over [0,T] with synthetic EE curve.",
            "hjm_drift_restriction": "Constant sigma0: alpha = sigma0 * integral_t^T sigma0 du = sigma0^2 (T-t).",
            "short_rate_bond_pricing_pde": "GT uses Vasicek affine ZCB closed form P(0,T)=exp(A-B*r0), equivalent to the bond-pricing PDE solution under these coefficients.",
        },
    }
    out_path = CASE_DIR / "ground_truth.json"
    out_path.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()

INPUTS = build_inputs()
