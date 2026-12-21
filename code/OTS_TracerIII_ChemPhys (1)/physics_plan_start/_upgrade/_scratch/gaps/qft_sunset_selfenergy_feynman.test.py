# Test the massless two-loop sunset master integral Laurent coefficients.
import sympy as sp
f = m.qft_sunset_selfenergy_feynman

r = f(p2=1.0)

# (1) Double UV pole 1/(2 eps^2): the unmistakable signature of a genuine two-loop integral.
assert abs(r["c_m2"] - 0.5) < 1e-9, f"c_-2 should be 1/2, got {r['c_m2']}"

# (2) Single pole coefficient 5/2 - gamma_E (exact, from the Gamma/Beta structure).
g = float(sp.EulerGamma)
assert abs(r["c_m1"] - (2.5 - g)) < 1e-9, f"c_-1 should be 5/2-gamma, got {r['c_m1']}"

# (3) Finite part 19/2 - 5 gamma_E + gamma_E^2 - pi^2/12 -- the -pi^2/12 transcendental
#     is exactly what strong models drop when they mishandle the epsilon expansion.
c0_exact = 9.5 - 5.0 * g + g * g - float(sp.pi ** 2) / 12.0
assert abs(r["c_0"] - c0_exact) < 1e-9, f"c_0 should be {c0_exact}, got {r['c_0']}"
assert abs(r["c_0"] - 6.124632565875941) < 1e-7, f"c_0 numeric mismatch: {r['c_0']}"

# (4) The Feynman-parameter Beta integrals (scipy.quad) must match their Gamma values.
assert r["quad_rel_err"] < 1e-6, f"Feynman-parameter quadrature off: {r['quad_rel_err']}"

# (5) External-momentum scaling: I(p^2) ~ (p^2)^{d-3} -> 1/p^2 at eps->0.
r2 = f(p2=4.0)
assert abs(r2["overall_scale"] - 0.25) < 1e-12, f"overall scale should be 1/p^2: {r2['overall_scale']}"
# Laurent coefficients are p^2-independent (pure prefactor).
assert abs(r2["c_0"] - r["c_0"]) < 1e-12, "prefactor must not depend on p^2"

print("c_-2 =", r["c_m2"], " c_-1 =", round(r["c_m1"], 6),
      " c_0 =", round(r["c_0"], 6), " quad_rel_err =", r["quad_rel_err"])
