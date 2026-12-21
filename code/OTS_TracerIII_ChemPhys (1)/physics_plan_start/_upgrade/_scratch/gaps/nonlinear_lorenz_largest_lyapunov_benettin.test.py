import numpy as np

# Classic chaotic Lorenz: largest Lyapunov exponent ~ 0.905 (Wolf 1985 / Sprott).
lam = nonlinear_lorenz_largest_lyapunov_benettin(n_renorm=3000, n_transient=200, t_renorm=0.5)
assert 0.84 < lam < 0.97, ("Lorenz lambda1 out of range", lam)

# Below chaos onset (rho < 24.74) the system is NOT chaotic -> non-positive leading exponent.
lam_stable = nonlinear_lorenz_largest_lyapunov_benettin(rho_lorenz=15.0, n_renorm=1500,
                                                        n_transient=300, t_renorm=0.5)
assert lam_stable < 0.05, ("stable rho=15 should not be chaotic", lam_stable)

print("OK Lorenz Lyapunov: lambda1=%.4f (chaotic), lambda1(rho=15)=%.4f" % (lam, lam_stable))
