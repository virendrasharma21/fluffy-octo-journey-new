import numpy as np

# ---------------------------------------------------------------------------
# 1. vacuum_polarization_uehling
# ---------------------------------------------------------------------------
# Cross-check the spectral integral (via 1/u substitution) against a direct
# quad over t in [1, 50] for a moderate x, and confirm sign + asymptotic order.
m_e = m.m_e; c = m.c; hbar = m.hbar; eps0 = m.epsilon_0; e = m.e_charge; afs = m.alpha_fs

def direct_uehling(r, alpha_em):
    x = m_e * c * r / hbar
    def f(t):
        return np.exp(-2.0 * x * t) * (1.0 + 1.0 / (2.0 * t * t)) * np.sqrt(t * t - 1.0) / (t * t)
    val, _ = integrate.quad(f, 1.0, 200.0, limit=300)
    coulomb = e**2 / (4.0 * np.pi * eps0 * r)
    return -(2.0 * alpha_em / (3.0 * np.pi)) * coulomb * val

# pick r so that x = m_e c r / hbar = 3
r3 = 3.0 * hbar / (m_e * c)
got = m.vacuum_polarization_uehling(r3)
ref = direct_uehling(r3, afs)
assert got < 0.0, "Uehling potential must be negative (attractive screening)"
assert abs(got - ref) / abs(ref) < 1e-6, f"spectral vs direct mismatch: {got} vs {ref}"
# Leading-order Laplace (saddle at t=1) cross-check of the spectral integral:
#   integral ~ e^{-2x} * (3/2) * sqrt(pi/2) * (2x)^{-3/2}.  Approaches the true value from below as x grows.
x = 3.0
spectral_asymp = np.exp(-2.0 * x) * 1.5 * np.sqrt(np.pi / 2.0) * (2.0 * x)**(-1.5)
asymp = -(2.0 * afs / (3.0 * np.pi)) * (e**2 / (4.0 * np.pi * eps0 * r3)) * spectral_asymp
assert 0.5 < got / asymp < 1.0, f"asymptotic order mismatch: {got} vs {asymp}, ratio={got/asymp}"

# ---------------------------------------------------------------------------
# 2. viola_seaborg_alpha_halflife  (Gamow integral)
# ---------------------------------------------------------------------------
t_po212 = m.viola_seaborg_alpha_halflife(82, 208, 8.954)
# order of magnitude: between 1e-9 and 1e-4 s (measured 3e-7 s)
assert 1e-9 < t_po212 < 1e-4, f"Po-212 t_half out of range: {t_po212}"
# Strong 1/sqrt(Q) sensitivity: +1 MeV shortens half-life by orders of magnitude
t_hiQ = m.viola_seaborg_alpha_halflife(82, 208, 9.954)
assert t_hiQ < t_po212 / 10.0, f"Q sensitivity too weak: {t_po212} -> {t_hiQ}"
t_loQ = m.viola_seaborg_alpha_halflife(82, 208, 7.954)
assert t_loQ > t_po212 * 10.0, f"Q sensitivity too weak (low Q): {t_po212} -> {t_loQ}"

# ---------------------------------------------------------------------------
# 3. muon_lifetime_from_fermi  (phase-space integral)
# ---------------------------------------------------------------------------
tau_massless = m.muon_lifetime_from_fermi(include_phase_space=False)
assert abs(tau_massless - 2.187e-6) / 2.187e-6 < 0.02, f"massless tau off: {tau_massless}"
tau_full = m.muon_lifetime_from_fermi(include_phase_space=True)
# f(x) ~ 0.999813 -> tau slightly longer
assert tau_full > tau_massless, "finite m_e should lengthen tau"
assert abs(tau_full - tau_massless) / tau_massless < 1e-3, "m_e correction should be sub-permille"
# both near the measured 2.197e-6 s order
assert 2.0e-6 < tau_full < 2.3e-6, f"tau_full out of band: {tau_full}"

# ---------------------------------------------------------------------------
# 4. bremsstrahlung_spectrum_endpoint  (Bethe-Heitler integral)
# ---------------------------------------------------------------------------
E0 = 1.0  # J
rad = m.bremsstrahlung_spectrum_endpoint(E0, X0=1.0)  # integrated radiated energy per X0
assert abs(rad - E0 / 1.0) < 1e-4, f"radiated energy should be E0/X0=1.0, got {rad}"
rad2 = m.bremsstrahlung_spectrum_endpoint(2.0, X0=2.0)
assert abs(rad2 - 2.0 / 2.0) < 1e-4, f"radiated energy E0/X0=1.0, got {rad2}"
# spectral value at a given E_gamma
spec = m.bremsstrahlung_spectrum_endpoint(E0, X0=1.0, E_gamma=0.5 * E0)
u = 0.5
expect_spec = (1.0 / (1.0 * 0.5 * E0)) * (4.0/3.0 - 4.0/3.0 * u + u * u)
assert abs(spec - expect_spec) < 1e-9, f"spectral value mismatch: {spec} vs {expect_spec}"

