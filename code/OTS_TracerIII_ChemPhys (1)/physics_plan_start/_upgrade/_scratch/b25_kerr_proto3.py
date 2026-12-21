import numpy as np
import sympy as sp
from scipy import optimize
import math

r, a = sp.symbols('r a', positive=True)
s = sp.Symbol('s')
E_expr = (r**2 - 2*r + s*a*sp.sqrt(r)) / (r*sp.sqrt(r**2 - 3*r + 2*s*a*sp.sqrt(r)))
dE = sp.diff(E_expr, r)

def isco(astar, sgn):
    f = sp.lambdify(r, dE.subs({a: astar, s: sgn}), 'numpy')
    # circular-orbit existence: denominator arg D(r)=r^2-3r+2 s a sqrt(r) > 0.
    # photon orbit r_ph = root of D; circular timelike orbits exist for r>r_ph.
    Dfun = sp.lambdify(r, (r**2 - 3*r + 2*s*a*sp.sqrt(r)).subs({a:astar, s:sgn}), 'numpy')
    # find r_ph by scanning from small r upward
    rs = np.linspace(0.5, 9.5, 4000)
    Dvals = np.array([Dfun(v) for v in rs])
    pos = np.where(Dvals > 1e-9)[0]
    r_ph = rs[pos[0]] if len(pos) else 1.0
    lo = r_ph + 1e-3
    hi = 9.6
    flo = f(lo)
    # march lo up until f finite and sign change with f(hi)
    fhi = f(hi)
    while not (np.isfinite(flo) and np.isfinite(fhi)):
        lo += 0.01; flo = f(lo)
        if lo > hi: break
    return optimize.brentq(f, lo, hi)

def bardeen(astar, sgn):
    Z1=1+(1-astar**2)**(1/3)*((1+astar)**(1/3)+(1-astar)**(1/3))
    Z2=math.sqrt(3*astar**2+Z1**2)
    return 3+Z2 - sgn*math.sqrt((3-Z1)*(3+Z1+2*Z2))

import warnings; warnings.filterwarnings('ignore')
for astar, sgn, lab in [(0.0,1,'schw'),(0.9999,1,'pro~1'),(1.0,-1,'retro1'),(0.5,-1,'retro.5'),(0.998,-1,'retro.998')]:
    try:
        v=isco(astar,sgn); print(lab,'diff',round(v,6),'bardeen',round(bardeen(astar,sgn),6))
    except Exception as ex:
        print(lab,'FAIL',repr(ex))
