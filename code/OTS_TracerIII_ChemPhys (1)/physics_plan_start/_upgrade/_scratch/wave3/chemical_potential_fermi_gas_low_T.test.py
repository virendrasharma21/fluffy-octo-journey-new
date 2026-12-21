# Test: chemical_potential_fermi_gas_low_T
# Honest root-find of mu(T) from number conservation; checked vs Sommerfeld expansion
# and vs the exact T->0 limit mu=E_F.
f = m.chemical_potential_fermi_gas_low_T
k_B = m.k_B
eV = m.eV

E_F = 7.0 * eV

# --- Main check: k_B T / E_F = 0.1, numeric mu/E_F vs Sommerfeld quadratic ---
T = 0.1 * E_F / k_B            # so k_B T / E_F = 0.1
mu = f(E_F, T)
mu_ratio = mu / E_F
sommerfeld = 1.0 - np.pi**2 / 12.0 * 0.1**2     # ~ 0.9917547
assert abs(mu_ratio - 0.991774) < 5e-4, f"mu/E_F={mu_ratio}, expected ~0.991774"
assert abs(mu_ratio - sommerfeld) < 5e-4, f"mu/E_F={mu_ratio} vs Sommerfeld {sommerfeld}"

# --- Limiting case: T -> 0 gives mu = E_F exactly ---
assert abs(f(E_F, 0.0) - E_F) < 1e-30, "T->0 must give mu=E_F"
# very small but finite T should also be essentially E_F
mu_cold = f(E_F, 1e-4 * E_F / k_B)
assert abs(mu_cold / E_F - 1.0) < 1e-6, f"cold limit mu/E_F={mu_cold/E_F}"

# --- High T: expansion fails, integral solution still finite & below E_F ---
T_hi = 0.5 * E_F / k_B
mu_hi = f(E_F, T_hi) / E_F
assert mu_hi < 1.0, "mu must drop below E_F as T rises"
# Sommerfeld would give 0.79444; the true value differs noticeably
assert abs(mu_hi - (1.0 - np.pi**2 / 12.0 * 0.25)) > 1e-3, "expansion should fail at kT/E_F=0.5"

print("OK chemical_potential_fermi_gas_low_T: mu_ratio=%.6f sommerfeld=%.6f mu_hi=%.5f" % (mu_ratio, sommerfeld, mu_hi))
