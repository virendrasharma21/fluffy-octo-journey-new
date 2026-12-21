hbar = const.hbar
m_e = const.m_e
k_B = const.k
e_charge = const.e
eV = const.eV

# ---------------------------------------------------------------------------
# 1. density_of_states_3d
# ---------------------------------------------------------------------------
E = 1.0 * eV
# parabolic default (grid integral) vs analytic sqrt(E) closed form
g_num = m.density_of_states_3d(E, m_e, n_grid=70)
g_analytic = (1.0 / (2.0 * np.pi**2)) * (2.0 * m_e / hbar**2)**1.5 * np.sqrt(E)
assert abs(g_num - g_analytic) / g_analytic < 0.15, (g_num, g_analytic)
# tight-binding: van Hove singularity at E=0 exceeds DOS at a band-edge energy
t = 1.0
a = 1.0
def E_tb(kx, ky, kz):
    return -2.0 * t * (np.cos(kx * a) + np.cos(ky * a) + np.cos(kz * a))
g_center = m.density_of_states_3d(0.0, E_of_k=E_tb, k_max=np.pi / a, n_grid=60)
g_edge = m.density_of_states_3d(5.0 * t, E_of_k=E_tb, k_max=np.pi / a, n_grid=60)
assert g_center > g_edge > 0.0, (g_center, g_edge)

# ---------------------------------------------------------------------------
# 2. electrocaloric_temperature_change
# ---------------------------------------------------------------------------
T = 300.0
C_vol = 2.0e6
# constant dP/dT = k -> closed form -(T/C) k (E2-E1)
kconst = -1.0e-3
dT_lin = m.electrocaloric_temperature_change(T, C_vol, dPdT_func=lambda E: kconst,
                                             E1=0.0, E2=1.0e6)
expected_lin = -(T / C_vol) * kconst * (1.0e6 - 0.0)
assert abs(dT_lin - expected_lin) < 1e-9, (dT_lin, expected_lin)
# field-dependent response: dP/dT = k0 * E -> integral = k0 * (E2^2/2)
k0 = -1.0e-9
dT_field = m.electrocaloric_temperature_change(T, C_vol, dPdT_func=lambda E: k0 * E,
                                               E1=0.0, E2=1.0e6)
expected_field = -(T / C_vol) * k0 * (1.0e6**2 / 2.0)
assert abs(dT_field - expected_field) / abs(expected_field) < 1e-6, (dT_field, expected_field)
# legacy path still works
dT_legacy = m.electrocaloric_temperature_change(T, C_vol, delta_P=0.05, E_applied=1.0e6)
assert abs(dT_legacy - (-(T / C_vol) * 0.05)) < 1e-9

# ---------------------------------------------------------------------------
# 3. gruneisen_parameter
# ---------------------------------------------------------------------------
# Theta_D(V) = C V^(-1/2) -> gamma = 1/2 exactly, independent of C, V
Cc = 1234.5
theta_of_V = lambda V: Cc * V**(-0.5)
V0 = 1.5e-29
gamma = m.gruneisen_parameter(V0, theta_of_V=theta_of_V)
assert abs(gamma - 0.5) < 1e-4, gamma
# legacy path
g_legacy = m.gruneisen_parameter(V0, dTheta_dV=-100.0, theta_D=300.0)
assert abs(g_legacy - (-V0 * (-100.0) / 300.0)) < 1e-12

# ---------------------------------------------------------------------------
# 4. nearly_free_electron_gap
# ---------------------------------------------------------------------------
VG = 1.5 * eV
a_lat = 3.0e-10
G = 2.0 * np.pi / a_lat
# V(x) = 2 VG cos(Gx) -> Fourier coeff = VG; gap at boundary = 2 VG
gap = m.nearly_free_electron_gap(V_func=lambda x: 2.0 * VG * np.cos(G * x), a=a_lat)
assert abs(gap - 2.0 * VG) / (2.0 * VG) < 1e-6, (gap, 2.0 * VG)
# legacy closed form
assert abs(m.nearly_free_electron_gap(VG) - 2.0 * VG) < 1e-30
# as |V_G| -> 0 the gap collapses
gap_small = m.nearly_free_electron_gap(V_func=lambda x: 2.0 * (1e-6 * eV) * np.cos(G * x), a=a_lat)
assert gap_small < gap, (gap_small, gap)

# ---------------------------------------------------------------------------
# 5. pyroelectric_coefficient
# ---------------------------------------------------------------------------
P_0 = 0.26
T_c = 400.0
beta = 0.5
P_s = lambda Tk: P_0 * (1.0 - Tk / T_c)**beta
Tp = 300.0
p_num = m.pyroelectric_coefficient(P_s_func=P_s, T=Tp)
p_analytic = -P_0 * beta / T_c * (1.0 - Tp / T_c)**(beta - 1.0)
assert abs(p_num - p_analytic) / abs(p_analytic) < 1e-4, (p_num, p_analytic)
# legacy identity path
assert abs(m.pyroelectric_coefficient(dP_dT=-3.3e-4) - (-3.3e-4)) < 1e-18

