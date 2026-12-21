# van der Pol limit cycle (mu=1): the Lyapunov spectrum is (0, negative).
# This is the verifiable signature of a STABLE LIMIT CYCLE (not chaos): one neutral
# direction along the periodic orbit (lambda_1 = 0) and transverse contraction (lambda_2 < 0).

l1, l2 = nonlinear_vanderpol_lyapunov_spectrum(mu_vdp=1.0, t_transient=40.0,
                                               t_total=800.0, n_renorm_steps=8000,
                                               seed=2)
assert isinstance(l1, float) and isinstance(l2, float)

# Largest exponent ~ 0 (neutral along-cycle direction). No positive exponent => non-chaotic.
assert abs(l1) < 0.03, f"limit-cycle lambda_1 should be ~0, got {l1}"

# Second exponent strictly negative (transverse contraction onto the cycle).
assert l2 < -0.01, f"limit-cycle lambda_2 should be negative, got {l2}"

# Ordering and a finite, negative (dissipative) sum.
assert l1 >= l2
assert -1.5 < (l1 + l2) < -0.5, f"sum of exponents (avg divergence) should be ~-1.06, got {l1+l2}"

# EXACT constraint: sum of Lyapunov exponents == time-averaged trace of the Jacobian
# = <mu(1 - x^2)> evaluated along the limit cycle. Compute it independently and compare.
def _flow(t, st):
    x, v = st
    return [v, 1.0 * (1.0 - x**2) * v - x]
_st = integrate.solve_ivp(_flow, (0.0, 60.0), [2.0, 0.0],
                          method="RK45", rtol=1e-10, atol=1e-12).y[:, -1]
_T = 200.0
_sol = integrate.solve_ivp(_flow, (0.0, _T), _st, method="RK45",
                           rtol=1e-10, atol=1e-12, dense_output=True, max_step=0.01)
_tt = np.linspace(0.0, _T, 200000)
_xx = _sol.sol(_tt)[0]
avg_div = np.trapezoid(1.0 * (1.0 - _xx**2), _tt) / _T   # <tr J> over the cycle
assert abs((l1 + l2) - avg_div) < 0.02, (
    f"sum of exponents {l1+l2:.5f} must equal <tr J> {avg_div:.5f}")

print(f"van der Pol spectrum: lambda_1 = {l1:.4f} (~0), lambda_2 = {l2:.4f} (<0); "
      f"sum {l1+l2:.4f} == <tr J> {avg_div:.4f}")
