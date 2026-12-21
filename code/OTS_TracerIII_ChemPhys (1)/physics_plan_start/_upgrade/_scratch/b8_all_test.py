# ---- basic_displacement_current ----
t_s, w_s, E0_s = sp.symbols('t w E0')
Eexpr = E0_s * sp.sin(w_s * t_s)
# substitute params into the expression so it has a single free symbol (t)
Eexpr_num = Eexpr.subs({E0_s: 1.0, w_s: 2.0})
eps0 = const.epsilon_0
jd0 = m.basic_displacement_current(Eexpr_num, 0.0, eps0)
assert abs(jd0 - eps0 * 1.0 * 2.0) < 1e-22, jd0          # eps0*E0*w at t=0
# DC field (constant callable) -> 0
jd_dc = m.basic_displacement_current(lambda t: 5.0, 3.0, eps0)
assert abs(jd_dc) < 1e-18, jd_dc
# numeric callable cross-check vs sympy at a non-trivial time
f = lambda t: 1.0 * np.sin(2.0 * t)
jd_num = m.basic_displacement_current(f, 0.3, eps0)
jd_sym = m.basic_displacement_current(Eexpr_num, 0.3, eps0)
assert abs(jd_num - jd_sym) < 1e-15, (jd_num, jd_sym)
# default epsilon == epsilon_0
assert abs(m.basic_displacement_current(Eexpr_num, 0.0) - jd0) < 1e-30

# ---- cyclic_coordinate_conservation ----
r, rdot, phi, phidot, mm = sp.symbols('r rdot phi phidot m')
V = sp.Function('V')
Lax = mm/2 * (rdot**2 + r**2 * phidot**2) - V(r)
res, p_phi = m.cyclic_coordinate_conservation(Lax, phi, phidot, {mm: 1.0, r: 2.0, phidot: 0.5})
assert abs(res) < 1e-12, res                              # phi is cyclic -> dL/dphi = 0
assert abs(p_phi - 2.0) < 1e-12, p_phi                    # p_phi = m r^2 phidot = 2.0
# r is NOT cyclic (dL/dr != 0): check residual nonzero with a concrete V
Lax2 = mm/2 * (rdot**2 + r**2 * phidot**2) - r**2
res_r, p_r = m.cyclic_coordinate_conservation(Lax2, r, rdot, {mm: 1.0, r: 2.0, rdot: 3.0, phidot: 0.5})
assert abs(res_r) > 1e-6, res_r                           # dL/dr = m r phidot^2 - 2r != 0
assert abs(p_r - 3.0) < 1e-12, p_r                        # p_r = m*rdot = 3

# ---- generalized_momentum ----
qd, msym = sp.symbols('qdot m')
Lkin = msym * qd**2 / 2
p1 = m.generalized_momentum(Lkin, qd, {msym: 2.0, qd: 3.0})
assert abs(p1 - 6.0) < 1e-12, p1                          # matches old kinetic case
# relativistic Lagrangian: p = gamma m qdot
cc = const.c
Lrel = -msym * cc**2 * sp.sqrt(1 - qd**2 / cc**2)
v = 0.6 * cc
gamma = 1.0 / np.sqrt(1 - 0.6**2)                         # 1.25
p_rel = m.generalized_momentum(Lrel, qd, {msym: 1.0, qd: v})
assert abs(p_rel - gamma * 1.0 * v) < 1e-3 * abs(gamma * v), p_rel
# magnetic-coupling Lagrangian L = m qdot^2/2 + A qdot -> p = m qdot + A
Asym = sp.symbols('A')
Lmag = msym * qd**2 / 2 + Asym * qd
p_mag = m.generalized_momentum(Lmag, qd, {msym: 2.0, qd: 3.0, Asym: 4.0})
assert abs(p_mag - (2.0 * 3.0 + 4.0)) < 1e-12, p_mag

