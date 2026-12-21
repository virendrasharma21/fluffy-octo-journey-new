import sympy as sp
import numpy as np

x = sp.symbols('x', positive=True)
# Planck occupation
n0 = 1/(sp.exp(x) - 1)
# Kompaneets diffusion operator acting on occupation: (1/x^2) d/dx[ x^4 ( n' + n + n^2 ) ]
# For the y-distortion the spectral shape is L(x) = (1/x^2) d/dx[x^4(n0' + n0 + n0^2)] / n0_thermal-norm.
# The standard tSZ result: Delta n / n_thermal-like ... let's just compute the bracket Y0 = g/( -x*dn0 ) form.
dn0 = sp.diff(n0, x)
# Full nonlinear Kompaneets operator
Kfull = sp.diff(x**4*(dn0 + n0 + n0**2), x)/x**2
# Linear (the part that survives for the spectral SHAPE of tSZ) is the same since n0 is the equilibrium:
# Actually n0'+n0+n0^2 = 0 identically for the Planck spectrum! check:
print("n0'+n0+n0^2 simplify:", sp.simplify(dn0 + n0 + n0**2))
