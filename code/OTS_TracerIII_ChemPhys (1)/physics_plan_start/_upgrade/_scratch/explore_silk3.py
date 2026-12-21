import numpy as np
from scipy import integrate
from scipy import constants as const

c = const.c
sigma_T = const.physical_constants['Thomson cross section'][0]
m_p = const.m_p; m_e = const.m_e; k_B = const.k; h_pl = const.h
G = const.G; eV = const.e
Mpc = const.parsec*1e6
T0 = 2.7255

def x_e_saha(a, n_b):
    # Saha for hydrogen: x^2/(1-x) = (1/n_b)(2 pi m_e k T/h^2)^{3/2} exp(-B/kT), B=13.6 eV
    T = T0/a
    B = 13.6*eV
    rhs = (1.0/n_b)*(2*np.pi*m_e*k_B*T/h_pl**2)**1.5*np.exp(-B/(k_B*T))
    # solve x^2 + rhs x - rhs = 0 -> x = (-rhs + sqrt(rhs^2+4 rhs))/2
    x = (-rhs + np.sqrt(rhs**2 + 4*rhs))/2.0
    return np.clip(x, 1e-12, 1.0)

def silk(Omega_b, Omega_m, h, z_star=1090.0, use_saha=True):
    H0 = h*100.0*1e3/Mpc
    Omega_g = 2.47e-5/h**2
    Omega_r = Omega_g*(1+0.2271*3.046)
    Omega_L = 1.0 - Omega_m - Omega_r
    a_star = 1.0/(1.0+z_star)
    rho_crit0 = 3*H0**2/(8*np.pi*G)
    rho_b0 = Omega_b*rho_crit0
    X_H = 0.76
    n_H0 = X_H*rho_b0/m_p          # hydrogen nuclei today
    def H_of_a(a):
        return H0*np.sqrt(Omega_m*a**-3 + Omega_r*a**-4 + Omega_L)
    def n_e(a):
        n_H = n_H0/a**3
        if use_saha:
            return x_e_saha(a, n_H)*n_H
        return n_H
    def R_of_a(a):
        return 0.75*Omega_b/Omega_g*a
    def integrand(a):
        R = R_of_a(a); H = H_of_a(a); ne = n_e(a)
        deta_da = c/(a**2*H)
        bracket = R**2/(1+R) + 16.0/15.0
        return deta_da*(1.0/(6.0*(1+R)*ne*sigma_T*a))*bracket
    kD2_inv, _ = integrate.quad(integrand, 1e-7, a_star, limit=600)
    kD = 1.0/np.sqrt(kD2_inv)
    def invE(z):
        return 1.0/np.sqrt(Omega_m*(1+z)**3 + Omega_r*(1+z)**4 + Omega_L)
    dC,_ = integrate.quad(invE, 0, z_star, limit=400)
    d_C = c/H0*dC
    return kD*d_C, kD*Mpc, d_C/Mpc

h=0.674
Ob=0.0224/h**2; Om=0.143/h**2
for saha in [False, True]:
    lD,kD,dC = silk(Ob,Om,h,use_saha=saha)
    print(f"saha={saha}: l_D={lD:.0f} kD={kD:.4f}/Mpc dC={dC:.0f}")
print("--- trend with Saha ---")
for obh2 in [0.018,0.0224,0.028]:
    Ob=obh2/h**2; Om=0.143/h**2
    lD,kD,_=silk(Ob,Om,h,use_saha=True)
    print(f"Omega_b h^2={obh2}: l_D={lD:.0f} kD={kD:.4f}")