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
