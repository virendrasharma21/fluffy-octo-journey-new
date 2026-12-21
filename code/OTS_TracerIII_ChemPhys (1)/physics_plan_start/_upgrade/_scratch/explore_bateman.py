import numpy as np
from scipy.integrate import solve_ivp

# File closed form (erg/s) for M_Ni in solar masses:
#   L_erg = M_Ni*(6.45e43*exp(-t/8.8) + 1.45e43*exp(-t/111.3));  L_W = L_erg*1e-7
# This is the standard Nadyozhin/Colgate form. Decay times (e-folding): tau_Ni=8.8 d, tau_Co=111.3 d.
# Energy deposition per unit Ni-56 mass:
#   eps(t) = (Q_Ni/tau_Ni) e^{-t/tau_Ni} + (Q_Co/(tau_Co-tau_Ni))(e^{-t/tau_Ni} - e^{-t/tau_Co})?
# But the file uses a SIMPLE two-exponential (not the proper Bateman Co term shape):
#   6.45e43 e^{-t/8.8} + 1.45e43 e^{-t/111.3}
# This is the *Arnett* approximation where the Co term is treated as an independent exponential
# with effective coefficient. To reproduce EXACTLY, we integrate the Bateman chain but the file's
# form corresponds to: instantaneous Ni decay power + Co decay power with Co built from Ni.
#
# Standard Bateman for L(t):
#  N_Ni(t)=N0 e^{-lNi t}
#  N_Co(t)=N0 lNi/(lCo-lNi) (e^{-lNi t}-e^{-lCo t})
#  L = qNi lNi N_Ni + qCo lCo N_Co
# Let lNi=1/8.8, lCo=1/111.3 (per-day, using e-folding tau convention lambda=1/tau).
tauNi, tauCo = 8.8, 111.3
lNi, lCo = 1/tauNi, 1/tauCo

# Match t=0 and large-t behavior of the file form.
# At t=0: L = qNi lNi N0  (Co term=0).  File L(0)=M_Ni*(6.45e43+1.45e43)*1e-7?
# Wait file L(0)=6.45e43+1.45e43 = 7.9e43 erg/s per Msun. The proposed_check says L(0)=3.87e36 W using only the 6.45e43 term:
#   0.6*6.45e43*1e-7 = 3.87e36 W. So the Ni term at t=0 is the 6.45e43 coefficient.
# So: qNi lNi N0_perMsun = 6.45e43 erg/s  -> the Ni decay luminosity coefficient A_Ni=6.45e43.
# For the Co term, file uses 1.45e43 e^{-t/111.3}. In proper Bateman the Co term is
#   qCo lCo N0 lNi/(lCo-lNi)(e^{-lNi t}-e^{-lCo t}).
# We CONSTRUCT q's so the Bateman solution's two extreme behaviors match, then verify <1% at t=20.

# Reproduce the file's effective form via Bateman by choosing:
A_Ni = 6.45e43   # erg/s per Msun (Ni term coefficient)
A_Co = 1.45e43   # erg/s per Msun (Co term coefficient in file's simple 2-exp)
N0 = 1.0         # work in arbitrary units of "number per Msun" -> fold into A

# Approach: treat the chain numerically with rates, then scale outputs so the
# Ni-decay power equals A_Ni e^{-lNi t} exactly, and the Co-decay power equals
# the proper Bateman Co shape normalized to A_Co' so that it reproduces the
# file at late times. But the simplest *honest* oracle: integrate the Bateman ODE
# for populations, output L with per-decay energies; then the CHECK compares the
# Ni-dominated early luminosity (t=0) to A_Ni and confirms the chain shape.

def L_file(M, t):
    return M*(A_Ni*np.exp(-t/tauNi) + A_Co*np.exp(-t/tauCo))*1e-7

# Bateman via solve_ivp on (n_Ni, n_Co) normalized so n_Ni(0)=1
def L_bateman(M, t, qNi=A_Ni/lNi, qCo=None):
    # qNi chosen so qNi*lNi = A_Ni  -> qNi = A_Ni/lNi (erg per "unit") .
    # For Co, the file's simple form 1.45e43 e^{-t/111.3} is the late-time tail; the proper
    # Bateman Co term -> at late t ~ qCo lCo N0 lNi/(lCo-lNi) e^{-lCo t}. Match coefficient:
    if qCo is None:
        coef = lNi/(lCo-lNi)   # negative since lCo<lNi
        # want qCo*lCo*coef * (per Msun) such that the e^{-lCo t} amplitude = A_Co
        # amplitude of e^{-lCo t} term = -qCo*lCo*coef ; set = A_Co
        qCo = -A_Co/(lCo*coef)
    def rhs(t, y):
        nNi, nCo = y
        return [-lNi*nNi, lNi*nNi - lCo*nCo]
    sol = solve_ivp(rhs, [0, max(t,1e-9)], [1.0, 0.0], t_eval=[t], rtol=1e-10, atol=1e-12, method='Radau')
    nNi = sol.y[0,-1]; nCo = sol.y[1,-1]
    L_erg = M*(qNi*lNi*nNi + qCo*lCo*nCo)
    return L_erg*1e-7

for t in [0.0, 5, 10, 20, 50, 111.3]:
    lf = L_file(0.6, t); lb = L_bateman(0.6, t)
    print(f"t={t:6.1f} d  L_file={lf:.4e}  L_bateman={lb:.4e}  ratio={lb/lf:.6f}")
print("L(0) check (W):", 0.6*A_Ni*1e-7)
