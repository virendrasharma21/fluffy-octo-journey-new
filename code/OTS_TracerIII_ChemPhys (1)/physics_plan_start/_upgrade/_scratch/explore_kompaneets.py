import sympy as sp
import numpy as np

x = sp.symbols('x', positive=True)
n = 1/(sp.exp(x) - 1)

# Kompaneets y-distortion (diffusion / Comptonization) operator on occupation number.
# The y-type distortion: Delta_n = (1/x^2) d/dx [ x^4 dn/dx ]   (per unit y)
dn = sp.diff(n, x)
op = sp.diff(x**4 * dn, x) / x**2
op = sp.simplify(op)
print("operator Delta_n / y =", op)

# Planck derivative wrt T at fixed nu maps to: -x * dn/dx is the RJ-normalizing factor.
# Fractional temperature change: delta_T/T = Delta_n / ( -x * dn/dx )  (brightness temp)
# Actually the photon-number distortion -> thermodynamic temperature:
# ThetaDistortion g(x) = Delta_n / ( x e^x/(e^x-1)^2 )   [divide by -dn/dx]
minus_dn = -dn  # = e^x/(e^x-1)^2
g = sp.simplify(op / minus_dn)
print("g(x) = op / (-dn/dx) =", g)
gsimp = sp.simplify(g - (x*sp.coth(x/2) - 4))
print("g - (x coth(x/2) - 4) =", gsimp)

# numeric check
gfun = sp.lambdify(x, g, 'numpy')
for xv in [1.0, 2.0, 3.83, 5.0]:
    closed = xv/np.tanh(xv/2) - 4
    print(f"x={xv}: g_op={gfun(xv):.6f}  closed={closed:.6f}")

# null crossing of g: solve x coth(x/2) - 4 = 0
from scipy.optimize import brentq
root = brentq(lambda xx: xx/np.tanh(xx/2) - 4, 3.0, 5.0)
print("null x =", root)
