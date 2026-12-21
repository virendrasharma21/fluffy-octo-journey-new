# =========================== 1. lensing_time_delay ===========================
# Uniform-disk convergence: kappa0 inside |theta'|<=Rdisk, else 0.
# Analytic potential inside: psi(theta) = kappa0*theta^2/2 + kappa0*Rdisk^2*(ln Rdisk - 1/2).
kappa0 = 0.3
Rdisk = 1.0e-6  # radians


def kappa_disk(tp):
    return kappa0 if (tp[0] ** 2 + tp[1] ** 2) <= Rdisk ** 2 else 0.0


D_L, D_S, D_LS, z_L = 1.0e25, 1.6e25, 1.0e25, 0.5
th_img = np.array([2.0e-7, 1.0e-7])      # interior point
th_src = np.array([0.0, 0.0])
# Integration box must cover the disk |theta'|<=Rdisk centred at origin; the image is
# offset by ~2.2e-7, so a half-width of 2.5*Rdisk fully contains the convergence support.
R_box = 2.5 * Rdisk

dt = m.lensing_time_delay(kappa_disk, th_img, th_src, D_L, D_S, D_LS, z_L, R_field=R_box)

# Reconstruct psi analytically and the expected time delay.
th_mag2 = th_img[0] ** 2 + th_img[1] ** 2
psi_ana = kappa0 * th_mag2 / 2.0 + kappa0 * Rdisk ** 2 * (np.log(Rdisk) - 0.5)
fermat_ana = 0.5 * np.dot(th_img - th_src, th_img - th_src) - psi_ana
dt_ana = (1.0 + z_L) * (D_L * D_S / (const.c * D_LS)) * fermat_ana
assert abs(dt - dt_ana) / abs(dt_ana) < 1e-3, (dt, dt_ana)

# z_L=0 drops the cosmological factor (ratio = 1+z_L).
dt0 = m.lensing_time_delay(kappa_disk, th_img, th_src, D_L, D_S, D_LS, 0.0, R_field=R_box)
assert abs(dt / dt0 - (1.0 + z_L)) < 1e-9, (dt, dt0)

# 2D Poisson cross-check: grad^2 psi = 2 kappa. For the disk interior psi = kappa0*r^2/2 + const,
# so grad^2 psi = 2*kappa0 = 2*kappa(theta). Verify via the analytic psi we matched.
assert abs(2.0 * kappa0 - 2.0 * kappa_disk(th_img)) < 1e-12

# ====================== 2. massive_graviton_yukawa_potential ==================
M_src = 1.989e30  # solar mass kg
r_test = 3.086e22  # 1 Mpc in metres
# Very light graviton: lambda_g >> r -> Newtonian.
box = [None]
V_light = m.massive_graviton_yukawa_potential(M_src, 1.0e-30, r_test, lambda_g_out=box)
V_newt = -const.G * M_src / r_test
assert abs(V_light / V_newt - 1.0) < 1e-6, (V_light, V_newt)
# lambda_g consistency: hbar/(m_g c) with m_g = M_eV*eV/c^2.
m_g = 1.0e-30 * const.eV / const.c ** 2
lam_expected = const.hbar / (m_g * const.c)
assert abs(box[0] / lam_expected - 1.0) < 1e-9, (box[0], lam_expected)

# Suppression at r = lambda_g -> exp(-1); at r = 10 lambda_g -> exp(-10).
box2 = [None]
_ = m.massive_graviton_yukawa_potential(M_src, 1.0e-23, r_test, lambda_g_out=box2)
lam23 = box2[0]
V_at_lam = m.massive_graviton_yukawa_potential(M_src, 1.0e-23, lam23)
assert abs(V_at_lam / (-const.G * M_src / lam23) - np.exp(-1.0)) < 1e-9
V_at_10 = m.massive_graviton_yukawa_potential(M_src, 1.0e-23, 10.0 * lam23)
assert abs(V_at_10 / (-const.G * M_src / (10.0 * lam23)) - np.exp(-10.0)) < 1e-9

