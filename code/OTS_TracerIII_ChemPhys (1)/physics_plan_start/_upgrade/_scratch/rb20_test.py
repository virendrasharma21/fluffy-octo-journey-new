import numpy as np

# 1. other_exterior_derivative_1form: f(x,y)=x^2 y at (2,3) -> (12,4)
dfdx, dfdy = m.other_exterior_derivative_1form(lambda x, y: x**2 * y, (2.0, 3.0))
assert abs(dfdx - 12.0) < 1e-4, dfdx
assert abs(dfdy - 4.0) < 1e-4, dfdy
# limiting/closed-form cross-check: f=x*y -> df=(y,x)=(5,7) at (7,5)
a, b = m.other_exterior_derivative_1form(lambda x, y: x * y, (7.0, 5.0))
assert abs(a - 5.0) < 1e-4 and abs(b - 7.0) < 1e-4, (a, b)
# backward-compat: two floats pass through
c0, c1 = m.other_exterior_derivative_1form(3.0, 9.0)
assert c0 == 3.0 and c1 == 9.0
print("PASS exterior_derivative")

# 2. other_green_function_heat_1d: x0=0,D=1,t=0.25,x=0 -> 1/sqrt(pi)
g = m.other_green_function_heat_1d(0.0, 0.0, 0.25, 1.0)
assert abs(g - 1.0 / np.sqrt(np.pi)) < 1e-6, g
# closed-form cross-check at off-center point
gc = m.other_green_function_heat_1d(0.5, 0.0, 0.25, 1.0)
closed = np.exp(-(0.5)**2 / (4 * 1.0 * 0.25)) / np.sqrt(4 * np.pi * 1.0 * 0.25)
assert abs(gc - closed) < 1e-6, (gc, closed)
# conservation: integral over all x ~ 1
from scipy import integrate as _ig
mass, _ = _ig.quad(lambda xx: m.other_green_function_heat_1d(xx, 0.0, 0.3, 2.0), -30, 30)
assert abs(mass - 1.0) < 1e-4, mass
print("PASS green_heat")

# 3. other_laplace_transform_step: legacy step at s=2 -> 0.5
assert abs(m.other_laplace_transform_step(2.0) - 0.5) < 1e-6
# general f=exp(-t), s=1 -> 1/(s+1)=0.5
v1 = m.other_laplace_transform_step(lambda t: np.exp(-t), 1.0)
assert abs(v1 - 0.5) < 1e-5, v1
# general f=t, s=2 -> 1/s^2 = 0.25
v2 = m.other_laplace_transform_step(lambda t: t, 2.0)
assert abs(v2 - 0.25) < 1e-5, v2
print("PASS laplace")

# 4. other_stokes_theorem_integral: default F=(-y,x,0) unit disk -> (2pi, 2pi)
surf, line = m.other_stokes_theorem_integral()
assert abs(surf - 2 * np.pi) < 1e-4, surf
assert abs(line - 2 * np.pi) < 1e-4, line
assert abs(surf - line) < 1e-4, (surf, line)
# limiting cross-check: conservative field F=grad(x)=(1,0,0) -> curl=0, both ~0
s2, l2 = m.other_stokes_theorem_integral(F=lambda x, y, z: (1.0, 0.0, 0.0))
assert abs(s2) < 1e-4 and abs(l2) < 1e-4, (s2, l2)
print("PASS stokes")

# 5. euler_bernoulli_beam_deflection_cantilever: tip load closed form
y_tip = m.euler_bernoulli_beam_deflection_cantilever(1000.0, 2.0, 2e11, 1e-6, 2.0)
assert abs(y_tip - 1000.0 * 2.0**3 / (3 * 2e11 * 1e-6)) < 1e-6, y_tip  # 0.013333
# second cross-check: uniform load w=const, P_tip=0 -> y(L)=w L^4/(8 EI)
w0 = 500.0
y_unif = m.euler_bernoulli_beam_deflection_cantilever(lambda x: w0, 2.0, 2e11, 1e-6, 2.0, P_tip=0.0)
expected_unif = w0 * 2.0**4 / (8 * 2e11 * 1e-6)
assert abs(y_unif - expected_unif) < 1e-6, (y_unif, expected_unif)
print("PASS beam")

print("ALL PASS")
