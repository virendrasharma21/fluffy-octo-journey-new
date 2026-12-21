# ---- age_of_universe_approx ----
# Planck LCDM ~13.7 Gyr
H0 = 2.27e-18
t0 = m.age_of_universe_approx(H0, Omega_m=0.315, Omega_L=0.685, Omega_r=9.2e-5)
assert 4.0e17 < t0 < 4.6e17, t0  # ~13.8 Gyr = 4.35e17 s
# EdS closed-form cross-check: (2/3)/H0
t0_eds = m.age_of_universe_approx(H0, Omega_m=1.0, Omega_L=0.0, Omega_r=0.0)
assert abs(t0_eds - (2.0/3.0)/H0) / ((2.0/3.0)/H0) < 1e-4, (t0_eds, (2.0/3.0)/H0)

# ---- conformal_time_matter ----
H0c = 2.2e-18
eta_eds = m.conformal_time_matter(1.0, H0c, 1.0)  # pure matter
eta_cf = 2.0 * np.sqrt(1.0) / (H0c * np.sqrt(1.0))
assert abs(eta_eds - eta_cf) / eta_cf < 1e-4, (eta_eds, eta_cf)
# changing the model (Omega_m 1->0.3, add Lambda) changes the value.
# Lowering Omega_m raises the early-time integrand a^-1/2/sqrt(Om), so eta grows.
eta_lcdm = m.conformal_time_matter(1.0, H0c, 0.3, Omega_r=0.0, Omega_L=0.7)
assert abs(eta_lcdm - eta_eds) / eta_eds > 0.1, (eta_lcdm, eta_eds)
assert eta_lcdm > eta_eds, (eta_lcdm, eta_eds)
# smaller a => smaller eta (monotone, integral from 0)
assert m.conformal_time_matter(0.5, H0c, 1.0) < eta_eds

# ---- linear_perturbation_growth_EdS ----
# EdS: D(a) = a exactly
for a in (0.2, 0.5, 1.0):
    D = m.linear_perturbation_growth_EdS(a, Omega_m0=1.0, Omega_L0=0.0)
    assert abs(D - a) < 1e-4, (a, D)
# LCDM growth-suppression g = D/a ~ 0.78 at a=1
D1 = m.linear_perturbation_growth_EdS(1.0, Omega_m0=0.3, Omega_L0=0.7)
g = D1 / 1.0
assert 0.76 < g < 0.80, g

# ---- growth_factor_linear ----
# EdS: D(z)/D(0) = 1/(1+z)
for z in (0.5, 1.0, 3.0):
    Dz = m.growth_factor_linear(1.0, z, Omega_L=0.0)
    assert abs(Dz - 1.0/(1.0+z)) < 1e-4, (z, Dz)
# normalisation at z=0
assert abs(m.growth_factor_linear(0.315, 0.0) - 1.0) < 1e-8
# z=1 LCDM growth < EdS-equivalent normalized? compare to CPT fit value ~ 0.61-0.62
Dz1 = m.growth_factor_linear(0.315, 1.0)
assert 0.59 < Dz1 < 0.64, Dz1
print("group1 asserts passed")
