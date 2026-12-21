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
