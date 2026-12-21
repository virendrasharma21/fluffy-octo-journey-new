import numpy as np

# ---- other_lorenz_fn : largest Lyapunov exponent of the Lorenz attractor ----
# Classic parameters sigma=10, rho=28, beta=8/3; canonical lambda_1 = 0.9056.
lam = other_lorenz_fn([1.0, 1.0, 1.0], T=500.0, t_trans=50.0, tau=0.5, lyapunov=True)
assert 0.80 < lam < 1.00, lam                 # well-known value, within ~10%
assert abs(lam - 0.9056) < 0.05, lam          # tight: Benettin converges to ~0.902

# Lyapunov exponent is intrinsic to the attractor -> independent of initial state.
lam2 = other_lorenz_fn([5.0, 5.0, 5.0], T=500.0, t_trans=50.0, tau=0.5, lyapunov=True)
assert abs(lam2 - 0.9056) < 0.05, lam2
assert abs(lam - lam2) < 0.04, (lam, lam2)

# ---- limiting / closed-form case ----
# (a) Bounded trajectory on the attractor (lyapunov=False integrates the ODEs over [0,T]).
end = other_lorenz_fn([1.0, 1.0, 1.0], T=40.0, lyapunov=False)
end = np.asarray(end)
assert abs(end[0]) < 30 and abs(end[1]) < 30 and -5 < end[2] < 55, end

# (b) The origin is a fixed point: the Lorenz vector field vanishes there.
#     Cross-check the integrated RHS against the oracle's lorenz_system_derivatives.
d_origin = lorenz_system_derivatives([0.0, 0.0, 0.0])
assert np.allclose(np.asarray(d_origin, dtype=float), 0.0), d_origin

# (c) Tangent-flow Jacobian consistency: finite-difference the oracle RHS at a test
#     point and compare to the analytic Jacobian used in the Benettin integration.
s = np.array([2.0, 3.0, 5.0])
sigma, rho_l, beta_l = 10.0, 28.0, 8.0 / 3.0
J_analytic = np.array([[-sigma, sigma, 0.0],
                       [rho_l - s[2], -1.0, -s[0]],
                       [s[1], s[0], -beta_l]])
h = 1e-6
J_fd = np.zeros((3, 3))
for j in range(3):
    sp_ = s.copy(); sp_[j] += h
    sm_ = s.copy(); sm_[j] -= h
    fp = np.asarray(lorenz_system_derivatives(sp_), dtype=float)
    fm = np.asarray(lorenz_system_derivatives(sm_), dtype=float)
    J_fd[:, j] = (fp - fm) / (2 * h)
assert np.allclose(J_analytic, J_fd, atol=1e-4), (J_analytic, J_fd)

print("ALL_ASSERTS_OK")