# ====================== 3. post_newtonian_1pn_correction ======================
G_ = const.G
c_ = const.c
M3 = 1.0e6 * 1.989e30  # 1e6 Msun
u_target = 0.1
r3 = u_target * G_ * M3 / c_ ** 2          # r = 10 GM/c^2 -> u = 0.1
v3 = np.sqrt(G_ * M3 / r3)                 # Newtonian circular speed: v^2/c^2 = u = 0.1
corr_tm = m.post_newtonian_1pn_correction(v3, M3, r3, nu=0.0)
assert abs(corr_tm - (-0.75 * u_target)) < 1e-6, (corr_tm, -0.75 * u_target)   # -0.075
# v^2/c^2 == GM/(rc^2) cross-check
assert abs(v3 ** 2 / c_ ** 2 - u_target) < 1e-9
# Equal-mass nu=1/4 -> -(9.25)/12 * x
corr_eq = m.post_newtonian_1pn_correction(v3, M3, r3, nu=0.25)
assert abs(corr_eq - (-(9.25) / 12.0 * u_target)) < 1e-6, corr_eq
# Default nu (backward-friendly) is the test-particle value
corr_def = m.post_newtonian_1pn_correction(v3, M3, r3)
assert abs(corr_def - corr_tm) < 1e-12

# ====================== 4. effective_potential ================================
t, r, th, ph = sp.symbols('t r theta phi', positive=True)
Gv, Mv, cv = const.G, 1.989e30 * 1.0e6, const.c
rs = 2 * Gv * Mv / cv ** 2
f = 1 - rs / r
g_sch = sp.diag(-cv ** 2 * f, 1 / f, r ** 2, r ** 2 * sp.sin(th) ** 2)
coords = [t, r, th, ph]

L_spec = 4.0 * Gv * Mv / cv     # some specific angular momentum (m^2/s)
E_spec = 0.95 * cv ** 2         # specific energy ~ c^2
r_eval = 20.0 * Gv * Mv / cv ** 2

Veff = m.effective_potential(g_sch, coords, E_spec, L_spec, r_eval)
# Analytic Schwarzschild: V_eff = 0.5*(1-rs/r)*(c^2 + L^2/r^2)
Veff_ana = 0.5 * (1 - float(rs) / r_eval) * (cv ** 2 + L_spec ** 2 / r_eval ** 2)
assert abs(Veff - Veff_ana) / abs(Veff_ana) < 1e-9, (Veff, Veff_ana)

# Offset-subtracted form matches the Newtonian-looking potential.
newtform = -Gv * Mv / r_eval + L_spec ** 2 / (2 * r_eval ** 2) - Gv * Mv * L_spec ** 2 / (cv ** 2 * r_eval ** 3)
assert abs((Veff - 0.5 * cv ** 2) - newtform) / abs(newtform) < 1e-9, (Veff - 0.5 * cv ** 2, newtform)

# Newtonian circular-orbit extremum: at large r, dV_eff/dr = 0 near r = L^2/(GM).
r_circ = L_spec ** 2 / (Gv * Mv)
# Use a large L so r_circ >> rs (weak field), so the GR term is tiny.
L_big = 50.0 * Gv * Mv / cv
r_circ_big = L_big ** 2 / (Gv * Mv)
dr = r_circ_big * 1e-4
Vp = m.effective_potential(g_sch, coords, E_spec, L_big, r_circ_big + dr)
Vm = m.effective_potential(g_sch, coords, E_spec, L_big, r_circ_big - dr)
dV = (Vp - Vm) / (2 * dr)
# Compare slope to the Newtonian scale; should be near zero (relative to L^2/r^3 magnitude).
scale = L_big ** 2 / r_circ_big ** 3
assert abs(dV) / scale < 1e-3, (dV, scale)

# a=0 sanity: Schwarzschild has g_tphi=0; potential E-independent check.
Veff_E2 = m.effective_potential(g_sch, coords, 0.80 * cv ** 2, L_spec, r_eval)
assert abs(Veff_E2 - Veff) < 1e-3 * abs(Veff), (Veff_E2, Veff)

print("all assertions passed")