# ---------------------------------------------------------------------------
# 5. evaporation_spectrum_neutron  (normalization + mean by integration)
# ---------------------------------------------------------------------------
T = 1.5
mean_E = m.evaporation_spectrum_neutron(0.0, T, return_mean=True)
assert abs(mean_E - 2.0 * T) < 1e-6, f"<E> should be 2T={3.0}, got {mean_E}"
# normalized spectrum integrates to 1
norm_int, _ = integrate.quad(lambda E: m.evaporation_spectrum_neutron(E, T, normalized=True), 0.0, np.inf)
assert abs(norm_int - 1.0) < 1e-6, f"normalized spectrum should integrate to 1, got {norm_int}"
# unnormalized value matches E exp(-E/T)
raw = m.evaporation_spectrum_neutron(2.0, T, normalized=False)
assert abs(raw - 2.0 * np.exp(-2.0 / T)) < 1e-12

# ---------------------------------------------------------------------------
# 6. integrated_luminosity  (integral of L(t))
# ---------------------------------------------------------------------------
L0 = 1e38
Tr = 1e7
# constant (legacy float) reproduces L0*T
assert abs(m.integrated_luminosity(L0, Tr) - L0 * Tr) / (L0 * Tr) < 1e-9
# constant callable too
assert abs(m.integrated_luminosity(lambda t: L0, Tr) - L0 * Tr) / (L0 * Tr) < 1e-9
# exponential burn-off, T = tau -> L0*tau*(1-1/e)
tau = 5e6
exp_int = m.integrated_luminosity(lambda t: L0 * np.exp(-t / tau), tau)
expect = L0 * tau * (1.0 - np.exp(-1.0))
assert abs(exp_int - expect) / expect < 1e-6, f"exp burn-off mismatch: {exp_int} vs {expect}"

# ---------------------------------------------------------------------------
# 7. neutral_current_cross_section  (dsigma/dy integral)
# ---------------------------------------------------------------------------
G_F = 1.1663787e-5
s = 100.0
sw = 0.231
sigma = m.neutral_current_cross_section(G_F, s, sw)
g_L = -0.5 + sw; g_R = sw
closed = G_F**2 * s / np.pi * (g_L**2 + g_R**2 / 3.0)
assert abs(sigma - closed) / closed < 1e-9, f"NC sigma mismatch: {sigma} vs {closed}"
# pure left-handed (g_R=0 -> sw=0): flat dsigma/dy, sigma = G_F^2 s g_L^2/pi with g_L=-1/2
sigma_L = m.neutral_current_cross_section(G_F, s, 0.0)
assert abs(sigma_L - G_F**2 * s / np.pi * 0.25) / (G_F**2 * s / np.pi * 0.25) < 1e-9

# ---------------------------------------------------------------------------
# 8. nuclear_level_spacing  (Bethe Fermi-gas level density)
# ---------------------------------------------------------------------------
D = m.nuclear_level_spacing(238, 6.0)
# closed-form cross-check
a = 238 / 8.0; U = 6.0
rho_cf = (np.sqrt(np.pi) / 12.0) * np.exp(2.0 * np.sqrt(a * U)) / (a**0.25 * U**1.25)
D_cf = 1.0 / rho_cf
assert abs(D - D_cf) / D_cf < 1e-9, f"level spacing mismatch: {D} vs {D_cf}"
# heavy-nucleus statistical level spacing at ~6 MeV excitation is tiny (sub-eV to keV scale).
# 1/rho(6 MeV) for A=238 falls in the ~1e-10..1e-3 MeV window depending on a and back-shift.
assert 1e-11 < D < 1e-1, f"D out of expected heavy-nucleus range: {D} MeV"
assert D < m.nuclear_level_spacing(238, 3.0), "spacing must shrink as excitation U increases"

# ---------------------------------------------------------------------------
# 9. secular_equilibrium_activity  (Bateman ODE)
# ---------------------------------------------------------------------------
# secular regime: lambda_p << lambda_d, evaluate at large t -> A_d -> A_p0
lam_p = 1e-9   # long-lived parent
lam_d = 1e-3   # short-lived daughter
N_p0 = 1e12
A_p0 = lam_p * N_p0
A_d = m.secular_equilibrium_activity(lam_p, lam_d, N_p0=N_p0, t=2e4)
assert abs(A_d - A_p0) / A_p0 < 1e-2, f"secular equilibrium not reached: {A_d} vs {A_p0}"
# Bateman analytic cross-check at intermediate time (transient regime)
lam_p2, lam_d2 = 0.1, 0.3
N0 = 1.0
tt = 5.0
A_num = m.secular_equilibrium_activity(lam_p2, lam_d2, N_p0=N0, N_d0=0.0, t=tt)
A_bate = lam_p2 * N0 * (lam_d2 / (lam_d2 - lam_p2)) * (np.exp(-lam_p2 * tt) - np.exp(-lam_d2 * tt))
assert abs(A_num - A_bate) / A_bate < 1e-5, f"Bateman mismatch: {A_num} vs {A_bate}"
# legacy single-arg secular shortcut
assert m.secular_equilibrium_activity(500.0) == 500.0

print("ALL_ASSERTS_OK")
