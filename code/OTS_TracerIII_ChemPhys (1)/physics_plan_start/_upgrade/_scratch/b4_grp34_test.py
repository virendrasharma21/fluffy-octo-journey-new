import numpy as np

# ---- astro_sedov_radius ----
R = m.astro_sedov_radius(1e44, 1e6, 1e10, gamma=5.0/3.0)
# recover xi0 from R: xi0 = R / (E t^2/rho)^(1/5)
rho = 1e6 * m.m_p
xi0 = R / (1e44 * (1e10)**2 / rho)**0.2
print("Sedov xi0 =", xi0, " R(m)=", R, " R(pc)=", R/3.086e16)
assert 1.0 <= xi0 <= 1.2, xi0           # proposed_check: xi0 in [1.0,1.2]
assert 5e16 < R < 2e17, R               # ~3 pc, order 1e17 m
# consistency with the legacy 1.15 closed form (xi0 ~ 1.15)
R_old = 1.15 * (1e44 * (1e10)**2 / rho)**0.2
assert abs(R - R_old)/R_old < 0.02, (R, R_old)
# gamma dependence: monatomic vs diatomic differ
R14 = m.astro_sedov_radius(1e44, 1e6, 1e10, gamma=1.4)
assert R14 != R and np.isfinite(R14), R14

# ---- astro_mass_luminosity_exponent ----
# electron scattering -> exactly 3.0 for any nu (classic high-mass homology)
a_es = m.astro_mass_luminosity_exponent(10.0, kappa_law='electron_scattering', nu_eps=4)
assert abs(a_es - 3.0) < 1e-9, a_es
a_es2 = m.astro_mass_luminosity_exponent(10.0, kappa_law='electron_scattering', nu_eps=18)
assert abs(a_es2 - 3.0) < 1e-9, a_es2
# Kramers nu=4 -> ~5.46 (textbook Kramers homology)
a_kr = m.astro_mass_luminosity_exponent(0.8, kappa_law='kramers', nu_eps=4)
assert abs(a_kr - 5.4615384615) < 1e-6, a_kr
# auto: high mass picks electron scattering (=3), low mass picks Kramers (>3)
a_hi = m.astro_mass_luminosity_exponent(20.0, kappa_law='auto')
a_lo = m.astro_mass_luminosity_exponent(0.5, kappa_law='auto')
assert abs(a_hi - 3.0) < 1e-9, a_hi
assert a_lo > 3.0, a_lo
print("ML exps: es=", a_es, "kramers=", a_kr, "auto_hi=", a_hi, "auto_lo=", a_lo)

# ---- gzk_cutoff_energy ----
E = m.gzk_cutoff_energy()
E_eV = E / m.eV
print("GZK E_p eV =", E_eV)
# within factor ~2 of 5e19 eV (proposed_check); actually ~5.5e19
assert 2.5e19 < E_eV < 1.0e20, E_eV
assert abs(E_eV - 5.5e19)/5.5e19 < 0.1, E_eV
# hotter CMB lowers threshold proportionally (E_p ~ 1/T)
E_hot = m.gzk_cutoff_energy(T_cmb=5.45) / m.eV   # double T -> half E
assert abs(E_hot - E_eV/2.0)/(E_eV/2.0) < 1e-6, (E_hot, E_eV)
print("ALL grp34 PASS")
