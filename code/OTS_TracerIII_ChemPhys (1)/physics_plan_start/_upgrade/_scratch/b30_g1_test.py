# ---- thermonuclear_reaction_rate ----
# Constant S-factor cross-check against saddle-point (Gamow-peak) approximation.
Z1, Z2 = 1, 1
mu_amu = 0.5            # p+p reduced mass ~ 0.5 u
T_keV = 15.0           # ~ solar-core-ish in keV
S0 = 1.0               # keV*barn, constant

amu_keV = const.physical_constants['atomic mass constant energy equivalent in MeV'][0] * 1.0e3
mu_c2_keV = mu_amu * amu_keV
# 2*pi*eta = b / sqrt(E), b in keV^{1/2}
b = 2.0 * np.pi * Z1 * Z2 * const.alpha * np.sqrt(mu_c2_keV / 2.0)
E0 = (b * T_keV / 2.0) ** (2.0 / 3.0)             # Gamow peak energy (keV)

# Saddle-point estimate of integral_0^inf S0 exp(-E/kT - b/sqrt(E)) dE
# f(E)=E/kT + b/sqrt(E); f''(E0)=(3/4) b E0^{-5/2}; f(E0)=3 E0/kT.
# tau = 3 E0/kT; leading Laplace term times the standard (1 + 5/(12 tau)) correction.
fpp = 0.75 * b * E0 ** (-2.5)
tau = 3.0 * E0 / T_keV
I_saddle = S0 * np.exp(-tau) * np.sqrt(2.0 * np.pi / fpp) * (1.0 + 5.0 / (12.0 * tau))

# Now compute <sigma v> via the oracle and via the saddle-point integral, compare ratio.
sigv = m.thermonuclear_reaction_rate(lambda E: S0, Z1, Z2, mu_amu, T_keV, 400.0)

# Build the same prefactor used in the function to convert I_saddle -> <sigma v>_saddle
keV_J = 1.0e3 * const.e
barn_m2 = 1.0e-28
mu_kg = mu_amu * const.physical_constants['atomic mass constant'][0]
kT_J = T_keV * keV_J
prefac = np.sqrt(8.0 / (np.pi * mu_kg)) * kT_J ** (-1.5)
sigv_saddle = prefac * (I_saddle * keV_J**2 * barn_m2) * 1.0e6

assert sigv > 0.0, sigv
rel = abs(sigv - sigv_saddle) / sigv_saddle
# corrected Gamow saddle-point matches the exact quad to ~1%
assert rel < 0.02, (sigv, sigv_saddle, rel)

# Reaction rate rises with temperature (Gamow window opens): T=30 > T=15 > T=8
sigv_hot = m.thermonuclear_reaction_rate(lambda E: S0, Z1, Z2, mu_amu, 30.0, 400.0)
sigv_cold = m.thermonuclear_reaction_rate(lambda E: S0, Z1, Z2, mu_amu, 8.0, 400.0)
assert sigv_hot > sigv > sigv_cold, (sigv_cold, sigv, sigv_hot)

# ---- decay_chain_abundances ----
import math as _math
ln2 = _math.log(2.0)
lambdas = [ln2 / 8.0, ln2 / 4.0]
N0 = [1000.0, 0.0]
t = 8.0
out = m.decay_chain_abundances(lambdas, N0, t)
l1, l2 = lambdas
N2_closed = N0[0] * l1 / (l2 - l1) * (np.exp(-l1 * t) - np.exp(-l2 * t))
N1_closed = N0[0] * np.exp(-l1 * t)
assert abs(out[0] - N1_closed) < 1e-6, (out[0], N1_closed)
assert abs(out[1] - N2_closed) < 1e-6, (out[1], N2_closed)

# n=1 chain -> pure exponential
out1 = m.decay_chain_abundances([ln2 / 5.0], [500.0], 5.0)
assert abs(out1[0] - 500.0 * np.exp(-ln2 / 5.0 * 5.0)) < 1e-7, out1

# n=3 chain conserves total nuclei when last member is stable (lambda_3=0)
lam3 = [ln2 / 2.0, ln2 / 3.0, 0.0]
o3 = m.decay_chain_abundances(lam3, [100.0, 0.0, 0.0], 1000.0)
assert abs(o3.sum() - 100.0) < 1e-4, o3      # everything ends up in the stable member
assert o3[2] > 99.0, o3
print("g1 ok", sigv, out, o3)
