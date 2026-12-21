# Test qft_sunset_twoloop_equal_mass_d2 against the exact Clausen-function closed form.
import math

# The simplex integral of 1/U equals 4*Cl2(pi/3)/sqrt(3). Build Cl2(pi/3) from its series
# Cl2(theta) = sum_{k>=1} sin(k theta)/k^2  (rapidly convergent).
def clausen2(theta, N=200000):
    s = 0.0
    for k in range(1, N + 1):
        s += math.sin(k * theta) / (k * k)
    return s

Cl2 = clausen2(math.pi / 3.0)
simplex_exact = 4.0 * Cl2 / math.sqrt(3.0)   # ~ 2.3439072
# also a high-precision literal as a backstop
assert abs(simplex_exact - 2.3439072386894589) < 1e-6, f"Cl2 series: {simplex_exact}"

m2, mu2 = 1.0, 1.0
got = m.qft_sunset_twoloop_equal_mass_d2(m2, mu2)
expected = (1.0 / (4.0 * math.pi) ** 2) * simplex_exact / m2
assert abs(got - expected) < 1e-7, f"sunset d=2: got {got}, expected {expected}"

# Use the precise literal too (independent of the slow series tail).
expected_lit = (1.0 / (4.0 * math.pi) ** 2) * 2.3439072386894589 / m2
assert abs(got - expected_lit) < 1e-10, f"sunset vs literal: {got} vs {expected_lit}"

# 1/m^2 scaling.
m2b = 4.0
gotb = m.qft_sunset_twoloop_equal_mass_d2(m2b, mu2)
assert abs(gotb - got / m2b) < 1e-12, f"scaling: {gotb} vs {got/m2b}"

# Positivity (Euclidean integrand > 0).
assert got > 0.0
print("sunset d=2 OK:", got, "simplex=", simplex_exact)
