import numpy as np
from scipy import integrate

def z_pp_over_z_dS(eta):
    return 2.0 / eta**2

def exact(k, eta):
    return np.exp(-1j*k*eta) * (1 - 1j/(k*eta)) / np.sqrt(2*k)

def exact_deriv(k, eta):
    # d/deta [ e^{-ik eta}(1 - i/(k eta)) ]/sqrt(2k)
    f = np.exp(-1j*k*eta)
    g = (1 - 1j/(k*eta))
    fp = -1j*k*f
    gp = 1j/(k*eta**2)
    return (fp*g + f*gp)/np.sqrt(2*k)

k = 1.0
eta_i = -50.0   # deep sub-horizon (|k eta| >> 1)
eta_f = -0.01   # super-horizon (|k eta| << 1)

v0 = exact(k, eta_i)
vp0 = exact_deriv(k, eta_i)

def rhs(eta, y):
    v, vp = y
    return [vp, -(k**2 - z_pp_over_z_dS(eta))*v]

sol = integrate.solve_ivp(rhs, [eta_i, eta_f], [v0, vp0], rtol=1e-10, atol=1e-12,
                          dense_output=True, method='DOP853')
v_num = sol.y[0, -1]
v_ex = exact(k, eta_f)
print("v_num =", v_num, "abs", abs(v_num))
print("v_ex  =", v_ex,  "abs", abs(v_ex))
print("rel err abs:", abs(abs(v_num)-abs(v_ex))/abs(v_ex))

# super-horizon |v/z|? z in dS ~ -1/(H eta) up to const; |v| ~ 1/(sqrt(2k)|k eta|) for k eta ->0
print("|v_ex| super-horizon ~", 1/(np.sqrt(2*k)*k*abs(eta_f)))
