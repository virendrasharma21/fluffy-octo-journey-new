# ---- matter_power_spectrum_parametric ----
A_s, n_s, Om, h = 2.1e-9, 0.965, 0.315, 0.674
# At k=k_pivot, z=0: P = A_s * T(k_pivot)^2 * 1  (growth=1 at z=0)
kp = 0.05
P = m.matter_power_spectrum_parametric(kp, A_s, n_s, Om, h, z=0.0, k_pivot=kp)
Tkp = m.transfer_function_bbks(kp, Om, h)
expected = A_s * Tkp**2
assert abs(P - expected) / expected < 1e-6, (P, expected)
# z=0 growth must be exactly 1: ratio of full P to primordial*T^2 == 1
x = 0.1 / kp
P2 = m.matter_power_spectrum_parametric(0.1, A_s, n_s, Om, h, z=0.0, k_pivot=kp)
prim_T = A_s * x**(n_s - 1) * m.transfer_function_bbks(0.1, Om, h)**2
assert abs(P2 / prim_T - 1.0) < 1e-6, (P2, prim_T)
# Small-k limit: T(k)->1, so P -> primordial power law A_s*(k/kp)^(n_s-1)
ksmall = 1e-4
Psmall = m.matter_power_spectrum_parametric(ksmall, A_s, n_s, Om, h, z=0.0, k_pivot=kp)
Pprim_small = A_s * (ksmall / kp)**(n_s - 1)
assert abs(Psmall / Pprim_small - 1.0) < 1e-2, (Psmall, Pprim_small)
# Growth suppresses power at higher z: P(z=1) < P(z=0)
Pz1 = m.matter_power_spectrum_parametric(0.1, A_s, n_s, Om, h, z=1.0, k_pivot=kp)
assert Pz1 < P2, (Pz1, P2)
# Growth factor from ODE should agree with the LCDM-fit growth_factor_linear within ~3%
# (extract growth^2 = P(z)/P(0) at fixed k)
growth_sq = Pz1 / P2
D_fit = m.growth_factor_linear(Om, 1.0)   # normalized D(z=1)/D(0)
assert abs(np.sqrt(growth_sq) - D_fit) < 0.03, (np.sqrt(growth_sq), D_fit)
# EdS sanity: Omega_m=1 -> D(z) = 1/(1+z) exactly (matter-dominated growth D~a)
P_eds_0 = m.matter_power_spectrum_parametric(0.1, A_s, n_s, 1.0, h, z=0.0, k_pivot=kp)
P_eds_1 = m.matter_power_spectrum_parametric(0.1, A_s, n_s, 1.0, h, z=1.0, k_pivot=kp)
D_eds = np.sqrt(P_eds_1 / P_eds_0)
assert abs(D_eds - 0.5) < 1e-3, D_eds   # 1/(1+1) = 0.5

# ---- cosmo_dark_energy_coincidence ----
r0 = m.cosmo_dark_energy_coincidence()
assert abs(r0 - 0.315/0.685) < 1e-9, r0
assert abs(r0 - 0.4599) < 1e-3, r0
# ratio grows as (1+z)^3
r1 = m.cosmo_dark_energy_coincidence(z=1.0)
assert abs(r1 - (0.315/0.685) * 8.0) < 1e-9, r1
# Matter-Lambda equality: ratio == 1 at z ~ 0.296
z_eq = (0.685/0.315)**(1.0/3.0) - 1.0
assert abs(m.cosmo_dark_energy_coincidence(z=z_eq) - 1.0) < 1e-9, z_eq
assert abs(z_eq - 0.296) < 2e-3, z_eq
print("ALL B18_B ASSERTIONS PASSED")
