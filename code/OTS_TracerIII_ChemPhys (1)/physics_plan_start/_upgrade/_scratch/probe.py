import sympy as sp
from sympy.physics.wigner import wigner_3j, wigner_6j

print("3j(1/2,1/2,0,1/2,-1/2,0)=",
      float(wigner_3j(sp.Rational(1, 2), sp.Rational(1, 2), 0,
                      sp.Rational(1, 2), sp.Rational(-1, 2), 0)))
print("6j(1,1,2,1,1,0)=", float(wigner_6j(1, 1, 2, 1, 1, 0)))
try:
    print("6j(1,1,3,1,1,1)=", float(wigner_6j(1, 1, 3, 1, 1, 1)))
except Exception as ex:
    print("6j triangle-violate raises:", type(ex).__name__, ex)
try:
    print("3j(1,1,3,0,0,0)=", float(wigner_3j(1, 1, 3, 0, 0, 0)))
except Exception as ex:
    print("3j triangle-violate raises:", type(ex).__name__, ex)
