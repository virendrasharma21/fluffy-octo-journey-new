import numpy as np
import cmath
f = qft_sunset_two_loop_d2_external_momentum

def li2(z):
    s = 0.0 + 0.0j
    zp = 1.0 + 0.0j
    for n in range(1, 100000):
        zp = zp * z
        s += zp / (n * n)
        if abs(zp) / (n * n) < 1e-18:
            break
    return s
Cl2 = li2(cmath.exp(1j * np.pi / 3.0)).imag
closed0 = (4.0 / np.sqrt(3.0)) * Cl2  # value at pE2=0, m=1

# (1) At pE2=0 it reduces to the exact zero-momentum constant (4/sqrt3)Cl2(pi/3).
assert abs(f(0.0, 1.0) - closed0) < 1e-8, (f(0.0, 1.0), closed0)
assert abs(f(0.0, 1.0) - 2.3439072386894589) < 1e-8

# (2) Consistency with the dedicated zero-momentum routine if present in the oracle namespace.
if 'qft_sunset_two_loop_d2_zero_momentum' in globals():
    assert abs(f(0.0, 1.0) - qft_sunset_two_loop_d2_zero_momentum(1.0)) < 1e-9
    assert abs(f(0.0, 2.0) - qft_sunset_two_loop_d2_zero_momentum(2.0)) < 1e-9

# (3) 1/m^2 scaling at pE2=0.
assert abs(f(0.0, 2.0) - closed0 / 4.0) < 1e-8

# (4) Monotonic decrease in external momentum (more virtuality -> larger F -> smaller 1/F integral).
s0 = f(0.0, 1.0)
s1 = f(1.0, 1.0)
s10 = f(10.0, 1.0)
assert s0 > s1 > s10 > 0.0
assert abs(s1 - 2.2368) < 5e-3, s1
assert abs(s10 - 1.6534) < 5e-3, s10

# (5) Dimensional scaling: F is homogeneous so S(pE2, m) = S(pE2/m^2, 1)/m^2.
assert abs(f(4.0, 2.0) - f(1.0, 1.0) / 4.0) < 1e-7  # pE2/m^2 = 1 in both

print("S(0)=%.6f (exact %.6f)  S(1)=%.6f  S(10)=%.6f" % (s0, closed0, s1, s10))
