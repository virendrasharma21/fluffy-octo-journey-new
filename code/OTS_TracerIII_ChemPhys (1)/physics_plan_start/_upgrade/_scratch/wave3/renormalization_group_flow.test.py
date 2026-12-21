# RG flow: integrate dg/dl = beta(g), find fixed points + critical exponents.
f = m.renormalization_group_flow

eps = 0.1
# phi^4 one-loop beta in the proposed_check normalization 3 g^2/(16 pi^2).
beta = lambda g: -eps * g + 3.0 * g**2 / (16.0 * np.pi**2)

out = f(beta, g0=1.0, l_max=200.0, n=600)

# --- Primary check: both fixed points found, incl. Wilson-Fisher g* = 16 pi^2 eps/3. ---
g_star = 16.0 * np.pi**2 * eps / 3.0   # ~= 5.2638
fps = out["fixed_points"]
assert any(abs(fp - g_star) < 1e-4 for fp in fps), fps
assert any(abs(fp - 0.0) < 1e-6 for fp in fps), fps   # trivial Gaussian fixed point

# --- Cross-check: linearized eigenvalue d beta/dg = +eps at g* (relevant), -eps at 0. ---
eig = out["eigenvalues"]
for fp, ev in zip(fps, eig):
    if abs(fp - g_star) < 1e-4:
        assert abs(ev - eps) < 1e-4, (fp, ev)        # relevant: y = +eps
    if abs(fp - 0.0) < 1e-6:
        assert abs(ev + eps) < 1e-4, (fp, ev)        # Gaussian: y = -eps

# --- Independent closed-form cross-check of the analytic eigenvalue. ---
# d beta/dg = -eps + 6 g/(16 pi^2); at g*=16 pi^2 eps/3 -> -eps + 2 eps = +eps.
assert abs((-eps + 6.0 * g_star / (16.0 * np.pi**2)) - eps) < 1e-12

# --- Flow behaviour: g* is UV-repulsive in this l=ln(b) (IR) convention. ---
# Forward flow from g0=1 (below g*) runs toward the Gaussian fixed point g=0.
assert abs(out["g_final"] - 0.0) < 1e-3, out["g_final"]
# Run the *reverse* (UV) flow, dg/d(-l) = -beta(g), from just below g*; it must
# converge to g* -> demonstrates the fixed point is an attractor of -beta.
out_uv = f(lambda g: -beta(g), g0=g_star - 0.5, l_max=300.0, n=600)
assert abs(out_uv["g_final"] - g_star) < 1e-3, out_uv["g_final"]

# trajectory shape sanity: starts at g0, monotone decreasing toward 0
g = out["g"]
assert g[0] == 1.0 and g[-1] < g[0] and out["l"][-1] == 200.0

print("renormalization_group_flow OK", out["fixed_points"], out["eigenvalues"], out_uv["g_final"])
