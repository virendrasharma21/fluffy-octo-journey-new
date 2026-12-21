# ---- integrated_sachs_wolfe_effect ----
# Static potential -> 0
assert abs(m.integrated_sachs_wolfe_effect(lambda eta: 0.0, 1.0, 5.0)) < 1e-30
# Constant decay rate reproduces old single-step value (2/c^2)*R*(eta_0-eta_rec)
R = -3.0e-20  # m^2/s^3, decaying potential
eta_rec, eta_0 = 1.0e13, 4.4e17
expected = (2.0 / m.c**2) * R * (eta_0 - eta_rec)
got = m.integrated_sachs_wolfe_effect(lambda eta: R, eta_rec, eta_0)
assert abs(got - expected) < abs(expected) * 1e-9, (got, expected)
# Decaying potential gives negative Delta T/T
assert got < 0
# Non-trivial integrand: dPhi/deta = R0 * exp(-eta/eta0): integral = R0*eta0*(e^{-a/eta0}-e^{-b/eta0})*(-1)
R0 = 1.0e-19
e0 = 1.0e17
f = lambda eta: R0 * np.exp(-eta / e0)
got2 = m.integrated_sachs_wolfe_effect(f, eta_rec, eta_0)
ana = (2.0 / m.c**2) * R0 * e0 * (np.exp(-eta_rec / e0) - np.exp(-eta_0 / e0))
assert abs(got2 - ana) < abs(ana) * 1e-6, (got2, ana)

# ---- visibility_function ----
# Build a sharp Gaussian free-electron "last-scattering" near z~1090.
# dtau/dz = n_e * sigma_T * c / ((1+z) H). Pick H const and n_e to shape dtau/dz
# as a Gaussian of area tau_total centred at z_star.
z_star, width = 1090.0, 20.0   # sharp recombination screen
sigma_T = const.physical_constants['Thomson cross section'][0]
H_const = 1.0e-16              # s^-1 (arbitrary but fixed)
tau_total = 8.0                # total optical depth through the screen
amp = tau_total / (width * np.sqrt(2 * np.pi))  # area under dtau/dz ~ tau_total
def n_e_func(z):
    gprof = amp * np.exp(-0.5 * ((z - z_star) / width)**2)
    return gprof * (1.0 + z) * H_const / (sigma_T * m.c)
def H_func(z):
    return H_const
# Visibility peaks sharply near z_star (a clear maximum over the screen, and far
# above values well away from decoupling).
zs = np.linspace(900, 1300, 4001)
gs = np.array([m.visibility_function(z, n_e_func, H_func) for z in zs])
z_peak = zs[int(np.argmax(gs))]
assert abs(z_peak - z_star) < 1.5 * width, (z_peak, z_star)     # peak at decoupling
assert gs.max() > m.visibility_function(500.0, n_e_func, H_func) * 1e3
assert gs.max() > m.visibility_function(2000.0, n_e_func, H_func) * 1e3
# integral of g dz over all redshift = 1 - exp(-tau_total) (last-scattering prob.)
zfull = np.linspace(0, 3000, 12001)
gfull = np.array([m.visibility_function(z, n_e_func, H_func) for z in zfull])
norm = np.trapezoid(gfull, zfull)
assert abs(norm - (1.0 - np.exp(-tau_total))) < 0.02, (norm, 1.0 - np.exp(-tau_total))
# With tau_total=8 this is ~0.99966, i.e. essentially 1 (normalized probability).
assert norm > 0.99
# At z=0 exp(-tau)=1, dtau/dz negligible -> g ~ 0 (non-negative)
assert m.visibility_function(0.0, n_e_func, H_func) >= 0.0

# ---- spherical_collapse_overdensity ----
dc = m.spherical_collapse_overdensity()
expected_dc = (3.0 / 20) * (12 * np.pi) ** (2.0 / 3)  # 1.68647
assert abs(dc - expected_dc) < 1e-3, (dc, expected_dc)
assert abs(dc - 1.68647) < 1e-3, dc

# ---- harrison_zeldovich_spectrum (general primordial spectrum) ----
A_s = 2.1e-9
# Scale-invariant recovers HZ exactly
assert abs(m.harrison_zeldovich_spectrum(A_s, 0.01) - A_s) < 1e-30
assert abs(m.harrison_zeldovich_spectrum(A_s, 10.0) - A_s) < 1e-30
# Planck tilt: ratio P/A_s = 2^{-0.035} at k=0.1 vs pivot 0.05
P = m.harrison_zeldovich_spectrum(A_s, 0.1, k_pivot=0.05, n_s=0.965)
ratio = P / A_s
assert abs(ratio - 2.0**(-0.035)) < 1e-9, (ratio, 2.0**(-0.035))
assert abs(ratio - 0.97603) < 1e-3, ratio
# Running term changes spectrum
P_run = m.harrison_zeldovich_spectrum(A_s, 0.1, k_pivot=0.05, n_s=0.965, alpha_s=-0.01)
assert P_run != P
print("ALL B18_A ASSERTIONS PASSED")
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
# ---- helium_4_mass_fraction_bbn (analytic default) ----
# Fiducial Planck point
yp = m.helium_4_mass_fraction_bbn(6.1, 3.046)
assert abs(yp - 0.2485) < 1e-9, yp
# N_eff dependence MUST now change the answer (old code dropped it)
yp_neff = m.helium_4_mass_fraction_bbn(6.1, 4.046)
assert abs(yp_neff - (0.2485 + 0.0016 * 0.25)) < 1e-9, yp_neff
assert abs(yp_neff - 0.2489) < 1e-9, yp_neff
assert yp_neff > yp, (yp_neff, yp)   # more relativistic species -> more He-4
# eta dependence (baryon density)
yp_eta = m.helium_4_mass_fraction_bbn(7.1, 3.046)
assert abs(yp_eta - (0.2485 + 0.0016 * 1.0)) < 1e-9, yp_eta
# Backward compatibility: single positional arg still works (old signature)
assert abs(m.helium_4_mass_fraction_bbn(6.1) - 0.2485) < 1e-9
# Lower eta -> lower Y_p (monotone in baryon density per the fit)
assert m.helium_4_mass_fraction_bbn(5.1, 3.046) < yp

# ---- full_network ODE path (real calculus) ----
yp_full = m.helium_4_mass_fraction_bbn(6.1, 3.046, full_network=True)
# Physically reasonable primordial helium fraction
assert 0.15 < yp_full < 0.35, yp_full
# Faster expansion (more neutrinos) -> earlier freeze-out -> MORE neutrons -> MORE He-4
yp_full_hi = m.helium_4_mass_fraction_bbn(6.1, 4.046, full_network=True)
assert yp_full_hi > yp_full, (yp_full_hi, yp_full)
# Returns a concrete float
assert isinstance(yp_full, float)
print("ALL B18_BBN ASSERTIONS PASSED")
