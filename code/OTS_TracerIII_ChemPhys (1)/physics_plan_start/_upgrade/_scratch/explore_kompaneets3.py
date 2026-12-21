import sympy as sp
import numpy as np

x = sp.symbols('x', positive=True)
n = 1/(sp.exp(x) - 1)
dn = sp.diff(n, x)
op = sp.diff(x**4 * dn, x) / x**2
g = op / (-x*dn)
# rewrite in exp and prove equals x coth(x/2)-4
diff = sp.simplify(sp.expand_trig((g - (x*sp.cosh(x/2)/sp.sinh(x/2) - 4)).rewrite(sp.exp)))
print("symbolic diff (rewrite exp):", diff)

# numeric over many points
gf = sp.lambdify(x, g, 'numpy')
xs = np.linspace(0.5, 8, 40)
closed = xs/np.tanh(xs/2) - 4
print("max abs diff numeric:", np.max(np.abs(gf(xs) - closed)))

# Sanity: Y1 at x->0 (RJ): Y0->-2, known low-freq rel correction.
Xc = x*sp.coth(x/2)
S2 = (x/sp.sinh(x/2))**2
Y0 = Xc - 4
Y1 = -10 + sp.Rational(47,2)*Xc - sp.Rational(42,5)*Xc**2 + sp.Rational(7,10)*Xc**3 + S2*(-sp.Rational(21,5) + sp.Rational(7,5)*Xc)
print("Y0(x->0) =", sp.limit(Y0, x, 0))
print("Y1(x->0) =", sp.limit(Y1, x, 0))  # known RJ limit of Y1 is -10? (Itoh: at RJ, Y1 -> -10+... )
