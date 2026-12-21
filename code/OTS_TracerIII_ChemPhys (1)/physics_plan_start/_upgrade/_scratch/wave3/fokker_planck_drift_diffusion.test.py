# Test: constant-drift Fokker-Planck via method-of-lines solve_ivp vs closed-form Gaussian.
v = 0.3      # m/s
D = 0.5      # m^2/s
x0 = 0.0
t_final = 2.0
x_grid = np.arange(-20.0, 20.0 + 1e-9, 0.05)
dx = x_grid[1] - x_grid[0]

P = m.fokker_planck_drift_diffusion(lambda x: v, D, x_grid, t_final, x0=x0)

# Mass conservation (probability integrates to ~1)
mass = np.trapezoid(P, x_grid)
assert abs(mass - 1.0) < 5e-2, f"mass not conserved: {mass}"

# Numerical moments of the evolved density
mean_num = np.trapezoid(x_grid * P, x_grid)
var_num = np.trapezoid((x_grid - mean_num) ** 2 * P, x_grid)

# Closed-form drift-diffusion: mean = x0 + v*t, var = 2*D*t  (the # check cross-check)
mean_cf = x0 + v * t_final
var_cf = 2.0 * D * t_final
assert abs(mean_num - mean_cf) < 5e-2, f"mean {mean_num} vs {mean_cf}"
assert abs(var_num - var_cf) < 1e-1, f"var {var_num} vs {var_cf}"

# Pointwise comparison to the analytic Gaussian at t_final near the peak
P_cf = np.exp(-((x_grid - x0 - v * t_final) ** 2) / (4 * D * t_final)) / np.sqrt(4 * np.pi * D * t_final)
peak = np.argmax(P_cf)
assert abs(P[peak] - P_cf[peak]) / P_cf[peak] < 0.05, f"peak {P[peak]} vs {P_cf[peak]}"

# Limiting case: zero drift -> distribution stays symmetric about x0 (mean ~ x0)
P_nodrift = m.fokker_planck_drift_diffusion(lambda x: 0.0, D, x_grid, t_final, x0=x0)
mean_nd = np.trapezoid(x_grid * P_nodrift, x_grid)
assert abs(mean_nd - x0) < 5e-2, f"no-drift mean drifted: {mean_nd}"
