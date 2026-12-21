import numpy as np
import cmath
f = qft_sunset_two_loop_d2_zero_momentum

# Clausen Cl2(pi/3) = Im Li2(e^{i pi/3}). Build a high-accuracy series for Li2.
def li2(z):
    s = 0.0 + 0.0j
    term = z
    for n in range(1, 200000):
        s += term / (n * n) * n  # = z^n/n^2 ; build term incrementally below
        break
    # incremental power series sum_{n>=1} z^n / n^2
    s = 0.0 + 0.0j
    zp = 1.0 + 0.0j
    for n in range(1, 100000):
        zp = zp * z
        s += zp / (n * n)
        if abs(zp) / (n * n) < 1e-18:
            break
    return s

Cl2 = li2(cmath.exp(1j * np.pi / 3.0)).imag
closed_m1 = (4.0 / np.sqrt(3.0)) * Cl2  # = 2.3439072386894589

# (1) m=1 reproduces the exact transcendental constant (4/sqrt3)*Cl2(pi/3).
val1 = f(1.0)
assert abs(val1 - closed_m1) < 1e-8, (val1, closed_m1)
assert abs(val1 - 2.3439072386894589) < 1e-8, val1

# (2) Cl2(pi/3) itself is ~1.0149416064.
assert abs(Cl2 - 1.0149416064096536) < 1e-9, Cl2

# (3) Exact 1/m^2 scaling.
assert abs(f(2.0) - closed_m1 / 4.0) < 1e-8
assert abs(f(0.5) * 0.25 - closed_m1) < 1e-8

# (4) Positivity (Euclidean integrand 1/U > 0 on the simplex).
assert f(3.0) > 0.0

print("S_d2(0,m=1) = %.10f  exact (4/sqrt3)Cl2(pi/3) = %.10f" % (val1, closed_m1))
