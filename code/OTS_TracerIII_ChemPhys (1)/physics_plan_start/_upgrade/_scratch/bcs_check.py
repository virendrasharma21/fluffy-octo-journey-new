import numpy as np
from scipy import optimize, integrate
k_B = 1.380649e-23
gamma = 0.5772156649015329
N0V = 0.3
Tc = 10.0
hbar_omega_D = k_B * Tc * (np.pi / (2.0 * np.exp(gamma))) * np.exp(1.0 / N0V)

def gap(T, Delta):
    val, _ = integrate.quad(lambda xi: np.tanh(np.sqrt(xi**2 + Delta**2) / (2 * k_B * T)) / np.sqrt(xi**2 + Delta**2), 0, hbar_omega_D, limit=200)
    return N0V * val - 1

def Delta(T):
    return optimize.brentq(lambda D: gap(T, D), hbar_omega_D * 1e-9, 10 * k_B * Tc, xtol=1e-30, rtol=1e-12)

print("Delta(0)/kTc =", Delta(0.001) / (k_B * Tc), " (expect 1.764)")
for t in [0.9, 0.95, 0.99, 0.999, 0.9999]:
    D = Delta(t * Tc)
    print(f"t={t}: Delta/(kTc sqrt(1-t)) = {D/(k_B*Tc*np.sqrt(1-t)):.4f}  (expect ->1.74)")
