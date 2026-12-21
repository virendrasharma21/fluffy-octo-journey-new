import sympy as sp
import numpy as np

x = sp.symbols('x', positive=True)
n0 = 1/(sp.exp(x) - 1)
dn0 = sp.diff(n0, x)

# tSZ: occupation change Delta n = y * (1/x^2) d/dx[ x^4 dn0/dx ]
g = sp.diff(x**4 * dn0, x) / x**2          # = Delta n / y  (occupation)
g_simpl = sp.simplify(g)
print("g(x) = Delta n / y (occupation form):", g_simpl)

# The brightness/temperature decrement: Delta T/T form.
# Delta I / I relation -> the canonical SZ bracket is  Y0 = x*coth(x/2) - 4 with Delta T/T = y*Y0.
# Relationship: Delta n / n0 expressed... The standard:  Delta T/T = (Delta n)/(x * dn0/dx) ... let's verify
Y0_from_g = sp.simplify(g / (x * dn0))
print("g/(x dn0):", Y0_from_g)
Y0_target = x*sp.cosh(x/2)/sp.sinh(x/2) - 4
print("matches x coth(x/2)-4 ?", sp.simplify((Y0_from_g - Y0_target).rewrite(sp.exp)))

# Numeric: at x=2
gf = sp.lambdify(x, Y0_from_g, 'numpy')
print("Y0 at x=2:", gf(2.0), " expected", 2/np.tanh(1.0)-4)
# crossover where Y0=0
from scipy.optimize import brentq
x0 = brentq(lambda xx: gf(xx), 2.0, 6.0)
print("non-rel crossover x0:", x0)

# --- Relativistic correction (Itoh/Nozawa Y1) ---
Xc = x*sp.cosh(x/2)/sp.sinh(x/2)
S2 = (x/sp.sinh(x/2))**2
Y1 = (-10 + sp.Rational(47,2)*Xc - sp.Rational(42,5)*Xc**2 + sp.Rational(7,10)*Xc**3
      + S2*(-sp.Rational(21,5) + sp.Rational(7,5)*Xc))
Y1f = sp.lambdify(x, Y1, 'numpy')
# distortion with theta_e: bracket = Y0 + theta_e*Y1  (relativistic correction to first order)
for theta_e in [0.0, 0.01, 0.02, 0.05]:
    f = lambda xx: gf(xx) + theta_e*Y1f(xx)
    x0r = brentq(f, 2.0, 7.0)
    print(f"theta_e={theta_e}: crossover x0={x0r:.4f}")