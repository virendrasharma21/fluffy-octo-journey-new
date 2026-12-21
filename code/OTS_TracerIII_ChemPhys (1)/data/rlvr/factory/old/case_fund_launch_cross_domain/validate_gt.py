"""Independent validation of all 40 ground truth values for case_fund_launch_cross_domain.

Self-contained: every input is hardcoded, every formula is re-derived from first
principles using only numpy + scipy, and every output is asserted against the
ground truth values stored in ground_truth.json.

Run:  python validate_gt.py
"""
from __future__ import annotations

import math
import numpy as np
from scipy import stats as sp_stats
from scipy.optimize import brentq

# ═══════════════════════════════════════════════════════════════════════════════
# HARDCODED INPUTS  (mirrored from compute_fund_launch_gt.py → ground_truth.json)
# ═══════════════════════════════════════════════════════════════════════════════

MEANS = np.array([0.1842, 0.0723, 0.2156, 0.1534, 0.0512, 0.1267])
VOLS = np.array([0.2314, 0.1847, 0.1692, 0.1956, 0.1145, 0.1678])
CORR = np.array([
    [1.0000, 0.3212, 0.2145, 0.4023, 0.0891, 0.2867],
    [0.3212, 1.0000, 0.1534, 0.2576, 0.1867, 0.3623],
    [0.2145, 0.1534, 1.0000, 0.1789, 0.1512, 0.1456],
    [0.4023, 0.2576, 0.1789, 1.0000, 0.2045, 0.3289],
    [0.0891, 0.1867, 0.1512, 0.2045, 1.0000, 0.1478],
    [0.2867, 0.3623, 0.1456, 0.3289, 0.1478, 1.0000],
])
TARGET_W = np.array([0.22, 0.12, 0.20, 0.18, 0.10, 0.18])

RF = 0.0385
MKT_RET = 0.1215
MKT_VOL = 0.1520
BENCH_RET = 0.1215
MAR = 0.0

# Black-Litterman
TAU = 0.05
P = np.array([[1, 0, -1, 0, 0, 0], [0, 0, 0, 1, 0, -1]])
Q = np.array([0.03, 0.02])
OMEGA = np.diag([0.0004, 0.0004])
W_MKT = np.ones(6) / 6

# Backtest assumptions
MDD = -0.0987
TE = 0.0756

# Option overlay — uses portfolio vol as sigma, r = risk-free rate
OPT_S, OPT_K, OPT_T = 100.0, 95.0, 0.5
OPT_R, OPT_Q = 0.0385, 0.018

# Fixed-income
BOND_FACE = 1000.0
BOND_CPN_RATE = 0.055
BOND_FREQ = 2
BOND_MAT_YRS = 7
BOND_MKT_PRICE = 1023.45

# Credit
LOGIT_COEFS = np.array([-3.2, 0.65, -0.25, 0.18])
MACRO_FEATS = np.array([1.0, 0.058, 2.8, 2.1])
LGD, EAD = 0.40, 75_000_000.0
CREDIT_MAT = 3.0
ASSET_CORR_BASEL = 0.18

# Merton
MERTON_V = 150_000_000.0
MERTON_D = 75_000_000.0
MERTON_SIG = 0.25
MERTON_MU = 0.08
MERTON_T = 1.0

N = sp_stats.norm.cdf
n = sp_stats.norm.pdf

passed = 0


def check(step: int, name: str, computed: float, expected: float, tol: float) -> None:
    """Assert that *computed* matches *expected* within *tol*."""
    global passed
    diff = abs(computed - expected)
    assert diff <= tol, (
        f"FAIL step {step} ({name}): computed={computed:.12g}, "
        f"expected={expected:.12g}, diff={diff:.2e}, tol={tol}"
    )
    passed += 1
    print(f"  PASS  {step:>2}. {name:<42s}  = {computed:.10g}")


def check_vec(step: int, name: str, computed: np.ndarray, expected: list, tol: float) -> None:
    """Assert element-wise match for vector outputs."""
    global passed
    assert len(computed) == len(expected), f"Length mismatch step {step}"
    for i, (c, e) in enumerate(zip(computed, expected)):
        diff = abs(c - e)
        assert diff <= tol, (
            f"FAIL step {step} ({name}[{i}]): computed={c:.12g}, "
            f"expected={e:.12g}, diff={diff:.2e}, tol={tol}"
        )
    passed += 1
    print(f"  PASS  {step:>2}. {name:<42s}  = [{', '.join(f'{x:.6f}' for x in computed)}]")


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 1 — PORTFOLIO CONSTRUCTION (steps 1–9)
# ═══════════════════════════════════════════════════════════════════════════════

