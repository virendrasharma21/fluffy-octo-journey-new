R = const.R
kB = const.k

# ---- joule_thomson_coefficient_ideal ----
# ideal gas default (symbolic EOS) -> exactly 0
mu_ideal = m.joule_thomson_coefficient_ideal(T=300.0, P=1.0e5, Cp=29.1)
assert mu_ideal == 0.0, mu_ideal
# explicit ideal-gas callable (finite-difference path) -> machine zero
mu_ideal2 = m.joule_thomson_coefficient_ideal(lambda T, P: R * T / P, T=300.0, P=1e5, Cp=29.1)
assert abs(mu_ideal2) < 1e-12, mu_ideal2

# van der Waals N2 molar volume by solving the cubic P v^3 - (P b + R T) v^2 + a v - a b = 0
a_vdw, b_vdw = 0.137, 3.87e-5
def V_vdw(T, P):
    coeffs = [P, -(P * b_vdw + R * T), a_vdw, -a_vdw * b_vdw]
    roots = np.roots(coeffs)
    real = roots[np.abs(roots.imag) < 1e-8].real
    real = real[real > b_vdw]  # physical: v > b
    return float(np.max(real))  # gas branch = largest real root
mu_vdw = m.joule_thomson_coefficient_ideal(V_vdw, T=300.0, P=1.0e5, Cp=29.1)
# positive (cooling) at 300 K, in the expected band
assert 1.5e-6 < mu_vdw < 3.5e-6, mu_vdw
# cross-check vs low-pressure closed form (2a/(RT) - b)/Cp (near-ideal at 1 bar)
mu_lowP = (2 * a_vdw / (R * 300.0) - b_vdw) / 29.1
assert abs(mu_vdw - mu_lowP) / mu_lowP < 0.05, (mu_vdw, mu_lowP)
# above inversion temperature (T_inv ~ 2a/(Rb) ~ 852 K) the sign flips negative
mu_hot = m.joule_thomson_coefficient_ideal(V_vdw, T=1000.0, P=1.0e5, Cp=29.1)
assert mu_hot < 0, mu_hot

# ---- mean_speed_maxwell ----
T, mp = 300.0, 4.65e-26
v_mean = m.mean_speed_maxwell(T, mp)
v_mean_cf = math.sqrt(8 * kB * T / (math.pi * mp))
assert abs(v_mean - v_mean_cf) < 1e-6 * v_mean_cf, (v_mean, v_mean_cf)
assert abs(v_mean - 476.0) < 5.0, v_mean  # ~476 m/s for N2-ish at 300 K
# moment=2 -> <v^2> = 3 kB T / m
v2 = m.mean_speed_maxwell(T, mp, moment=2)
assert abs(v2 - 3 * kB * T / mp) < 1e-6 * (3 * kB * T / mp), v2
# moment=0 -> normalization = 1
norm = m.mean_speed_maxwell(T, mp, moment=0)
assert abs(norm - 1.0) < 1e-6, norm

# ---- clausius_clapeyron ----
L = 4.07e4
T0, P0, Ttar = 373.15, 1.013e5, 363.15
P_int = m.clausius_clapeyron(L, T0, P0, Ttar)
P_cf = P0 * math.exp(-(L / R) * (1.0 / Ttar - 1.0 / T0))
assert abs(P_int - P_cf) / P_cf < 1e-4, (P_int, P_cf)
assert 6.8e4 < P_int < 7.2e4, P_int  # boiling-point depression ~7.0e4 Pa
# integrating back to T0 returns P0
assert abs(m.clausius_clapeyron(L, T0, P0, T0) - P0) < 1e-3, m.clausius_clapeyron(L, T0, P0, T0)
# custom delta_V_func reproduces the ideal-gas approx when given R T / P
P_custom = m.clausius_clapeyron(L, T0, P0, Ttar, delta_V_func=lambda T, P: R * T / P)
assert abs(P_custom - P_cf) / P_cf < 1e-4, (P_custom, P_cf)

# ---- dipole_radiation_power ----
eps0 = const.epsilon_0
cc = const.c
p0, w = 1.0e-29, 2.0e15  # optical-frequency oscillating dipole
prefac = 1.0 / (6 * math.pi * eps0 * cc**3)
# instantaneous at t=0: p_ddot = -p0 w^2 cos(0) = -p0 w^2 -> P = p0^2 w^4 /(6 pi eps0 c^3)
P_inst0 = m.dipole_radiation_power(lambda t: p0 * math.cos(w * t), 0.0)
P_inst0_cf = p0**2 * w**4 * prefac
assert abs(P_inst0 - P_inst0_cf) / P_inst0_cf < 1e-4, (P_inst0, P_inst0_cf)
# instantaneous at a phase where cos^2 = 1/2 (w t = pi/4)
t_q = (math.pi / 4) / w
P_q = m.dipole_radiation_power(lambda t: p0 * math.cos(w * t), t_q)
P_q_cf = p0**2 * w**4 * math.cos(w * t_q)**2 * prefac
assert abs(P_q - P_q_cf) / P_q_cf < 1e-3, (P_q, P_q_cf)
# cycle-averaged over one period -> p0^2 w^4 /(12 pi eps0 c^3)
Tper = 2 * math.pi / w
P_avg = m.dipole_radiation_power(lambda t: p0 * math.cos(w * t), 0.0, average_over=Tper)
P_avg_cf = 0.5 * p0**2 * w**4 * prefac
assert abs(P_avg - P_avg_cf) / P_avg_cf < 1e-3, (P_avg, P_avg_cf)
# vector dipole p(t) = (p0 cos wt, 0, 0) gives same instantaneous power as scalar
P_vec = m.dipole_radiation_power(lambda t: np.array([p0 * math.cos(w * t), 0.0, 0.0]), 0.0)
assert abs(P_vec - P_inst0_cf) / P_inst0_cf < 1e-4, (P_vec, P_inst0_cf)
print("thermo/EM all asserts passed")
