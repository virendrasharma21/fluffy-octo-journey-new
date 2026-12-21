import numpy as np
from scipy import integrate, optimize, constants as const

c = const.c
G = const.G
sigma_SB = const.sigma
Mpc_m = 3.0856775814913673e22  # metres per Mpc

def omega_gamma(H0_kmsMpc, T_cmb):
    H0 = H0_kmsMpc * 1e3 / Mpc_m  # s^-1
    rho_crit = 3 * H0**2 / (8 * np.pi * G)        # kg/m^3
    a_rad = 4 * sigma_SB / c                        # J m^-3 K^-4
    rho_gamma = a_rad * T_cmb**4 / c**2             # kg/m^3
    return rho_gamma / rho_crit

def sound_horizon(z_drag=1060.0, Omega_m=0.315, Omega_b=0.0493, H0=67.4, T_cmb=2.725, N_eff=3.046):
    Og = omega_gamma(H0, T_cmb)
    Onu = Og * (7.0/8.0) * (4.0/11.0)**(4.0/3.0) * N_eff
    Or = Og + Onu
    H0_si = H0 * 1e3 / Mpc_m
    def integrand(z):
        # R = 3 rho_b / (4 rho_gamma) = (3 Omega_b)/(4 Omega_gamma (1+z))
        R = 3 * Omega_b / (4 * Og * (1 + z))
        cs = c / np.sqrt(3 * (1 + R))               # m/s
        Hz = H0_si * np.sqrt(Omega_m*(1+z)**3 + Or*(1+z)**4)
        return cs / Hz                               # metres (comoving per dz? actually cs/H is physical)
    val, _ = integrate.quad(integrand, z_drag, 1e6, limit=400)
    # cs/H dz integrates to comoving sound horizon in metres
    return val / Mpc_m

for zd in [1060, 1059.94]:
    print(f"z_drag={zd}: r_s = {sound_horizon(z_drag=zd):.3f} Mpc")
print("Higher Omega_b:", sound_horizon(Omega_b=0.06), "Mpc (should be smaller)")
print("Lower Omega_b:", sound_horizon(Omega_b=0.04), "Mpc (should be larger)")
print("Omega_gamma h^2:", omega_gamma(67.4, 2.725)*0.674**2, "(expect ~2.47e-5)")
