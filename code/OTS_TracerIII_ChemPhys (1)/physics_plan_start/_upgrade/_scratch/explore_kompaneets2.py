import sympy as sp
import numpy as np
from scipy.optimize import brentq

x = sp.symbols('x', positive=True)
n = 1/(sp.exp(x) - 1)
dn = sp.diff(n, x)

# y-distortion operator (Comptonization diffusion term):
op = sp.diff(x**4 * dn, x) / x**2
# Thermodynamic (CMB) temperature distortion normalization: divide by (-x * dn/dx)
g = sp.simplify(op / (-x*dn))
print("g(x) =", g)
print("g - closed =", sp.simplify(g - (x*sp.coth(x/2) - 4)))

# Relativistic correction (Itoh et al. 1998 / Sazonov-Sunyaev). First-order in theta_e:
# Delta_T/T = y [ g0(x) + theta_e * g1(x) + ... ]
# g0 = x coth(x/2) - 4  (== Y0)
# Common expansion uses S = x/sinh(x/2), Xc = x coth(x/2). Itoh Y1:
# Y1 = -10 + 47/2 Xc - 42/5 Xc^2 + 7/10 Xc^3 + S^2*(-21/5 + 7/5 Xc)
Xc = x*sp.coth(x/2)
S2 = (x/sp.sinh(x/2))**2
Y0 = Xc - 4
Y1 = -10 + sp.Rational(47,2)*Xc - sp.Rational(42,5)*Xc**2 + sp.Rational(7,10)*Xc**3 + S2*(-sp.Rational(21,5) + sp.Rational(7,5)*Xc)
Y0f = sp.lambdify(x, Y0, 'numpy')
Y1f = sp.lambdify(x, Y1, 'numpy')

# Null crossing as function of theta_e: g0 + theta_e g1 = 0
for th in [0.0, 0.01, 0.02, 0.05]:
    f = lambda xx: Y0f(xx) + th*Y1f(xx)
    root = brentq(f, 3.0, 5.5)
    nu = root * (k := 1.0)  # x = h nu / k_B T_cmb ; T_cmb=2.725
    # 217 GHz corresponds to x ~ 3.83
    print(f"theta_e={th}: null x = {root:.4f}  (nu approx {root*2.725*1.380649e-23/6.62607e-34/1e9*1.0:.2f} ... )")

# Frequency for x: x = h nu /(k_B T), T=2.725 K -> nu = x * k_B T / h
T=2.725; h=6.62607015e-34; kB=1.380649e-23
print("x=3.83 -> nu =", 3.83*kB*T/h/1e9, "GHz")
