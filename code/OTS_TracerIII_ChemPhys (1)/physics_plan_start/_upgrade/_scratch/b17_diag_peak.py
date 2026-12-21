import numpy as np
from scipy import integrate, constants as const

c = const.c; G = const.G; sigma_SB = const.sigma
Mpc_m = 3.0856775814913673e22

def omega_gamma(H0, T_cmb):
    H0s = H0 * 1e3 / Mpc_m
    rho_crit = 3 * H0s**2 / (8 * np.pi * G)
    rho_gamma = (4 * sigma_SB / c) * T_cmb**4 / c**2
    return rho_gamma / rho_crit

def first_peak(z_star=1090.0, Omega_m=0.315, Omega_b=0.0493, Omega_L=0.685, H0=67.4,
               T_cmb=2.725, N_eff=3.046):
    Og = omega_gamma(H0, T_cmb)
    Onu = Og * (7.0/8.0) * (4.0/11.0)**(4.0/3.0) * N_eff
    Or = Og + Onu
    Omega_k = 1.0 - Omega_m - Omega_L - Or
    H0s = H0 * 1e3 / Mpc_m
    def E(z):
        return np.sqrt(Omega_m*(1+z)**3 + Or*(1+z)**4 + Omega_k*(1+z)**2 + Omega_L)
    # comoving distance to z_star
    Dc_m = (c / H0s) * integrate.quad(lambda z: 1.0/E(z), 0.0, z_star, limit=400)[0]
    Dc = Dc_m / Mpc_m
    # sound horizon at z_star
    def cs_over_H(z):
        R = 3*Omega_b/(4*Og*(1+z))
        cs = c/np.sqrt(3*(1+R))
        return cs / (H0s*E(z))
    rs = integrate.quad(cs_over_H, z_star, 1e6, limit=400)[0] / Mpc_m
    l_A = np.pi * Dc / rs
    phase = 0.267 * (Omega_m)**0.1   # Hu & White driving/phase shift
    l_1 = l_A * (1.0 - phase)
    return l_1, l_A, Dc, rs

l1, lA, Dc, rs = first_peak()
print(f"l_A={lA:.1f}  Dc={Dc:.1f} Mpc  rs={rs:.2f} Mpc  l_1={l1:.1f}")
# open universe: Omega_L smaller -> Omega_k>0
l1o, lAo, Dco, rso = first_peak(Omega_L=0.6)
print(f"open-ish (OL=0.6): l_1={l1o:.1f} (Dc={Dco:.1f})")
l1c, _, _, _ = first_peak(Omega_L=0.75)  # closed-ish Omega_k<0
print(f"closed-ish (OL=0.75): l_1={l1c:.1f}")