import math

# ---------------- hellmann_feynman_force ----------------
k = 100.0
Re = 1.0e-10
E_harm = lambda R: 0.5 * k * (R - Re) ** 2
# at R=1.5e-10 force = -k*(R-Re)
R = 1.5e-10
F = m.hellmann_feynman_force(E_harm, R, h=1e-13)
assert abs(F - (-k * (R - Re))) < 1e-3 * abs(k * (R - Re)), F
# at equilibrium force = 0
assert abs(m.hellmann_feynman_force(E_harm, Re, h=1e-13)) < 1e-9, "eq force not zero"

# Morse cross-check: analytic F = -dE/dR = -2 De a (1-e^{-a x}) e^{-a x}
De = 4.0e-19
a_m = 2.0e10
Re2 = 1.1e-10
E_morse = lambda R: De * (1 - math.exp(-a_m * (R - Re2))) ** 2
Rt = 1.3e-10
x = Rt - Re2
F_analytic = -2 * De * a_m * (1 - math.exp(-a_m * x)) * math.exp(-a_m * x)
F_num = m.hellmann_feynman_force(E_morse, Rt, h=1e-14)
assert abs(F_num - F_analytic) < 1e-2 * abs(F_analytic), (F_num, F_analytic)

# ---------------- comp_bdf2_step ----------------
# Stiff linear ODE y' = -15 y. f(t,y) = -15 y.
f_stiff = lambda t, y: -15.0 * y
y_n, y_nm1, dt = 1.0, 1.0, 0.1
y_np1 = m.comp_bdf2_step(f_stiff, y_n, y_nm1, 0.1, dt)
# Closed form for linear BDF2 step: y = (4 y_n - y_nm1)/3 / (1 + 10 dt)
expected = ((4 * y_n - y_nm1) / 3.0) / (1 + 10.0 * dt)
assert abs(y_np1 - expected) < 1e-9, (y_np1, expected)
# stable & positive (explicit Euler would give 1-1.5=-0.5 < 0)
assert 0.0 < y_np1 < 1.0, y_np1

# A genuinely nonlinear RHS to exercise the root find: y' = -10*y + sin(t)
f_nl = lambda t, y: -10.0 * y + math.sin(t)
yb = m.comp_bdf2_step(f_nl, 0.5, 0.4, 0.2, 0.05)
# verify residual of the BDF2 equation
a = (4 * 0.5 - 0.4) / 3.0
b = 2 * 0.05 / 3.0
assert abs(yb - a - b * f_nl(0.2, yb)) < 1e-9, "BDF2 residual nonzero"

# ---------------- chebyshev_spectral_derivative ----------------
N = 16
j = np.arange(N + 1)
xnodes = np.cos(np.pi * j / N)
u_exp = np.exp(xnodes)
du = m.chebyshev_spectral_derivative(u_exp, N)
assert np.max(np.abs(du - np.exp(xnodes))) < 1e-9, np.max(np.abs(du - np.exp(xnodes)))
# polynomial exactness: x^2 -> 2x
u_poly = xnodes ** 2
dpoly = m.chebyshev_spectral_derivative(u_poly, N)
assert np.max(np.abs(dpoly - 2 * xnodes)) < 1e-9, np.max(np.abs(dpoly - 2 * xnodes))

# ---------------- topological_charge_lattice ----------------
# zero field -> Q = 0
Fz = np.zeros((1, 4, 4, 1, 1))
assert abs(m.topological_charge_lattice(Fz, 1.0)) < 1e-15

# Single-site Abelian self-dual: F01 = F23 = B (antisymmetric), Nc=1.
B = 0.7
a_lat = 0.3
Fsd = np.zeros((4, 4, 1, 1), dtype=complex)
Fsd[0, 1, 0, 0] = B; Fsd[1, 0, 0, 0] = -B
Fsd[2, 3, 0, 0] = B; Fsd[3, 2, 0, 0] = -B
Q = m.topological_charge_lattice(Fsd, a_lat)
# eps F F = 8 B^2 ; Q = a^4 * 8 B^2 / (32 pi^2) = a^4 B^2 / (4 pi^2)
Qexp = a_lat ** 4 * B ** 2 / (4 * np.pi ** 2)
assert abs(Q - Qexp) < 1e-12, (Q, Qexp)
# anti-self-dual (flip F23 sign) -> opposite charge
Fasd = Fsd.copy()
Fasd[2, 3, 0, 0] = -B; Fasd[3, 2, 0, 0] = B
Qa = m.topological_charge_lattice(Fasd, a_lat)
assert abs(Qa + Qexp) < 1e-12, (Qa, Qexp)
