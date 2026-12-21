# ---- 1. gw_inspiral_time_to_merger ----
Mc = 1.2 * M_sun
f0 = 10.0
t_num = gw_inspiral_time_to_merger(f0, Mc, f_max=1e4)
t_closed = (5.0 / 256) * (c**3 / (G * Mc))**(5.0 / 3) * (np.pi * f0)**(-8.0 / 3)
assert abs(t_num - t_closed) / t_closed < 1e-4, (t_num, t_closed)
# limiting case: integrating to the SAME upper limit twice (f0 -> f0) gives ~0 time
t_zero = gw_inspiral_time_to_merger(500.0, Mc, f_max=500.0)
assert abs(t_zero) < 1e-9, t_zero
print("test1 ok", t_num, t_closed)

# ---- 2. lensing_time_delay ----
# Circularly symmetric uniform disk of convergence kappa0, radius R. By the 2D Newton shell theorem
# the lensing potential OUTSIDE the disk is psi(theta) = theta_E2*ln|theta| + const, theta_E2=kappa0*R^2.
# The unknown additive const cancels in the time-delay DIFFERENCE between two images, giving an EXACT
# analytic target that validates the computed 2D potential integral.
import numpy as _np
kappa0 = 0.3
R = 1.0e-6  # rad
def kappa_disk(tv):
    return kappa0 if (tv[0]**2 + tv[1]**2) <= R**2 else 0.0
theta_E2 = kappa0 * R**2
D_L, D_S, D_LS, zL = 1.0e25, 1.5e25, 0.8e25, 0.4
beta = _np.array([0.0, 0.0])
th1 = _np.array([4.0e-6, 0.0])
th2 = _np.array([0.0, 7.0e-6])
pref = (1.0 + zL) * D_L * D_S / (c * D_LS)
dt1 = lensing_time_delay(kappa_disk, th1, beta, D_L, D_S, D_LS, z_L=zL, integ_radius=10.0 * R)
dt2 = lensing_time_delay(kappa_disk, th2, beta, D_L, D_S, D_LS, z_L=zL, integ_radius=10.0 * R)
ddt_num = dt2 - dt1
# Analytic difference (const cancels): pref*[ (1/2)(|th2|^2-|th1|^2) - theta_E2*(ln|th2|-ln|th1|) ]
m1, m2 = _np.hypot(*th1), _np.hypot(*th2)
ddt_analytic = pref * (0.5 * (m2**2 - m1**2) - theta_E2 * (_np.log(m2) - _np.log(m1)))
relerr = abs(ddt_num - ddt_analytic) / abs(ddt_analytic)
assert relerr < 1e-2, (ddt_num, ddt_analytic, relerr)
# limiting case: zero convergence (no lens) -> psi=0 -> pure geometric (1/2)|theta-beta|^2 term
def kappa_zero(tv):
    return 0.0
dt_geom = lensing_time_delay(kappa_zero, th1, beta, D_L, D_S, D_LS, z_L=zL, integ_radius=6.0 * R)
dt_geom_expect = pref * 0.5 * float(_np.dot(th1 - beta, th1 - beta))
assert abs(dt_geom - dt_geom_expect) / abs(dt_geom_expect) < 1e-9, (dt_geom, dt_geom_expect)
print("test2 ok", ddt_num, ddt_analytic, relerr)

# ---- 3. massive_graviton_yukawa ----
# Use a graviton mass whose Compton wavelength is macroscopic, then probe at r = lambda_g and
# r = 10*lambda_g where the suppression is e^-1 and e^-10 (mass-independent dimensionless statement).
m_g_eV = 1e-29                       # lambda_g ~ few Mpc
lam_g = hbar * c / (m_g_eV * eV)
r_test = lam_g                       # r/lambda_g = 1 -> suppression e^-1
V = massive_graviton_yukawa(m_g_eV, r_test, M_source=M_sun)
V_expect = -(G * M_sun / r_test) * np.exp(-1.0)
assert abs(V - V_expect) / abs(V_expect) < 1e-12, (V, V_expect)
# suppression e^-10 at r = 10*lambda_g
V10 = massive_graviton_yukawa(m_g_eV, 10.0 * lam_g, M_source=M_sun)
V10_expect = -(G * M_sun / (10.0 * lam_g)) * np.exp(-10.0)
assert abs(V10 - V10_expect) / abs(V10_expect) < 1e-9, (V10, V10_expect)
# limiting case: tiny graviton mass (huge lambda_g) -> Newtonian -GM/r at the SAME r
V_newt = massive_graviton_yukawa(1e-40, r_test, M_source=M_sun)
assert abs(V_newt - (-G * M_sun / r_test)) / (G * M_sun / r_test) < 1e-6, V_newt
# force option sign: attractive (negative) and finite
F = massive_graviton_yukawa(m_g_eV, r_test, M_source=M_sun, return_force=True)
assert F < 0.0
print("test3 ok", V, V_expect, "force", F)

# ---- 4. post_newtonian_1pn_correction ----
M = 10.0 * M_sun
r = 10.0 * G * M / c**2
v = np.sqrt(G * M / r)
corr = post_newtonian_1pn_correction(v, M, r, nu=0.0)
x = G * M / (r * c**2)  # = 0.1
expect = -9.0 / 12.0 * x   # coeff -(9+nu)/12 with nu=0
assert abs(corr - expect) / abs(expect) < 1e-9, (corr, expect)
# limiting case: nu=1/4 (equal mass) coefficient -(9.25)/12
corr_eq = post_newtonian_1pn_correction(v, M, r, nu=0.25)
expect_eq = -(9.0 + 0.25) / 12.0 * x
assert abs(corr_eq - expect_eq) / abs(expect_eq) < 1e-9, (corr_eq, expect_eq)
print("test4 ok", corr, expect)

# ---- 5. schwarzschild_effective_potential ----
L = 1.0e15
M5 = M_sun
r5 = 1.0e7
Veff = schwarzschild_effective_potential(L, M5, r5)
Veff_closed = -G * M5 / r5 + L**2 / (2 * r5**2) - G * M5 * L**2 / (c**2 * r5**3)
assert abs(Veff - Veff_closed) / abs(Veff_closed) < 1e-9, (Veff, Veff_closed)
# limiting case: drop the GR term -> Newtonian; the extremum of -GM/r + L^2/(2r^2) is at r=L^2/(GM).
# Check the Newtonian piece dominates at large r (compare to pure Newtonian potential there).
r_far = 1.0e12
Veff_far = schwarzschild_effective_potential(L, M5, r_far)
Vnewt_far = -G * M5 / r_far + L**2 / (2 * r_far**2)
assert abs(Veff_far - Vnewt_far) / abs(Vnewt_far) < 1e-6, (Veff_far, Vnewt_far)
print("test5 ok", Veff, Veff_closed)

print("ALL_BATCH8_OK")
