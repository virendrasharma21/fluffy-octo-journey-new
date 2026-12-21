# Tests for rbatch_019. Namespace provides: m (live oracle with new sources exec'd in),
# np, sp, math, const, integrate, and all oracle globals.

# ---------- other_wigner_3j_symbol ----------
# proposed_check values + a triangle-violating selection + half-integer case.
v = m.other_wigner_3j_symbol(1, 1, 0, 0, 0, 0)
assert abs(v - (-1.0 / math.sqrt(3.0))) < 1e-9, f"3j(1,1,0,...) = {v}"
v = m.other_wigner_3j_symbol(0.5, 0.5, 0, 0.5, -0.5, 0)
assert abs(v - (1.0 / math.sqrt(2.0))) < 1e-9, f"3j(1/2,1/2,0,...) = {v}"
v = m.other_wigner_3j_symbol(2, 2, 2, 0, 0, 0)
# magnitude sqrt(2/35); Condon-Shortley sign is negative for this set.
assert abs(abs(v) - math.sqrt(2.0 / 35.0)) < 1e-9, f"|3j(2,2,2,0,0,0)| = {abs(v)}"
assert v < 0, f"3j(2,2,2,0,0,0) sign should be negative, got {v}"
# Limiting/selection case: m1+m2+m3 != 0 -> 0; triangle violation -> 0.
assert m.other_wigner_3j_symbol(1, 1, 1, 1, 0, 0) == 0.0
assert m.other_wigner_3j_symbol(1, 1, 5, 0, 0, 0) == 0.0
# Cross-check against sympy on a non-trivial set.
from sympy.physics.wigner import wigner_3j as _w3
assert abs(m.other_wigner_3j_symbol(3, 2, 1, -1, 2, -1) - float(_w3(3, 2, 1, -1, 2, -1))) < 1e-10

# ---------- other_wigner_6j_symbol ----------
v = m.other_wigner_6j_symbol(1, 1, 1, 1, 1, 1)
assert abs(v - 1.0 / 6.0) < 1e-9, f"6j(1,1,1,1,1,1) = {v}"
v = m.other_wigner_6j_symbol(1, 1, 2, 1, 1, 0)
assert abs(v - 1.0 / 3.0) < 1e-9, f"6j(1,1,2,1,1,0) = {v}"
# Triangle-violating set -> 0.0 (limiting case).
assert m.other_wigner_6j_symbol(1, 1, 5, 1, 1, 5) == 0.0
# Cross-check against sympy incl. half-integers.
from sympy.physics.wigner import wigner_6j as _w6
assert abs(m.other_wigner_6j_symbol(2, 2, 2, 2, 2, 2) - float(_w6(2, 2, 2, 2, 2, 2))) < 1e-10
assert abs(m.other_wigner_6j_symbol(0.5, 0.5, 1, 0.5, 0.5, 1) - float(_w6(0.5, 0.5, 1, 0.5, 0.5, 1))) < 1e-10

# ---------- sonoluminescence_rayleigh_plesset ----------
res = m.sonoluminescence_rayleigh_plesset(4.5e-6, 1.3e5, 1.01e5, 998, 0.0725, 1e-3, 26.5e3)
assert isinstance(res, dict) and 'R_min_over_R0' in res
# Strongly nonlinear collapse: large expansion and clear compression.
assert res['R_max'] / 4.5e-6 > 3.0, f"R_max/R0 = {res['R_max']/4.5e-6}"
assert res['R_min_over_R0'] < 0.85, f"R_min/R0 = {res['R_min_over_R0']}"
assert len(res['R']) == len(res['t']) and len(res['t']) > 100
# Viscous cross-check: the 4*mu*R_dot/R term must change R_min vs the inviscid run.
res_inv = m.sonoluminescence_rayleigh_plesset(4.5e-6, 1.3e5, 1.01e5, 998, 0.0725, 0.0, 26.5e3)
assert abs(res['R_min_over_R0'] - res_inv['R_min_over_R0']) > 0.05, \
    f"viscous vs inviscid R_min indistinguishable: {res['R_min_over_R0']} vs {res_inv['R_min_over_R0']}"

# ---------- fourier_transform_gaussian ----------
v = m.fourier_transform_gaussian(1.0, 0.0)
assert abs(v - math.sqrt(2.0 * math.pi)) < 1e-6, f"FT Gauss k=0 = {v}"
v = m.fourier_transform_gaussian(1.0, 1.0)
assert abs(v - math.sqrt(2.0 * math.pi) * math.exp(-0.5)) < 1e-6, f"FT Gauss k=1 = {v}"
# Cross-check closed form at another point.
v = m.fourier_transform_gaussian(2.0, 0.7)
exp = 2.0 * math.sqrt(2.0 * math.pi) * math.exp(-0.7**2 * 2.0**2 / 2.0)
assert abs(v - exp) < 1e-6, f"FT Gauss s=2,k=0.7 = {v} vs {exp}"

# ---------- fourier_transform_lorentzian ----------
v = m.fourier_transform_lorentzian(1.0, 0.0)
assert abs(v - 1.0) < 1e-6, f"FT Lor k=0 = {v}"
v = m.fourier_transform_lorentzian(1.0, 2.0)
assert abs(v - math.exp(-2.0)) < 1e-6, f"FT Lor k=2 = {v}"
# Cusp/limiting cross-check.
v = m.fourier_transform_lorentzian(0.5, 3.0)
assert abs(v - math.exp(-0.5 * 3.0)) < 1e-6, f"FT Lor g=0.5,k=3 = {v}"

print("ALL_TESTS_PASSED")
