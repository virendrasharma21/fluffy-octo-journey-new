# Test qed_vacuum_polarization_pi_finite against the low-q^2 Uehling slope and on-shell subtraction.
import math

alpha = const.alpha
m_e_GeV = const.m_e * const.c**2 / (const.e * 1e9)

# 1) On-shell subtraction: Pi_hat(0) = 0 exactly.
assert abs(m.qed_vacuum_polarization_pi_finite(0.0, m_e_GeV, alpha)) < 1e-14

# 2) Low-q^2 limit: Pi_hat(q^2) -> -(alpha/(15 pi)) * q^2/m^2 as q^2/m^2 -> 0.
#    Use z = q^2/m^2 small enough that the leading slope dominates to the requested precision.
z = -1e-6                      # q^2/m^2, dimensionless and tiny
q2 = z * m_e_GeV**2
got = m.qed_vacuum_polarization_pi_finite(q2, m_e_GeV, alpha)
expected = -(alpha / (15.0 * math.pi)) * z
assert abs(got - expected) / abs(expected) < 1e-5, f"low-q slope: {got} vs {expected}"

# 2b) Exact two-term small-z expansion: Pi_hat = -(2 alpha/pi)*(z/30 + z^2/280 + ...).
#     int_0^1 x^2(1-x)^2 dx = 1/30 ; int_0^1 x^3(1-x)^3 dx = 1/140 -> z^2 coeff (z^2/2)*(1/140)=z^2/280.
z2 = -0.05
got2 = m.qed_vacuum_polarization_pi_finite(z2 * m_e_GeV**2, m_e_GeV, alpha)
two_term = -(2.0 * alpha / math.pi) * (z2 / 30.0 + z2**2 / 280.0)
assert abs(got2 - two_term) / abs(two_term) < 5e-4, f"two-term expansion: {got2} vs {two_term}"

# 3) Sign: spacelike q^2<0 -> Delta=m^2 - x(1-x)q^2 > m^2 -> ln(m^2/Delta)<0 ->
#    Pi_hat = -(2a/pi)*negative > 0, so alpha_run = alpha/(1-Pi_hat) > alpha (charge screening:
#    the coupling grows toward short distance / large spacelike |q^2|).
q2b = -0.5 * (2 * m_e_GeV)**2  # below pair threshold |q2|<4m^2
g = m.qed_vacuum_polarization_pi_finite(q2b, m_e_GeV, alpha)
assert g > 0.0, f"spacelike Pi_hat must be positive: {g}"
alpha_run = alpha / (1.0 - g)
assert alpha_run > alpha

# 4) Independent quad cross-check of the integral with explicit prefactor.
from scipy import integrate as _ig
m2 = m_e_GeV**2
q2c = -3.0 * m2
intg, _ = _ig.quad(lambda x: x*(1-x)*math.log(m2/(m2 - x*(1-x)*q2c)), 0.0, 1.0, limit=200)
ref = -(2*alpha/math.pi)*intg
got4 = m.qed_vacuum_polarization_pi_finite(q2c, m_e_GeV, alpha)
assert abs(got4 - ref) < 1e-14, f"{got4} vs {ref}"
print("QED vacuum polarization OK:", got, got4)
