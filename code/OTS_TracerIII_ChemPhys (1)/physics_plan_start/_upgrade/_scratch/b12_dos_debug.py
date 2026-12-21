import numpy as np
from scipy import constants as const

hbar = const.hbar
m_e = const.m_e
eV = const.eV

E = 1.0 * eV
m_eff = m_e
g_analytic = (1.0 / (2.0 * np.pi**2)) * (2.0 * m_eff / hbar**2)**1.5 * np.sqrt(E)
print("analytic", g_analytic)

def dos(E, m_eff, k_max_factor, n_grid, broad_factor):
    k_at_E = np.sqrt(2.0 * m_eff * abs(E)) / hbar
    k_max = k_max_factor * k_at_E
    kx = np.linspace(-k_max, k_max, n_grid)
    dk = kx[1] - kx[0]
    KX, KY, KZ = np.meshgrid(kx, kx, kx, indexing="ij")
    Ek = ((hbar**2 / (2.0 * m_eff)) * (KX**2 + KY**2 + KZ**2)).ravel()
    broadening = broad_factor * (Ek.max() - Ek.min()) / n_grid
    cell_vol = dk**3
    gauss = np.exp(-0.5 * ((Ek - E) / broadening)**2) / (broadening * np.sqrt(2.0 * np.pi))
    g = np.sum(gauss) * cell_vol / (2.0 * np.pi)**3
    return g, broadening, k_max, dk

for kmf in [1.3, 1.5, 2.0, 3.0]:
    for ng in [60, 80, 120]:
        for bf in [1.0, 2.0, 3.0, 5.0]:
            g, br, km, dk = dos(E, m_eff, kmf, ng, bf)
            print(f"kmf={kmf} ng={ng} bf={bf}: g/analytic={g/g_analytic:.3f}")
