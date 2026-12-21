import numpy as np
from scipy import integrate
from scipy import constants as const

c = const.c
sigma_T = const.physical_constants['Thomson cross section'][0]
m_p = const.m_p
G = const.G
Mpc = const.parsec*1e6

def silk(Omega_b, Omega_m, h, z_star=1090.0):
    H0 = h*100.0*1e3/Mpc
    Omega_g = 2.47e-5/h**2
    Neff = 3.046
    Omega_r = Omega_g*(1+0.2271*Neff)
    Omega_L = 1.0 - Omega_m - Omega_r
    a_star = 1.0/(1.0+z_star)
    rho_crit0 = 3*H0**2/(8*np.pi*G)
    rho_b0 = Omega_b*rho_crit0
    # electron number density today: hydrogen mass fraction X_H=0.76, fully ionized H -> n_e = X_H rho_b/m_p
    X_H = 0.76
    n_e0 = X_H*rho_b0/m_p
    def R_of_a(a):
        return 0.75*Omega_b/Omega_g*a
    def H_of_a(a):
        return H0*np.sqrt(Omega_m*a**-3 + Omega_r*a**-4 + Omega_L)
    def n_e(a):
        return n_e0/a**3
    def integrand(a):
        R = R_of_a(a); H = H_of_a(a); ne = n_e(a)
        deta_da = c/(a**2*H)
        bracket = R**2/(1+R) + 16.0/15.0
        return deta_da * (1.0/(6.0*(1+R)*ne*sigma_T*a)) * bracket
    kD2_inv, _ = integrate.quad(integrand, 1e-8, a_star, limit=400)
    kD = 1.0/np.sqrt(kD2_inv)
    def invE(z):
        return 1.0/np.sqrt(Omega_m*(1+z)**3 + Omega_r*(1+z)**4 + Omega_L)
    dC, _ = integrate.quad(invE, 0, z_star, limit=400)
    d_C = c/H0*dC
    l_D = kD*d_C
    return l_D, kD*Mpc, d_C/Mpc

h=0.674
Ob = 0.0224/h**2; Om = 0.143/h**2
lD, kD, dC = silk(Ob, Om, h)
print(f"Planck: l_D={lD:.1f}  kD={kD:.4f}/Mpc  d_C={dC:.0f} Mpc")
print("ref: kD~0.14/Mpc, d_C~13.9 Gpc, l_D=kD*d_C")
for obh2 in [0.018, 0.0224, 0.028]:
    Ob = obh2/h**2; Om = 0.143/h**2
    lD,kD,_ = silk(Ob, Om, h)
    print(f"Omega_b h^2={obh2}: l_D={lD:.1f}  kD={kD:.4f}/Mpc")
