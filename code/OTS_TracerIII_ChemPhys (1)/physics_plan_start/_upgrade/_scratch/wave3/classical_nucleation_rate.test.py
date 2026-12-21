# Test: classical nucleation rate with the barrier found by maximizing the cluster
# free energy Delta_G(r) = 4 pi r^2 gamma - (4/3) pi r^3 dg (not a hard-coded constant).
# gamma=0.1 J/m^2, dg=1e8 J/m^3 -> r*=2e-9 m, Delta_G* ~= 1.676e-18 J.
gamma = 0.1
dg = 1.0e8
T = 300.0
D = 1.0e-9
n = 1.0e28

rate = m.classical_nucleation_rate(gamma, dg, T, D, n)
assert isinstance(rate, float)
assert rate >= 0.0

# Closed-form barrier (the # check), computed independently.
r_star_cf = 2.0 * gamma / dg
dG_star_cf = 16.0 * np.pi * gamma**3 / (3.0 * dg**2)
assert abs(r_star_cf - 2.0e-9) / 2.0e-9 < 1e-12, r_star_cf
assert abs(dG_star_cf - 1.676e-18) / 1.676e-18 < 1e-3, dG_star_cf

# The function's returned rate must equal n*D*exp(-Delta_G*/kT) with the numerically
# extremized Delta_G*, which matches the closed-form barrier to high precision.
rate_cf = n * D * np.exp(-dG_star_cf / (k_B * T))
assert abs(rate - rate_cf) / rate_cf < 1e-4, (rate, rate_cf)

# Independent re-derivation: maximize Delta_G(r) here and compare barrier height.
def dGfun(r):
    return 4.0 * np.pi * r**2 * gamma - (4.0/3.0) * np.pi * r**3 * dg
res = integrate  # placeholder to ensure 'integrate' is in namespace (unused)
from scipy import optimize as _opt
rr = _opt.minimize_scalar(lambda r: -dGfun(r), bounds=(1e-12, 1e-6), method='bounded',
                          options={'xatol': 1e-15})
assert abs(rr.x - r_star_cf) / r_star_cf < 1e-4, (rr.x, r_star_cf)
assert abs(dGfun(rr.x) - dG_star_cf) / dG_star_cf < 1e-4, (dGfun(rr.x), dG_star_cf)

# Arrhenius scaling: raising T lowers the barrier penalty -> larger rate.
rate_hot = m.classical_nucleation_rate(gamma, dg, 600.0, D, n)
assert rate_hot > rate, (rate_hot, rate)
# Ratio must equal the pure exponential factor (same prefactor n*D).
ratio = rate_hot / rate
ratio_cf = np.exp(-dG_star_cf / (k_B * 600.0)) / np.exp(-dG_star_cf / (k_B * 300.0))
assert abs(ratio - ratio_cf) / ratio_cf < 1e-4, (ratio, ratio_cf)

# Custom dG_func path: pass an explicit spherical model and recover the same barrier.
rate_custom = m.classical_nucleation_rate(gamma, dg, T, D, n, dG_func=dGfun)
assert abs(rate_custom - rate) / rate < 1e-4, (rate_custom, rate)

print("classical_nucleation_rate OK", rate, dG_star_cf, rr.x)
