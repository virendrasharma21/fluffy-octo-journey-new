import numpy as np
from scipy import integrate, optimize

M_Pl = 1.220910e19  # GeV
GEV2_TO_CM3_S = 1.16733e-17
s0 = 2891.2          # cm^-3 present entropy density
rho_c_over_h2 = 1.0537e-5  # GeV/cm^3

def lnYeq(x, g=2.0, g_star_s=90.0):
    # ln of nonrel equilibrium Y_eq = (45/(2pi^4)) sqrt(pi/8)(g/g_*s) x^{3/2} e^{-x}
    pref = (45.0/(2*np.pi**4)) * np.sqrt(np.pi/8.0) * (g/g_star_s)
    return np.log(pref) + 1.5*np.log(x) - x

def relic_omega_h2(sigma_v_cm3_s, m_GeV=100.0, g_star=90.0, g_dof=2.0,
                   x_i=1.0, x_f=500.0):
    sv_nat = sigma_v_cm3_s / GEV2_TO_CM3_S
    g_star_s = g_star
    lam = sv_nat * (2*np.pi**2/45.0) * g_star_s * m_GeV * M_Pl / (1.66*np.sqrt(g_star))
    # integrate W = ln Y.  dW/dx = -(lam/x^2)(e^W - e^{2 lnYeq - W})
    def rhs(x, W):
        w = W[0]
        lye = lnYeq(x, g_dof, g_star_s)
        return [-(lam/x**2) * (np.exp(w) - np.exp(2*lye - w))]
    W0 = lnYeq(x_i, g_dof, g_star_s)
    sol = integrate.solve_ivp(rhs, (x_i, x_f), [W0], rtol=1e-9, atol=1e-12,
                              method='BDF', dense_output=True)
    Y_inf = np.exp(sol.y[0, -1])
    Omega_h2 = m_GeV * Y_inf * s0 / rho_c_over_h2
    return Omega_h2, Y_inf, sol

def find_xf(sol, g_dof=2.0, g_star_s=90.0):
    xs = np.linspace(3, 100, 1000)
    W = sol.sol(xs)[0]
    Y = np.exp(W); Yq = np.exp(lnYeq(xs, g_dof, g_star_s))
    dev = (Y - Yq)/Yq
    idx = np.argmax(dev > 1.0)
    return xs[idx] if idx > 0 else float('nan')

for sv in [1e-26, 2e-26, 2.2e-26, 3e-26, 5e-26]:
    oh2, Yinf, sol = relic_omega_h2(sv)
    print(f"<sv>={sv:.2e} cm^3/s -> Omega h^2 = {oh2:.4f}  (Y_inf={Yinf:.3e}, x_f~{find_xf(sol):.1f})")

target = 0.12
f = lambda sv: relic_omega_h2(sv)[0] - target
sv_sol = optimize.brentq(f, 1e-27, 1e-24, rtol=1e-6)
oh2c, Yc, solc = relic_omega_h2(sv_sol)
print(f"\nbrentq: <sv> = {sv_sol:.3e} cm^3/s -> Omega h^2={oh2c:.4f}, x_f~{find_xf(solc):.1f}")
print("analytic wimp_relic_abundance 3e-27/<sv>:", 3e-27/sv_sol)