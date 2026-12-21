# Lorenz direct-shadowing largest LE must match the variational value ~0.906.
lam_lor = m.nonlinear_trajectory_divergence_lyapunov(system='lorenz', n_segments=2000,
                                                     seg_time=0.9, n_transient=40)
assert abs(lam_lor - 0.906) < 0.04, f"Lorenz two-trajectory lambda1 off: {lam_lor}"

# Ueda Duffing chaotic -> positive lambda1 ~0.10.
lam_duf = m.nonlinear_trajectory_divergence_lyapunov(system='duffing', delta_d=0.05, alpha_d=0.0,
                                                     beta_dcube=1.0, gamma_d=7.5, omega_d=1.0,
                                                     seg_time=2 * math.pi, n_segments=1200,
                                                     n_transient=150)
assert 0.05 < lam_duf < 0.17, f"Ueda Duffing two-trajectory lambda1 off: {lam_duf}"
print("nonlinear_trajectory_divergence_lyapunov OK", lam_lor, lam_duf)
