import numpy as np
# Classic Lorenz parameters: largest Lyapunov exponent ~ 0.9056 (positive => chaos).
lam = m.nonlinear_lorenz_max_lyapunov(sigma=10.0, rho=28.0, beta=8.0/3.0,
                                      t_total=300.0, dt=0.5, t_transient=20.0)
assert 0.80 < lam < 1.00, f"Lorenz lambda_max out of benchmark range: {lam}"
assert lam > 0.0, "chaotic Lorenz must have positive largest Lyapunov exponent"

# Below the chaotic onset (rho < ~24.74) the origin/fixed points are stable: lambda_max <= 0.
lam_stable = m.nonlinear_lorenz_max_lyapunov(sigma=10.0, rho=15.0, beta=8.0/3.0,
                                             t_total=200.0, dt=0.5, t_transient=30.0)
assert lam_stable < 0.05, f"non-chaotic regime should not be strongly positive: {lam_stable}"
print("nonlinear_lorenz_max_lyapunov OK", lam, lam_stable)
