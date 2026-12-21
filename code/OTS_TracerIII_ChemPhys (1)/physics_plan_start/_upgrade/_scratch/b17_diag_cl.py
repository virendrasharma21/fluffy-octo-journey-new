import numpy as np
from scipy import integrate, special

def cl_integral(l, x_hi, x_lo=1e-6):
    f = lambda x: special.spherical_jn(l, x)**2 / x
    val, err = integrate.quad(f, x_lo, x_hi, limit=800)
    return val

for l in [2, 5, 10, 30]:
    exact = 1.0 / (2 * l * (l + 1))
    for x_hi in [50, 200, 1000, 5000, 20000]:
        v = cl_integral(l, x_hi)
        print(f"l={l:3d} x_hi={x_hi:6d} I={v:.6e} exact={exact:.6e} ratio={v/exact:.5f}")
    print()
