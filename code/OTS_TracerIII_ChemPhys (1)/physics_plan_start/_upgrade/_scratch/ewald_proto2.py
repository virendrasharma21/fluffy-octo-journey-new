import numpy as np
exec(open(r"C:\Users\ISR831\Documents\git\tracer-iii\physics_plan_start\_upgrade\_scratch\ewald_proto.py").read().split("# NaCl")[0])

a = 1.0
# CsCl: simple cubic, Cs (0,0,0), Cl (1/2,1/2,1/2); r0 = a*sqrt(3)/2
A = a * np.eye(3)
pos = a * np.array([[0, 0, 0], [0.5, 0.5, 0.5]])
charges = np.array([1, -1], float)
r0 = a * np.sqrt(3) / 2
al, _ = madelung_alpha(charges, pos, A, r0, n_real=10, n_recip=10)
print(f"CsCl: alpha = {al:.6f}  (expect 1.762675)")

# ZnS zincblende: FCC, Zn at fcc, S at fcc + (1/4,1/4,1/4); r0 = a*sqrt(3)/4
A = a * np.eye(3)
fcc = a * np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]])
zn = fcc
s = fcc + a * np.array([0.25, 0.25, 0.25])
pos = np.vstack([zn, s])
charges = np.array([1, 1, 1, 1, -1, -1, -1, -1], float)
r0 = a * np.sqrt(3) / 4
al, _ = madelung_alpha(charges, pos, A, r0, n_real=10, n_recip=10)
print(f"ZnS:  alpha = {al:.6f}  (expect 1.638055)")
