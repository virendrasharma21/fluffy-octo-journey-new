# Test: electronic_specific_heat_coefficient
# Honest Sommerfeld gamma from the heat-capacity integral C_el(T)/T at low T,
# cross-checked against the closed form gamma = pi^2 n k_B^2 / (2 E_F).
f = m.electronic_specific_heat_coefficient
k_B = m.k_B
eV = m.eV

# --- Copper free-electron parameters ---
n = 8.5e28
E_F = 7.0 * eV
gamma_closed = np.pi**2 * n * k_B**2 / (2.0 * E_F)   # ~ 71.29 J/(m^3 K^2)

gamma_num = f(n, E_F)
assert abs(gamma_num - gamma_closed) / gamma_closed < 5e-3, \
    f"gamma_num={gamma_num} vs closed {gamma_closed}"
assert abs(gamma_num - 71.29) < 1.0, f"gamma_num={gamma_num}, expected ~71.3"

# --- Scaling check: gamma is independent of T_probe deep in the degenerate regime ---
T_F = E_F / k_B
g1 = f(n, E_F, T_probe=1e-3 * T_F)
g2 = f(n, E_F, T_probe=3e-3 * T_F)
assert abs(g1 - g2) / g1 < 1e-2, f"gamma should be T-independent at low T: {g1} vs {g2}"

# --- Linearity in n at fixed E_F: gamma proportional to n ---
g_double = f(2.0 * n, E_F)
assert abs(g_double - 2.0 * gamma_num) / (2.0 * gamma_num) < 5e-3, "gamma must scale linearly with n"

print("OK electronic_specific_heat_coefficient: gamma_num=%.4f closed=%.4f" % (gamma_num, gamma_closed))
