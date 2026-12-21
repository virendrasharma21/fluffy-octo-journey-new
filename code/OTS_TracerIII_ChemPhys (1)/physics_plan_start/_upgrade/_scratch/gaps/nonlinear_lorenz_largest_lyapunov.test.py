# Largest Lyapunov exponent of the classic Lorenz attractor.
# Canonical literature value (Benettin / Wolf et al. 1985): lambda_max ~ 0.9056.
# Use a shorter run for test speed but enough for convergence to ~few % .
lam = nonlinear_lorenz_largest_lyapunov(t_transient=30.0, t_total=600.0,
                                        n_renorm_steps=6000, seed=1)
assert isinstance(lam, float), f"expected float, got {type(lam)}"
assert 0.82 < lam < 0.98, f"Lorenz lambda_max out of band: {lam}"

# Sanity: must be clearly positive (chaotic). A stable/periodic system would give ~0 or negative.
assert lam > 0.5, f"expected positive (chaotic) exponent, got {lam}"

print(f"Lorenz lambda_max = {lam:.4f} (literature ~0.906)")
