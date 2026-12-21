import numpy as np
from scipy import integrate, special

A_s = 2.1e-9
deta = 14000.0
k_pivot = 0.05

def cl_func(l, n_s):
    def integrand(x):
        jl = special.spherical_jn(l, x)
        k = x / deta
        return A_s * (k / k_pivot)**(n_s - 1.0) * jl * jl / x
    x_lo = 1e-8
    x_hi = max(200.0, 30.0 * (l + 1))
    val, err = integrate.quad(integrand, x_lo, x_hi, limit=600)
    C_l = (4.0 * np.pi / 9.0) * val
    return l * (l + 1) * C_l / (2.0 * np.pi), val, err

for l in [2, 10, 30]:
    res, val, err = cl_func(l, 1.0)
    exact = A_s / 9.0
    print(f"l={l}: result={res:.6e} exact_plateau={exact:.6e} ratio={res/exact:.5f} quad_err={err:.2e}")
    # compare to pure j_l^2/x integral
    pure = integrate.quad(lambda x: special.spherical_jn(l, x)**2/x, 1e-8, max(200.0,30.0*(l+1)), limit=600)[0]
    print(f"   pure int j_l^2/x = {pure:.6e}, exact = {1/(2*l*(l+1)):.6e}, ratio={pure*2*l*(l+1):.5f}")
