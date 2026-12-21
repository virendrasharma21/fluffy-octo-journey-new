import numpy as np
from scipy import integrate, optimize

M_Pl = 1.220910e19  # GeV, Planck mass
# conversion: <sigma v> in GeV^-2 -> cm^3/s
GEV2_TO_CM3_S = 1.16733e-17

def Yeq(x, g=2.0, g_star_s=90.0):
    # nonrel equilibrium abundance Y_eq = n_eq/s
    # n_eq = g (m T/2pi)^{3/2} e^{-m/T}; s = (2pi^2/45) g_*s T^3 ; with x=m/T
    # Y_eq = (45/(2 pi^4)) sqrt(pi/8) (g/g_*s) x^{3/2} e^{-x}
    return (45.0/(2*np.pi**4)) * np.sqrt(np.pi/8.0) * (g/g_star_s) * x**1.5 * np.exp(-x)

def relic_omega_h2(sigma_v_cm3_s, m_GeV=100.0, g_star=90.0, g_dof=2.0,
                   x_i=2.0, x_f=1000.0):
    sv_nat = sigma_v_cm3_s / GEV2_TO_CM3_S  # GeV^-2
    g_star_s = g_star
    # lambda coefficient: dY/dx = -(lambda/x^2)(Y^2 - Yeq^2)
    # lambda = <sv> * (2 pi^2/45) g_*s m M_Pl / (1.66 sqrt(g_*))
    lam = sv_nat * (2*np.pi**2/45.0) * g_star_s * m_GeV * M_Pl / (1.66*np.sqrt(g_star))
    def rhs(x, Y):
        return [-(lam/x**2) * (Y[0]**2 - Yeq(x, g_dof, g_star_s)**2)]
    Y0 = Yeq(x_i, g_dof, g_star_s)
    sol = integrate.solve_ivp(rhs, (x_i, x_f), [Y0], rtol=1e-8, atol=1e-30,
                              method='LSODA', dense_output=True)
    Y_inf = sol.y[0, -1]
    # Omega h^2 = 2.744e8 * (m/GeV) * Y_inf   (s_0=2891.2 cm^-3, rho_c/h^2=1.0537e-5 GeV/cm^3)
    s0 = 2891.2
    rho_c_over_h2 = 1.0537e-5  # GeV/cm^3
    Omega_h2 = m_GeV * Y_inf * s0 / rho_c_over_h2
    return Omega_h2, Y_inf

# estimate freeze-out x_f: where Y deviates significantly from Yeq
def find_xf(sigma_v_cm3_s, m_GeV=100.0, g_star=90.0):
    sv_nat = sigma_v_cm3_s / GEV2_TO_CM3_S
    lam = sv_nat * (2*np.pi**2/45.0) * g_star * m_GeV * M_Pl / (1.66*np.sqrt(g_star))
    def rhs(x, Y):
        return [-(lam/x**2)*(Y[0]**2 - Yeq(x)**2)]
    xs = np.linspace(2, 100, 500)
    sol = integrate.solve_ivp(rhs, (2, 100), [Yeq(2.0)], t_eval=xs, rtol=1e-8, atol=1e-30, method='LSODA')
    Y = sol.y[0]; Yq = Yeq(xs)
    dev = (Y - Yq)/Yq
    idx = np.argmax(dev > 1.0)  # where Y exceeds Yeq by 100%
    return xs[idx]

for sv in [1e-26, 2e-26, 3e-26, 5e-26]:
    oh2, Yinf = relic_omega_h2(sv)
    print(f"<sv>={sv:.1e} cm^3/s -> Omega h^2 = {oh2:.4f}  (Y_inf={Yinf:.3e})")

# root-find <sv> for Omega h^2 = 0.12
target = 0.12
f = lambda sv: relic_omega_h2(sv)[0] - target
sv_sol = optimize.brentq(f, 1e-27, 1e-24, xtol=1e-30, rtol=1e-6)
print(f"\nbrentq: <sv> = {sv_sol:.3e} cm^3/s for Omega h^2 = 0.12")
print(f"x_f ~ {find_xf(sv_sol):.1f}")
