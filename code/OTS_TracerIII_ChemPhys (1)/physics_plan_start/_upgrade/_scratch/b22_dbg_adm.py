import importlib.util, math
import numpy as np, sympy as sp
from scipy import constants as const, integrate
P = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
s = importlib.util.spec_from_file_location("m", P); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
src = open(r"C:\Users\ISR831\Documents\git\tracer-iii\physics_plan_start\_upgrade\_scratch\b22_all_src.py", encoding="utf-8").read()
exec(compile(src, "<new>", "exec"), m.__dict__)
G=m.G; c=m.c
M_sun=1.98847e30
def g_ij_func(x,y,z):
    r=math.sqrt(x*x+y*y+z*z); phi=2.0*G*M_sun/(c**2*r); return (1.0+phi)*np.eye(3)
r_s=2*G*M_sun/c**2
for fac in [1e5, 1e6, 1e7, 1e8]:
    v=m.adm_mass(g_ij_func, fac*r_s)
    print(f"r={fac:.0e} r_s : M_adm/M_sun = {v/M_sun:.12f}  dev={v/M_sun-1:.3e}")