# ---- isothermal_work ----
Rg = const.R
n, T = 1.0, 300.0
P_ideal = lambda Vv: n * Rg * T / Vv
W = m.isothermal_work(P_ideal, 1e-3, 2e-3)
W_closed = n * Rg * T * np.log(2e-3 / 1e-3)
assert abs(W - W_closed) < 1e-6, (W, W_closed)
assert abs(W - 1728.94) < 0.1, W
# van der Waals cross-check vs analytic integral
a, b = 0.1, 5e-5
P_vdw = lambda Vv: n * Rg * T / (Vv - n * b) - a * n**2 / Vv**2
W_vdw = m.isothermal_work(P_vdw, 1e-3, 2e-3)
W_vdw_closed = n * Rg * T * np.log((2e-3 - n*b) / (1e-3 - n*b)) + a * n**2 * (1/2e-3 - 1/1e-3)
assert abs(W_vdw - W_vdw_closed) < 1e-4, (W_vdw, W_vdw_closed)

# ---- damped_oscillator_amplitude ----
A0, g, w0 = 1.0, 0.5, 2.0
wd = np.sqrt(w0**2 - g**2)
x_ode = m.damped_oscillator_amplitude(A0, g, 1.0, w0, v0=0.0)
x_closed = A0 * np.exp(-g * 1.0) * (np.cos(wd * 1.0) + (g / wd) * np.sin(wd * 1.0))
assert abs(x_ode - x_closed) < 1e-6, (x_ode, x_closed)
assert abs(x_ode - (-0.0706445509)) < 1e-6, x_ode
# critically damped: x(t)=A0 (1 + g t) exp(-g t)
xc = m.damped_oscillator_amplitude(1.0, 2.0, 1.0, 2.0, v0=0.0)
xc_closed = 1.0 * (1 + 2.0 * 1.0) * np.exp(-2.0 * 1.0)
assert abs(xc - xc_closed) < 1e-6, (xc, xc_closed)
# overdamped: roots r1,r2 = -g +/- sqrt(g^2 - w0^2)
g2, w02 = 3.0, 2.0
xo = m.damped_oscillator_amplitude(1.0, g2, 1.0, w02, v0=0.0)
s = np.sqrt(g2**2 - w02**2)
r1, r2 = -g2 + s, -g2 - s
# x(0)=1, x'(0)=0 -> C1 r1 + C2 r2 = 0, C1 + C2 = 1
C1 = -r2 / (r1 - r2); C2 = r1 / (r1 - r2)
xo_closed = C1 * np.exp(r1 * 1.0) + C2 * np.exp(r2 * 1.0)
assert abs(xo - xo_closed) < 1e-6, (xo, xo_closed)
# t=0 returns A0 exactly
assert abs(m.damped_oscillator_amplitude(0.7, 0.5, 0.0, 2.0) - 0.7) < 1e-15

# ---- maxwell_relation_dv_dt ----
Rg = const.R
def G_ideal(T, P):
    Pref = 1e5
    return Rg * T * sp.log(P / Pref) + T**2   # f(T)=T^2 cancels in V and in the cross-deriv test
dVdT, residual = m.maxwell_relation_dv_dt(G_ideal, 300.0, 1e5)
assert abs(dVdT - Rg / 1e5) < 1e-12, dVdT     # (dV/dT)_P = R/P = 8.314e-5
assert abs(residual) < 1e-15, residual        # equality of mixed partials
# a non-ideal G: G = a*T*P + b*P^2 -> V=aT+2bP, (dV/dT)_P=a; S=-aP, -(dS/dP)=a -> equal
def G_quad(T, P):
    return 2.0 * T * P + 3.0 * P**2
dVdT2, res2 = m.maxwell_relation_dv_dt(G_quad, 300.0, 1e5)
assert abs(dVdT2 - 2.0) < 1e-9, dVdT2
assert abs(res2) < 1e-6, res2

print("all assertions passed")
