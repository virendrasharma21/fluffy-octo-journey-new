import numpy as np

# stefan_boltzmann_from_partition: Planck spectral integral -> photon-gas energy density.

# 1. The dimensionless frequency integral performed inside equals pi^4/15 = 6 zeta(4).
I, _ = integrate.quad(lambda x: x ** 3 / np.expm1(x), 0.0, 200.0)
assert abs(I - np.pi ** 4 / 15.0) < 1e-8, (I, np.pi ** 4 / 15.0)
assert abs(I - 6.493939402266829) < 1e-6, I       # numeric value of pi^4/15

# 2. Proposed check: u(300 K) ~ 6.13e-6 J/m^3.
T = 300.0
u = m.stefan_boltzmann_from_partition(T)
assert abs(u - 6.13e-6) / 6.13e-6 < 0.02, u

# 3. Closed-form cross-check: u = a_rad * T^4 with a_rad = pi^2 k_B^4/(15 hbar^3 c^3).
a_rad = np.pi ** 2 * k_B ** 4 / (15.0 * hbar ** 3 * c ** 3)
assert abs(u - a_rad * T ** 4) / (a_rad * T ** 4) < 1e-8, (u, a_rad * T ** 4)
assert abs(a_rad - 7.566e-16) / 7.566e-16 < 1e-3, a_rad

# 4. Radiation constant identity a_rad = 4 sigma_SB / c (independent constants).
assert abs(a_rad - 4.0 * sigma_SB / c) / a_rad < 1e-6, (a_rad, 4.0 * sigma_SB / c)

# 5. Limiting/scaling law: energy density scales as T^4.
u2 = m.stefan_boltzmann_from_partition(600.0)
assert abs(u2 / u - 16.0) < 1e-6, (u2 / u)

print("ALL_ASSERTS_OK")
