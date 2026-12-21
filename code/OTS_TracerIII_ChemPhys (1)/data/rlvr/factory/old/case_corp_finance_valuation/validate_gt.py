#!/usr/bin/env python3
"""Independent validation of all 19 GT steps for case_corp_finance_valuation (Case C).
No imports from the GT calculator.
"""
from __future__ import annotations
import sys

PASS = FAIL = 0

def check(step, name, computed, expected, tol):
    global PASS, FAIL
    diff = abs(computed - expected)
    ok = diff <= tol
    PASS += ok; FAIL += (not ok)
    tag = "PASS" if ok else "FAIL"
    print(f"  [{tag}] step {step:>2}: {name:<35s} computed={computed:<22.10f} expected={expected:<22.10f} diff={diff:.2e} tol={tol}")

print("Validating 19 GT steps for case_corp_finance_valuation\n")

# Raw inputs
rev, cogs, var_costs = 420e6, 273e6, 294e6
ebit, ni, re = 58.8e6, 38.5e6, 112e6
da, capex = 14.2e6, 19.8e6
ta, tl, te = 310e6, 186e6, 124e6
wc, shares, wavg_sh = 47e6, 18.5e6, 18.2e6
ar_avg, ppe_avg = 52.5e6, 142e6
ocf, dnwc, nb = 51.2e6, 3.2e6, 5e6
mktcap, price, mkt_eq = 259e6, 14.0, 259e6
req_cash = 12e6
r_e, g_tv, T, g_fcfe = 0.105, 0.025, 5, 0.04
eps1, eps2, g_norm = 2.25, 2.42, 0.06
exposures = [75e6, 50e6, 30e6]
risk_wts = [1.00, 0.50, 0.20]

# 1
gp = rev - cogs
check(1, "gross_profit", gp, 147e6, 1e5)
# 2
check(2, "net_income", ni, 38.5e6, 1e5)
# 3
eps = ni / wavg_sh
check(3, "eps", eps, 2.1153846154, 0.02)
# 4
cm = rev - var_costs
check(4, "contribution_margin", cm, 126e6, 1e5)
# 5
cmr = cm / rev
check(5, "contribution_margin_ratio", cmr, 0.3, 0.005)
# 6
cfm = ocf / rev
check(6, "cash_flow_margin", cfm, 0.1219047619, 0.005)
# 7
fcf = ocf - capex
check(7, "free_cash_flow", fcf, 31.4e6, 1e5)
# 8
cs = max(fcf - req_cash, 0)
check(8, "cash_sweep", cs, 19.4e6, 1e5)
# 9
fcfe = ni + da - capex - dnwc + nb
check(9, "fcfe", fcfe, 34.7e6, 1e5)
# 10
pv_fcfe = sum(fcfe * (1+g_fcfe)**t / (1+r_e)**t for t in range(1, T+1))
fcfe_T = fcfe * (1+g_fcfe)**T
tv = fcfe_T * (1+g_tv) / (r_e - g_tv)
pv_tv = tv / (1+r_e)**T
dcf = pv_fcfe + pv_tv
check(10, "fcfe_dcf_intrinsic_value", dcf, 473516380.31, 5e5)
# 11
aeg = eps2 - eps1 * (1 + r_e)
cap_eps = eps1 / r_e
pv_aeg = aeg / (r_e - g_norm)
oj_price = cap_eps + pv_aeg
check(11, "abnormal_earnings_growth", oj_price, 19.9563, 0.5)
# 12
bvps = te / shares
check(12, "book_value_per_share", bvps, 6.7027027027, 0.05)
# 13
btm = te / mktcap
check(13, "book_to_market_ratio", btm, 0.4787644788, 0.005)
# 14
pb = price / bvps
check(14, "price_to_book", pb, 2.0887096774, 0.01)
# 15
rt = rev / ar_avg
check(15, "receivables_turnover", rt, 8.0, 0.05)
# 16
dso = 365 * ar_avg / rev
check(16, "days_sales_outstanding", dso, 45.625, 0.5)
# 17
fat = rev / ppe_avg
check(17, "fixed_asset_turnover", fat, 2.9577464789, 0.05)
# 18
rwa = sum(e*w for e, w in zip(exposures, risk_wts))
check(18, "risk_weighted_assets", rwa, 106e6, 1e5)
# 19
x1 = wc/ta; x2 = re/ta; x3 = ebit/ta; x4 = mkt_eq/tl; x5 = rev/ta
z = 1.2*x1 + 1.4*x2 + 3.3*x3 + 0.6*x4 + 1.0*x5
check(19, "altman_z_score", z, 3.504, 0.02)
zone = "safe" if z > 2.99 else ("grey" if z >= 1.81 else "distress")
assert zone == "safe", f"Zone mismatch: {zone}"
print(f"\n  Altman zone: {zone}")

print(f"\n{'='*60}\n  PASSED: {PASS}/{PASS+FAIL}  FAILED: {FAIL}/{PASS+FAIL}")
if FAIL: sys.exit(1)
else: print("  All ground truth values validated.")
