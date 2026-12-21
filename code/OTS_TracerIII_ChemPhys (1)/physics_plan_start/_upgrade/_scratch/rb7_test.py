# Tests run in the live oracle namespace: m, np, sp, math, const, integrate + oracle globals
# (G, c, M_sun, R_sun, AU, M_earth, R_earth, ...) are available.

# ---- shapiro_time_delay ----
M = 1.989e30
b = R_sun
r1 = r2 = AU
dt = shapiro_time_delay(M, r1, r2, b)
# weak-field closed-form cross-check: (4 G M / c^3) ln(4 r1 r2 / b^2)
dt_closed = (4 * G * M / c**3) * np.log(4 * r1 * r2 / b**2)
assert dt > 0, f"shapiro positive: {dt}"
assert abs(dt - dt_closed) / dt_closed < 5e-3, f"shapiro vs closed form: {dt} vs {dt_closed}"
# order of magnitude: grazing-Sun Shapiro delay (with factor 2) ~ 2.4e-4 s
assert 1e-4 < dt < 4e-4, f"shapiro magnitude: {dt}"
# limiting case: larger impact parameter -> smaller delay
dt_far = shapiro_time_delay(M, r1, r2, 10 * b)
assert dt_far < dt, f"shapiro monotonic in b: {dt_far} !< {dt}"

# ---- bssn_conformal_factor ----
phi0, tg0 = bssn_conformal_factor(np.diag([1.0, 1.0, 1.0]))
assert abs(phi0) < 1e-12, f"flat phi: {phi0}"
assert np.allclose(tg0, np.eye(3)), f"flat tilde_gamma: {tg0}"
phi1, tg1 = bssn_conformal_factor(np.diag([4.0, 4.0, 4.0]))
assert abs(phi1 - (1.0/12.0)*np.log(64.0)) < 1e-12, f"phi diag4: {phi1}"
assert np.allclose(tg1, np.eye(3)), f"tilde_gamma diag4: {tg1}"
# defining property: det(tilde_gamma)=1 for a generic (non-diagonal) metric
gen = np.array([[2.0, 0.3, 0.0], [0.3, 2.0, 0.0], [0.0, 0.0, 1.0]])
phi2, tg2 = bssn_conformal_factor(gen)
assert abs(np.linalg.det(tg2) - 1.0) < 1e-12, f"det tilde_gamma=1: {np.linalg.det(tg2)}"

# ---- de_sitter_precession ----
# GP-B-like polar LEO orbit around Earth
a = R_earth + 6.42e5  # ~642 km altitude (GP-B)
omega = np.sqrt(G * M_earth / a**3)
r_s_earth = 2 * G * M_earth / c**2
rate = de_sitter_precession(omega, r_s_earth, a)
# closed-form geodetic rate (no stray factor of 2): (3/2) GM/(c^2 a) * omega
GM = r_s_earth * c**2 / 2.0
rate_closed = 1.5 * GM / (c**2 * a) * omega
assert abs(rate - rate_closed) / rate_closed < 1e-4, f"deSitter vs closed: {rate} vs {rate_closed}"
# convert to arcsec/yr and check GP-B magnitude ~6.6 arcsec/yr
arcsec_per_yr = rate * (180/np.pi*3600) * (365.25*24*3600)
assert 5.5 < arcsec_per_yr < 7.5, f"GP-B geodetic rate arcsec/yr: {arcsec_per_yr}"

# ---- flrw_metric_scale_factor_lambda ----
Hl = 2.2e-18
a_t = flrw_metric_scale_factor_lambda(1.0, 1e17, Hl)
a_closed = 1.0 * np.exp(Hl * 1e17)
assert abs(a_t - a_closed) / a_closed < 1e-5, f"lambda ODE vs exp: {a_t} vs {a_closed}"
# limiting case t=0 -> a_0
assert abs(flrw_metric_scale_factor_lambda(3.0, 0.0, Hl) - 3.0) < 1e-12

# ---- flrw_metric_scale_factor_radiation ----
a_r = flrw_metric_scale_factor_radiation(1.0, 4.0, 1.0)
assert abs(a_r - 2.0) < 1e-5, f"radiation a(4): {a_r}"  # (t/t0)^(1/2) = 2
# general power-law cross-check at another time
a_r2 = flrw_metric_scale_factor_radiation(2.0, 9.0, 1.0)
assert abs(a_r2 - 2.0 * (9.0/1.0)**0.5) < 1e-4, f"radiation a(9): {a_r2}"
# t=t_0 -> a_0
assert abs(flrw_metric_scale_factor_radiation(5.0, 2.0, 2.0) - 5.0) < 1e-12

print("ALL_ASSERTS_OK")