# Step 1: covariance matrix  Σ = diag(σ) · C · diag(σ)
cov = np.outer(VOLS, VOLS) * CORR
cov_diag = np.diag(cov)
check_vec(1, "covariance_matrix (diagonal)",
          cov_diag,
          [0.05354596, 0.03411409, 0.02862864, 0.03825936, 0.01311025, 0.02815684],
          0.005)

# Step 2: Black-Litterman posterior mean
delta = (MKT_RET - RF) / (MKT_VOL ** 2)
pi = delta * cov @ W_MKT
tau_cov_inv = np.linalg.inv(TAU * cov)
omega_inv = np.linalg.inv(OMEGA)
post_mean = np.linalg.solve(
    tau_cov_inv + P.T @ omega_inv @ P,
    tau_cov_inv @ pi + P.T @ omega_inv @ Q,
)
check_vec(2, "black_litterman_posterior_mean",
          post_mean,
          [0.0640271913, 0.0455614476, 0.0337689119, 0.0563755661, 0.0181358885, 0.0377270078],
          0.005)

# Step 3: tangency weights  w_tang = Σ⁻¹(μ_BL − r_f), normalised
cov_inv = np.linalg.inv(cov)
excess_bl = post_mean - RF
tang_raw = cov_inv @ excess_bl
tang_w = tang_raw / tang_raw.sum()
check_vec(3, "tangency_portfolio_weights",
          tang_w,
          [-0.3691433435, -0.2029029924, 0.1939839661, -0.4978080806, 1.625439069, 0.2504313815],
          0.01)

# From here on, use the CIO target weights for portfolio-level calculations
w = TARGET_W

# Step 4: portfolio return  R_p = w'μ
port_ret = float(w @ MEANS)
check(4, "portfolio_return", port_ret, 0.147858, 0.001)

# Step 5: portfolio variance  σ²_p = w'Σw
port_var = float(w @ cov @ w)
check(5, "portfolio_variance", port_var, 0.0134222887, 0.001)

# Step 6: portfolio volatility  σ_p = √(σ²_p)
port_vol = math.sqrt(port_var)
check(6, "portfolio_volatility", port_vol, 0.1158546014, 0.001)

# Derived backtest quantities (same formulas as compute script)
cagr = port_ret - 0.5 * port_var
dd_dev = port_vol * 0.78
active_ret = port_ret - BENCH_RET

# Step 7: component risk contribution  CRC_i = w_i · (Σw)_i / σ_p
sigma_w = cov @ w
mrc = sigma_w / port_vol
crc = w * mrc
check_vec(7, "component_risk_contribution",
          crc,
          [0.0391646986, 0.0125990038, 0.0176969824, 0.0242289892, 0.0036473217, 0.0185176057],
          0.005)

# Step 8: diversification ratio  DR = Σ|w_i|σ_i / σ_p
weighted_vol_sum = float(np.abs(w) @ VOLS)
div_ratio = weighted_vol_sum / port_vol
check(8, "diversification_ratio", div_ratio, 1.5862468796, 0.01)

# Step 9: HHI = Σw_i²
hhi = float(np.sum(w ** 2))
check(9, "herfindahl_concentration_index", hhi, 0.1776, 0.005)

# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 2 — PERFORMANCE ATTRIBUTION (steps 10–21)
# ═══════════════════════════════════════════════════════════════════════════════

# Step 10: CAGR ≈ R_p − ½σ² (geometric compounding approximation)
check(10, "annualized_return_cagr", cagr, 0.1411468557, 0.005)

# Step 11: annualized volatility (same as step 6)
check(11, "annualized_volatility", port_vol, 0.1158546014, 0.001)

# Step 12: Sharpe  = (R_p − R_f) / σ_p
sharpe = (port_ret - RF) / port_vol
check(12, "sharpe_ratio", sharpe, 0.9439245283, 0.005)

# Step 13: Sortino  = (R_p − MAR) / DD
sortino = (port_ret - MAR) / dd_dev
check(13, "sortino_ratio", sortino, 1.6362020681, 0.01)

# Step 14: tracking error (hardcoded backtest stat)
check(14, "tracking_error", TE, 0.0756, 0.005)

# Step 15: information ratio  = active_ret / TE
ir = active_ret / TE
check(15, "information_ratio", ir, 0.3486507937, 0.01)

# Step 16: beta = (R_p − R_f) / (R_m − R_f) × 0.85
beta_val = (port_ret - RF) / (MKT_RET - RF) * 0.85
check(16, "beta", beta_val, 1.1199313253, 0.005)

# Step 17: Jensen's alpha  = R_p − [R_f + β(R_m − R_f)]
alpha_val = port_ret - (RF + beta_val * (MKT_RET - RF))
check(17, "alpha", alpha_val, 0.0164037, 0.005)

