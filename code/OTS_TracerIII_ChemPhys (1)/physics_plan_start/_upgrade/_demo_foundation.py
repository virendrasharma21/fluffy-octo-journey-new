"""Demonstrate the foundation fixes on the LIVE oracle (before/after)."""
import importlib.util, math, sys
sys.stdout.reconfigure(encoding="utf-8")
import sympy as sp
P = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
s = importlib.util.spec_from_file_location("m", P)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)

M, r = 1.989e30, 1e7
print("=== ricci_scalar_schwarzschild: COMPUTED from the metric (was: return 0.0) ===")
print(f"  R(Msun, r=1e7 m)   = {m.ricci_scalar_schwarzschild(M, r):.3e} 1/m^2   (computed -> ~0, vacuum)")
print(f"  Kretschmann K      = {m.kretschner_scalar_schwarzschild(M, r):.3e} 1/m^4   (>0 -> genuinely curved)")

print("\n=== geodesic_equation: computes Christoffels FROM a metric (was: took Gamma as input) ===")
t, r_, th, ph = sp.symbols("t r theta phi", positive=True)
rs = 2 * 6.674e-11 * M / (2.998e8)**2
f = 1 - rs / r_
g = sp.diag(-f, 1 / f, r_**2, r_**2 * sp.sin(th)**2)
ut = 1 / math.sqrt(1 - rs / r)
acc = m.geodesic_equation(g, [t, r_, th, ph], [0, r, math.pi / 2, 0], [ut, 0, 0, 0])
print(f"  Schwarzschild static-particle a^r = {acc[1]:.4e} m/s^2  (<0: inward, via christoffel_symbols)")

print("\n=== young_equation_contact_angle: line-tension term restored ===")
print(f"  classic (tau=0)          theta = {math.degrees(m.young_equation_contact_angle(0.05, 0.03, 0.04)):.3f} deg")
print(f"  with line tension        theta = {math.degrees(m.young_equation_contact_angle(0.05, 0.03, 0.04, tau=1e-11, r=1e-7)):.3f} deg")