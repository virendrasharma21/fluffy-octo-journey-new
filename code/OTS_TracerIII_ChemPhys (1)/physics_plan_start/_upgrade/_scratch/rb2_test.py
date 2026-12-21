# Namespace provides: m, np, sp, math, const, integrate AND oracle globals (G, c, M_sun, ...)

# ---------- kerr_isco_prograde ----------
r_g = G * M_sun / c**2
# a*=0 -> 6 GM/c^2 (Schwarzschild)
assert abs(m.kerr_isco_prograde(M_sun, 0.0) - 6.0 * r_g) / (6.0 * r_g) < 1e-6
# a*=1 prograde -> GM/c^2 (extremal, double root)
isco_ext = m.kerr_isco_prograde(M_sun, r_g, True)
assert abs(isco_ext - 1.0 * r_g) / r_g < 1e-4, isco_ext / r_g
# retrograde a*=1 -> 9 GM/c^2
isco_retro = m.kerr_isco_prograde(M_sun, r_g, False)
assert abs(isco_retro - 9.0 * r_g) / (9.0 * r_g) < 1e-4, isco_retro / r_g
# cross-check vs Bardeen Z1/Z2 closed form at a*=0.5 prograde
a_star = 0.5
Z1 = 1 + (1 - a_star**2)**(1/3) * ((1 + a_star)**(1/3) + (1 - a_star)**(1/3))
Z2 = (3 * a_star**2 + Z1**2)**0.5
r_bardeen = (3 + Z2 - ((3 - Z1) * (3 + Z1 + 2 * Z2))**0.5) * r_g
assert abs(m.kerr_isco_prograde(M_sun, 0.5 * r_g, True) - r_bardeen) / r_bardeen < 1e-6

# ---------- kerr_metric ----------
M = M_sun
rs = 2.0 * G * M / c**2
r, theta, a = 10.0 * rs, np.pi / 2.0, 0.5 * rs
g = m.kerr_metric(r, theta, M, a)
assert g.shape == (4, 4)
# Kerr determinant identity det(g) = -Sigma^2 sin^2 theta (general, off-equator)
r2, th2, a2 = 7.3 * rs, 1.1, 0.7 * rs
g2 = m.kerr_metric(r2, th2, M, a2)
Sigma2 = r2**2 + a2**2 * np.cos(th2)**2
assert abs(np.linalg.det(g2) - (-(Sigma2**2) * np.sin(th2)**2)) / abs(Sigma2**2 * np.sin(th2)**2) < 1e-8
# a=0 -> diagonal Schwarzschild, g_tt = -(1-rs/r), g_t phi = 0
g0 = m.kerr_metric(r, theta, M, 0.0)
assert abs(g0[0, 3]) < 1e-12
assert abs(g0[0, 0] - (-(1.0 - rs / r))) < 1e-12
assert abs(g0[3, 3] - r**2 * np.sin(theta)**2) / (r**2) < 1e-12
# a=0, r=rs -> g_tt = 0 (horizon)
assert abs(m.kerr_metric(rs, theta, M, 0.0)[0, 0]) < 1e-9

# ---------- orbital_precession_schwarzschild ----------
a_semi, e_orb = 5.79e10, 0.2056
prec = m.orbital_precession_schwarzschild(a_semi, e_orb, M_sun)
closed = 6 * np.pi * G * M_sun / (a_semi * (1 - e_orb**2) * c**2)
assert abs(prec - 5.02e-7) / 5.02e-7 < 1e-2, prec
assert abs(prec - closed) / closed < 1e-3, (prec, closed)
# weak-field limit: larger a (GM/(a c^2) -> 0) approaches closed form even more tightly
a_big = 5.79e13
prec_big = m.orbital_precession_schwarzschild(a_big, e_orb, M_sun)
closed_big = 6 * np.pi * G * M_sun / (a_big * (1 - e_orb**2) * c**2)
# integral converges to closed form MORE tightly than the Mercury case (1e-3 above)
assert abs(prec_big - closed_big) / closed_big < 1e-4, (prec_big, closed_big)

# ---------- perihelion_precession_mercury ----------
val = m.perihelion_precession_mercury()           # Mercury defaults
assert abs(val - 43.0) < 1.0, val
# general: per-orbit advance vs closed form for an arbitrary orbit (use arcsec back-out)
M2, a2o, e2o = M_sun, 5.79e10, 0.2056
arcsec = m.perihelion_precession_mercury(M2, a2o, e2o)
T = 2 * np.pi * np.sqrt(a2o**3 / (G * M2))
opc = (100 * 365.25 * 86400) / T
dphi = arcsec / (opc * (180.0 / np.pi * 3600.0))
closed_orbit = 6 * np.pi * G * M2 / (c**2 * a2o * (1 - e2o**2))
assert abs(dphi - closed_orbit) / closed_orbit < 1e-2, (dphi, closed_orbit)
# weak-field limit: huge semi-major axis -> precession per orbit -> ~0
arcsec_weak = m.perihelion_precession_mercury(M_sun, 1.0e15, 0.2056)
T_w = 2 * np.pi * np.sqrt((1.0e15)**3 / (G * M_sun))
opc_w = (100 * 365.25 * 86400) / T_w
dphi_w = arcsec_weak / (opc_w * (180.0 / np.pi * 3600.0))
assert dphi_w < 1e-9 and dphi_w < closed_orbit / 100.0, dphi_w   # vanishes vs Mercury (~5e-7)

# ---------- radial_free_fall_proper_time ----------
r0 = 10.0 * rs
tau = m.radial_free_fall_proper_time(r0, M_sun, 0.0)
closed_tau = (np.pi / 2) * (r0 / c) * np.sqrt(r0 / rs)
assert abs(tau - closed_tau) / closed_tau < 1e-6, (tau, closed_tau)
# Starting from REST at r0, a small fall has tau ~ (r0 - r_final)^(1/2):
# near r0, rs/r - rs/r0 ~ rs(r0-r)/r0^2, so int dr/sqrt(r0-r) = 2 sqrt(r0-r_final).
def small_tau(rf):
    return m.radial_free_fall_proper_time(r0, M_sun, rf)
t1 = small_tau(r0 * (1 - 1e-3))
t2 = small_tau(r0 * (1 - 4e-3))   # 4x larger drop -> sqrt(4) = 2x larger tau
assert abs(t2 / t1 - 2.0) / 2.0 < 5e-2, (t1, t2, t2 / t1)

print("all assertions passed")
