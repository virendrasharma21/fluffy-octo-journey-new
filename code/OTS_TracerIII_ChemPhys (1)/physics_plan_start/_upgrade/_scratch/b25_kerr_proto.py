import numpy as np
from scipy import optimize
import math

# Kerr equatorial circular geodesics (Bardeen-Press-Teukolsky 1972), geometrized G=M=c=1.
# Effective potential approach. For equatorial timelike circular orbits, the energy and
# angular momentum per unit mass for a circular orbit at radius r (Boyer-Lindquist),
# with sign s = +1 prograde, -1 retrograde:
#   E = (r^2 - 2 r + s a sqrt(r)) / (r (r^2 - 3 r + 2 s a sqrt(r))^{1/2})   ... actually standard:
# Standard BPT results (units M=1):
#   E/mu = (r^{3/2} - 2 r^{1/2} + s a) / (r^{3/4} (r^{3/2} - 3 r^{1/2} + 2 s a)^{1/2})
# Let x = sqrt(r). Then:
def E_circ(r, a, s):
    x = math.sqrt(r)
    num = x**3 - 2*x + s*a
    den = (x**3)**0.5 * math.sqrt(x**3 - 3*x + 2*s*a)  # x^{3/2} ... wait
    # r^{3/4} = x^{3/2}
    den = x**1.5 * math.sqrt(x**3 - 3*x + 2*s*a)
    return num/den

# ISCO is where dE/dr = 0 (marginally stable circular orbit). Root-find dE/dr.
def dEdr(r, a, s, h=1e-6):
    return (E_circ(r+h,a,s)-E_circ(r-h,a,s))/(2*h)

for a, s, label, expected in [(0.0,1,'schw',6.0),(0.999999,1,'pro a=1',1.0),(0.999999,-1,'retro a=1',9.0),(0.5,1,'pro 0.5',None),(0.5,-1,'retro 0.5',None)]:
    # bracket: retrograde large radii, prograde small
    try:
        r = optimize.brentq(dEdr, 1.001, 9.5, args=(a,s))
        print(label, 'isco', r, 'expected', expected)
    except Exception as ex:
        print(label, 'FAIL', ex)

# Bardeen closed form cross-check
def bardeen(astar, s):
    Z1=1+(1-astar**2)**(1/3)*((1+astar)**(1/3)+(1-astar)**(1/3))
    Z2=math.sqrt(3*astar**2+Z1**2)
    return 3+Z2 - s*math.sqrt((3-Z1)*(3+Z1+2*Z2))
print('bardeen pro 0.5', bardeen(0.5,1), 'retro 0.5', bardeen(0.5,-1))
