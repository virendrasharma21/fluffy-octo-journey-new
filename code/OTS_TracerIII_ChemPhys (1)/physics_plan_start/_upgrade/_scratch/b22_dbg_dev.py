import importlib.util, math
import numpy as np, sympy as sp
from scipy import constants as const, integrate
P = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
s = importlib.util.spec_from_file_location("m", P); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
src = open(r"C:\Users\ISR831\Documents\git\tracer-iii\physics_plan_start\_upgrade\_scratch\b22_all_src.py", encoding="utf-8").read()
exec(compile(src, "<new>", "exec"), m.__dict__)

td, rd, thd, phd, Md = sp.symbols('t r theta phi M', positive=True)
fd = 1 - 2*Md/rd
gD = sp.Matrix([[-fd,0,0,0],[0,1/fd,0,0],[0,0,rd**2,0],[0,0,0,rd**2*sp.sin(thd)**2]])
coordsD=[td,rd,thd,phd]
Rup = m.riemann_tensor(gD, coordsD)
# Print key symbolic components
print("R^r_{trt} =", sp.simplify(Rup[1][0][1][0]))   # R^r_{t r t}
print("R^r_{ttr} =", sp.simplify(Rup[1][0][0][1]))
print("R^t_{rtr} =", sp.simplify(Rup[0][1][0][1]))
print("R^theta_{ttheta} contributions:")
print("R^th_{t th t}=", sp.simplify(Rup[2][0][2][0]))
print("R^th_{t t th}=", sp.simplify(Rup[2][0][0][2]))

pt={Md:1.0, rd:10.0, thd:sp.pi/2}
ut=1.0/math.sqrt(1-2*1.0/10.0)
print("u^t =", ut, " (u^t)^2 =", ut**2)
acc_r = m.gr_geodesic_deviation(0.0, g_metric=gD, coords=coordsD, point=pt, u=[ut,0,0,0], xi=[0,1,0,0])
acc_th = m.gr_geodesic_deviation(0.0, g_metric=gD, coords=coordsD, point=pt, u=[ut,0,0,0], xi=[0,0,1,0])
print("acc radial:", acc_r)
print("acc theta :", acc_th)
# Compare: 2M/r^3 = 0.002 ; M/r^3 = 0.001
print("2M/r^3 =", 2*1.0/10.0**3, " M/r^3 =", 1.0/10.0**3)
print("2M/r^3*(u^t)^2 =", 2*1.0/10.0**3*ut**2)
# So which matches acc_r[1]?
# Likely R^r_{trt} = -(2M/r^3)*f and u^t^2 = 1/f cancels -> -2M/r^3, negated -> +2M/r^3?
# Let's verify symbolic R^r_{trt}*(u^t)^2:
val = sp.simplify(Rup[1][0][1][0].subs({Md:1.0,rd:10.0,thd:sp.pi/2}))
print("R^r_{trt} numeric =", float(val), " times (u^t)^2 =", float(val)*ut**2)