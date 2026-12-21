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
               T_cmb=2.725, N_eff=3.046, phase_coeff=0.267):
    Og = omega_gamma(H0, T_cmb)
    Onu = Og * (7.0/8.0) * (4.0/11.0)**(4.0/3.0) * N_eff
    Or = Og + Onu
    Omega_k = 1.0 - Omega_m - Omega_L - Or
    H0s = H0 * 1e3 / Mpc_m
    D_H = c / H0s  # Hubble distance, metres
    def E(z):
        return np.sqrt(Omega_m*(1+z)**3 + Or*(1+z)**4 + Omega_k*(1+z)**2 + Omega_L)
    # line-of-sight comoving distance
    Dc = D_H * integrate.quad(lambda z: 1.0/E(z), 0.0, z_star, limit=400)[0]
    # transverse comoving (curvature-corrected) distance D_M
    if abs(Omega_k) < 1e-8:
        D_M = Dc
    elif Omega_k > 0:  # open
        sk = np.sqrt(Omega_k)
        D_M = D_H / sk * np.sinh(sk * Dc / D_H)
    else:  # closed
        sk = np.sqrt(-Omega_k)
        D_M = D_H / sk * np.sin(sk * Dc / D_H)
    def cs_over_H(z):
        R = 3*Omega_b/(4*Og*(1+z))
        cs = c/np.sqrt(3*(1+R))
        return cs / (H0s*E(z))
    rs = integrate.quad(cs_over_H, z_star, 1e6, limit=400)[0]
    l_A = np.pi * D_M / rs
    phase = phase_coeff * (Omega_m)**0.1
    l_1 = l_A * (1.0 - phase)
    return l_1, l_A, D_M/Mpc_m, rs/Mpc_m, Omega_k

for pc in [0.267, 0.29, 0.30]:
    l1, lA, DM, rs, Ok = first_peak(phase_coeff=pc)
    print(f"phase_coeff={pc}: l_A={lA:.1f} l_1={l1:.1f} (DM={DM:.0f} rs={rs:.2f} Ok={Ok:.2e})")
print("---- curvature sensitivity (phase_coeff=0.29) ----")
l1f,_,DMf,_,_ = first_peak(phase_coeff=0.29)
l1o,_,DMo,_,Oko = first_peak(Omega_L=0.6, phase_coeff=0.29)   # open Ok>0
l1c,_,DMc,_,Okc = first_peak(Omega_L=0.75, phase_coeff=0.29)  # closed Ok<0
print(f"flat:   l_1={l1f:.1f} DM={DMf:.0f}")
print(f"open(OL=0.6, Ok={Oko:.3f}):  l_1={l1o:.1f} DM={DMo:.0f}  (expect l_1 HIGHER)")
print(f"closed(OL=0.75,Ok={Okc:.3f}): l_1={l1c:.1f} DM={DMc:.0f}  (expect l_1 LOWER)")
