import numpy as np
from scipy import integrate

kappa0 = 0.3
Rdisk = 1.0e-6
th = np.array([2.0e-7, 1.0e-7])

def integrand(yp, xp):
    if (xp*xp + yp*yp) > Rdisk*Rdisk:
        return 0.0
    d = np.hypot(th[0]-xp, th[1]-yp)
    if d == 0.0:
        return 0.0
    return kappa0*np.log(d)

# Try several box half-widths
for Rf in [Rdisk, 1.5*Rdisk, 2*Rdisk, 3*Rdisk]:
    val,err = integrate.dblquad(integrand, th[0]-Rf, th[0]+Rf, th[1]-Rf, th[1]+Rf, epsabs=1e-12, epsrel=1e-10)
    psi = val/np.pi
    th2 = th[0]**2+th[1]**2
    psi_ana = kappa0*th2/2 + kappa0*Rdisk**2*(np.log(Rdisk)-0.5)
    print(f"Rf={Rf/Rdisk:.1f}*R  psi={psi:.6e}  ana={psi_ana:.6e}  rel={abs(psi-psi_ana)/abs(psi_ana):.3e}  err={err:.1e}")

# polar reference integral (exact-ish) centered at origin
def polar_integrand(rp, phip):
    xp = rp*np.cos(phip); yp = rp*np.sin(phip)
    d = np.hypot(th[0]-xp, th[1]-yp)
    if d == 0: return 0.0
    return kappa0*np.log(d)*rp
valp,_ = integrate.dblquad(polar_integrand, 0, 2*np.pi, 0, Rdisk, epsabs=1e-12, epsrel=1e-10)
print("polar psi =", valp/np.pi)
