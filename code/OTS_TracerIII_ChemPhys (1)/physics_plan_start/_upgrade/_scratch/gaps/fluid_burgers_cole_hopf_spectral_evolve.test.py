# Viscous Burgers pseudo-spectral evolution must match the exact Cole-Hopf solution to high accuracy.
res = m.fluid_burgers_cole_hopf_spectral_evolve(nu=0.1, t_final=2.0, n_x=512, amp=0.5)
assert res['max_error'] < 1e-7, f"Burgers field error vs Cole-Hopf too large: {res['max_error']}"
assert abs(res['u_at_sample'] - res['u_exact_at_sample']) < 1e-7, \
    f"sample mismatch: {res['u_at_sample']} vs {res['u_exact_at_sample']}"
# Periodic Burgers conserves integral of u (momentum) -> drift ~ 0.
assert res['momentum_drift'] < 1e-9, f"momentum not conserved: {res['momentum_drift']}"
print("fluid_burgers_cole_hopf_spectral_evolve OK", res['max_error'], res['u_at_sample'],
      res['u_exact_at_sample'], res['momentum_drift'])
