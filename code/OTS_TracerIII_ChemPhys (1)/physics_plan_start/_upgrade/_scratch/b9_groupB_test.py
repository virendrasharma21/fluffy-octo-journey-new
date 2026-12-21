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
