import numpy as np
f = qcd_alpha_s_flavor_threshold_running

# (1) Identity at the reference scale.
assert abs(f(91.1876) - 0.118) < 1e-9

# (2) Coupling grows toward the infrared (asymptotic freedom in reverse).
a10 = f(10.0)
a5 = f(5.0)
a_tau = f(1.777)  # tau mass scale
assert a10 < a5 < a_tau
assert a10 > 0.118  # below M_Z, larger than alpha_s(M_Z)

# (3) alpha_s(m_tau) world-average ballpark ~0.31-0.33.
assert 0.30 < a_tau < 0.34, a_tau

# (4) Above the b threshold (Q=5 GeV > m_c, < m_b) only the nf=5 region is used down to m_b,
#     then nf=4 below; the result must EQUAL a plain single-flavour nf=5 integration to 5 GeV
#     ONLY if 5>m_b -- here 5>4.18 so no threshold crossed: must match single nf=5 run.
b0 = (33.0 - 2.0 * 5) / (12.0 * np.pi)
b1 = (153.0 - 19.0 * 5) / (24.0 * np.pi**2)
from scipy import integrate as _ig
def _seg(a0, mu0, mu1, nf):
    bb0 = (33.0 - 2.0 * nf) / (12.0 * np.pi)
    bb1 = (153.0 - 19.0 * nf) / (24.0 * np.pi**2)
    sol = _ig.solve_ivp(lambda t, y: [-y[0]**2 * (bb0 + bb1 * y[0])],
                        (np.log(mu0**2), np.log(mu1**2)), [a0], rtol=1e-11, atol=1e-14)
    return float(sol.y[0, -1])
single_nf5 = _seg(0.118, 91.1876, 5.0, 5)
assert abs(a5 - single_nf5) < 1e-6, (a5, single_nf5)  # 5 GeV > m_b=4.18 -> no crossing

# (5) Crossing the b threshold changes the flavour content: alpha_s at 2 GeV (nf=4 below m_b,
#     nf=3 below m_c=1.27 -> here 2>m_c so nf stays 4) must differ from a naive nf=5 run to 2 GeV.
a2 = f(2.0)
naive_nf5_2 = _seg(0.118, 91.1876, 2.0, 5)
assert abs(a2 - naive_nf5_2) > 1e-4, (a2, naive_nf5_2)

print("alpha_s: M_Z=0.118  10GeV=%.4f  5GeV=%.4f  tau=%.4f" % (a10, a5, a_tau))
