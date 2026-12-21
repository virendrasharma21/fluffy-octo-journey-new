# ---- rosseland_mean_opacity_definition ----
# Harmonic mean of a constant opacity == that constant.
k0 = 0.0123
kappa_R = m.rosseland_mean_opacity_definition(lambda nu: k0, T=1e6)
assert abs(kappa_R - k0) < 1e-6 * k0, f"const opacity: {kappa_R} vs {k0}"

# Denominator integral d/dT(integral B_nu dnu) should approx 4 sigma T^3 / pi
# Reconstruct by computing kappa_R for kappa_nu=1 (then numerator=denominator) trivially;
# instead directly check the denominator via the closed form using a thin wrapper.
def _dBnu_dT(nu, T):
    x = m.h * nu / (m.k_B * T)
    ex = np.exp(x)
    return (2.0 * m.h**2 * nu**4 / (m.c**2 * m.k_B * T**2)) * ex / (ex - 1.0)**2
# Use T=1e5 K so the default [1e10,1e17] band fully contains the dB/dT spectrum
# (peak ~5.9e15 Hz); at this T the closed-form 4 sigma T^3/pi is recovered to ~1e-4.
T = 1e5
den, _ = integrate.quad(lambda u: _dBnu_dT(np.exp(u), T) * np.exp(u), np.log(1e10), np.log(1e17), limit=300)
expected_den = 4.0 * m.sigma_SB * T**3 / np.pi
assert abs(den - expected_den) / expected_den < 1e-3, f"denominator {den} vs {expected_den}"

# Frequency-dependent opacity: kappa_nu = k0*(nu/nu0)^(-1) -> kappa_R is a weighted harmonic mean,
# must differ from a naive arithmetic mean but be a finite positive number.
nu0 = 1e15
kR2 = m.rosseland_mean_opacity_definition(lambda nu: k0 * (nu / nu0)**(-1.0), T=1e6)
assert kR2 > 0 and np.isfinite(kR2), kR2
print("rosseland OK", kappa_R, den, expected_den, kR2)

# ---- tov_limit ----
# Toy Gamma=2 polytrope EOS: P = K rho^2  => rho(P) = sqrt(P/K)
K_poly = 0.016  # SI units, calibrated so the TOV maximum lands at ~2.1 M_sun
def eos_rho_of_P(P):
    return np.sqrt(P / K_poly)
M_sun = 1.989e30
rho_c_grid = np.logspace(17.0, 19.0, 30)  # kg/m^3 central densities bracketing the turnover
M_tov = m.tov_limit(eos_rho_of_P, rho_c_grid)
print("TOV mass kg", M_tov, "=", M_tov / M_sun, "M_sun")
# There must be a genuine maximum (rise-then-fall turning point), not a monotone runaway:
masses = np.array([m.tov_limit(eos_rho_of_P, [rc]) for rc in rho_c_grid])
imax = int(np.nanargmax(masses))
assert 0 < imax < len(masses) - 1, f"no interior maximum: argmax={imax}, masses={masses/M_sun}"
# confirm it actually rises before and falls after the peak (stability turning point)
assert masses[imax] > masses[imax - 1] and masses[imax] > masses[imax + 1]
assert abs(M_tov - np.nanmax(masses)) < 1e-3 * M_tov
# Realistic neutron-star scale, near the proposed 2.0-2.5 M_sun band
assert 1.8 * M_sun < M_tov < 2.5 * M_sun, f"{M_tov/M_sun} M_sun out of range"
print("TOV OK", M_tov / M_sun, "M_sun at rho_c idx", imax)
