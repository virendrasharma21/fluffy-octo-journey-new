# Test the variational largest-Lyapunov-exponent estimator on known regimes.
f = m.nonlinear_lyapunov_duffing_variational

# (1) Classic CHAOTIC Duffing set (delta=0.3, alpha=-1, beta=1, gamma=0.5, omega=1.2):
#     positive largest Lyapunov exponent ~ 0.1 (documented strange-attractor value).
lam_chaos = f(system="duffing", T=4000.0)
assert lam_chaos > 0.05, f"expected positive LLE for chaotic Duffing, got {lam_chaos}"
assert 0.05 < lam_chaos < 0.20, f"chaotic Duffing LLE out of band: {lam_chaos}"

# (2) Weakly-forced Duffing (gamma reduced to 0.2): settles to a periodic orbit,
#     so the largest Lyapunov exponent must be <= 0 (NOT chaotic).
lam_periodic = f(system="duffing", params={"gamma": 0.2}, T=3000.0)
assert lam_periodic < 0.02, f"expected non-positive LLE for weak forcing, got {lam_periodic}"
assert lam_periodic < lam_chaos, "weak-forcing LLE must be below chaotic LLE"

# (3) van der Pol self-sustained LIMIT CYCLE (mu=1): the largest Lyapunov exponent
#     of an attracting periodic orbit is ZERO (direction along the flow neither grows
#     nor shrinks on average).
lam_vdp = f(system="vanderpol", params={"mu": 1.0}, T=4000.0)
assert abs(lam_vdp) < 0.01, f"van der Pol limit cycle should give ~0 LLE, got {lam_vdp}"

print("Duffing LLE =", round(lam_chaos, 4),
      "| weak-forcing LLE =", round(lam_periodic, 4),
      "| vdP LLE =", round(lam_vdp, 5))
