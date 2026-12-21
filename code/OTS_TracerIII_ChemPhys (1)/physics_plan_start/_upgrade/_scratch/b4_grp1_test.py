import numpy as np

# --- emission_measure ---
# constant density: EM = n^2 L
em_const = m.emission_measure(2.0, 2.0, 0.0, 3.0)
assert abs(em_const - 12.0) < 1e-6, em_const
# callable constant agrees with legacy n_e*n_H*dV
assert abs(m.emission_measure(lambda l: 2.0, lambda l: 2.0, 0.0, 3.0) - 12.0) < 1e-6
# exponential disk: integral n0^2 exp(-2 l/h) dl over [0, inf) = n0^2 h /2
n0, hgt = 1.0, 2.0
em_exp = m.emission_measure(lambda l: n0*np.exp(-l/hgt), lambda l: n0*np.exp(-l/hgt), 0.0, 200.0)
assert abs(em_exp - n0**2*hgt/2.0) < 1e-4, em_exp

# --- bremsstrahlung_emissivity ---
# flat Gaunt recovers legacy closed form
ne, ni, T = 1.0, 1.0, 1e7
expected = 1.4e-27 * 1**2 * ne * ni * np.sqrt(T) * 1.2
got = m.bremsstrahlung_emissivity(ne, ni, T)
assert abs(got - expected) / expected < 1e-3, (got, expected)
# a flat custom gaunt g=2.4 (== 2*1.2) doubles emissivity (integral of 2*e^-x = 2)
got2 = m.bremsstrahlung_emissivity(ne, ni, T, gaunt_func=lambda nu, TT: 2.4)
assert abs(got2 - 2.0*expected) / (2.0*expected) < 1e-3, (got2, expected)

# --- astro_free_fall_time ---
rho = 1e-19
tff = m.astro_free_fall_time(rho)
closed = np.sqrt(3*np.pi/(32*m.G*rho))
assert abs(tff - closed)/closed < 1e-3, (tff, closed)
# magnitude sanity: rho=1e-19 -> closed form ~6.7e6 yr (proposal's 2.1e5 yr hint
# actually corresponds to a denser ~1e10 m^-3 cloud); confirm order of magnitude.
yr = 3.156e7
assert 1e6 < tff/yr < 1e7, tff/yr
# R-independence
assert abs(m.astro_free_fall_time(rho, R=1e16) - closed)/closed < 1e-3
print("grp1 numbers:", em_const, em_exp, got, tff, closed, tff/yr)
