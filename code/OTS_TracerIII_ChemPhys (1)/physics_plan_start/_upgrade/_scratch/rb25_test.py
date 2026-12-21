import numpy as np

# ====================== born_approximation_cross_section ======================
# Yukawa V(r) = V0 exp(-r/a)/r
V0 = 1.0e-28   # J*m
a_y = 1.0e-10  # m
k = 1.0e10     # 1/m
mass = m_e


def yukawa(r):
    return V0 * np.exp(-r / a_y) / r


def yukawa_analytic(theta):
    q = 2.0 * k * np.sin(theta / 2.0)
    pref = (2.0 * mass * V0 * a_y ** 2 / hbar ** 2) ** 2
    return pref / (1.0 + (q * a_y) ** 2) ** 2


# finite angle theta=pi/3 -> q=k, q*a=1
th = np.pi / 3.0
ds = born_approximation_cross_section(yukawa, k, th, mass)
ds_an = yukawa_analytic(th)
assert ds > 0, ds
assert abs(ds - ds_an) / ds_an < 1e-3, (ds, ds_an)

# at theta->0 reduces to the old forward prefactor (2 m V0 a^2/hbar^2)^2
ds_fwd = born_approximation_cross_section(yukawa, k, 1e-6, mass)
pref0 = (2.0 * mass * V0 * a_y ** 2 / hbar ** 2) ** 2
assert abs(ds_fwd - pref0) / pref0 < 1e-3, (ds_fwd, pref0)

# finite theta MUST fall off below the forward value (old bug returned the constant)
assert ds < ds_fwd, (ds, ds_fwd)
# monotone falloff with angle
ds_big = born_approximation_cross_section(yukawa, k, np.pi, mass)
assert ds_big < ds, (ds_big, ds)

# ====================== instanton_action_double_well ======================
m_inst = 1.0e-27
a_dw = 1.0e-9
omega0 = 1.0e13
lam = m_inst * omega0 ** 2 / (8.0 * a_dw ** 2)


def Vquartic(x):
    return lam * (x ** 2 - a_dw ** 2) ** 2


S = instanton_action_double_well(Vquartic, m_inst, -a_dw, a_dw)
S_analytic = (2.0 / 3.0) * m_inst * omega0 * a_dw ** 2  # = 6.667e-33 J*s
assert abs(S - S_analytic) / S_analytic < 1e-4, (S, S_analytic)
# limiting case: deeper barrier (larger lam) -> larger action (sqrt scaling)
lam2 = 4.0 * lam


def Vquartic2(x):
    return lam2 * (x ** 2 - a_dw ** 2) ** 2


S2 = instanton_action_double_well(Vquartic2, m_inst, -a_dw, a_dw)
assert abs(S2 / S - 2.0) < 1e-4, (S2, S)  # sqrt(4)=2

# ====================== absorption_cross_section_line ======================
f_osc = 0.4162  # Lyman-alpha
nu0 = const.c / 121.567e-9  # Hz
gamma = 9.94e7  # Hz (~ A21 for Ly-alpha)
S_int = absorption_cross_section_line(f_osc, nu0, gamma)  # nu_grid None -> integrated
S_rule = e_charge ** 2 * f_osc / (4.0 * epsilon_0 * m_e * c)
assert abs(S_int - S_rule) / S_rule < 1e-3, (S_int, S_rule)
assert abs(S_int - 1.10e-6) / 1.10e-6 < 0.05, S_int  # ~1.10e-6 m^2 Hz (sum rule)

# integrated value independent of gamma
S_int2 = absorption_cross_section_line(f_osc, nu0, 5.0 * gamma)
assert abs(S_int2 - S_int) / S_int < 1e-3, (S_int2, S_int)

# peak sigma scales as f_osc/gamma; sigma(nu0) on grid
sig0 = absorption_cross_section_line(f_osc, nu0, gamma, nu_grid=np.array([nu0]))[0]
A = e_charge ** 2 / (4.0 * epsilon_0 * m_e * c)
sig0_an = A * f_osc * (2.0 / (np.pi * gamma))
assert abs(sig0 - sig0_an) / sig0_an < 1e-9, (sig0, sig0_an)
# halving gamma doubles the peak
sig0_half = absorption_cross_section_line(f_osc, nu0, gamma / 2.0, nu_grid=np.array([nu0]))[0]
assert abs(sig0_half / sig0 - 2.0) < 1e-6, (sig0_half, sig0)

# ====================== first_order_energy_correction ======================
L = 1.0


def psi_n_factory(n):
    return lambda x: np.sqrt(2.0 / L) * np.sin(n * np.pi * x / L)


# constant perturbation -> E^(1)=V0 for all n
V0c = 3.0
for n in (1, 2, 5):
    E1 = first_order_energy_correction(psi_n_factory(n), lambda x: V0c, (0.0, L))
    assert abs(E1 - V0c) < 1e-6, (n, E1)

# linear ramp V=eps*x -> E^(1)=eps*L/2 independent of n
eps = 2.0
for n in (1, 3):
    E1r = first_order_energy_correction(psi_n_factory(n), lambda x: eps * x, (0.0, L))
    assert abs(E1r - eps * L / 2.0) < 1e-6, (n, E1r)

# n-dependent shift for a localized bump near centre
def bump(x):
    return 10.0 * np.exp(-((x - 0.5) / 0.02) ** 2)


E1a = first_order_energy_correction(psi_n_factory(1), bump, (0.0, L))
E1b = first_order_energy_correction(psi_n_factory(2), bump, (0.0, L))
assert E1a > 0 and E1b >= 0
assert abs(E1a - E1b) > 1e-3, (E1a, E1b)  # antinode vs node at centre

# ====================== landau_zener_probability ======================
delta = 1.0e-23   # J
alpha = 1.0e-12   # J/s
P = landau_zener_probability(delta, alpha)
P_formula = np.exp(-2.0 * np.pi * delta ** 2 / (hbar * alpha))
assert abs(P - P_formula) / P_formula < 0.01, (P, P_formula)
assert abs(P - 2.58e-3) / 2.58e-3 < 0.05, P

# fast sweep (large alpha) -> diabatic, P -> 1
P_fast = landau_zener_probability(delta, 1.0e-8)
assert P_fast > 0.99, P_fast
# slow sweep (small alpha) -> adiabatic, P -> 0
P_slow = landau_zener_probability(delta, 2.0e-14)
assert P_slow < 0.05, P_slow

print("ALL_ASSERTS_OK")
