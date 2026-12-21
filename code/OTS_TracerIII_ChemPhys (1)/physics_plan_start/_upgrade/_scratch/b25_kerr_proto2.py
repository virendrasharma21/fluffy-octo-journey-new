import numpy as np
import sympy as sp
from scipy import optimize
import math

# Geometrized units M=1. Build the equatorial Kerr effective potential for a TIMELIKE
# circular geodesic and derive the ISCO from V_eff' = V_eff'' = 0 honestly via sympy.
#
# Equatorial Kerr geodesic (theta=pi/2). The radial equation of motion:
#   (dr/dtau)^2 = E^2 + (2/r)(a E - L)^2 + (a^2 E^2 - L^2)/r^2 - (1 - 2/r) ...
# Standard form (Bardeen 1972), units M=1, mu=1:
#   r^3 (dr/dtau)^2 = R(r) = E^2 (r^3 + a^2 r + 2 a^2) - 4 a E L - (r-2) L^2 - r^2
# Wait, use the clean MTW/Bardeen radial potential:
#   (dr/dtau)^2 = E^2 - V_eff(r; E, L)
# For circular orbits at radius r:  V_eff = E^2 and dV_eff/dr = 0 -> solve E(r), L(r).
# ISCO: additionally d^2 V_eff/dr^2 = 0.
#
# Use the known closed forms for E(r), L(r) on circular equatorial orbits (s=+1 prograde):
#   These come FROM solving V=V'=0. Then impose dE/dr=0 which equals the marginal stability.
# To make it genuine calculus: take E(r) symbolic, differentiate, root-find dE/dr=0.

r, a = sp.symbols('r a', positive=True)
s = sp.Symbol('s')  # +1 prograde, -1 retrograde
x = sp.sqrt(r)
# Bardeen E for circular equatorial geodesic (units M=1):
E_expr = (r**2 - 2*r + s*a*sp.sqrt(r)) / (r*sp.sqrt(r**2 - 3*r + 2*s*a*sp.sqrt(r)))
dE = sp.diff(E_expr, r)

def isco_via_diff(astar, sgn):
    f = sp.lambdify(r, dE.subs({a: astar, s: sgn}), 'numpy')
    # circular orbits exist for r > photon-orbit radius; bracket above it.
    # use Bardeen as a hint for bracketing
    Z1=1+(1-astar**2)**(1/3)*((1+astar)**(1/3)+(1-astar)**(1/3))
    Z2=math.sqrt(3*astar**2+Z1**2)
    guess = 3+Z2 - sgn*math.sqrt((3-Z1)*(3+Z1+2*Z2))
    lo = max(guess-2.0, 1.0+1e-4); hi = guess+2.0
    # ensure f finite at endpoints; shrink if nan
    for _ in range(50):
        try:
            flo=f(lo); fhi=f(hi)
        except Exception:
            flo=np.nan; fhi=np.nan
        if np.isfinite(flo) and np.isfinite(fhi) and flo*fhi<0:
            break
        lo+=0.05
    return optimize.brentq(f, lo, hi)

def bardeen(astar, sgn):
    Z1=1+(1-astar**2)**(1/3)*((1+astar)**(1/3)+(1-astar)**(1/3))
    Z2=math.sqrt(3*astar**2+Z1**2)
    return 3+Z2 - sgn*math.sqrt((3-Z1)*(3+Z1+2*Z2))

for astar, sgn, lab in [(0.0,1,'schw'),(0.999999,1,'pro1'),(0.999999,-1,'retro1'),(0.5,-1,'retro.5'),(0.5,1,'pro.5'),(0.9,-1,'retro.9')]:
    try:
        v = isco_via_diff(astar,sgn)
        print(lab, 'diff', round(v,6), 'bardeen', round(bardeen(astar,sgn),6))
    except Exception as ex:
        print(lab, 'FAIL', repr(ex))