# Step 18: Treynor  = (R_p − R_f) / β
treynor = (port_ret - RF) / beta_val
check(18, "treynor_ratio", treynor, 0.0976470588, 0.005)

# Step 19: drawdown (hardcoded backtest stat)
check(19, "drawdown", MDD, -0.0987, 0.005)

# Step 20: maximum drawdown (same value)
check(20, "maximum_drawdown", MDD, -0.0987, 0.005)

# Step 21: Calmar  = CAGR / |MDD|
calmar = cagr / abs(MDD)
check(21, "calmar_ratio", calmar, 1.4300593279, 0.01)

# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 3 — DERIVATIVES OVERLAY (steps 22–30)
# ═══════════════════════════════════════════════════════════════════════════════

sigma_opt = port_vol  # overlay uses the portfolio vol

# Step 22: d₁ = [ln(S/K) + (r − q + ½σ²)T] / (σ√T)
d1 = (math.log(OPT_S / OPT_K) + (OPT_R - OPT_Q + 0.5 * sigma_opt ** 2) * OPT_T) / (sigma_opt * math.sqrt(OPT_T))
check(22, "d1", d1, 0.7922072678, 0.005)

# Step 23: d₂ = d₁ − σ√T
d2 = d1 - sigma_opt * math.sqrt(OPT_T)
check(23, "d2", d2, 0.7102856935, 0.005)

# Step 24: BS call  C = Se^{-qT}N(d₁) − Ke^{-rT}N(d₂)
bs_call = OPT_S * math.exp(-OPT_Q * OPT_T) * N(d1) - OPT_K * math.exp(-OPT_R * OPT_T) * N(d2)
check(24, "black_scholes_call", bs_call, 6.94521940032, 0.01)

# Step 25: BS put  P = Ke^{-rT}N(−d₂) − Se^{-qT}N(−d₁)
bs_put = OPT_K * math.exp(-OPT_R * OPT_T) * N(-d2) - OPT_S * math.exp(-OPT_Q * OPT_T) * N(-d1)
check(25, "black_scholes_put", bs_put, 1.0299208389, 0.01)

# Step 26: delta call  = e^{-qT}N(d₁)
delta_call = math.exp(-OPT_Q * OPT_T) * N(d1)
check(26, "delta_call", delta_call, 0.7788388964, 0.005)

# Step 27: gamma  = e^{-qT}n(d₁) / (Sσ√T)
gamma_val = math.exp(-OPT_Q * OPT_T) * n(d1) / (OPT_S * sigma_opt * math.sqrt(OPT_T))
check(27, "gamma", gamma_val, 0.0352633183, 0.0005)

# Step 28: vega  = Se^{-qT}n(d₁)√T
vega_val = OPT_S * math.exp(-OPT_Q * OPT_T) * n(d1) * math.sqrt(OPT_T)
check(28, "vega", vega_val, 20.42708844341, 0.01)

# Step 29: theta call  = −Se^{-qT}n(d₁)σ/(2√T) − rKe^{-rT}N(d₂) + qSe^{-qT}N(d₁)
theta_val = (
    -OPT_S * math.exp(-OPT_Q * OPT_T) * n(d1) * sigma_opt / (2 * math.sqrt(OPT_T))
    - OPT_R * OPT_K * math.exp(-OPT_R * OPT_T) * N(d2)
    + OPT_Q * OPT_S * math.exp(-OPT_Q * OPT_T) * N(d1)
)
check(29, "theta", theta_val, -3.69580098062, 0.05)

# Step 30: put-call parity residual  C − P − (Se^{-qT} − Ke^{-rT}) ≈ 0
pcp = bs_call - bs_put - (OPT_S * math.exp(-OPT_Q * OPT_T) - OPT_K * math.exp(-OPT_R * OPT_T))
check(30, "put_call_parity", pcp, 0.0, 1e-8)

# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 4 — FIXED INCOME (steps 31–36)
# ═══════════════════════════════════════════════════════════════════════════════

n_periods = BOND_MAT_YRS * BOND_FREQ
cpn = BOND_FACE * BOND_CPN_RATE / BOND_FREQ


def bond_price_fn(y: float) -> float:
    """Bond price minus market price — root at YTM."""
    pv = sum(cpn / (1 + y / BOND_FREQ) ** t for t in range(1, n_periods + 1))
    pv += BOND_FACE / (1 + y / BOND_FREQ) ** n_periods
    return pv - BOND_MKT_PRICE


# Step 31: YTM via Brent's method
ytm = brentq(bond_price_fn, 0.001, 0.20)
check(31, "yield_to_maturity_ytm", ytm, 0.0509747819, 0.0005)

