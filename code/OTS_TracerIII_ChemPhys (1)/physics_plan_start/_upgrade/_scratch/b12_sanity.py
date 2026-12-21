import numpy as np
from scipy import constants as const, integrate

hbar = const.hbar; m_e = const.m_e; k_B = const.k; e_charge = const.e; eV = const.eV

# --- Sommerfeld: verify df/dT formula & positivity, and the logistic stability ---
n_density = 5.0e28; E_F = 5.0 * eV; mu = E_F
def g_of_E(E):
    return (3.0 * n_density) / (2.0 * E_F) * np.sqrt(np.clip(E, 0.0, None) / E_F)

def C_el(T):
    E_max = mu + 30.0 * k_B * T
    def integrand(E):
        x = (E - mu) / (k_B * T)
        ex = np.exp(-np.abs(x))
        dfermi_dT = (E - mu) / (k_B * T**2) * ex / (1.0 + ex)**2
        return g_of_E(E) * (E - mu) * dfermi_dT
    val, _ = integrate.quad(integrand, 0.0, E_max, limit=200)
    return val

# cross-check the stable logistic against the direct expression at a few T
def C_el_direct(T):
    E_max = mu + 40.0 * k_B * T
    def integrand(E):
        x = (E - mu) / (k_B * T)
        # direct (overflow-prone) form: df/dT = (E-mu)/(k_B T^2) * e^x/(e^x+1)^2
        with np.errstate(over='ignore'):
            ex = np.exp(np.clip(x, -700, 700))
            dfdT = (E - mu) / (k_B * T**2) * ex / (1.0 + ex)**2
        return g_of_E(E) * (E - mu) * dfdT
    val, _ = integrate.quad(integrand, 0.0, E_max, limit=300)
    return val

for T in [10, 30, 100, 300, 1000]:
    c1 = C_el(T); c2 = C_el_direct(T)
    gT = (np.pi**2 / 2.0) * n_density * k_B**2 * T / E_F
    print(f"T={T}: C_stable={c1:.4e} C_direct={c2:.4e} gammaT={gT:.4e} ratio={c1/gT:.4f} pos={c1>0}")

# As T->0 ratio -> 1; at large T it should bend (correction). Confirm monotone positivity.

# --- nearly_free_electron: check k=0 gap >> 2|V_G| (proposed_check secondary claim) ---
def nfe_gap(k, G, VG, m=m_e, n_planewaves=2):
    ns = np.arange(n_planewaves)
    H = np.zeros((n_planewaves, n_planewaves), dtype=complex)
    for i, ni in enumerate(ns):
        H[i, i] = (hbar**2 * (k - ni * G)**2) / (2.0 * m)
    for i in range(n_planewaves):
        for j in range(n_planewaves):
            if ns[j] - ns[i] == 1:
                H[i, j] = VG
            elif ns[j] - ns[i] == -1:
                H[i, j] = np.conj(VG)
    ev = np.linalg.eigvalsh(H)
    return ev[1] - ev[0]

a = 3e-10; G = 2*np.pi/a; VG = 1.5*eV
print("gap@boundary/2VG:", nfe_gap(G/2, G, VG)/(2*VG))
print("gap@k=0 / 2VG:", nfe_gap(0.0, G, VG)/(2*VG), "(should be >>1)")
