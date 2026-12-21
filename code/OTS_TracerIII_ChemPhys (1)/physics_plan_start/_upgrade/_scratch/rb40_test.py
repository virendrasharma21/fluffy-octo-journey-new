# Tests run with oracle globals available (k_B, hbar, etc.) plus m, np, sp, integrate.

# ---- 1. fokker_planck_drift_diffusion ----
D, v, x0, t = 1.0, 0.5, 0.0, 2.0
mean = x0 + v * t          # 1.0
var = 2 * D * t            # 4.0
# Probe a few points; compare to the constant-coefficient closed-form Gaussian.
def gauss(xq):
    return np.exp(-(xq - mean) ** 2 / (2 * var)) / np.sqrt(2 * np.pi * var)
xs = np.array([-2.0, 0.0, 1.0, 2.0, 4.0])
P = fokker_planck_drift_diffusion(D, v, xs, t, x0=x0)
ref = gauss(xs)
# method-of-lines vs analytic Gaussian, loose tol from grid/upwind diffusion
assert np.allclose(P, ref, atol=0.012), f"FP PDE vs Gaussian mismatch: {P} vs {ref}"
# Mass conservation across a wide grid
xfull = np.linspace(-20, 25, 4000)
Pfull = fokker_planck_drift_diffusion(D, v, xfull, t, x0=x0)
mass = np.trapezoid(Pfull, xfull)
assert abs(mass - 1.0) < 0.02, f"FP mass not conserved: {mass}"
# Recovered mean from the numeric density
num_mean = np.trapezoid(xfull * Pfull, xfull)
assert abs(num_mean - mean) < 0.05, f"FP mean off: {num_mean} vs {mean}"
# Position-dependent drift must at least run and return finite, normalised density
Pvar = fokker_planck_drift_diffusion(lambda xx: -0.3 * xx, D, xfull, 1.0, x0=1.0)
assert np.all(np.isfinite(Pvar)) and abs(np.trapezoid(Pvar, xfull) - 1.0) < 0.05

# ---- 2. kramers_moyal_expansion_drift ----
k, Dou, xpt, dt = 0.5, 1.0, 2.0, 1e-3
def ou_kernel(xp, x, dt_):
    m_ = x - k * x * dt_
    var_ = 2 * Dou * dt_
    return np.exp(-(xp - m_) ** 2 / (2 * var_)) / np.sqrt(2 * np.pi * var_)
a1 = kramers_moyal_expansion_drift(ou_kernel, xpt, dt, x_range=(-50.0, 50.0))
assert abs(a1 - (-k * xpt)) < 1e-2, f"KM drift wrong: {a1} vs {-k*xpt}"
# Limiting case: zero drift kernel (mean = x) -> a_1 = 0
def sym_kernel(xp, x, dt_):
    var_ = 2 * Dou * dt_
    return np.exp(-(xp - x) ** 2 / (2 * var_)) / np.sqrt(2 * np.pi * var_)
a1_zero = kramers_moyal_expansion_drift(sym_kernel, 3.0, dt)
assert abs(a1_zero) < 1e-3, f"KM zero-drift not ~0: {a1_zero}"

# ---- 3. green_kubo_viscosity ----
G0, tau, Vol, Temp = 1e6, 1e-12, 1e-26, 300.0
C = lambda tt: G0 * np.exp(-tt / tau)
eta = green_kubo_viscosity(Vol, Temp, C, 50 * tau)
eta_closed = Vol * G0 * tau / (k_B * Temp)
assert abs(eta - eta_closed) / eta_closed < 0.01, f"GK eta wrong: {eta} vs {eta_closed}"
# Infinite upper limit path
eta_inf = green_kubo_viscosity(Vol, Temp, C, None)
assert abs(eta_inf - eta_closed) / eta_closed < 1e-3, f"GK inf eta: {eta_inf}"
# Discrete ACF array path (sampled exp) cross-checks quad
tt = np.linspace(0, 60 * tau, 4000)
eta_arr = green_kubo_viscosity(Vol, Temp, G0 * np.exp(-tt / tau), tt)
assert abs(eta_arr - eta_closed) / eta_closed < 0.01, f"GK array eta: {eta_arr}"

# ---- 4. sm_einstein_solid_energy ----
U = sm_einstein_solid_energy(300.0, 300.0, 1.0)
x = 1.0  # theta_E/T
U_closed = 3 * 1.0 * k_B * 300.0 * (0.5 + 1.0 / (np.exp(x) - 1))
assert abs(U - U_closed) / U_closed < 1e-9, f"Einstein U wrong: {U} vs {U_closed}"
# High-T Dulong-Petit: U -> 3 N k_B T
T_hi = 3000.0
U_hi = sm_einstein_solid_energy(T_hi, 300.0, 1.0)
assert abs(U_hi - 3 * 1.0 * k_B * T_hi) / (3 * k_B * T_hi) < 0.02, f"Einstein high-T: {U_hi}"
# Low-T zero-point: U -> 3N hbar w / 2 = 1.5 N k_B theta_E
omega_E = k_B * 300.0 / hbar
U_lo = sm_einstein_solid_energy(3.0, 300.0, 1.0)
zp = 3 * 1.0 * hbar * omega_E / 2.0
assert abs(U_lo - zp) / zp < 1e-6, f"Einstein low-T zero-point: {U_lo} vs {zp}"

# ---- 5. sm_free_energy_qho ----
Tq, w, Nq = 300.0, 1e13, 1.0
F = sm_free_energy_qho(Tq, w, Nq)
F_closed = Nq * k_B * Tq * np.log(2 * np.sinh(hbar * w / (2 * k_B * Tq)))
assert abs(F - F_closed) / abs(F_closed) < 1e-9, f"QHO F wrong: {F} vs {F_closed}"
# Low-T limit: F -> N hbar w / 2 (zero-point)
F_lo = sm_free_energy_qho(1.0, w, Nq)
zp_q = Nq * hbar * w / 2.0
assert abs(F_lo - zp_q) / zp_q < 1e-6, f"QHO low-T: {F_lo} vs {zp_q}"

print("ALL_BATCH_TESTS_OK")
