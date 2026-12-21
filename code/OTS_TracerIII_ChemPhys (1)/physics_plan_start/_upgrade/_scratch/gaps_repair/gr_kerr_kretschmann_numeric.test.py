# Test gr_kerr_kretschmann_numeric: the FULL finite-difference tensor-calculus
# Kretschmann invariant of the Kerr black hole must reproduce INDEPENDENT references:
#   (A) the symbolic oracle helper kretschmann_scalar_general on the a=0 (Schwarzschild)
#       limit of kerr_metric  ->  K = 12 rs^2 / r^6 = 48 (GM/c^2)^2 / r^6 (exact, sympy);
#   (B) the Schwarzschild closed form K = 48 G^2 M^2 / (c^4 r^6) at a=0;
#   (C) the literature Kerr Kretschmann closed form (Henry 2000, arXiv astro-ph/9912320;
#       Wikipedia "Kerr metric"):  K = 48 (GM/c^2)^2 (r^6 - 15 a^2 r^4 cos^2 th
#       + 15 a^4 r^2 cos^4 th - a^6 cos^6 th) / Sigma^6,  Sigma = r^2 + a^2 cos^2 th,
#       at several rotating (a != 0) points -- NOT a circular self-check;
#   (D) the equatorial identity (cos th = 0 => K = 48 (GM/c^2)^2 / r^6 for ANY spin a);
#   (E) monotone growth toward the ring singularity.
import numpy as np

f = m.gr_kerr_kretschmann_numeric
G = m.G
c = m.c
M_sun = m.M_sun

M = 8.0 * M_sun                 # 8 solar-mass black hole
rg = G * M / c**2               # geometric mass length GM/c^2 (~ 11.8 km)


def K_kerr_closed_SI(M, r, theta, a):
    """Independent SI closed form: K = 48 (GM/c^2)^2 P(r,th,a) / Sigma^6."""
    Mg = G * M / c**2
    ct = np.cos(theta)
    Sigma = r**2 + a**2 * ct**2
    P = r**6 - 15.0 * a**2 * r**4 * ct**2 + 15.0 * a**4 * r**2 * ct**4 - a**6 * ct**6
    return 48.0 * Mg**2 * P / Sigma**6


# --- (A) Independent SYMBOLIC cross-check through the oracle helper at a = 0. ---
# Build the Schwarzschild metric (a->0 limit of kerr_metric) symbolically with rs a free
# symbol and confirm kretschmann_scalar_general returns exactly 12 rs^2 / r^6.
import sympy as sp
t_s, r_s, th_s, ph_s = sp.symbols("t r th ph", positive=True)
rs_s = sp.symbols("rs", positive=True)
g_sym = sp.zeros(4, 4)
g_sym[0, 0] = -(1 - rs_s / r_s)
g_sym[1, 1] = 1 / (1 - rs_s / r_s)
g_sym[2, 2] = r_s**2
g_sym[3, 3] = r_s**2 * sp.sin(th_s) ** 2
K_sym = m.kretschmann_scalar_general(g_sym, [t_s, r_s, th_s, ph_s])
assert sp.simplify(K_sym - 12 * rs_s**2 / r_s**6) == 0, sp.simplify(K_sym)
# Numerically anchor the symbolic result to the function at a concrete Schwarzschild point.
r0, th0 = 4.0 * rg, 1.0
rs_val = 2.0 * G * M / c**2
K_sym_num = float(K_sym.subs({rs_s: rs_val, r_s: r0}))
K_num_a0 = f(M, r0, th0, 0.0)
assert abs(K_num_a0 - K_sym_num) / K_sym_num < 1e-5, (K_num_a0, K_sym_num)

# --- (B) Schwarzschild closed form K = 48 G^2 M^2 / (c^4 r^6) at a = 0. ---
for (r, th) in [(4.0 * rg, 1.0), (3.5 * rg, np.pi / 2), (10.0 * rg, 0.4)]:
    kn = f(M, r, th, 0.0)
    kc = 48.0 * G**2 * M**2 / (c**4 * r**6)
    assert abs(kn - kc) / kc < 1e-4, ("Schwarzschild", r / rg, kn, kc)

# --- (C) Rotating Kerr closed form (literature) at several a != 0 points. ---
kerr_cases = [
    (4.0 * rg, 1.0, 0.6 * rg),
    (3.0 * rg, 0.7, 0.9 * rg),
    (6.0 * rg, 0.3, 0.5 * rg),
    (5.0 * rg, 2.2, 0.7 * rg),
]
for (r, th, a) in kerr_cases:
    kn = f(M, r, th, a)
    kc = K_kerr_closed_SI(M, r, th, a)
    assert kn > 0.0, ("K must be positive outside ring", kn)
    assert abs(kn - kc) / abs(kc) < 1e-4, ("Kerr", r / rg, th, a / rg, kn, kc)

# --- (D) Equatorial identity: at theta=pi/2, cos th = 0 so K = 48 (GM/c^2)^2 / r^6
# for EVERY spin a (the a-dependent terms vanish). Confirm spin-independence. ---
r_eq = 5.0 * rg
K_eq_expected = 48.0 * (G * M / c**2) ** 2 / r_eq**6
for a in [0.0, 0.3 * rg, 0.7 * rg, 0.95 * rg]:
    kn = f(M, r_eq, np.pi / 2, a)
    assert abs(kn - K_eq_expected) / K_eq_expected < 1e-4, ("equatorial", a / rg, kn, K_eq_expected)

# --- (E) Curvature grows toward the ring singularity (smaller r => larger K). ---
a = 0.8 * rg
K_far = f(M, 8.0 * rg, 1.0, a)
K_mid = f(M, 5.0 * rg, 1.0, a)
K_near = f(M, 2.5 * rg, 1.0, a)
assert K_far < K_mid < K_near, ("monotone growth toward ring", K_far, K_mid, K_near)

# --- The function must also agree with the helper's RESULT shape: same value to the
# closed form the helper analytically produced (a=0), tying the numeric body to sympy. ---
assert abs(f(M, 4.0 * rg, np.pi / 3, 0.0) - 48.0 * G**2 * M**2 / (c**4 * (4.0 * rg) ** 6)) \
    / (48.0 * G**2 * M**2 / (c**4 * (4.0 * rg) ** 6)) < 1e-4

print("OK gr_kerr_kretschmann_numeric:")
print("  symbolic a=0 (kretschmann_scalar_general) K = 12 rs^2/r^6  ->", sp.simplify(K_sym))
print("  K_num(a=0, 4rg) = %.6e  vs sympy %.6e" % (K_num_a0, K_sym_num))
kk = f(M, 4.0 * rg, 1.0, 0.6 * rg)
print("  K_num(Kerr a=0.6rg, r=4rg, th=1) = %.6e  vs closed form %.6e"
      % (kk, K_kerr_closed_SI(M, 4.0 * rg, 1.0, 0.6 * rg)))
print("  equatorial spin-independence and ring-growth checks passed.")
