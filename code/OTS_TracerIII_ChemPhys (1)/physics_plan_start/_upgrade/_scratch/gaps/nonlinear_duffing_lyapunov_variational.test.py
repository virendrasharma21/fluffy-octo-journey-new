# Ueda strange attractor: lambda1 ~ 0.10 (positive => chaos). Use moderate segment count for speed.
lam_ueda = m.nonlinear_duffing_lyapunov_variational(delta_d=0.05, alpha_d=0.0, beta_d=1.0,
                                                    gamma_d=7.5, omega_d=1.0,
                                                    n_segments=1500, n_transient=150)
assert 0.06 < lam_ueda < 0.16, f"Ueda Duffing lambda1 out of range: {lam_ueda}"

# Holmes two-well chaotic case lambda1 ~ 0.11
lam_holmes = m.nonlinear_duffing_lyapunov_variational(delta_d=0.25, alpha_d=-1.0, beta_d=1.0,
                                                      gamma_d=0.30, omega_d=1.0,
                                                      n_segments=1500, n_transient=150)
assert 0.05 < lam_holmes < 0.18, f"Holmes Duffing lambda1 out of range: {lam_holmes}"

# Strongly damped, weak forcing -> periodic limit cycle -> lambda1 must be ~0 or negative.
lam_reg = m.nonlinear_duffing_lyapunov_variational(delta_d=0.5, alpha_d=1.0, beta_d=1.0,
                                                   gamma_d=0.10, omega_d=1.0,
                                                   n_segments=800, n_transient=200)
assert lam_reg < 0.02, f"Regular (periodic) case should have lambda1<=0, got {lam_reg}"
print("nonlinear_duffing_lyapunov_variational OK", lam_ueda, lam_holmes, lam_reg)
