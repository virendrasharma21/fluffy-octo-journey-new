# Tests for rbatch_043. Namespace has: m, np, sp, math, const, integrate, and oracle globals
# (k_B, h, hbar, c, sigma_SB, ...). Functions exec'd into oracle namespace.

# ---- 1. renormalization_group_flow ----
eps = 0.1
beta_phi4 = lambda g: -eps * g + 3.0 * g**2 / (16.0 * np.pi**2)
res = renormalization_group_flow(beta_phi4, g0=1.0, l_max=200.0, n=400)
g_star_WF = 16.0 * np.pi**2 * eps / 3.0  # ~ 5.2638
# Wilson-Fisher fixed point recovered among the roots
assert any(abs(fp - g_star_WF) < 1e-3 for fp in res["fixed_points"]), res["fixed_points"]
# trivial fixed point g*=0 also present
assert any(abs(fp - 0.0) < 1e-3 for fp in res["fixed_points"]), res["fixed_points"]
# WF point is relevant (unstable): flow from g0=1 < g* flows DOWN to the trivial point 0
assert abs(res["g_final"] - 0.0) < 1e-3, res["g_final"]
# starting just above WF, the flow runs away (g grows) -> confirms WF is unstable
res_above = renormalization_group_flow(beta_phi4, g0=g_star_WF + 0.1, l_max=50.0, n=200)
assert res_above["g_final"] > g_star_WF + 0.1, res_above["g_final"]
# critical exponents: slope at WF point = +eps (relevant), at 0 = -eps (irrelevant)
fp_arr = res["fixed_points"]; ev_arr = res["critical_exponents"]
ev_WF = [ev for fp, ev in zip(fp_arr, ev_arr) if abs(fp - g_star_WF) < 1e-3][0]
ev_0 = [ev for fp, ev in zip(fp_arr, ev_arr) if abs(fp) < 1e-3][0]
assert abs(ev_WF - eps) < 1e-3, ev_WF
assert abs(ev_0 + eps) < 1e-3, ev_0

# ---- 2. debye_model_low_T_heat_capacity ----
# limiting integral over [0,inf] -> 4 pi^4 / 15 = 25.97586 (use x_D=60 where it has converged)
big = debye_model_low_T_heat_capacity(1.0, 60.0, 1.0) / (9.0 * 1.0 * k_B * (1.0/60.0)**3)
assert abs(big - 4.0 * np.pi**4 / 15.0) < 1e-3, big
# low-T cross-check vs (12 pi^4/5) n k_B (T/Theta)^3  (Cu Theta_D=428 K)
theta_D = 428.0; n_at = 8.49e28; T_lo = 10.0
cv_full = debye_model_low_T_heat_capacity(T_lo, theta_D, n_at)
cv_low = (12.0 * np.pi**4 / 5.0) * n_at * k_B * (T_lo / theta_D)**3
assert abs(cv_full - cv_low) / cv_low < 5e-3, (cv_full, cv_low)
# high-T Dulong-Petit: C_V -> 3 n k_B
cv_high = debye_model_low_T_heat_capacity(4280.0, theta_D, n_at)
assert abs(cv_high - 3.0 * n_at * k_B) / (3.0 * n_at * k_B) < 1e-2, cv_high

# ---- 3. stefan_boltzmann_from_partition ----
u300 = stefan_boltzmann_from_partition(300.0)
a_rad = 4.0 * sigma_SB / c
assert abs(u300 - a_rad * 300.0**4) / (a_rad * 300.0**4) < 1e-4, u300
# dimensionless integral -> pi^4/15
dimless = u300 / (k_B**4 * 300.0**4 / (np.pi**2 * hbar**3 * c**3))
assert abs(dimless - np.pi**4 / 15.0) < 1e-4, dimless

# ---- 4. stratonovich_correction ----
assert abs(stratonovich_correction(lambda x: x**2, 3.0) - 27.0) < 1e-4
sigma = 0.4
assert abs(stratonovich_correction(lambda x: sigma * x, 5.0) - 0.4) < 1e-6
# legacy scalar path: g=2.0, dg/dx=6.0 -> 6.0
assert abs(stratonovich_correction(2.0, 6.0) - 6.0) < 1e-9

# ---- 5. ideal_gas_partition_function ----
V = 1e-3; T = 300.0; mp = 6.63e-26; N = 1000  # ~Ar-like
lnZ = ideal_gas_partition_function(V, T, mp, N)
lam_th = h / np.sqrt(2.0 * np.pi * mp * k_B * T)
from scipy.special import gammaln
lnZ_ref = N * np.log(V / lam_th**3) - gammaln(N + 1.0)
assert abs(lnZ - lnZ_ref) / abs(lnZ_ref) < 1e-6, (lnZ, lnZ_ref)
# pressure P = -dF/dV = N k_B T / V via finite difference of F = -kT ln Z
def F(Vv):
    return -k_B * T * ideal_gas_partition_function(Vv, T, mp, N)
dV = V * 1e-6
P = -(F(V + dV) - F(V - dV)) / (2.0 * dV)
assert abs(P - N * k_B * T / V) / (N * k_B * T / V) < 1e-4, P

print("ALL_OK")
