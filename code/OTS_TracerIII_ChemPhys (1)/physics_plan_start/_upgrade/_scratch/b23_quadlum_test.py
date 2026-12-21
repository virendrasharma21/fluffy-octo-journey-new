Gc = const.G
cc = const.c
Msun = 1.989e30
m1 = 1.4 * Msun
m2 = 1.4 * Msun
M = m1 + m2
mu = m1 * m2 / M
a = 1.0e9
omega = np.sqrt(Gc * M / a**3)   # Keplerian orbital angular frequency (circular)

def I_ij(t):
    x = a * np.cos(omega * t)
    y = a * np.sin(omega * t)
    pos = np.array([x, y, 0.0])
    r2 = a**2
    return mu * (np.outer(pos, pos) - (1.0 / 3.0) * np.eye(3) * r2)

# pick a step small vs orbital period
T = 2 * np.pi / omega
dt = T / 2000.0
L = m.gw_quadrupole_formula_luminosity(I_ij, 0.37 * T, dt=dt)
L_peters = (32.0 / 5) * Gc**4 * m1**2 * m2**2 * M / (cc**5 * a**5)
assert abs(L - L_peters) < 2e-2 * L_peters, (L, L_peters)

# Instantaneous L is constant in time for a circular orbit: check at another phase
L2 = m.gw_quadrupole_formula_luminosity(I_ij, 0.81 * T, dt=dt)
assert abs(L2 - L_peters) < 2e-2 * L_peters, (L2, L_peters)
assert abs(L - L2) < 1e-3 * L_peters, (L, L2)

# Scaling check: doubling the orbital amplitude (a->2a at SAME omega) scales |dddI|^2 by (2)^...
# I ~ mu a^2, dddI ~ mu a^2 omega^3, |dddI|^2 ~ a^4 -> L scales by 16 at fixed omega.
def I_ij_2a(t):
    x = 2 * a * np.cos(omega * t)
    y = 2 * a * np.sin(omega * t)
    pos = np.array([x, y, 0.0])
    r2 = (2 * a)**2
    return mu * (np.outer(pos, pos) - (1.0 / 3.0) * np.eye(3) * r2)
L_2a = m.gw_quadrupole_formula_luminosity(I_ij_2a, 0.37 * T, dt=dt)
assert abs(L_2a - 16.0 * L) < 2e-2 * 16.0 * L, (L_2a, 16.0 * L)
print("quadlum ok", L, L_peters)