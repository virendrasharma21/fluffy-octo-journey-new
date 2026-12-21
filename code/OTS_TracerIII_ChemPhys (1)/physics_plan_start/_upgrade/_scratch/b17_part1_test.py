# --- dark_energy_density_evolution ---
# Cosmological constant: rho constant for all z
w_lcdm = lambda a: -1.0
assert abs(m.dark_energy_density_evolution(1.0, w_lcdm, 0.0) - 1.0) < 1e-10
assert abs(m.dark_energy_density_evolution(7.0, w_lcdm, 3.0) - 7.0) < 1e-9
# CPL cross-check against closed form at z=1, a=0.5
w0, wa = -0.9, -0.1
w_cpl = lambda a: w0 + wa * (1.0 - a)
z = 1.0
got = m.dark_energy_density_evolution(1.0, w_cpl, z)
closed = (1 + z)**(3 * (1 + w0 + wa)) * np.exp(-3 * wa * z / (1 + z))
assert abs(closed - np.exp(0.15)) < 1e-9, closed
assert abs(got - closed) < 1e-6, (got, closed)
# proposed_check value ~1.16183
assert abs(got - 1.161834) < 1e-4, got

# --- fisher_matrix_element ---
A = np.array([[1.0, 0.0], [0.0, 2.0]])
model = lambda th: A @ np.asarray(th, dtype=float)
C_inv = np.eye(2)
th0 = np.array([0.3, -1.7])  # arbitrary; F must be independent of theta0
F00 = m.fisher_matrix_element(model, th0, C_inv, 0, 0)
F11 = m.fisher_matrix_element(model, th0, C_inv, 1, 1)
F01 = m.fisher_matrix_element(model, th0, C_inv, 0, 1)
assert abs(F00 - 1.0) < 1e-6, F00
assert abs(F11 - 4.0) < 1e-6, F11
assert abs(F01 - 0.0) < 1e-6, F01
# independence of theta0
F00b = m.fisher_matrix_element(model, np.array([5.0, 5.0]), C_inv, 0, 0)
assert abs(F00b - 1.0) < 1e-6, F00b

# --- linear_growth_rate ---
# EdS: f = 1 exactly at any z
assert abs(m.linear_growth_rate(1.0, 0.0) - 1.0) < 2e-3, m.linear_growth_rate(1.0, 0.0)
assert abs(m.linear_growth_rate(1.0, 2.0) - 1.0) < 2e-3, m.linear_growth_rate(1.0, 2.0)
# LCDM Omega_m=0.3 at z=0 -> f ~ 0.51, near Omega_m(0)^0.55
f0 = m.linear_growth_rate(0.3, 0.0)
fit = 0.3**0.55
assert abs(f0 - fit) < 0.03, (f0, fit)
assert 0.47 < f0 < 0.55, f0
# at high z f -> 1 (matter domination)
assert m.linear_growth_rate(0.3, 5.0) > 0.95

# --- cmb_angular_power_spectrum_cl ---
A_s = 2.1e-9
deta = 14000.0  # Mpc-ish comoving distance to LSS
# n_s = 1 plateau: l(l+1)C_l/(2pi) = A_s/9, independent of l
p2 = m.cmb_angular_power_spectrum_cl(2, A_s, 1.0, deta)
p10 = m.cmb_angular_power_spectrum_cl(10, A_s, 1.0, deta)
p30 = m.cmb_angular_power_spectrum_cl(30, A_s, 1.0, deta)
expected = A_s / 9.0
assert abs(p2 - expected) / expected < 0.05, (p2, expected)
assert abs(p10 - expected) / expected < 0.05, (p10, expected)
assert abs(p30 - expected) / expected < 0.05, (p30, expected)
# plateau flatness across l
assert abs(p2 - p30) / expected < 0.05, (p2, p30)
# red tilt n_s<1 raises low-l relative to high-l plateau
pr2 = m.cmb_angular_power_spectrum_cl(2, A_s, 0.96, deta)
pr30 = m.cmb_angular_power_spectrum_cl(30, A_s, 0.96, deta)
assert pr2 > pr30, (pr2, pr30)
print("PART1_OK")
