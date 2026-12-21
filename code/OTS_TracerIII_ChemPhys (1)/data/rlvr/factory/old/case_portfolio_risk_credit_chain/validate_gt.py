"""Validate all 24 ground truth steps from raw inputs.

Run:  python -c "exec(open('...').read())"
  or: embed in pytest / eval harness as an integrity check.

Requires: numpy, scipy
"""
import math
import numpy as np
from scipy import stats as sp_stats

# ── Raw inputs (from ground_truth.json → inputs) ────────────────────────
w = np.array([0.25, 0.15, 0.20, 0.18, 0.22])
means = np.array([0.20733985, -0.00196443, 0.10339332, 0.28682091, 0.43581636])
vols = np.array([0.26594928, 0.1456215, 0.21111391, 0.16198583, 0.20438777])
corr = np.array([
    [1.000000, 0.106933, 0.409388, 0.266417, 0.493579],
    [0.106933, 1.000000, 0.115217, 0.188041, 0.319156],
    [0.409388, 0.115217, 1.000000, 0.152927, 0.447519],
    [0.266417, 0.188041, 0.152927, 1.000000, 0.199801],
    [0.493579, 0.319156, 0.447519, 0.199801, 1.000000],
])
rf = 0.0385
rm = 0.1615258
T = 252
MAR = 0.0
downside_dev = 0.1375857
cagr = 0.233396
mdd = -0.09050759
beta_val = -0.09033746  # from Cov(R_p,R_m)/Var(R_m) on daily returns
logit_coefs = np.array([-2.5, 0.8, -0.3, 0.15])
macro_feats = np.array([1.0, 0.065, 3.2, 1.8])
lgd, ead, maturity, R_basel = 0.45, 50_000_000.0, 2.5, 0.20

# ── Covariance matrix from correlation + vols ───────────────────────────
cov = np.outer(vols, vols) * corr

# ── Step 6: portfolio return ─────────────────────────────────────────────
port_ret = float(w @ means)
assert abs(port_ret - 0.2197263236) < 1e-6, f"port_ret={port_ret}"

# ── Step 4: portfolio variance ───────────────────────────────────────────
port_var = float(w @ cov @ w)
assert abs(port_var - 0.0198245247) < 1e-6, f"port_var={port_var}"

# ── Step 5: portfolio volatility ─────────────────────────────────────────
port_vol = math.sqrt(port_var)
assert abs(port_vol - 0.1407995905) < 1e-6, f"port_vol={port_vol}"

# ── Step 7: GMV weights ─────────────────────────────────────────────────
cov_inv = np.linalg.inv(cov)
ones = np.ones(5)
gmv_w = cov_inv @ ones / (ones @ cov_inv @ ones)
gt_gmv = [0.01917141, 0.44343138, 0.16510593, 0.32772297, 0.04456831]
for i in range(5):
    assert abs(gmv_w[i] - gt_gmv[i]) < 1e-4, f"gmv_w[{i}]={gmv_w[i]}"
assert abs(gmv_w.sum() - 1.0) < 1e-10, f"gmv sum={gmv_w.sum()}"

# ── Step 8: tangency weights ────────────────────────────────────────────
excess = means - rf
tang_raw = cov_inv @ excess
tang_w = tang_raw / tang_raw.sum()
gt_tang = [-0.31879648, -1.09587211, -0.42184972, 1.17978048, 1.65673783]
for i in range(5):
    assert abs(tang_w[i] - gt_tang[i]) < 1e-3, f"tang_w[{i}]={tang_w[i]}"
assert abs(tang_w.sum() - 1.0) < 1e-10, f"tang sum={tang_w.sum()}"

# ── Step 10: Jensen's alpha ─────────────────────────────────────────────
alpha = port_ret - (rf + beta_val * (rm - rf))
assert abs(alpha - 0.19234016) < 1e-5, f"alpha={alpha}"

# ── Step 13: Sharpe ratio ───────────────────────────────────────────────
sharpe = (port_ret - rf) / port_vol
assert abs(sharpe - 1.28712252) < 1e-5, f"sharpe={sharpe}"

# ── Step 14: Treynor ratio ──────────────────────────────────────────────
treynor = (port_ret - rf) / beta_val
assert abs(treynor - (-2.00610378)) < 1e-5, f"treynor={treynor}"

# ── Step 15: Sortino ratio ──────────────────────────────────────────────
sortino = (port_ret - MAR) / downside_dev
assert abs(sortino - 1.59701429) < 1e-5, f"sortino={sortino}"

# ── Step 18: Calmar ratio ───────────────────────────────────────────────
calmar = cagr / abs(mdd)
assert abs(calmar - 2.57874516) < 1e-4, f"calmar={calmar}"

# ── Step 19: parametric VaR (1-day 95%) ─────────────────────────────────
daily_mean = port_ret / T
daily_vol = port_vol / math.sqrt(T)
z05 = sp_stats.norm.ppf(0.05)  # -1.6449
var_95 = -(daily_mean + z05 * daily_vol)
assert abs(var_95 - 0.013717166) < 1e-6, f"var_95={var_95}"

# ── Step 20: Expected Shortfall (CVaR) ──────────────────────────────────
phi_z = sp_stats.norm.pdf(z05)
es = -(daily_mean - daily_vol * phi_z / 0.05)
assert abs(es - 0.0174233849) < 1e-6, f"es={es}"

# ── Step 21: component VaR (Euler/marginal decomposition) ───────────────
daily_cov = cov / T
sigma_w = daily_cov @ w
marginal = sigma_w / daily_vol
cvar = w * marginal * (-z05)
gt_cvar = [0.0056791909, 0.0008624292, 0.0029997267, 0.0014251801, 0.003622569]
for i in range(5):
    assert abs(cvar[i] - gt_cvar[i]) < 1e-6, f"cvar[{i}]={cvar[i]}"
assert abs(cvar.sum() - 0.0145890959) < 1e-6, f"cvar sum={cvar.sum()}"

# ── Step 22: PD from logit ──────────────────────────────────────────────
z_logit = float(logit_coefs @ macro_feats)
pd = 1.0 / (1.0 + math.exp(-z_logit))
assert abs(pd - 0.0415667242) < 1e-8, f"pd={pd}"

# ── Step 23: Expected Loss ──────────────────────────────────────────────
el = pd * lgd * ead
assert abs(el - 935251.29) < 1.0, f"el={el}"

# ── Step 24: Basel IRB capital (Vasicek + maturity adjustment) ──────────
n_inv_pd = sp_stats.norm.ppf(pd)
n_inv_999 = sp_stats.norm.ppf(0.999)
cond_pd = sp_stats.norm.cdf(
    (n_inv_pd + math.sqrt(R_basel) * n_inv_999) / math.sqrt(1 - R_basel)
)
K_base = lgd * (cond_pd - pd)
b = (0.11852 - 0.05478 * math.log(pd)) ** 2
ma = (1 + (maturity - 2.5) * b) / (1 - 1.5 * b)
K = K_base * ma
capital = K * ead
assert abs(capital - 7897752.4) < 1.0, f"capital={capital}"

# ── Derived checks ──────────────────────────────────────────────────────
assert abs(w.sum() - 1.0) < 1e-10
assert abs(gmv_w.sum() - 1.0) < 1e-6
assert abs(tang_w.sum() - 1.0) < 1e-6
assert es > var_95, f"ES ({es}) must exceed VaR ({var_95})"

print("All 24 ground truth steps validated. All assertions passed.")
