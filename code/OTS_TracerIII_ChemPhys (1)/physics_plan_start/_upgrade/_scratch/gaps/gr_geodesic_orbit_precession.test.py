# Mercury: integrated Schwarzschild geodesic precession must match the weak-field closed form
# Delta phi = 6 pi G M /(c^2 a (1-e^2)) per orbit.
M = m.M_sun
a = 5.79e10          # Mercury semi-major axis (m)
e = 0.2056
adv = m.gr_geodesic_orbit_precession(M, a, e)
closed = 6.0 * math.pi * m.G * M / (m.c**2 * a * (1.0 - e**2))
assert adv > 0.0
assert abs(adv - closed) / closed < 1e-4, (adv, closed)   # ~6 sig-fig agreement

# Per-century check: 415.2 orbits/century -> ~43 arcsec/century (the famous anomaly).
arcsec_per_century = adv * (100.0 * 365.25 / 87.969) * (180.0 / math.pi) * 3600.0
assert 42.0 < arcsec_per_century < 44.0, arcsec_per_century

# Stronger field: the integrated value must exceed the leading-order formula (higher-order GR),
# and converge toward it as the orbit widens.
Lgeo = m.G * M / m.c**2
adv_strong = m.gr_geodesic_orbit_precession(M, 200.0 * Lgeo, 0.2)
closed_strong = 6.0 * math.pi * m.G * M / (m.c**2 * 200.0 * Lgeo * (1.0 - 0.2**2))
assert adv_strong > closed_strong                          # nonlinear correction is positive
assert abs(adv_strong - closed_strong) / closed_strong < 0.05
print("gr_geodesic_orbit_precession OK: Mercury=%.6e rad (closed=%.6e), %.2f arcsec/century"
      % (adv, closed, arcsec_per_century))
