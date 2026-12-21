import numpy as np

# ---------------------------------------------------------------------------
# stat_mech_correlation_length_from_ornstein : xi from structure-factor curvature
# ---------------------------------------------------------------------------
nm = 1.0e-9

# 1. Pure Lorentzian G(k)=1/(1+(k*2nm)^2) -> chi_0=1, xi=2nm recovered exactly.
xi_true = 2.0 * nm
G = lambda k: 1.0 / (1.0 + (k * xi_true) ** 2)
xi = m.stat_mech_correlation_length_from_ornstein(G)
assert abs(xi - xi_true) / xi_true < 1e-4, (xi, xi_true)

# 2. Different amplitude and length: chi_0=5, xi=0.7nm.
xi_true2 = 0.7 * nm
G2 = lambda k: 5.0 / (1.0 + (k * xi_true2) ** 2)
xi2 = m.stat_mech_correlation_length_from_ornstein(G2)
assert abs(xi2 - xi_true2) / xi_true2 < 1e-4, (xi2, xi_true2)

# 3. Cross-check against the analytic curvature definition
#    xi^2 = -(1/(2 chi_0)) d^2G/dk^2|_{k=0} computed symbolically with sympy.
ks = sp.symbols('k', real=True)
xi_sym = 1.3 * nm
chi0_sym = 3.0
Gexpr = chi0_sym / (1 + ks ** 2 * xi_sym ** 2)
G0 = float(Gexpr.subs(ks, 0))
d2 = float(sp.diff(Gexpr, ks, 2).subs(ks, 0))
xi_from_curv = float(sp.sqrt(-d2 / (2.0 * G0)))
G3 = lambda k: float(chi0_sym / (1.0 + (k * float(xi_sym)) ** 2))
xi3 = m.stat_mech_correlation_length_from_ornstein(G3)
assert abs(xi3 - xi_from_curv) / xi_from_curv < 1e-4, (xi3, xi_from_curv)
assert abs(xi_from_curv - float(xi_sym)) / float(xi_sym) < 1e-12  # sympy curvature is exact

# 4. Monotonicity: a sharper-peaked structure factor -> longer correlation length.
G_short = lambda k: 1.0 / (1.0 + (k * 1.0 * nm) ** 2)
G_long = lambda k: 1.0 / (1.0 + (k * 4.0 * nm) ** 2)
assert m.stat_mech_correlation_length_from_ornstein(G_long) > \
       m.stat_mech_correlation_length_from_ornstein(G_short)

# 5. Legacy mode preserved: two scalars -> 1/kappa_oz.
kappa = 1.0 / (3.0 * nm)
assert abs(m.stat_mech_correlation_length_from_ornstein(2.0, kappa) - 1.0 / kappa) < 1e-18
