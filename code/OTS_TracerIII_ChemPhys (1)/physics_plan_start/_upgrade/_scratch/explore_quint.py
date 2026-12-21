import numpy as np
from scipy import integrate

# Reduced-Planck units: 8 pi G = 1, so H^2 = (1/3)(0.5 phidot^2 + V)
def run(V, dV, phi0, phidot0, t_eval, sign=+1):
    def rhs(t, y):
        phi, phid = y
        rho = 0.5*phid**2 + V(phi)
        H = sign*np.sqrt(max(rho,0)/3.0)
        phidd = -3*H*phid - dV(phi)
        return [phid, phidd]
    sol = integrate.solve_ivp(rhs, [0, t_eval], [phi0, phidot0], rtol=1e-9, atol=1e-12,
                              dense_output=True, method='RK45', max_step=t_eval/2000)
    phi, phid = sol.y[0,-1], sol.y[1,-1]
    KE = 0.5*phid**2
    Vv = V(phi)
    w = (KE - Vv)/(KE + Vv)
    return w, phi, phid

# 1) Exponential scaling attractor: V=V0 exp(-lambda phi) -> w = lambda^2/3 - 1
lam = 1.0
V0 = 1.0
V = lambda p: V0*np.exp(-lam*p)
dV = lambda p: -lam*V0*np.exp(-lam*p)
# start somewhere, integrate long enough to reach attractor
w, phi, phid = run(V, dV, 0.0, 0.1, 60.0)
print(f"exp scaling lam={lam}: w={w:.4f}  expected {lam**2/3-1:.4f}")

lam = 0.5
V = lambda p: V0*np.exp(-lam*p)
dV = lambda p: -lam*V0*np.exp(-lam*p)
w, phi, phid = run(V, dV, 0.0, 0.1, 200.0)
print(f"exp scaling lam={lam}: w={w:.4f}  expected {lam**2/3-1:.4f}")

# 2) Slow-roll quadratic, V dominated, phidot~0 -> w -> -1
m2 = 1e-4
V = lambda p: 0.5*m2*p**2
dV = lambda p: m2*p
w, phi, phid = run(V, dV, 20.0, 0.0, 5.0)
print(f"slow-roll quad: w={w:.4f} (expect ~ -1)")

# 3) kinetic dominated: large phidot, tiny V -> w -> +1
V = lambda p: 1e-8
dV = lambda p: 0.0
w, phi, phid = run(V, dV, 0.0, 1.0, 0.001)
print(f"kinetic dom: w={w:.6f} (expect ~ +1)")
