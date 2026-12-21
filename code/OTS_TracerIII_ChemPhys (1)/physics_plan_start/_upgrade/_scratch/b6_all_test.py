# ---- euler_lagrange_equation ----
q, qd, t = sp.symbols('q qd t')
m_, k_ = 1.0, 4.0
L = sp.Rational(1, 2) * m_ * qd**2 - sp.Rational(1, 2) * k_ * q**2
# solve for qddot (SHO): qddot = -k q / m
qddot_val = m.euler_lagrange_equation(L, q, qd, t, {q: 0.5, qd: 0.0, t: 0.0})
assert abs(qddot_val - (-2.0)) < 1e-9, qddot_val
# residual at given qddot=0 -> m*0 + k*q = k*q = 2.0
res = m.euler_lagrange_equation(L, q, qd, t, {q: 0.5, qd: 0.0, t: 0.0}, qddot_known=0.0)
assert abs(res - 2.0) < 1e-9, res
# closed-form cross-check across random points: residual == m*qddot + k*q
for qv, qddv in [(0.3, 1.1), (-0.7, -2.0), (2.0, 0.0)]:
    r = m.euler_lagrange_equation(L, q, qd, t, {q: qv, qd: 0.0, t: 0.0}, qddot_known=qddv)
    assert abs(r - (m_ * qddv + k_ * qv)) < 1e-9, (qv, qddv, r)

# pendulum check: L = 1/2 m l^2 thetadot^2 + m g l cos(theta) -> thetaddot = -(g/l) sin(theta)
th, thd, tt = sp.symbols('th thd tt')
mp, lp, gp = 2.0, 1.5, 9.81
Lp = sp.Rational(1, 2) * mp * lp**2 * thd**2 + mp * gp * lp * sp.cos(th)
thddot = m.euler_lagrange_equation(Lp, th, thd, tt, {th: 0.4, thd: 0.0, tt: 0.0})
assert abs(thddot - (-(gp / lp) * math.sin(0.4))) < 1e-9, thddot

# ---- hamiltons_principle_action ----
assert abs(m.hamiltons_principle_action(2.0, 0.0, 3.0) - 6.0) < 1e-12
assert abs(m.hamiltons_principle_action(lambda tt: 2.0, 0.0, 3.0) - 6.0) < 1e-9
# free particle L = 1/2 m v^2 const -> S = 1/2 m v^2 * (t2-t1)
mfp, vfp = 3.0, 2.0
Sfree = m.hamiltons_principle_action(lambda tt: 0.5 * mfp * vfp**2, 1.0, 4.0)
assert abs(Sfree - 0.5 * mfp * vfp**2 * 3.0) < 1e-9, Sfree
# SHO on-shell over one period -> 0 (virial: <T> = <V>)
A, w, ms, ks = 0.5, 2.0, 1.0, 4.0  # w = sqrt(k/m) = 2 (on-shell)
Tperiod = 2 * math.pi / w
def L_sho(tt):
    qq = A * math.cos(w * tt)
    qqd = -A * w * math.sin(w * tt)
    return 0.5 * ms * qqd**2 - 0.5 * ks * qq**2
S_sho = m.hamiltons_principle_action(L_sho, 0.0, Tperiod)
assert abs(S_sho) < 1e-7, S_sho

# ---- canonical_transformation_generating_function ----
qq, PP, ttt = sp.symbols('qq PP ttt')
F2_id = qq * PP
p_id, Q_id = m.canonical_transformation_generating_function(F2_id, qq, PP, {qq: 7.0, PP: 4.0})
assert abs(p_id - 4.0) < 1e-12 and abs(Q_id - 7.0) < 1e-12, (p_id, Q_id)
# point transformation F2 = q^2 * P -> p = 2 q P, Q = q^2
F2_pt = qq**2 * PP
p_pt, Q_pt = m.canonical_transformation_generating_function(F2_pt, qq, PP, {qq: 2.0, PP: 1.0})
assert abs(p_pt - 4.0) < 1e-12 and abs(Q_pt - 4.0) < 1e-12, (p_pt, Q_pt)
# time-dependent: F2 = q*P + a*t -> dF2/dt = a
a = sp.Symbol('a')
out = m.canonical_transformation_generating_function(qq * PP + 3 * ttt, qq, PP, {qq: 1.0, PP: 2.0, ttt: 0.0}, t_sym=ttt)
assert len(out) == 3 and abs(out[2] - 3.0) < 1e-12, out

# ---- small_oscillation_matrix ----
K = np.array([[7.0, -3.0], [-3.0, 7.0]])
M = np.eye(2)
om = m.small_oscillation_matrix(K, M)
assert abs(om[0] - 2.0) < 1e-9 and abs(om[1] - math.sqrt(10.0)) < 1e-9, om
# uncoupled (kc=0): K=4 I -> both modes sqrt(k/m)=2
om0 = m.small_oscillation_matrix(np.array([[4.0, 0.0], [0.0, 4.0]]), np.eye(2))
assert np.allclose(om0, [2.0, 2.0], atol=1e-9), om0
# general kc: k=4,m=1,kc=3 -> high mode sqrt((k+2kc)/m)=sqrt(10)
k_, m_, kc_ = 4.0, 1.0, 3.0
Kg = np.array([[k_ + kc_, -kc_], [-kc_, k_ + kc_]])
omg = m.small_oscillation_matrix(Kg, m_ * np.eye(2))
assert abs(omg[1] - math.sqrt((k_ + 2 * kc_) / m_)) < 1e-9, omg

# ---- coupled_oscillators_normal_modes ----
# N=2 equal masses, must match old closed form
def old_cnm(k1, k2, k_c, m1, m2):
    o1 = (k1 + k_c) / m1
    o2 = (k2 + k_c) / m2
    coup = k_c**2 / (m1 * m2)
    avg = (o1 + o2) / 2
    dff = math.sqrt((o1 - o2)**2 / 4 + coup)
    return math.sqrt(avg - dff), math.sqrt(avg + dff)
k1, k2, kc, m1, m2 = 3.0, 5.0, 2.0, 1.0, 2.0
Kc = np.array([[k1 + kc, -kc], [-kc, k2 + kc]])
Mc = np.diag([m1, m2])
freqs, modes = m.coupled_oscillators_normal_modes(Kc, Mc)
om_minus, om_plus = old_cnm(k1, k2, kc, m1, m2)
assert np.allclose(np.sort(freqs), np.sort([om_minus, om_plus]), atol=1e-9), (freqs, om_minus, om_plus)
assert modes.shape == (2, 2)
# N=3 uniform chain tridiag(2,-1), M=I -> sqrt(2-sqrt2), sqrt2, sqrt(2+sqrt2)
K3 = np.array([[2.0, -1.0, 0.0], [-1.0, 2.0, -1.0], [0.0, -1.0, 2.0]])
f3, _ = m.coupled_oscillators_normal_modes(K3, np.eye(3))
expected3 = np.sqrt(np.sort([2 - math.sqrt(2), 2.0, 2 + math.sqrt(2)]))
assert np.allclose(f3, expected3, atol=1e-9), (f3, expected3)
print("mech all asserts passed")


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
