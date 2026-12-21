import math

# ---- 1. kubo_formula_conductivity ----
C0, tau, T, V = 2.0, 3e-13, 300.0, 1e-27
t_arr = np.linspace(0.0, 10.0 * tau, 4000)
acf = C0 * np.exp(-t_arr / tau)
# DC: integral -> C0*tau (minus exp(-10)*tau tail), sigma = V*C0*tau/(k_B*T)
sigma_dc = m.kubo_formula_conductivity(acf, t_arr, T, V, omega=0.0)
expected_dc = V * C0 * tau / (k_B * T)
assert math.isclose(sigma_dc, expected_dc, rel_tol=1e-3), (sigma_dc, expected_dc)
# AC limiting case: cosine transform of C0*exp(-t/tau) -> C0*tau/(1+(w tau)^2)
omega = 5e12
t_arr2 = np.linspace(0.0, 40.0 * tau, 20000)
acf2 = C0 * np.exp(-t_arr2 / tau)
sigma_ac = m.kubo_formula_conductivity(acf2, t_arr2, T, V, omega=omega)
expected_ac = V / (k_B * T) * C0 * tau / (1.0 + (omega * tau) ** 2)
assert math.isclose(sigma_ac, expected_ac, rel_tol=2e-3), (sigma_ac, expected_ac)

# ---- 2. sm_boltzmann_h_theorem ----
# 1D Maxwellian with variance sigma2 = kT/m. Use sigma2 = 1.0 (units arbitrary).
def maxwell_1d(sigma2):
    norm = 1.0 / math.sqrt(2.0 * math.pi * sigma2)
    return lambda v: norm * math.exp(-v * v / (2.0 * sigma2))

s2 = 1.0
H = m.sm_boltzmann_h_theorem(maxwell_1d(s2), -20.0, 20.0)
H_analytic = -0.5 * math.log(2.0 * math.pi * math.e * s2)
assert math.isclose(H, H_analytic, rel_tol=1e-4, abs_tol=1e-6), (H, H_analytic)
# Hotter (broader) distribution -> lower (more negative) H
H_hot = m.sm_boltzmann_h_theorem(maxwell_1d(4.0 * s2), -40.0, 40.0)
assert H_hot < H, (H_hot, H)

# ---- 3. sm_fluctuation_dissipation_classical ----
tau3 = 1e-3
C = lambda t: k_B * T * math.exp(-t / tau3)
chi = m.sm_fluctuation_dissipation_classical(C, T, t_max=np.inf)
assert math.isclose(chi, tau3, rel_tol=1e-4), (chi, tau3)
# finite t_max truncation reduces the area
chi_finite = m.sm_fluctuation_dissipation_classical(C, T, t_max=tau3)
assert chi_finite < chi and chi_finite > 0.0, (chi_finite, chi)

# ---- 4. sm_partition_harmonic ----
Tp, w = 300.0, 1e13
Z = m.sm_partition_harmonic(Tp, w)
Z_closed = 1.0 / (2.0 * math.sinh(hbar * w / (2.0 * k_B * Tp)))
assert math.isclose(Z, Z_closed, rel_tol=1e-10), (Z, Z_closed)
# High-T limit: Z -> k_B T/(hbar omega)
Th = 1e6
Zh = m.sm_partition_harmonic(Th, w)
Zh_hi = k_B * Th / (hbar * w)
assert math.isclose(Zh, Zh_hi, rel_tol=1e-3), (Zh, Zh_hi)

# ---- 5. sm_photon_number_density ----
n_cmb = m.sm_photon_number_density(2.725)
# Closed form cross-check: 2 zeta(3) (kT/hbar c)^3 / pi^2
zeta3 = 1.2020569031595942
n_closed = 2.0 * zeta3 * (k_B * 2.725 / (hbar * c)) ** 3 / math.pi ** 2
assert math.isclose(n_cmb, n_closed, rel_tol=1e-5), (n_cmb, n_closed)
assert 3.0e8 < n_cmb < 5.0e8, n_cmb

print("PASS")
