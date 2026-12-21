# Test cm_weiss_mean_field_magnetization_curve: the self-consistent Brillouin/Weiss solve must
# give the second-order transition (m=0 above T_c, m->1 at T->0) with mean-field beta=1/2.
import numpy as np

f = m.cm_weiss_mean_field_magnetization_curve
Tc = 1000.0

# (1) Saturation: T -> 0 gives m -> 1.
r0 = f(1.0, 0.5, 2.0, Tc)
assert abs(r0["m"] - 1.0) < 1e-6, f"low-T m should be 1: {r0['m']}"

# (2) Paramagnet above T_c (B=0): m = 0 exactly.
rhi = f(1.2 * Tc, 0.5, 2.0, Tc)
assert rhi["m"] == 0.0, f"above T_c m should be 0: {rhi['m']}"

# (3) Just below T_c there is a small nonzero m that grows as T decreases (monotone order param).
m_just = f(0.99 * Tc, 0.5, 2.0, Tc)["m"]
m_more = f(0.95 * Tc, 0.5, 2.0, Tc)["m"]
assert 0.0 < m_just < m_more < 1.0, f"order parameter not monotone: {m_just}, {m_more}"

# (4) Mean-field critical exponent beta = 1/2: fit ln m vs ln(1 - T/T_c) near T_c.
ts = np.array([0.999, 0.998, 0.996, 0.994, 0.992]) * Tc
ms = np.array([f(t, 0.5, 2.0, Tc)["m"] for t in ts])
tau = 1.0 - ts / Tc
beta_fit = np.polyfit(np.log(tau), np.log(ms), 1)[0]
assert abs(beta_fit - 0.5) < 0.02, f"mean-field beta should be 0.5: got {beta_fit}"
# cross-check against the oracle's mean-field critical exponents table
assert abs(beta_fit - m.mean_field_critical_exponents()["beta"]) < 0.02, "beta != oracle MF beta"

# (5) Spin-1/2 closed-form self-consistency m = tanh((T_c/T) m): solve independently and compare.
T = 0.6 * Tc
from scipy.optimize import brentq
m_ref = brentq(lambda mm: mm - np.tanh((Tc / T) * mm), 1e-6, 1.0)
m_num = f(T, 0.5, 2.0, Tc)["m"]          # a=3*0.5/1.5=1, so x=(Tc/T)m and B_{1/2}=tanh
assert abs(m_num - m_ref) < 1e-6, f"spin-1/2 m mismatch: {m_num} vs tanh fixed point {m_ref}"

# (6) Consistency with the live Brillouin function at the solved point.
r = f(0.7 * Tc, 1.5, 2.0, Tc)
assert abs(r["m"] - m.brillouin_function(1.5, r["x"])) < 1e-7, "m != B_J(x) at solution"

print("Weiss MF: m(T->0)=", round(r0["m"], 6), "| beta_fit=", round(beta_fit, 4),
      "| spin-1/2 m(0.6Tc)=", round(m_num, 6))
