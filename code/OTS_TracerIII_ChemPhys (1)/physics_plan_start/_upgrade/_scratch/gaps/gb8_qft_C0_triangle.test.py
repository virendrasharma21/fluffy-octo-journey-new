# Test qft_passarino_veltman_C0_triangle against the exact zero-momentum closed form.
# C0(0,0,0; m^2,m^2,m^2) = -1/(2 m^2)  (denominator D=m^2 const over the unit simplex of area 1/2).
import math

m2 = 2.0
val = m.qft_passarino_veltman_C0_triangle(0.0, 0.0, 0.0, m2, m2, m2)
expected = -1.0 / (2.0 * m2)
assert abs(val - expected) < 1e-9, f"equal-mass zero-p C0: got {val}, expected {expected}"

# Cross-check a second mass: scaling C0 ~ 1/m^2.
m2b = 5.0
valb = m.qft_passarino_veltman_C0_triangle(0.0, 0.0, 0.0, m2b, m2b, m2b)
assert abs(valb - (-1.0 / (2.0 * m2b))) < 1e-9, f"scaling check failed: {valb}"

# Unequal masses, zero momenta: D = x*m1+y*m2+z*m3 (linear); integral over simplex is analytic.
# integral_simplex 1/(a x + b y + c z) with z=1-x-y has a known closed form. Use a numeric
# independent reference via fine grid to confirm sign & magnitude are sensible (negative, O(1/m^2)).
m1, m2c, m3 = 1.0, 2.0, 3.0
valc = m.qft_passarino_veltman_C0_triangle(0.0, 0.0, 0.0, m1, m2c, m3)
assert valc < 0.0, "C0 must be negative for positive masses, zero momenta"
assert -1.0 < valc < -0.05, f"magnitude check: {valc}"

# Closed form for distinct masses at zero momentum (symmetric Carlson-type / dilog):
# integral_0^1 dx integral_0^{1-x} dy 1/(a x + b y + c (1-x-y))
#   = [ a^2 ln a (b-c) + b^2 ln b (c-a) + c^2 ln c (a-b) ] / [ (a-b)(b-c)(c-a) ] ... times -1
# Verify with a direct high-accuracy quad reference.
from scipy import integrate as _ig
a, b, cc = m1, m2c, m3
def D(y, x):
    z = 1.0 - x - y
    return -1.0 / (a * x + b * y + cc * z)
ref, _ = _ig.dblquad(D, 0.0, 1.0, lambda x: 0.0, lambda x: 1.0 - x, epsabs=1e-12, epsrel=1e-11)
assert abs(valc - ref) < 1e-8, f"distinct-mass C0 vs reference: {valc} vs {ref}"
print("C0 triangle OK:", val, valc)
