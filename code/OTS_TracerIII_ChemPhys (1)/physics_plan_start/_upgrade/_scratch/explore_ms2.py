import numpy as np
from scipy import integrate

def z_pp_over_z_dS(eta):
    return 2.0 / eta**2

def exact(k, eta):
    return np.exp(-1j*k*eta) * (1 - 1j/(k*eta)) / np.sqrt(2*k)

k = 1.0
# generic BD IC (NOT exact): v=e^{-ik eta}/sqrt(2k), v'=-ik e^{-ik eta}/sqrt(2k)
for eta_i in [-50.0, -200.0, -1000.0]:
    v0 = np.exp(-1j*k*eta_i)/np.sqrt(2*k)
    vp0 = -1j*k*np.exp(-1j*k*eta_i)/np.sqrt(2*k)
    eta_f = -0.01
    def rhs(eta, y):
        v, vp = y
        return [vp, -(k**2 - z_pp_over_z_dS(eta))*v]
    sol = integrate.solve_ivp(rhs, [eta_i, eta_f], [v0, vp0], rtol=1e-11, atol=1e-13, method='DOP853')
    v_num = sol.y[0,-1]
    v_ex = exact(k, eta_f)
    print(f"eta_i={eta_i}: |v_num|={abs(v_num):.6f} |v_ex|={abs(v_ex):.6f} relerr={abs(abs(v_num)-abs(v_ex))/abs(v_ex):.2e}")
