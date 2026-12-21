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
import math

hbar = const.hbar
m_e = const.m_e
eps0 = const.epsilon_0
ee = const.e

# ---------------- thomas_fermi_kinetic_energy ----------------
C_TF = (3.0 / 10) * (3 * np.pi ** 2) ** (2.0 / 3) * hbar ** 2 / m_e
# Uniform density over a box -> exact analytic value.
n0 = 1.0e29
L = 2.0e-10
bounds_box = ((0.0, L), (0.0, L), (0.0, L))
V = L ** 3
T = m.thomas_fermi_kinetic_energy(lambda x, y, z: n0 + 0 * x, bounds_box, grid=20)
T_exact = C_TF * n0 ** (5.0 / 3) * V
assert abs(T - T_exact) < 1e-9 * abs(T_exact), (T, T_exact)

# Non-uniform Gaussian bump: integral must be strictly less than uniform-at-peak,
# and strictly positive (demonstrates the spatial integral is non-trivial).
alpha_t = 4.0e20
peak = 1.0e29
nb = lambda x, y, z: peak * np.exp(-alpha_t * ((x - L / 2) ** 2 + (y - L / 2) ** 2 + (z - L / 2) ** 2))
Tb = m.thomas_fermi_kinetic_energy(nb, bounds_box, grid=48)
assert 0 < Tb < C_TF * peak ** (5.0 / 3) * V, (Tb,)

# ---------------- hartree_energy_dft ----------------
# Gaussian density: E_H = (N^2 e^2/(4 pi eps0)) sqrt(alpha/(2 pi))
N_el = 2.0
alpha = 1.0e20            # width^-2 (width ~1e-10 m)
pref = N_el * (alpha / np.pi) ** 1.5
W = 6.0e-10
b = ((-W, W), (-W, W), (-W, W))
ngauss = lambda x, y, z: pref * np.exp(-alpha * (x * x + y * y + z * z))
E_H = m.hartree_energy_dft(ngauss, b, n_grid=28)
E_H_exact = (N_el ** 2 * ee ** 2 / (4 * np.pi * eps0)) * math.sqrt(alpha / (2 * np.pi))
rel = abs(E_H - E_H_exact) / abs(E_H_exact)
assert rel < 0.05, (E_H, E_H_exact, rel)

# ---------------- hohenberg_kohn_functional ----------------
# Uniform test: v=-8/V, n=1 -> integral = -8 ; F_HK=5 -> E = -3.
Lh = 1.0e-9
Vh = Lh ** 3
bh = ((0.0, Lh), (0.0, Lh), (0.0, Lh))
v_uniform = lambda x, y, z: -8.0 / Vh + 0 * x
n_uniform = lambda x, y, z: 1.0 + 0 * x
E = m.hohenberg_kohn_functional(5.0, v_uniform, n_uniform, bh)
assert abs(E - (-3.0)) < 1e-9, E

# Non-trivial: linear potential v=g*x times density n=const -> integral = g*const*(L^2/2)*L*L
g = 3.0e10
vc = lambda x, y, z: g * x
nc = lambda x, y, z: 2.0 + 0 * x
E2 = m.hohenberg_kohn_functional(0.0, vc, nc, bh)
# integral = 2*g * [int x dx over (0,L)] * L * L = 2*g*(L^2/2)*L^2 = g*L^4
E2_exact = g * Lh ** 4
assert abs(E2 - E2_exact) < 1e-6 * abs(E2_exact), (E2, E2_exact)
import math

eps0 = const.epsilon_0
ee = const.e

# ---------------- pbe_exchange_correlation ----------------
# grad_n = 0 -> exactly the LDA (Dirac) value.
n_up = 5.0e28
n_dn = 5.0e28
n_tot = n_up + n_dn
lda = (-(3.0 / 4) * (3 * n_tot / np.pi) ** (1.0 / 3) * ee ** 2 / (4 * np.pi * eps0)) * n_tot
val0 = m.pbe_exchange_correlation(n_up, n_dn, 0.0, 0.0)
assert abs(val0 - lda) < 1e-9 * abs(lda), (val0, lda)

# Large gradient -> F_x saturates to 1+kappa = 1.804 (so |val| ~ 1.804 * |LDA|).
big = 1.0e43          # s ~ 3500, deep in the saturation regime
val_big = m.pbe_exchange_correlation(n_up, n_dn, big, 0.0)
ratio = val_big / lda
assert abs(ratio - 1.804) < 1e-3, ratio

# Intermediate gradient: enhancement strictly between 1 and 1.804 -> |val| > |LDA|.
# All values negative, so more-enhanced => more negative: lda*1.804 < val_mid < lda.
val_mid = m.pbe_exchange_correlation(n_up, n_dn, 5.0e38, 5.0e38)
assert lda * 1.804 < val_mid < lda, (val_mid, lda)

# Explicit F_x cross-check at a chosen s.
n_t = 1.0e29
grad = 2.0e38
kF = (3 * np.pi ** 2 * n_t) ** (1.0 / 3)
s = grad / (2 * kF * n_t)
Fx = 1 + 0.804 - 0.804 / (1 + 0.21951 * s ** 2 / 0.804)
eps_lda = -(3.0 / 4) * (3 * n_t / np.pi) ** (1.0 / 3) * ee ** 2 / (4 * np.pi * eps0)
expect = n_t * eps_lda * Fx
got = m.pbe_exchange_correlation(n_t / 2, n_t / 2, grad / 2, grad / 2)
assert abs(got - expect) < 1e-6 * abs(expect), (got, expect)

# ---------------- comp_ewald_real_fn (full Ewald) ----------------
L = 1.0e-9
charges = np.array([ee, -ee])
positions = np.array([[0.0, 0.0, 0.0],
                      [0.5e-9, 0.5e-9, 0.5e-9]])
# Total energy must be (approximately) independent of the splitting parameter alpha.
base_alpha = 3.0 / L
energies = []
for fac in (0.7, 1.0, 1.3):
    a = base_alpha * fac
    E = m.comp_ewald_real_fn(charges, positions, L, a, n_real=4, k_max=10)
    energies.append(E)
energies = np.array(energies)
spread = (energies.max() - energies.min()) / abs(np.mean(energies))
assert spread < 0.01, (energies, spread)

# Energy of this NaCl-like pair lattice should be negative (attractive Madelung).
assert np.mean(energies) < 0, energies

# Per-ion energy normalized by Coulomb scale e^2/(4 pi eps0 d), d = nn distance L/2,
# should be of order the NaCl Madelung constant (~ -1.7476) within a factor.
d_nn = L / 2.0
coul = ee ** 2 / (4 * np.pi * eps0 * d_nn)
madelung_like = np.mean(energies) / coul   # total for 2 ions
per_ion = madelung_like / 2.0 * 2.0        # report scale
assert -3.0 < madelung_like < 0.0, madelung_like

# Trivial check: zero charges -> zero energy.
z = m.comp_ewald_real_fn(np.array([0.0, 0.0]), positions, L, base_alpha, n_real=2, k_max=4)
assert abs(z) < 1e-30, z
