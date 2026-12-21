# ---- stat_mech_heat_capacity_two_level ----
# Real calculus: C = dU/dT with U = -d ln Z / d beta (sympy symbolic derivatives),
# cross-checked against the closed Schottky form C = N k_B x^2 / cosh^2(x), x=E_gap/(2 k_B T).
import numpy as np

# (1) x = E_gap/(k_B T) = 1 -> C/k_B = e/(e+1)^2 = 0.196612 (proposed_check 0.1966)
T = 100.0
E_gap = k_B * T                      # so E_gap/(k_B T) = 1
C = m.stat_mech_heat_capacity_two_level(E_gap, T, 1)
target = np.e / (np.e + 1.0)**2      # = 0.196612...
assert abs(C / k_B - target) < 1e-9, (C / k_B, target)
assert abs(C / k_B - 0.19661) < 1e-4, (C / k_B)

# (2) Cross-check vs Schottky closed form over a sweep of temperatures and N.
for Tt, Eg, Np in [(50.0, 3.0e-21, 4), (250.0, 1.5e-21, 1), (10.0, 2.0e-22, 7)]:
    Cnum = m.stat_mech_heat_capacity_two_level(Eg, Tt, Np)
    xx = Eg / (2.0 * k_B * Tt)
    C_schottky = Np * k_B * xx**2 / np.cosh(xx)**2
    assert abs(Cnum - C_schottky) < abs(C_schottky) * 1e-9 + 1e-30, (Cnum, C_schottky)

# (3) Schottky peak: maximal C/(N k_B) ~ 0.4392 at E_gap/(k_B T) ~ 2.40.
Eg = 1.0e-21
Cs = []
ys = np.linspace(1.5, 3.5, 401)      # y = E_gap/(k_B T)
for y in ys:
    Tt = Eg / (k_B * y)
    Cs.append(m.stat_mech_heat_capacity_two_level(Eg, Tt, 1) / k_B)
Cs = np.array(Cs)
ipk = int(np.argmax(Cs))
assert abs(Cs[ipk] - 0.4392) < 5e-3, Cs[ipk]
assert abs(ys[ipk] - 2.3994) < 0.03, ys[ipk]

# (4) Derivative sanity: numeric central difference of U(T) matches returned C at one point.
def U_of_T(Tt):
    b = 1.0 / (k_B * Tt)
    Z = 1.0 + np.exp(-b * E_gap)
    return E_gap * np.exp(-b * E_gap) / Z   # U per particle
T0, dT = 123.0, 1e-3
C_fd = (U_of_T(T0 + dT) - U_of_T(T0 - dT)) / (2 * dT)
C_ret = m.stat_mech_heat_capacity_two_level(E_gap, T0, 1)
assert abs(C_ret - C_fd) < abs(C_fd) * 1e-5, (C_ret, C_fd)

print("stat_mech_heat_capacity_two_level OK", C / k_B, Cs[ipk], ys[ipk])
