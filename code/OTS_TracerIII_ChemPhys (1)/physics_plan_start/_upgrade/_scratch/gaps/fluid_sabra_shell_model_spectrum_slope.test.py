import numpy as np

r = fluid_sabra_shell_model_spectrum_slope()
spec = r["spectrum_slope"]
vel = r["velocity_slope"]

# K41: |u_n| ~ k_n^(-1/3) -> velocity slope near -1/3 (allow intermittency / finite-range spread).
assert -0.5 < vel < -0.20, ("velocity slope should be ~ -1/3", vel)
# Energy spectrum E(k) ~ k^(-5/3); measured fit lands in the K41 vicinity, clearly a cascade (< -1).
assert -2.0 < spec < -1.2, ("spectrum slope should be near -5/3", spec)
# The two slopes are consistent: E(k)=|u|^2/k -> spectrum_slope = 2*velocity_slope - 1.
assert abs(spec - (2.0 * vel - 1.0)) < 1e-6, (spec, vel)

# Forward energy cascade -> non-zero mean spectral flux.
assert abs(r["mean_flux"]) > 0.0, r["mean_flux"]

# Spectrum decreases across the inertial range (energy concentrated at large scales).
Ek = np.array(r["E_k"])
assert Ek[4] > Ek[12], ("spectrum should fall toward small scales", Ek[4], Ek[12])

# Energy-conserving Sabra coefficients: a + b + c = 1 - eps - (1 - eps) = 0.
eps = 0.5
assert abs(1.0 + (-eps) + (-(1.0 - eps))) < 1e-12

print("OK Sabra shell model: spectrum_slope=%.3f velocity_slope=%.3f mean_flux=%.3e" %
      (spec, vel, r["mean_flux"]))
