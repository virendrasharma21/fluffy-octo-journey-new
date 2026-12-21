import sympy as sp

z = sp.symbols('z', nonnegative=True)
Om, OL, Ode, w = sp.symbols('Om OL Ode w', positive=True)

# General: matter + dark energy with constant w (+ Lambda allowed). Use Omega_de(1+z)^{3(1+w)}.
# For flat: Ode = 1 - Om - OL.
E2 = Om*(1+z)**3 + Ode*(1+z)**(3*(1+w)) + OL
E = sp.sqrt(E2)

# q(z) = (1+z) E'/E - 1
Ep = sp.diff(E, z)
q = (1+z)*Ep/E - 1
# j(z) = q(2q+1) + (1+z) dq/dz
dq = sp.diff(q, z)
j = q*(2*q+1) + (1+z)*dq
j = sp.simplify(j)

# LCDM: Ode=0, w arbitrary, OL = 1-Om
jL = j.subs({Ode: 0})
jL = sp.simplify(jL.subs({OL: 1-Om}))
print("LCDM j(z) =", sp.simplify(jL))  # expect 1

# numeric LCDM check
import math
def jnum(Omv, OLv, wv, zv):
    return float(j.subs({Om: Omv, OL: OLv, Ode: 1-Omv-OLv, w: wv, z: zv}))

print("LCDM Om=0.3 OL=0.7 z=0:", jnum(0.3, 0.7, -1.0, 0.0))
print("LCDM Om=0.3 OL=0.7 z=1:", jnum(0.3, 0.7, -1.0, 1.0))
# wCDM w=-0.9 (no Lambda, flat: Ode=1-Om), use OL=0
def jnum2(Omv, wv, zv):
    return float(j.subs({Om: Omv, OL: 0, Ode: 1-Omv, w: wv, z: zv}))
print("wCDM Om=0.3 w=-0.9 z=0:", jnum2(0.3, -0.9, 0.0))
print("wCDM Om=0.3 w=-0.8 z=0:", jnum2(0.3, -0.8, 0.0))
