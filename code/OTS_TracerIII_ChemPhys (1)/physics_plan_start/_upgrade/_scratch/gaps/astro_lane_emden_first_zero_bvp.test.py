import numpy as np

# n=1: exact theta = sin(xi)/xi -> xi_1 = pi, theta'(pi) = -1/pi, mass_coeff = pi.
r1 = astro_lane_emden_first_zero_bvp(1.0)
assert abs(r1["xi_1"] - np.pi) < 1e-3, r1["xi_1"]
assert abs(r1["dtheta_dxi_surface"] - (-1.0 / np.pi)) < 1e-3, r1["dtheta_dxi_surface"]
assert abs(r1["mass_coeff"] - np.pi) < 2e-3, r1["mass_coeff"]
assert abs(r1["rho_ratio"] - (np.pi ** 2) / 3.0) < 5e-3, r1["rho_ratio"]

# n=0: exact theta = 1 - xi^2/6 -> xi_1 = sqrt(6), mass_coeff = 2*sqrt(6), rho_ratio = 1.
r0 = astro_lane_emden_first_zero_bvp(0.0)
assert abs(r0["xi_1"] - np.sqrt(6.0)) < 1e-3, r0["xi_1"]
assert abs(r0["mass_coeff"] - 2.0 * np.sqrt(6.0)) < 5e-3, r0["mass_coeff"]
assert abs(r0["rho_ratio"] - 1.0) < 5e-3, r0["rho_ratio"]

# n=3 (Eddington standard model): tabulated xi_1 ~ 6.897, mass_coeff ~ 2.018, rho_ratio ~ 54.18.
r3 = astro_lane_emden_first_zero_bvp(3.0, xi_max=12.0)
assert abs(r3["xi_1"] - 6.897) < 0.02, r3["xi_1"]
assert abs(r3["mass_coeff"] - 2.018) < 0.02, r3["mass_coeff"]
assert 53.0 < r3["rho_ratio"] < 55.5, r3["rho_ratio"]

# n=5: no finite surface (Schuster polytrope) -> xi_1 = inf within the window.
r5 = astro_lane_emden_first_zero_bvp(5.0, xi_max=25.0)
assert np.isinf(r5["xi_1"]), r5["xi_1"]

print("OK Lane-Emden: xi1(n=1)=%.5f xi1(n=0)=%.5f xi1(n=3)=%.4f rho_ratio(n=3)=%.3f" %
      (r1["xi_1"], r0["xi_1"], r3["xi_1"], r3["rho_ratio"]))
