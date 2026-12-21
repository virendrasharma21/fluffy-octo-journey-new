import numpy as np

# ---------------------------------------------------------------------------
# 1) first_passage_time_1d_diffusion : Kramers MFPT double integral
# ---------------------------------------------------------------------------
# Free-diffusion limit U=0, a=0, x0=0, b=L=1, D=1 -> L^2/(2D) = 0.5 EXACT
t_free = first_passage_time_1d_diffusion(None, 1.0, 300.0, 0.0, 0.0, 1.0)
assert abs(t_free - 0.5) < 1e-6, f"free MFPT {t_free}"

# General D, free potential: <t> = L^2/(2D)
L, D = 3.0e-3, 2.0e-9
t_free2 = first_passage_time_1d_diffusion(lambda x: 0.0, D, 300.0, 0.0, 0.0, L)
assert abs(t_free2 - L**2 / (2 * D)) / (L**2 / (2 * D)) < 1e-6, f"free2 {t_free2}"

# Cross-check vs constant-force Kramers closed form: U=-F x, f = beta*F.
# tau_closed = (1/(D f))*(L - (1 - e^{-fL})/f)
T = 300.0
beta = 1.0 / (k_B * T)
F = 0.4 * k_B * T / L          # so f*L = beta*F*L = 0.4 (modest drift)
f = beta * F
U = lambda x: -F * x
tau_num = first_passage_time_1d_diffusion(U, D, T, 0.0, 0.0, L)
tau_closed = (1.0 / (D * f)) * (L - (1.0 - np.exp(-f * L)) / f)
assert abs(tau_num - tau_closed) / tau_closed < 1e-4, f"drift MFPT {tau_num} vs {tau_closed}"

# Arrhenius scaling: a barrier of height dE in the middle multiplies MFPT by ~e^{beta dE}.
def barrier(dE):
    # smooth bump peaked at L/2, ~0 at the ends; peak height dE
    return lambda x: dE * np.exp(-((x - L / 2) / (L / 8))**2)
tau_lo = first_passage_time_1d_diffusion(barrier(2.0 * k_B * T), D, T, 0.0, 0.0, L)
tau_hi = first_passage_time_1d_diffusion(barrier(4.0 * k_B * T), D, T, 0.0, 0.0, L)
# raising the barrier by 2 k_B T multiplies <t> roughly by e^2 ~ 7.4 (Arrhenius)
assert tau_hi > tau_lo, "barrier should increase MFPT"
assert abs((tau_hi / tau_lo) / np.exp(2.0) - 1.0) < 0.35, f"Arrhenius ratio {tau_hi/tau_lo}"

# ---------------------------------------------------------------------------
# 2) survival_probability_absorbing_boundary : diffusion PDE + absorbing BC
# ---------------------------------------------------------------------------
from scipy import special as _sp

# x0=0, L=1, D=1, t=1 -> S ~ erf(0.5) = 0.5205, PDE matches to grid tolerance
S1 = survival_probability_absorbing_boundary(0.0, 1.0, 1.0, 1.0)
S1_erf = _sp.erf((1.0 - 0.0) / (2 * np.sqrt(1.0 * 1.0)))
assert abs(S1 - S1_erf) < 0.02, f"S(t=1) {S1} vs erf {S1_erf}"

# Limiting case: very early time -> almost no absorption, S ~ 1 (erf(50) ~ 1)
S_early = survival_probability_absorbing_boundary(0.0, 1.0, 1.0e-4, 1.0)
assert S_early > 0.98, f"early survival {S_early}"

# Another point: t=0.25 -> erf(1.0) = 0.8427
S2 = survival_probability_absorbing_boundary(0.0, 1.0, 0.25, 1.0)
S2_erf = _sp.erf(1.0 / (2 * np.sqrt(0.25)))
assert abs(S2 - S2_erf) < 0.02, f"S(t=0.25) {S2} vs erf {S2_erf}"

# ---------------------------------------------------------------------------
# 3) stat_mech_correlation_length_from_ornstein : curvature extraction
# ---------------------------------------------------------------------------
# Pure Lorentzian with xi = 2 nm, chi_0 = 1
xi_true = 2.0e-9
G = lambda k: 1.0 / (1.0 + (k * xi_true)**2)
xi = stat_mech_correlation_length_from_ornstein(G, 1.0)
assert abs(xi - xi_true) / xi_true < 1e-3, f"xi {xi} vs {xi_true}"

# Different scale + nontrivial chi_0; matches 1/kappa built into G
chi0 = 3.5
kappa = 5.0e8                 # m^-1  -> xi = 1/kappa = 2e-9 m
G2 = lambda k: chi0 / (1.0 + (k / kappa)**2)
xi2 = stat_mech_correlation_length_from_ornstein(G2, chi0)
assert abs(xi2 - 1.0 / kappa) / (1.0 / kappa) < 1e-3, f"xi2 {xi2} vs {1/kappa}"

# ---------------------------------------------------------------------------
# 4) stat_mech_ising_1d_correlation : transfer-matrix eigenvalues
# ---------------------------------------------------------------------------
T = 300.0
J = 0.5 * k_B * T             # so beta*J = 0.5
corr = stat_mech_ising_1d_correlation(J, T, 3)
expected = np.tanh(0.5)**3
assert abs(corr - expected) < 1e-9, f"ising corr {corr} vs {expected}"

# limiting case: r=1 -> tanh(beta J)
corr1 = stat_mech_ising_1d_correlation(J, T, 1)
assert abs(corr1 - np.tanh(0.5)) < 1e-9, f"ising r=1 {corr1}"

# h=0 general formula must still equal tanh^r for several r
for r in (2, 5, 8):
    c = stat_mech_ising_1d_correlation(J, T, r)
    assert abs(c - np.tanh(0.5)**r) < 1e-9, f"ising r={r} {c}"

# h != 0 : correlator stays bounded in [-1,1] and tends to <s>^2 >= 0 at large r
ch = stat_mech_ising_1d_correlation(J, T, 50, h_field=0.3 * k_B * T)
assert -1.0 <= ch <= 1.0 and ch > 0.0, f"ising h!=0 large-r {ch}"

print("all rb47 asserts passed")
