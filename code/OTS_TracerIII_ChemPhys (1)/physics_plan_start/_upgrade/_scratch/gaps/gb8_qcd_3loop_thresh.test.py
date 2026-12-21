# Test qcd_alpha_s_three_loop_threshold_running.
import numpy as np
from scipy import integrate

# 1) At the reference scale the ODE integrates over zero length -> returns alpha0 exactly.
a0 = 0.1179
got_ref = m.qcd_alpha_s_three_loop_threshold_running(91.1876, 91.1876, a0)
assert abs(got_ref - a0) < 1e-10, f"reference identity: {got_ref}"

# 2) Asymptotic freedom: running UP from M_Z must DECREASE alpha_s.
a_up = m.qcd_alpha_s_three_loop_threshold_running(200.0, 91.1876, a0, nf_high=5)
assert a_up < a0, f"alpha_s should decrease upward: {a_up}"
assert 0.10 < a_up < 0.115, f"alpha_s(200 GeV) magnitude: {a_up}"

# 3) Running DOWN to low scale crossing the b threshold must INCREASE alpha_s.
a_dn = m.qcd_alpha_s_three_loop_threshold_running(3.0, 91.1876, a0, thresholds_GeV=(4.18, 1.27), nf_high=5)
assert a_dn > a0, f"alpha_s should increase downward: {a_dn}"
assert 0.20 < a_dn < 0.32, f"alpha_s(3 GeV) magnitude: {a_dn}"

# 4) Independent cross-check: between M_Z and just above the b threshold (no crossing),
# the three-loop result must equal a direct single-segment solve_ivp with nf=5.
def beta5(t, a):
    nf = 5
    beta0 = 11 - 2*nf/3; beta1 = 102 - 38*nf/3
    beta2 = 2857/2 - 5033/18*nf + 325/54*nf**2
    fp = 4*np.pi; b0, b1, b2 = beta0/fp, beta1/fp**2, beta2/fp**3
    x = a[0]
    return [-x*x*(b0 + b1*x + b2*x*x)]
Q = 5.0  # above b=4.18, so still nf=5, no threshold crossing
t0, t1 = np.log(91.1876**2), np.log(Q**2)
ref = float(integrate.solve_ivp(beta5, (t0, t1), [a0], rtol=1e-12, atol=1e-14).y[0, -1])
got4 = m.qcd_alpha_s_three_loop_threshold_running(Q, 91.1876, a0, thresholds_GeV=(4.18, 1.27), nf_high=5)
assert abs(got4 - ref) < 1e-7, f"single-segment cross-check: {got4} vs {ref}"

# 5) Threshold matching changes nf: integrating across b should differ from a naive nf=5-only run.
def run_nf5_only(Q):
    t1 = np.log(Q**2)
    return float(integrate.solve_ivp(beta5, (t0, t1), [a0], rtol=1e-12, atol=1e-14).y[0, -1])
naive = run_nf5_only(3.0)  # no threshold matching, nf=5 all the way
matched = a_dn
assert abs(matched - naive) > 1e-3, f"threshold matching must shift result: matched={matched}, naive={naive}"
print("3-loop threshold running OK: up", a_up, "down", a_dn, "matched-vs-naive", matched - naive)
