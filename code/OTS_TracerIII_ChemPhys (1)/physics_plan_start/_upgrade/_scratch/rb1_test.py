import numpy as np

# ---------------------------------------------------------------------------
# 1. gr_stress_energy_em : full EM stress-energy tensor with metric contraction
# ---------------------------------------------------------------------------
g = np.diag([-1.0, 1.0, 1.0, 1.0])
E = 1.0e5
# SI field tensor with F_{0i} = -E_i/c so the energy density is eps0 E^2/2.
Ex = E / c
F = np.zeros((4, 4))
F[0, 1] = -Ex
F[1, 0] = +Ex
T = m.gr_stress_energy_em(F, g)
assert T.shape == (4, 4)
# Symmetry of the stress-energy tensor.
assert np.allclose(T, T.T, atol=1e-30 + 1e-9 * np.max(np.abs(T)))
# Energy density T^{00} = eps0 E^2/2 (closed-form cross-check).
u = epsilon_0 * E ** 2 / 2.0
assert abs(T[0, 0] - u) / u < 1e-9, (T[0, 0], u)
# Principal pressures: -u along x, +u along y,z (pure E_x field).
assert abs(T[1, 1] - (-u)) / u < 1e-9
assert abs(T[2, 2] - u) / u < 1e-9
assert abs(T[3, 3] - u) / u < 1e-9
# Off-diagonals vanish.
off = T - np.diag(np.diag(T))
assert np.max(np.abs(off)) < 1e-9 * u
# Tracelessness g_{mu nu} T^{mu nu} = 0 to machine precision (convention-independent invariant).
trace = np.einsum('mn,mn->', g, T)
assert abs(trace) < 1e-6 * u, trace
# Limiting case: zero field -> zero tensor.
assert np.allclose(m.gr_stress_energy_em(np.zeros((4, 4)), g), 0.0)
# Legacy scalar mode preserved.
assert abs(m.gr_stress_energy_em(3.0) - 3.0 ** 2 / mu_0) < 1e-6

# ---------------------------------------------------------------------------
# 2. gr_weak_lensing_convergence_power : Limber line-of-sight integral
# ---------------------------------------------------------------------------
chi_s = 9.2571e25          # 3 Gpc in metres
A = 1.0e6
P_delta = lambda k, chi: A * k ** (-2.0)
Cl = m.gr_weak_lensing_convergence_power(1000.0, P_delta, chi_s,
                                         Omega_m=0.315, H0=2.18e-18)
assert np.isfinite(Cl) and Cl > 0.0, Cl
# Cross-validation: independent quad of the same integrand reproduces it.
H0 = 2.18e-18
pref = 1.5 * (H0 / c) ** 2 * 0.315
l = 1000.0
def integ(chi):
    if chi <= 0 or chi >= chi_s:
        return 0.0
    W = pref * chi * (chi_s - chi) / chi_s
    return W * W / chi ** 2 * P_delta(l / chi, chi)
ref, _ = integrate.quad(integ, 0.0, chi_s, limit=200)
assert abs(Cl - ref) / ref < 1e-6, (Cl, ref)
# More power -> more convergence power (monotone in amplitude A).
Cl2 = m.gr_weak_lensing_convergence_power(1000.0, lambda k, chi: 2 * A * k ** -2.0,
                                          chi_s, Omega_m=0.315, H0=2.18e-18)
assert Cl2 > Cl
# Legacy scalar power spectrum still returns a finite positive number.
Cl_legacy = m.gr_weak_lensing_convergence_power(1000.0, 1.0e6, chi_s)
assert np.isfinite(Cl_legacy) and Cl_legacy > 0.0

# ---------------------------------------------------------------------------
# 3. gw_energy_loss_quadrupole : Q_ij(t) -> 3rd derivative -> orbit-average
# ---------------------------------------------------------------------------
m1 = m2 = 1.4 * 1.989e30
a_sep = 1.0e9
P_num = m.gw_energy_loss_quadrupole(m1, m2, a_sep, e_orb=0.0)
M = m1 + m2
P_closed = (32.0 / 5.0) * G ** 4 * m1 ** 2 * m2 ** 2 * M / (c ** 5 * a_sep ** 5)
assert abs(P_num - P_closed) / P_closed < 0.01, (P_num, P_closed)
# Eccentric orbit Peters enhancement f(e=0.5) ~ 4.88.
P_ecc = m.gw_energy_loss_quadrupole(m1, m2, a_sep, e_orb=0.5)
f_e = (1 + 73.0 / 24 * 0.25 + 37.0 / 96 * 0.0625) / (1 - 0.25) ** 3.5
assert abs(P_ecc / P_closed - f_e) / f_e < 0.03, (P_ecc / P_closed, f_e)

# ---------------------------------------------------------------------------
# 4. gw_inspiral_frequency : integrate the chirp ODE (solve_ivp)
# ---------------------------------------------------------------------------
Mc = 1.2 * 1.989e30
f_num = m.gw_inspiral_frequency(Mc, 100.0, f_start=10.0)
Mcs = G * Mc / c ** 3
tc = (5.0 / 256.0) * Mcs ** (-5.0 / 3.0) * (np.pi * 10.0) ** (-8.0 / 3.0)
f_closed = (1.0 / np.pi) * (5 / (256 * (tc - 100.0))) ** (3.0 / 8) * Mcs ** (-5.0 / 8)
assert abs(f_num - f_closed) / f_closed < 1e-3, (f_num, f_closed)
assert 10.0 < f_num < 30.0          # "tens of Hz"
# Limiting case: at t -> 0 the integrated frequency returns to f_start.
f0 = m.gw_inspiral_frequency(Mc, 1e-6, f_start=10.0)
assert abs(f0 - 10.0) / 10.0 < 1e-4, f0

# ---------------------------------------------------------------------------
# 5. gw_quadrupole_formula_luminosity : I_ij(t) -> 3 time derivatives -> contract
# ---------------------------------------------------------------------------
mu = m1 * m2 / (m1 + m2)
w = np.sqrt(G * (m1 + m2) / a_sep ** 3)
def I_ij(t):
    x = a_sep * np.cos(w * t)
    y = a_sep * np.sin(w * t)
    pos = np.array([x, y, 0.0])
    r2 = x * x + y * y
    return mu * (np.outer(pos, pos) - (1.0 / 3.0) * np.eye(3) * r2)
# Use a derivative step small vs the orbital period.
T_orb = 2 * np.pi / w
L_num = m.gw_quadrupole_formula_luminosity(I_ij, T_orb * 0.137, dt=T_orb * 1e-4)
L_closed = (32.0 / 5.0) * G ** 4 * m1 ** 2 * m2 ** 2 * (m1 + m2) / (c ** 5 * a_sep ** 5)
assert abs(L_num - L_closed) / L_closed < 0.02, (L_num, L_closed)
# Legacy scalar third-derivative mode preserved.
val = 1.23e40
assert abs(m.gw_quadrupole_formula_luminosity(val) - G * val ** 2 / (5 * c ** 5)) < 1e-9 * abs(G * val ** 2 / (5 * c ** 5))

print("ALL_ASSERTS_OK")
