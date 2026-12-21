# ---- 1. Bose gas pressure: g_{5/2}(z) via the Bose integral ----
# Helper to recover g52 from the returned pressure: P = k_B T / lambda_th^3 * g52
def _g52_from_P(T, m, mu):
    lam = h / np.sqrt(2 * np.pi * m * k_B * T)
    P = stat_mech_ideal_bose_pressure(T, m, mu)
    return P / (k_B * T / lam ** 3)

# z=1 (mu=0) -> g_{5/2} = zeta(5/2) = 1.341487
g52_z1 = _g52_from_P(10.0, m_p, 0.0)
assert abs(g52_z1 - 1.341487257) < 2e-3, ("g52(z=1)", g52_z1)
# z=0.5 -> integral gives 0.554997 (== polylog(2.5,0.5); NOT the buggy 0.610 three-term series)
mu_half = k_B * 10.0 * np.log(0.5)
g52_zh = _g52_from_P(10.0, m_p, mu_half)
assert abs(g52_zh - 0.554997) < 5e-3, ("g52(z=0.5)", g52_zh)
# the truncated 3-term surrogate in old_source overshoots: 0.5+0.0884+0.0214=0.610 (~10% high)
assert g52_zh < 0.610, ("integral below truncated-series surrogate", g52_zh)
# limiting cross-check: rapidly converging series sum_{l>=1} z^l/l^2.5 at z=0.5
z = 0.5
series = sum(z ** l / l ** 2.5 for l in range(1, 60))
assert abs(g52_zh - series) < 5e-3, ("series mismatch", g52_zh, series)
# small-z limit g52 -> z
g52_small = _g52_from_P(10.0, m_p, k_B * 10.0 * np.log(1e-3))
assert abs(g52_small - 1e-3) < 1e-4, ("g52 small-z", g52_small)

# ---- 2. Casimir force per area from zeta-regularized mode sum ----
d = 1e-6
FA = casimir_force_per_area(d)
closed = -np.pi ** 2 * hbar * c / (240 * d ** 4)
assert FA < 0.0, ("Casimir should be attractive", FA)
assert abs(FA - closed) / abs(closed) < 1e-9, ("Casimir F/A", FA, closed)
assert abs(closed - (-1.30e-3)) / 1.30e-3 < 0.05, ("Casimir magnitude ~1.3e-3 Pa", closed)
# scaling limit: F/A ~ d^-4
assert abs(casimir_force_per_area(2e-6) / FA - (1 / 16.0)) < 1e-9, "d^-4 scaling"

# ---- 3. Particle number fluctuation = k_B T dN/dmu ----
T = 300.0
kT = k_B * T
# classical ideal gas: <N>(mu) = N0 exp(mu/kT) -> variance = <N> (Poisson)
N0 = 50.0
mu0 = -2.0 * kT
N_of_mu = lambda mu: N0 * np.exp(mu / kT)
var = particle_number_fluctuation_grand(T, mu0, N_of_mu, None)
N_here = N_of_mu(mu0)
assert abs(var - N_here) / N_here < 1e-4, ("Poisson variance", var, N_here)
# explicit check value: <N>=1e3 -> variance=1e3
N_of_mu2 = lambda mu: 1.0e3 * np.exp((mu - mu0) / kT)
var2 = particle_number_fluctuation_grand(T, mu0, N_of_mu2, None)
assert abs(var2 - 1.0e3) / 1.0e3 < 1e-4, ("variance==<N>=1e3", var2)
# degenerate-Fermi-like limit: nearly flat N(mu) -> variance << <N>
N_flat = lambda mu: 1.0e3 + 1e-6 * (mu - mu0) / kT
var_flat = particle_number_fluctuation_grand(T, mu0, N_flat, None)
assert var_flat < 1e-3, ("Pauli suppression", var_flat)

# ---- 4. Boltzmann collision integral: detailed balance I[f_eq]=0 ----
mass, Tg = m_p, 300.0
beta = mass / (2 * k_B * Tg)
A_norm = (beta / np.pi) ** 1.5
def f_eq(v):
    v = np.asarray(v, dtype=float)
    return A_norm * np.exp(-beta * (v @ v))
vth = np.sqrt(2 * k_B * Tg / mass)  # ~2200 m/s
v2_grid = np.linspace(-2.5 * vth, 2.5 * vth, 9)
theta_grid = np.linspace(0.0, np.pi, 7)
phi_grid = np.linspace(0.0, 2 * np.pi, 7)
v1 = np.array([0.5 * vth, 0.0, 0.0])
sigma_const = 1e-19  # m^2/sr (hard-sphere-ish)
I_eq = collision_integral_boltzmann(f_eq, v1, sigma_const, v2_grid, theta_grid, phi_grid)
# scale: gross gain/loss magnitude ~ sigma * vth * f^2 * (velocity^3 * solid angle)
scale = sigma_const * vth * A_norm ** 2 * (5 * vth) ** 3 * 4 * np.pi
assert abs(I_eq) < 1e-3 * scale, ("detailed balance I[f_eq]~0", I_eq, scale)
# perturbed distribution -> nonzero collision integral (relaxation drive)
def f_pert(v):
    v = np.asarray(v, dtype=float)
    return f_eq(v) * (1.0 + 0.3 * np.tanh(v[0] / vth))
I_pert = collision_integral_boltzmann(f_pert, v1, sigma_const, v2_grid, theta_grid, phi_grid)
assert abs(I_pert) > abs(I_eq), ("perturbation drives collisions", I_pert, I_eq)

# ---- 5. Kubo linear response: chi(omega) = FT of retarded phi(t) ----
m_, w0, gamma = 1.0, 1.0, 0.1
def phi_dho(t):
    return (1.0 / (m_ * w0)) * np.exp(-gamma * t) * np.sin(w0 * t)  # theta(t) implied by [0,inf)
# Exact one-sided FT of (1/(m w0)) e^{-gamma t} sin(w0 t): chi(w)=1/(m((gamma-i w)^2 + w0^2)).
def chi_closed(om):
    return 1.0 / (m_ * ((gamma - 1j * om) ** 2 + w0 ** 2))
# static chi(0) = 1/(m(gamma^2+w0^2)) = 1/1.01 = 0.990099 (exact; ~1.0 in the small-gamma limit)
chi0 = linear_response_kubo(phi_dho, 0.0, t_max=400.0)
assert abs(chi0 - chi_closed(0.0)) < 1e-3, ("chi(0)", chi0, chi_closed(0.0))
assert abs(chi0.real - 0.990099) < 1e-3, ("chi(0)=0.990099", chi0)
# resonance: |chi(w0)| ~ 1/(2 gamma w0) = 5.0 (here 4.995 exact)
chi_res = linear_response_kubo(phi_dho, w0, t_max=400.0)
assert abs(chi_res - chi_closed(w0)) < 1e-3, ("chi(w0) vs exact Lorentzian", chi_res, chi_closed(w0))
assert abs(abs(chi_res) - 5.0) < 0.1, ("|chi(w0)|~5.0", abs(chi_res))

print("ALL_ASSERTS_OK")