# ---------------------------------------------------------------------------
# 6. reciprocal_lattice_vector_cubic
# ---------------------------------------------------------------------------
a_c = 4.0e-10
h, kk, ll = 1, 1, 0
Gc = m.reciprocal_lattice_vector_cubic(a_c, h, kk, ll)
Gc_expected = (2.0 * np.pi / a_c) * np.sqrt(h**2 + kk**2 + ll**2)
assert abs(Gc - Gc_expected) / Gc_expected < 1e-9, (Gc, Gc_expected)
# hexagonal: compare |G| against 2*pi/d_hexagonal from the oracle's own d_spacing_hexagonal
a_h = 3.0e-10
c_h = 5.0e-10
A_hex = np.array([[a_h, 0.0, 0.0],
                  [-a_h / 2.0, a_h * np.sqrt(3.0) / 2.0, 0.0],
                  [0.0, 0.0, c_h]])
hh, kh, lh = 1, 2, 1
G_hex = m.reciprocal_lattice_vector_cubic(a_c, hh, kh, lh, lattice_vectors=A_hex)
d_hex = m.d_spacing_hexagonal(a_h, c_h, hh, kh, lh)
assert abs(G_hex - 2.0 * np.pi / d_hex) / (2.0 * np.pi / d_hex) < 1e-9, (G_hex, 2.0 * np.pi / d_hex)

# ---------------------------------------------------------------------------
# 7. seebeck_coefficient_mott
# ---------------------------------------------------------------------------
E_F = 5.0 * eV
Ts = 300.0
p_exp = 1.5
sigma0 = 1.0e6
sigma_E = lambda Ej: sigma0 * (Ej / E_F)**p_exp
S_num = m.seebeck_coefficient_mott(Ts, E_F, sigma_of_E=sigma_E)
S_analytic = -(np.pi**2 * k_B**2 * Ts * p_exp) / (3.0 * e_charge * E_F)
assert abs(S_num - S_analytic) / abs(S_analytic) < 1e-3, (S_num, S_analytic)
assert abs(S_num) < 1e-4 and abs(S_num) > 1e-6, S_num  # tens of microV/K
# legacy path
S_legacy = m.seebeck_coefficient_mott(Ts, E_F, sigma=1.0e6, dsigma_dE=1.0e6 * p_exp / E_F)
assert abs(S_legacy - S_analytic) / abs(S_analytic) < 1e-9

# ---------------------------------------------------------------------------
# 8. sommerfeld_electronic_heat_capacity
# ---------------------------------------------------------------------------
n_den = 5.0e28
E_Fs = 5.0 * eV
# low T: integral -> gamma T = (pi^2/2) n k_B^2 T / E_F
T_low = 30.0
C_num = m.sommerfeld_electronic_heat_capacity(n_den, T_low, E_Fs)
gamma_T = (np.pi**2 / 2.0) * n_den * k_B**2 * T_low / E_Fs
assert abs(C_num - gamma_T) / gamma_T < 0.02, (C_num, gamma_T)
# higher T: deviation from gamma T grows (positive O((kT/E_F)^2) correction relative scale)
T_hi = 0.1 * E_Fs / k_B
C_hi = m.sommerfeld_electronic_heat_capacity(n_den, T_hi, E_Fs)
gamma_T_hi = (np.pi**2 / 2.0) * n_den * k_B**2 * T_hi / E_Fs
rel_dev = abs(C_hi - gamma_T_hi) / gamma_T_hi
assert rel_dev > 0.01, rel_dev  # genuinely deviates from leading term

# ---------------------------------------------------------------------------
# 9. hysteresis_loop_energy_loss
# ---------------------------------------------------------------------------
H_c = 1000.0
B_r = 1.2
# square loop vertices (+/-H_c, +/-B_r) traced counterclockwise -> area 4 H_c B_r
H_sq = [H_c, -H_c, -H_c, H_c]
B_sq = [B_r, B_r, -B_r, -B_r]
W_sq = m.hysteresis_loop_energy_loss(B_r, H_c, H_array=H_sq, B_array=B_sq)
assert abs(W_sq - 4.0 * H_c * B_r) / (4.0 * H_c * B_r) < 1e-9, (W_sq, 4.0 * H_c * B_r)
# elliptical loop -> area pi H_c B_r
tt = np.linspace(0.0, 2.0 * np.pi, 2000, endpoint=False)
H_el = H_c * np.cos(tt)
B_el = B_r * np.sin(tt)
W_el = m.hysteresis_loop_energy_loss(B_r, H_c, H_array=H_el, B_array=B_el)
assert abs(W_el - np.pi * H_c * B_r) / (np.pi * H_c * B_r) < 1e-3, (W_el, np.pi * H_c * B_r)
# legacy rectangular approx
assert abs(m.hysteresis_loop_energy_loss(B_r, H_c) - 4.0 * H_c * B_r) < 1e-9

print("ALL ASSERTIONS PASSED")
