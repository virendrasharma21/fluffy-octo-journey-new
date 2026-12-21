import numpy as np
from scipy.integrate import solve_ivp

tauNi, tauCo = 8.8, 111.3
lNi, lCo = 1/tauNi, 1/tauCo
A_Ni = 6.45e43   # erg/s per Msun, Ni term coefficient (file)
A_Co = 1.45e43   # erg/s per Msun, late Co tail coefficient (file)

# per-"unit" decay energies chosen so:
#  Ni decay power qNi*lNi*nNi  with nNi(0)=1  ->  qNi*lNi = A_Ni
qNi = A_Ni/lNi
#  Co Bateman amplitude of e^{-lCo t} term equals A_Co:
coef = lNi/(lCo-lNi)            # <0
qCo = -A_Co/(lCo*coef)

def L_bateman_ivp(M, t):
    def rhs(t, y):
        nNi, nCo = y
        return [-lNi*nNi, lNi*nNi - lCo*nCo]
    sol = solve_ivp(rhs, [0, max(t,1e-12)], [1.0, 0.0], t_eval=[t], rtol=1e-10, atol=1e-13, method='Radau')
    nNi, nCo = sol.y[0,-1], sol.y[1,-1]
    return M*(qNi*lNi*nNi + qCo*lCo*nCo)*1e-7

def L_bateman_analytic(M, t):
    nNi = np.exp(-lNi*t)
    nCo = coef*(np.exp(-lNi*t)-np.exp(-lCo*t))
    return M*(qNi*lNi*nNi + qCo*lCo*nCo)*1e-7

def L_file(M,t):
    return M*(A_Ni*np.exp(-t/tauNi)+A_Co*np.exp(-t/tauCo))*1e-7

print("=== solve_ivp vs analytic Bateman (should match to ~1e-6) ===")
for t in [0.0, 1, 20, 60, 150]:
    a = L_bateman_ivp(0.6,t); b=L_bateman_analytic(0.6,t)
    print(f"t={t:6.1f}  ivp={a:.6e}  analytic={b:.6e}  reldiff={abs(a-b)/b if b else 0:.2e}")

print("\n=== t=0 check ===")
print("L(0) =", L_bateman_ivp(0.6,0.0), " expected 3.87e36")

print("\n=== late-time convergence to file two-exponential ===")
for t in [100, 150, 200, 300]:
    print(f"t={t}: ivp={L_bateman_ivp(0.6,t):.4e}  file={L_file(0.6,t):.4e}  ratio={L_bateman_ivp(0.6,t)/L_file(0.6,t):.4f}")

# total energy released: integral_0^inf L dt should be finite and ~ qNi + (qCo path)
from scipy.integrate import quad
E_tot,_ = quad(lambda t: L_bateman_ivp(0.6,t), 0, 2000, limit=200)
print("\nTotal radiated (J) over 2000 d:", E_tot*86400)
