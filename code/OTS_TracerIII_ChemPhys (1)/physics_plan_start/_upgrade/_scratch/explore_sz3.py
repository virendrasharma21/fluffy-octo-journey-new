import sympy as sp
import numpy as np
from scipy.optimize import brentq

x = sp.symbols('x', positive=True)
n0 = 1/(sp.exp(x) - 1)
dn0 = sp.diff(n0, x)
g = sp.diff(x**4 * dn0, x) / x**2
# Correct SZ bracket: Y0 = -g/(x dn0) = x coth(x/2) - 4
Y0e = sp.simplify(-g/(x*dn0))
print("Y0 =", sp.simplify(Y0e.rewrite(sp.exp)))
Y0t = x*sp.cosh(x/2)/sp.sinh(x/2) - 4
print("Y0 - target:", sp.simplify((Y0e - Y0t).rewrite(sp.exp)))  # expect 0

Y0f = sp.lambdify(x, Y0e, 'numpy')
print("Y0(2)=", Y0f(2.0), "expected -1.374")

Xc = x*sp.cosh(x/2)/sp.sinh(x/2)
S2 = (x/sp.sinh(x/2))**2
Y1 = (-10 + sp.Rational(47,2)*Xc - sp.Rational(42,5)*Xc**2 + sp.Rational(7,10)*Xc**3
      + S2*(-sp.Rational(21,5) + sp.Rational(7,5)*Xc))
Y1f = sp.lambdify(x, Y1, 'numpy')

# Itoh empirical crossover: x0(theta) = 3.830(1 + 1.1674 theta - 0.8533 theta^2)
for theta_e in [0.0, 0.01, 0.02, 0.05]:
    f = lambda xx: Y0f(xx) + theta_e*Y1f(xx)
    x0r = brentq(f, 2.5, 7.0)
    x0_itoh = 3.830*(1 + 1.1674*theta_e - 0.8533*theta_e**2)
    print(f"theta_e={theta_e}: bracket-crossover x0={x0r:.4f}  Itoh-empirical={x0_itoh:.4f}")