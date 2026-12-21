import numpy as np
from scipy import integrate
from scipy import constants as const

c = const.c
sigma_T = const.physical_constants['Thomson cross section'][0]
m_p = const.m_p
G = const.G
Mpc = const.parsec*1e6

def silk(Omega_b, Omega_m, h, z_star=1090.0):
    H0 = h*100.0*1e3/Mpc        # 1/s
    Omega_g = 2.47e-5/h**2      # photons today
    Omega_r = Omega_g*(1+0.2271*3.046)  # incl neutrinos
    a_star = 1.0/(1.0+z_star)
    # baryon number density today (electrons ~ protons, neglect He for ionization fraction ~1)
    rho_crit0 = 3*H0**2/(8*np.pi*G)
    rho_b0 = Omega_b*rho_crit0
    n_e0 = rho_b0/m_p           # 1/m^3 today (X_e=1, H only approx)
    # R(a) = 3 rho_b/(4 rho_gamma) = (3 Omega_b)/(4 Omega_g) a
    def R_of_a(a):
        return 0.75*Omega_b/Omega_g*a
    def H_of_a(a):
        return H0*np.sqrt(Omega_m*a**-3 + Omega_r*a**-4)
    def n_e(a):
        return n_e0/a**3
    # k_D^{-2} = int_0^{a*} da/(a^2 H) * 1/(6(1+R) n_e sigma_T a) [R^2/(1+R) + 16/15]
    def integrand(a):
        R = R_of_a(a)
        H = H_of_a(a)
        ne = n_e(a)
        # comoving conformal-time element deta = c*da/(a^2 H)  [metres]
        deta_da = c/(a**2*H)
        bracket = R**2/(1+R) + 16.0/15.0
        return deta_da * (1.0/(6.0*(1+R)*ne*sigma_T*a)) * bracket
    kD2_inv, _ = integrate.quad(integrand, 1e-8, a_star, limit=400)
    kD = 1.0/np.sqrt(kD2_inv)   # comoving 1/m
    # comoving distance to z_star: d_C = c/H0 int_0^z dz/E
    def invE(z):
        a = 1/(1+z)
        return 1.0/np.sqrt(Omega_m*(1+z)**3 + Omega_r*(1+z)**4)
    dC, _ = integrate.quad(invE, 0, z_star, limit=400)
    d_C = c/H0*dC               # metres (flat)
    l_D = kD*d_C
    return l_D, kD, d_C/Mpc

for (Ob, Om, h) in [(0.0224/0.674**2, 0.143/0.674**2, 0.674)]:
    lD, kD, dC = silk(Ob, Om, h)
    print(f"Ob={Ob:.4f} Om={Om:.4f} h={h}: l_D={lD:.1f}  kD={kD*Mpc:.4f}/Mpc  d_C={dC:.0f} Mpc")

# trend: increase Omega_b h^2 -> l_D should decrease ~ (Omega_b h^2)^-1/2
h=0.674
for obh2 in [0.018, 0.0224, 0.028]:
    Ob = obh2/h**2
    Om = 0.143/h**2
    lD,_,_ = silk(Ob, Om, h)
    print(f"Omega_b h^2={obh2}: l_D={lD:.1f}")