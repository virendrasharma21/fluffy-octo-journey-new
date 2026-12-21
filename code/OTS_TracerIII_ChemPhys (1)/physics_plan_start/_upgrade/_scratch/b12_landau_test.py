# downstream caller landau_diamagnetic_susceptibility uses density_of_states_3d(E_F, m_eff)
n = 8.5e28
chi = m.landau_diamagnetic_susceptibility(n)
E_F = m.fermi_energy_free_electron(n)
g_an = (1 / (2 * np.pi**2)) * (2 * const.m_e / const.hbar**2)**1.5 * np.sqrt(E_F)
chi_an = -const.mu_0 * m.mu_B**2 * g_an / 3
assert chi < 0, chi
assert abs(chi - chi_an) / abs(chi_an) < 0.15, (chi, chi_an)
print("landau chi=", chi, "analytic=", chi_an, "rel=", abs(chi - chi_an) / abs(chi_an))
print("OK")