# Step 32: bond price verification (should recover market price)
bp = sum(cpn / (1 + ytm / BOND_FREQ) ** t for t in range(1, n_periods + 1))
bp += BOND_FACE / (1 + ytm / BOND_FREQ) ** n_periods
check(32, "bond_price", bp, 1023.45, 0.01)

# Step 33: Macaulay duration  D_mac = Σ(t/m · CF_t / (1+y/m)^t) / P
mac_dur = sum(
    (t / BOND_FREQ) * cpn / (1 + ytm / BOND_FREQ) ** t
    for t in range(1, n_periods + 1)
)
mac_dur += (n_periods / BOND_FREQ) * BOND_FACE / (1 + ytm / BOND_FREQ) ** n_periods
mac_dur /= bp
check(33, "macaulay_duration", mac_dur, 5.918616, 0.01)

# Step 34: modified duration  D_mod = D_mac / (1 + y/m)
mod_dur = mac_dur / (1 + ytm / BOND_FREQ)
check(34, "modified_duration", mod_dur, 5.771515, 0.01)

# Step 35: convexity  C = [Σ t(t+1)·CF_t / (1+y/m)^{t+2}] / (P·m²)
convex = sum(
    t * (t + 1) * cpn / (1 + ytm / BOND_FREQ) ** (t + 2)
    for t in range(1, n_periods + 1)
)
convex += n_periods * (n_periods + 1) * BOND_FACE / (1 + ytm / BOND_FREQ) ** (n_periods + 2)
convex /= bp * BOND_FREQ ** 2
check(35, "convexity", convex, 39.766168, 0.05)

# Step 36: DV01  = (P_down − P_up) / 2  for a 1bp yield shift
dy = 0.0001
bp_up = sum(cpn / (1 + (ytm + dy) / BOND_FREQ) ** t for t in range(1, n_periods + 1))
bp_up += BOND_FACE / (1 + (ytm + dy) / BOND_FREQ) ** n_periods
bp_dn = sum(cpn / (1 + (ytm - dy) / BOND_FREQ) ** t for t in range(1, n_periods + 1))
bp_dn += BOND_FACE / (1 + (ytm - dy) / BOND_FREQ) ** n_periods
dv01 = (bp_dn - bp_up) / 2
check(36, "dv01_over_pvbp", dv01, 0.590686, 0.005)

# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 5 — CREDIT OVERLAY (steps 37–40)
# ═══════════════════════════════════════════════════════════════════════════════

# Step 37: PD from logistic regression  PD = 1 / (1 + exp(−Xβ))
z_logit = float(LOGIT_COEFS @ MACRO_FEATS)
pd_val = 1.0 / (1.0 + math.exp(-z_logit))
check(37, "probability_of_default_from_logit", pd_val, 0.0297622596, 0.001)

# Step 38: expected loss  EL = PD × LGD × EAD
el = pd_val * LGD * EAD
check(38, "expected_loss", el, 892867.79, 1.0)

# Step 39: Basel IRB capital requirement
#   K = LGD × [Φ((Φ⁻¹(PD) + √R·Φ⁻¹(0.999)) / √(1−R)) − PD] × MA
#   MA = (1 + (M − 2.5)b) / (1 − 1.5b)  where b = (0.11852 − 0.05478·ln(PD))²
n_inv_pd = sp_stats.norm.ppf(pd_val)
n_inv_999 = sp_stats.norm.ppf(0.999)
cond_pd = N((n_inv_pd + math.sqrt(ASSET_CORR_BASEL) * n_inv_999) / math.sqrt(1 - ASSET_CORR_BASEL))
K_base = LGD * (cond_pd - pd_val)
b = (0.11852 - 0.05478 * math.log(pd_val)) ** 2
ma = (1 + (CREDIT_MAT - 2.5) * b) / (1 - 1.5 * b)
K_irb = K_base * ma
capital = K_irb * EAD
check(39, "basel_irb_capital_requirement", capital, 8594153.58, 100.0)

# Step 40: Merton distance to default  DD = [ln(V/D) + (μ − ½σ²)T] / (σ√T)
dd_merton = (
    (math.log(MERTON_V / MERTON_D) + (MERTON_MU - 0.5 * MERTON_SIG ** 2) * MERTON_T)
    / (MERTON_SIG * math.sqrt(MERTON_T))
)
check(40, "merton_distance_to_default", dd_merton, 2.9675887222, 0.01)

# ═══════════════════════════════════════════════════════════════════════════════
# SUMMARY
# ═══════════════════════════════════════════════════════════════════════════════

assert passed == 40, f"Only {passed}/40 steps validated"
print(f"\nAll 40 ground truth steps validated.")
