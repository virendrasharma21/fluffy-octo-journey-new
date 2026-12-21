# ---- Tests for rbatch_022 upgraded functions ----
# Namespace provides: m, np, sp, math, const, integrate + all oracle globals.

# ===== 1. other_green_function_wave_3d =====
# Static default reproduces bare kernel 1/(4 pi r).
g = other_green_function_wave_3d(2.0, 0.0, c)
assert abs(g - 1.0 / (4 * np.pi * 2.0)) < 1e-12, f"static kernel {g}"

# General path: a smeared (normalised Gaussian) static point source integrated over
# the box should reproduce ~1/(4 pi r) (Coulomb-like limit) when the cloud is compact.
sigma = 0.05  # narrow cloud relative to r=1
norm = 1.0 / ((2 * np.pi * sigma ** 2) ** 1.5)
def rho_static(X, Y, Z, t_ret):
    r2 = X * X + Y * Y + Z * Z
    return norm * np.exp(-r2 / (2 * sigma ** 2))
phi = other_green_function_wave_3d(1.0, 0.0, c, rho_func=rho_static, grid_pts=61, L=1.0)
coulomb = 1.0 / (4 * np.pi * 1.0)
assert abs(phi - coulomb) / coulomb < 0.05, f"smeared point source phi={phi} vs {coulomb}"

# Retarded structure: a compact pulsed point source turned on at t_ret=0 produces a
# response at the observer that PEAKS at the light-travel time t = r/c (the spherical
# shell arrival), not at t=0. Scan observation time and confirm the peak location.
sig_s = 0.02            # very compact spatial cloud about origin
norm_s = 1.0 / ((2 * np.pi * sig_s ** 2) ** 1.5)
tau = 0.02 / c          # pulse duration ~ time light crosses the cloud
def rho_pulse(X, Y, Z, t_ret):
    r2 = X * X + Y * Y + Z * Z
    space = norm_s * np.exp(-r2 / (2 * sig_s ** 2))
    time = np.exp(-(t_ret / tau) ** 2)        # short pulse centred on t_ret=0
    return space * time
r_obs = 0.5
t_arr = r_obs / c
t_scan = np.linspace(0.0, 2 * t_arr, 21)
resp = np.array([
    other_green_function_wave_3d(r_obs, ti, c, rho_func=rho_pulse, grid_pts=61, L=0.12)
    for ti in t_scan
])
t_peak = t_scan[int(np.argmax(resp))]
# peak arrival time within ~10% of r/c, and response there far exceeds the t=0 value
assert abs(t_peak - t_arr) / t_arr < 0.12, f"peak at {t_peak} vs r/c={t_arr}"
assert resp.max() > 5 * resp[0], f"shell peak {resp.max()} vs t=0 {resp[0]}"
print("PASS green_function")

# ===== 2. watts_strogatz_rewiring =====
# p=0 must give ratio exactly 1.
assert watts_strogatz_rewiring(0.0, 10, 200) == 1.0
# Ring-lattice L(0) analytic ~ N/(2k). Probe via reconstructing L0 from ratio at p=0
# is trivially 1; instead check that finite p collapses the ratio well below the old
# linear placeholder (1-p) and below ~0.7, the small-world signature.
ratio = watts_strogatz_rewiring(0.05, 10, 200, n_realizations=8, seed=1)
assert 0.1 < ratio < 0.7, f"WS small-world ratio {ratio}"
# Monotonic-ish: more rewiring shortens paths further.
ratio2 = watts_strogatz_rewiring(0.2, 10, 200, n_realizations=8, seed=1)
assert ratio2 <= ratio + 0.05, f"ratio(0.2)={ratio2} not <= ratio(0.05)={ratio}"
print("PASS watts_strogatz")

# ===== 3. persistence_length_wlc =====
L = 1e-6
lp_true = 5e-8
R2 = 2 * lp_true * L * (1 - (lp_true / L) * (1 - np.exp(-L / lp_true)))
R = np.sqrt(R2)
assert abs(R2 - 9.50e-14) / 9.50e-14 < 0.02, f"R2={R2}"
lp = persistence_length_wlc(L, R)
assert abs(lp - lp_true) / lp_true < 1e-3, f"recovered lp={lp} vs {lp_true}"
# Flexible limit L >> lp: root approaches truncated R^2/(2L).
L2 = 1e-4
lp_small = 5e-8
R2b = 2 * lp_small * L2 * (1 - (lp_small / L2) * (1 - np.exp(-L2 / lp_small)))
lp_rec = persistence_length_wlc(L2, np.sqrt(R2b))
assert abs(lp_rec - lp_small) / lp_small < 1e-2, f"flexible lp={lp_rec}"
# also crude truncated estimate should be close in this regime
assert abs((R2b / (2 * L2)) - lp_small) / lp_small < 0.05
print("PASS persistence_length")

# ===== 4. euler_buckling_load =====
E, I, Lc = 2e11, 1e-6, 3.0
P_pin = euler_buckling_load(E, I, Lc, K_eff=1.0, n=200)
P_closed = np.pi ** 2 * E * I / Lc ** 2
assert abs(P_pin - P_closed) / P_closed < 0.01, f"pin-pin {P_pin} vs {P_closed}"
assert abs(P_closed - 2.193e5) / 2.193e5 < 0.01, f"closed {P_closed}"
# Variable-EI sanity: constant EI via callable must match scalar path.
P_call = euler_buckling_load(E, I, Lc, K_eff=1.0, EI_callable=lambda x: E * I, n=200)
assert abs(P_call - P_pin) / P_pin < 1e-6, f"callable {P_call} vs {P_pin}"
print("PASS euler_buckling")

# ===== 5. bifurcation_pitchfork =====
xT_pos = bifurcation_pitchfork(1.0, 0.1, T=10.0)
assert abs(xT_pos - 1.0) < 1e-3, f"r=1 -> {xT_pos} (expect +1)"
xT_zero = bifurcation_pitchfork(-1.0, 0.5, T=10.0)
assert abs(xT_zero) < 1e-3, f"r=-1 -> {xT_zero} (expect 0)"
# Negative initial condition -> -sqrt(r) branch.
xT_neg = bifurcation_pitchfork(1.0, -0.1, T=10.0)
assert abs(xT_neg + 1.0) < 1e-3, f"r=1,x0<0 -> {xT_neg} (expect -1)"
# Closed-form cross-check at finite t (r>0): x(t)^2 = r/(1+(r/x0^2-1)e^{-2 r t}).
r, x0, T = 2.0, 0.3, 1.5
xT = bifurcation_pitchfork(r, x0, T=T)
x_closed = np.sqrt(r / (1 + (r / x0 ** 2 - 1) * np.exp(-2 * r * T)))
assert abs(xT - x_closed) < 1e-4, f"closed-form {xT} vs {x_closed}"
print("PASS bifurcation_pitchfork")

print("ALL TESTS PASSED")
