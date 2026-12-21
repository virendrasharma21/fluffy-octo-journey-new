# Grad-Shafranov Solov'ev solve: on-axis flux -> -0.125 (analytic), small PDE error, 2nd-order convergence.
res = m.mhd_grad_shafranov_solovev_solve(A_coef=1.0, C_coef=0.5, n_R=81, n_Z=81)
assert abs(res['psi_axis_exact'] - (-0.125)) < 1e-12, res['psi_axis_exact']
assert abs(res['psi_axis'] - (-0.125)) < 1e-4, f"GS on-axis flux wrong: {res['psi_axis']}"
assert res['max_error'] < 5e-6, f"GS PDE error too large at 81x81: {res['max_error']}"

# Second-order convergence: halving the step (n=41 -> n=81) should cut the error by ~4x.
res_coarse = m.mhd_grad_shafranov_solovev_solve(A_coef=1.0, C_coef=0.5, n_R=41, n_Z=41)
ratio = res_coarse['max_error'] / res['max_error']
assert 3.0 < ratio < 5.0, f"GS convergence not ~2nd order: ratio={ratio}"
print("mhd_grad_shafranov_solovev_solve OK", res['psi_axis'], res['max_error'], "conv ratio", ratio)
