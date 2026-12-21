"""Self-verify one upgraded/new function against the LIVE oracle namespace.
Usage: python verify_snippet.py <source.py> <test.py>
Loads the live oracle as module m, exec's the candidate source into m's __dict__
(so it can call helpers like christoffel_symbols / ricci_scalar_general), then runs
the test (namespace: m, np, sp, math, const, integrate). Prints PASS or FAIL+trace."""
import importlib.util, math, sys, traceback
import numpy as np, sympy as sp
from scipy import constants as const, integrate

P = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
src = open(sys.argv[1], encoding="utf-8").read()
test = open(sys.argv[2], encoding="utf-8").read()
s = importlib.util.spec_from_file_location("m", P)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
try:
    exec(compile(src, "<new>", "exec"), m.__dict__)
    tns = dict(m.__dict__)  # expose oracle globals (G, c, hbar, ...) + functions, like the integrator
    tns.update({"m": m, "np": np, "sp": sp, "math": math, "const": const, "integrate": integrate})
    exec(compile(test, "<test>", "exec"), tns)
    print("PASS")
except Exception:
    print("FAIL")
    traceback.print_exc()