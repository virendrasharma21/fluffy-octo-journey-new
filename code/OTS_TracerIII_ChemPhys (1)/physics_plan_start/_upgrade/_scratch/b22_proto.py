"""Prototype to confirm GR helper behavior / conventions in the live oracle."""
import importlib.util, math
import numpy as np, sympy as sp
from scipy import constants as const, integrate

P = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
s = importlib.util.spec_from_file_location("m", P)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)

print("G =", m.G, "c =", m.c)

# 2-sphere radius a: metric diag(a^2, a^2 sin^2 th)
a, th, ph = sp.symbols('a theta phi', positive=True)
g2 = sp.Matrix([[a**2, 0], [0, a**2 * sp.sin(th)**2]])
coords2 = [th, ph]
print("--- 2-sphere ---")
Gam = m.christoffel_symbols(g2, coords2)
print("Gamma^th_phph =", Gam[0][1][1])   # expect -sin cos
print("Gamma^ph_thph =", Gam[1][0][1])   # expect cot th
Rs = m.ricci_scalar_general(g2, coords2)
print("Ricci scalar =", sp.simplify(Rs))  # expect 2/a^2
Riem = m.riemann_tensor(g2, coords2)
print("R^th_phthph =", sp.simplify(Riem[0][1][0][1]))  # expect sin^2 th
# lower: R_thphthph = g_thth * R^th_phthph = a^2 sin^2 th
Rl = sp.simplify(g2[0,0] * Riem[0][1][0][1])
print("R_thphthph =", Rl)  # expect a^2 sin^2 th
K2 = m.kretschmann_scalar_general(g2, coords2)
print("Kretschmann 2-sphere =", sp.simplify(K2))  # expect 4/a^4 for 2-sphere

# Schwarzschild metric (G=c=1, M as symbol). coords t,r,th,ph
t, r, M = sp.symbols('t r M', positive=True)
f = 1 - 2*M/r
gS = sp.Matrix([
    [-f, 0, 0, 0],
    [0, 1/f, 0, 0],
    [0, 0, r**2, 0],
    [0, 0, 0, r**2 * sp.sin(th)**2],
])
coordsS = [t, r, th, ph]
print("--- Schwarzschild (G=c=1) ---")
GamS = m.christoffel_symbols(gS, coordsS)
print("Gamma^t_tr =", sp.simplify(GamS[0][0][1]))   # expect M/(r(r-2M)) -> with c: GM/(c^2 r(r-r_s))? here G=c=1
print("Gamma^r_thth =", sp.simplify(GamS[1][2][2]))  # expect -(r-2M)
KS = m.kretschmann_scalar_general(gS, coordsS)
print("Kretschmann Schw =", sp.simplify(KS))  # expect 48 M^2/r^6
RicS = m.ricci_scalar_general(gS, coordsS)
print("Ricci scalar Schw =", sp.simplify(RicS))  # expect 0
print("DONE")
