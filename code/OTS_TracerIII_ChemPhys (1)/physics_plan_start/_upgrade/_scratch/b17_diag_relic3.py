import numpy as np
from scipy import integrate, optimize

M_Pl = 1.220910e19
GEV2_TO_CM3_S = 1.16733e-17
s0 = 2891.2
rho_c_over_h2 = 1.0537e-5

def lnYeq(x, g, g_star_s):
    pref = (45.0/(2*np.pi**4)) * np.sqrt(np.pi/8.0) * (g/g_star_s)
    return np.log(pref) + 1.5*np.log(x) - x

def relic_omega_h2(sigma_v_cm3_s, m_GeV=100.0, g_star=90.0, g_dof=2.0, x_i=1.0, x_f=500.0):
    sv_nat = sigma_v_cm3_s / GEV2_TO_CM3_S
    g_star_s = g_star
    lam = sv_nat * (2*np.pi**2/45.0) * g_star_s * m_GeV * M_Pl / (1.66*np.sqrt(g_star))
    def rhs(x, W):
        w = W[0]; lye = lnYeq(x, g_dof, g_star_s)
        return [-(lam/x**2) * (np.exp(w) - np.exp(2*lye - w))]
    W0 = lnYeq(x_i, g_dof, g_star_s)
    sol = integrate.solve_ivp(rhs, (x_i, x_f), [W0], rtol=1e-9, atol=1e-12, method='BDF')
    Y_inf = np.exp(sol.y[0, -1])
    return m_GeV * Y_inf * s0 / rho_c_over_h2

target = 0.12
# root-find in log10(sigma_v) space
g = lambda u: relic_omega_h2(10**u) - target
print("g(-26)=", g(-26), " g(-25)=", g(-25))
u_sol = optimize.brentq(g, -26.0, -25.0, xtol=1e-8)
sv_sol = 10**u_sol
print(f"<sv> = {sv_sol:.3e} cm^3/s -> Omega h^2 = {relic_omega_h2(sv_sol):.5f}")

# also test m=10 and m=1000 GeV to confirm generality (sv changes mildly with m via log)
for mchi in [10, 100, 1000]:
    gm = lambda u: relic_omega_h2(10**u, m_GeV=mchi) - target
    us = optimize.brentq(gm, -27.0, -24.0, xtol=1e-8)
    print(f"m={mchi} GeV -> <sv>={10**us:.3e} cm^3/s")