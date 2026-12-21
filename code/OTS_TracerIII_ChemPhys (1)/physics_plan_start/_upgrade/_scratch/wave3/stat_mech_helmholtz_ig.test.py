# ---- stat_mech_helmholtz_ig ----
# Real calculus: single-particle Z_1 from the Gaussian momentum (phase-space) integral,
# then F = -N k_B T (ln(Z_1/N)+1).  Cross-check vs analytic lambda^3 and the closed form.
import numpy as np

# 1 mol of argon-like gas
N = N_A
m_Ar = 6.63e-26
T = 300.0
V = 0.0224

F = m.stat_mech_helmholtz_ig(N, T, V, m_Ar)

# (1) Closed-form cross-check: lambda = h/sqrt(2 pi m k_B T); F = -N kT(ln(V/(N lam^3))+1).
lam = h / np.sqrt(2.0 * np.pi * m_Ar * k_B * T)
F_closed = -N * k_B * T * (np.log(V / (N * lam**3)) + 1.0)
assert abs(F - F_closed) < abs(F_closed) * 1e-9, (F, F_closed)

# (2) The quadrature must reproduce lambda^3 exactly: Z_1 = V/lambda^3 implies
#     V/Z_1 = lambda^3.  Recover Z_1 from F and check against (h/sqrt(2 pi m kT))^3.
#     ln(Z_1/N) = -F/(N kT) - 1  ->  Z_1 = N*exp(-F/(N kT) - 1).
Z1 = N * np.exp(-F / (N * k_B * T) - 1.0)
lam3_quad = V / Z1
assert abs(lam3_quad - lam**3) < lam**3 * 1e-9, (lam3_quad, lam**3)

# (3) The dimensionless Gaussian integral the body relies on: int_0^inf u^2 e^{-u^2} du = sqrt(pi)/4.
from scipy import integrate
g, _ = integrate.quad(lambda u: u * u * np.exp(-u * u), 0.0, np.inf)
assert abs(g - np.sqrt(np.pi) / 4.0) < 1e-12, g

# (4) Order-of-magnitude / scaling: F is negative for this dilute gas, and scales
#     like N at fixed intensive state (V/N, T) up to the -N kT ln N piece.  Check
#     thermodynamic consistency S = -(dF/dT)_{N,V} > 0 via central difference.
dT = 1e-3
Fp = m.stat_mech_helmholtz_ig(N, T + dT, V, m_Ar)
Fm = m.stat_mech_helmholtz_ig(N, T - dT, V, m_Ar)
S = -(Fp - Fm) / (2 * dT)
assert S > 0.0, S
# Sackur-Tetrode entropy cross-check (same lambda): S = N k(5/2 + ln(V/(N lam^3))).
S_ST = N * k_B * (2.5 + np.log(V / (N * lam**3)))
assert abs(S - S_ST) < abs(S_ST) * 1e-4, (S, S_ST)

print("stat_mech_helmholtz_ig OK", F, F_closed)
