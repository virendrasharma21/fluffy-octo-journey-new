import numpy as np

# Double-well chaotic Duffing -> positive largest Lyapunov exponent.
lam_chaos = nonlinear_duffing_largest_lyapunov_benettin(alpha_d=-1.0, beta_d=1.0, delta_d=0.3,
                                                        omega_d=1.2, F0_d=0.5,
                                                        n_renorm=5000, n_transient=400)
assert lam_chaos > 0.02, ("expected chaotic positive Lyapunov", lam_chaos)
# Physical bound: |lambda_1| stays below the damping (sum of exponents = -delta).
assert lam_chaos < 0.3, ("Lyapunov unphysically large vs damping", lam_chaos)

# Strongly damped, weak drive -> periodic attractor -> non-positive Lyapunov exponent.
lam_reg = nonlinear_duffing_largest_lyapunov_benettin(alpha_d=1.0, beta_d=1.0, delta_d=0.8,
                                                      omega_d=1.2, F0_d=0.1,
                                                      n_renorm=2500, n_transient=400)
assert lam_reg < 0.0, ("expected regular negative Lyapunov", lam_reg)

print("OK Duffing Lyapunov: chaotic lambda1=%.4f  regular lambda1=%.4f" % (lam_chaos, lam_reg))
