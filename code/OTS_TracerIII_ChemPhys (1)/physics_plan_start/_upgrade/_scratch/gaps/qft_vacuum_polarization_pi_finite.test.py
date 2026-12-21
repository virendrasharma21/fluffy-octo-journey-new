import numpy as np
f = qft_vacuum_polarization_pi_finite
alpha = const.alpha

# (1) On-shell renormalization condition: Pi_R(0) = 0 exactly.
assert abs(f(0.0, m_GeV=1.0)) < 1e-12

# (2) Low-energy (leading) limit: Pi_R(q^2) -> -(alpha/(15 pi)) (q^2/m^2).
m = 1.0
q2 = 1e-3
approx = -(alpha / (15.0 * np.pi)) * (q2 / m**2)
val = f(q2, m_GeV=m, alpha=alpha)
assert abs(val / approx - 1.0) < 5e-3, (val, approx)

# (3) Sign: timelike small q2>0 gives Pi_R<0; spacelike q2<0 gives Pi_R>0.
assert f(0.01, m_GeV=1.0) < 0.0
assert f(-0.01, m_GeV=1.0) > 0.0

# (4) Antisymmetry of the leading term about q2=0 (odd in q2 at leading order).
assert abs(f(0.001, m_GeV=1.0) + f(-0.001, m_GeV=1.0)) < 1e-7

# (5) Effective coupling grows in the deep SPACELIKE region (q2<0 -> Pi_R>0 -> alpha/(1-Pi_R)>alpha),
#     the QED screening/anti-screening statement. (Timelike q2>0 gives Pi_R<0 and a weaker coupling.)
pi_r = f(-0.5, m_GeV=1.0)
alpha_eff = alpha / (1.0 - pi_r)
assert pi_r > 0.0
assert alpha_eff > alpha
assert np.isfinite(pi_r)

print("Pi_R(0)=0  Pi_R(1e-3,m=1)=%.4e  low-E approx=%.4e" % (val, approx))
