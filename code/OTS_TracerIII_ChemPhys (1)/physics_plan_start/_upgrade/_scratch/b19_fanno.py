"""Nail the Fanno integrand: integrate dM from M to 1, match closed form."""
import numpy as np
from scipy import integrate


def fanno_closed(M, gamma=1.4):
    return (1 - M**2) / (gamma * M**2) + (gamma + 1) / (2 * gamma) * np.log(
        (gamma + 1) * M**2 / (2 + (gamma - 1) * M**2))


# d(4fL*/D)/dM : differentiate closed form analytically using sympy to get the true integrand
import sympy as sp
Ms, g = sp.symbols('M gamma', positive=True)
F = (1 - Ms**2) / (g * Ms**2) + (g + 1) / (2 * g) * sp.log((g + 1) * Ms**2 / (2 + (g - 1) * Ms**2))
dF = sp.simplify(sp.diff(F, Ms))
print("dF/dM =", dF)

# The Fanno function decreases from M=0 to M=1 (it's 0 at M=1, positive for M<1),
# so dF/dM < 0 for M<1. 4fL*/D = integral_M^1 (-dF/dM') dM' = F(M) - F(1) = F(M).
# Build numeric integrand = -dF/dM:
integrand = sp.lambdify((Ms, g), -dF, 'numpy')

for M in [0.5, 2.0, 0.3, 0.8]:
    val, _ = integrate.quad(integrand, M, 1.0, args=(1.4,))
    print(f"M={M}: integral(-dF) from M to 1 = {val:.6f}  closed={fanno_closed(M):.6f}")

# Also express integrand in clean closed form: -dF/dM = 2(1-M^2)/(gamma M^3 (1+(gamma-1)/2 M^2))? check
clean = 2 * (1 - Ms**2) / (g * Ms**3 * (1 + (g - 1) / 2 * Ms**2))
print("clean - (-dF) simplifies to:", sp.simplify(clean - (-dF)))
