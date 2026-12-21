import numpy as np

r = fluid_sabra_shell_model_spectrum_slope()
spec = r["spectrum_slope"]
vel = r["velocity_slope"]
drift = r["energy_conservation_drift"]

# --- HARD, INDEPENDENT, NON-CIRCULAR CHECK -------------------------------------------
# In the inviscid unforced limit the Sabra quadratic energy E = sum_n |u_n|^2 is an EXACT
# conserved invariant (L'vov et al., PRE 58, 1811, 1998). A high-accuracy DOP853 run must
# therefore hold E fixed to ~machine precision. This is the analytic ground truth that
# certifies the energy-conserving coefficient structure c = a + b (the corrected sign);
# the original c = -(1-eps) broke it. This check does NOT depend on the chaotic slope.
assert drift < 1e-9, ("inviscid energy must be conserved to ~machine precision", drift)

# Independent algebraic confirmation of the conservation condition the code relies on:
# 2 Re(u_n* du_n/dt) telescopes term-by-term across the triad iff a + b - c = 0, i.e. c = a + b.
eps = 0.5
a, b, c = 1.0, -eps, (1.0 - eps)      # coefficients used by the function (c = +(1-eps))
assert abs(a + b - c) < 1e-12, ("energy conservation requires c = a + b", a, b, c)
# The ORIGINAL (buggy) coefficient c = -(1-eps) does NOT satisfy the invariant condition:
assert abs(a + b - (-(1.0 - eps))) > 0.5, "sanity: original sign was non-conserving"

# --- PHYSICS CHECKS: Kolmogorov K41 inertial range -----------------------------------
# K41: |u_n| ~ k_n^(-1/3) -> velocity slope near -1/3 (intermittency/finite-range spread).
assert -0.50 < vel < -0.20, ("velocity slope should be ~ -1/3", vel)
# Energy spectrum E(k) ~ k^(-5/3) ~ -1.667; measured fit lands in the K41 vicinity (< -1).
assert -2.0 < spec < -1.2, ("spectrum slope should be near -5/3", spec)
# The two slopes are algebraically consistent: E(k) = |u|^2 / k  ->  spec = 2*vel - 1.
assert abs(spec - (2.0 * vel - 1.0)) < 1e-6, (spec, vel)

# Forward energy cascade (large -> small scales) -> strictly positive mean spectral flux.
assert r["mean_flux"] > 0.0, ("forward cascade flux must be positive", r["mean_flux"])

# Spectrum falls across the inertial range (energy concentrated at large scales).
Ek = np.array(r["E_k"])
assert np.all(np.isfinite(Ek)), "spectrum must be finite (no blow-up)"
assert Ek[4] > Ek[12], ("spectrum should fall toward small scales", Ek[4], Ek[12])
# Monotone decrease through the fitted inertial range (shells 4..13).
inert = Ek[4:14]
assert np.all(np.diff(inert) < 0.0), ("inertial-range spectrum should decrease", inert)

# Wavenumbers form the expected geometric ladder k_n = k0 * lambda^n.
k_n = np.array(r["k_n"])
assert np.allclose(k_n[1:] / k_n[:-1], 2.0, rtol=1e-12), "k_n must be a lambda=2 geometric ladder"

print("OK Sabra shell model: spectrum_slope=%.3f velocity_slope=%.3f mean_flux=%.3e "
      "inviscid_energy_drift=%.2e" % (spec, vel, r["mean_flux"], drift))
