import numpy as np
c = const.c; G = const.G
M_sun = 1.98892e30

M_total = 2.83 * M_sun
P_b = 27907.0
e = 0.617

rate = m.gr_binary_pulsar_periastron_advance(M_total, P_b, e)

# PN cross-check (a from Kepler, same as inside the function)
a = (G * M_total * (P_b / (2*np.pi))**2)**(1.0/3.0)
rate_pn = 6*np.pi*G*M_total/(c**2 * a * (1 - e**2)) / P_b

# Quadrature must match the PN closed form (this is a weak field, agreement is excellent)
assert abs(rate - rate_pn)/rate_pn < 5e-3, (rate, rate_pn)

# Hulse-Taylor observed ~4.2 deg/yr
deg_per_yr = rate * (180/np.pi) * 3.15576e7
assert abs(deg_per_yr - 4.2) < 0.2, deg_per_yr
assert abs(rate - 2.34e-9) < 2e-10, rate

# explicit semi-major axis path agrees with Kepler-derived path
rate2 = m.gr_binary_pulsar_periastron_advance(M_total, P_b, e, a)
assert abs(rate2 - rate)/rate < 1e-9, (rate2, rate)

# Circular limit e->0: must match EXACT Schwarzschild circular precession
# 2 pi [(1-6GM/c^2 r)^{-1/2} - 1] / P_b (not just leading PN), to high precision.
rate_circ = m.gr_binary_pulsar_periastron_advance(M_total, P_b, 1e-4)
rg = G*M_total/c**2
rate_circ_exact = 2*np.pi*((1 - 6*rg/a)**(-0.5) - 1) / P_b
assert abs(rate_circ - rate_circ_exact)/rate_circ_exact < 1e-4, (rate_circ, rate_circ_exact)
print("periastron asserts passed; rate=%.4e rad/s, %.3f deg/yr" % (rate, deg_per_yr))