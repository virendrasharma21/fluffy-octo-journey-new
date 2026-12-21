import numpy as np

# --- emission_measure ---
# constant density: EM = n^2 L
em_const = m.emission_measure(2.0, 2.0, 0.0, 3.0)
assert abs(em_const - 12.0) < 1e-6, em_const
# callable constant agrees with legacy n_e*n_H*dV
assert abs(m.emission_measure(lambda l: 2.0, lambda l: 2.0, 0.0, 3.0) - 12.0) < 1e-6
# exponential disk: integral n0^2 exp(-2 l/h) dl over [0, inf) = n0^2 h /2
n0, hgt = 1.0, 2.0
em_exp = m.emission_measure(lambda l: n0*np.exp(-l/hgt), lambda l: n0*np.exp(-l/hgt), 0.0, 200.0)
assert abs(em_exp - n0**2*hgt/2.0) < 1e-4, em_exp

# --- bremsstrahlung_emissivity ---
# flat Gaunt recovers legacy closed form
ne, ni, T = 1.0, 1.0, 1e7
expected = 1.4e-27 * 1**2 * ne * ni * np.sqrt(T) * 1.2
got = m.bremsstrahlung_emissivity(ne, ni, T)
assert abs(got - expected) / expected < 1e-3, (got, expected)
# a flat custom gaunt g=2.4 (== 2*1.2) doubles emissivity (integral of 2*e^-x = 2)
got2 = m.bremsstrahlung_emissivity(ne, ni, T, gaunt_func=lambda nu, TT: 2.4)
assert abs(got2 - 2.0*expected) / (2.0*expected) < 1e-3, (got2, expected)

# --- astro_free_fall_time ---
rho = 1e-19
tff = m.astro_free_fall_time(rho)
closed = np.sqrt(3*np.pi/(32*m.G*rho))
assert abs(tff - closed)/closed < 1e-3, (tff, closed)
# magnitude sanity: rho=1e-19 -> closed form ~6.7e6 yr (proposal's 2.1e5 yr hint
# actually corresponds to a denser ~1e10 m^-3 cloud); confirm order of magnitude.
yr = 3.156e7
assert 1e6 < tff/yr < 1e7, tff/yr
# R-independence
assert abs(m.astro_free_fall_time(rho, R=1e16) - closed)/closed < 1e-3
print("grp1 numbers:", em_const, em_exp, got, tff, closed, tff/yr)
import numpy as np

# --- kramers_opacity ---
# calibration point reproduces the textbook closed form exactly
rho, T, Z = 1.0, 1e6, 0.02
ref_cgs = 4.34e21 * (Z + 0.001) * (rho*1e-3) * T**(-3.5)
ref_si = ref_cgs * 0.1
got = m.kramers_opacity(rho, T, Z)
assert abs(got - ref_si)/ref_si < 1e-6, (got, ref_si)

# T-scaling slope ~ -3.5 at fixed rho (the integral, not a hardcoded power)
Ts = np.array([1e5, 3e5, 1e6, 3e6, 1e7])
ks = np.array([m.kramers_opacity(1.0, t, Z) for t in Ts])
slopeT = np.polyfit(np.log(Ts), np.log(ks), 1)[0]
assert abs(slopeT - (-3.5)) < 0.05, slopeT

# rho-scaling slope ~ +1 at fixed T
rhos = np.array([0.1, 0.3, 1.0, 3.0, 10.0])
kr = np.array([m.kramers_opacity(r, 1e6, Z) for r in rhos])
slopeR = np.polyfit(np.log(rhos), np.log(kr), 1)[0]
assert abs(slopeR - 1.0) < 1e-6, slopeR

# --- astro_free_free_rosseland_opacity ---
ne = ni = 1e28
kff = m.astro_free_free_rosseland_opacity(ne, ni, 1e6)
assert np.isfinite(kff) and kff > 0, kff
# explicit-constant magnitude: order 1-1e3 m^2/kg for these dense hot conditions
assert 1e-2 < kff < 1e4, kff
# T^-7/2 mass-opacity scaling at fixed densities
Ts2 = np.array([1e5, 3e5, 1e6, 3e6, 1e7])
kffs = np.array([m.astro_free_free_rosseland_opacity(ne, ni, t) for t in Ts2])
slope_ff = np.polyfit(np.log(Ts2), np.log(kffs), 1)[0]
assert abs(slope_ff - (-3.5)) < 0.05, slope_ff
print("grp2 numbers:", got, ref_si, slopeT, slopeR, kff, slope_ff)
import numpy as np
Msun = 1.989e30

# M=0.6 Msun -> R ~ 8500 km (allow generous tolerance for integrated structure)
R06 = m.white_dwarf_radius(0.6*Msun, mu_e=2.0)
print("R(0.6 Msun) km =", R06/1e3)
assert 6.5e6 < R06 < 1.1e7, R06/1e3  # ~6500-11000 km bracket around 8500 km

# non-relativistic mass-radius slope: R ~ M^-1/3 at low mass
R03 = m.white_dwarf_radius(0.3*Msun, mu_e=2.0)
R045 = m.white_dwarf_radius(0.45*Msun, mu_e=2.0)
print("R(0.3),R(0.45) km =", R03/1e3, R045/1e3)
# ratio R03/R06 should be near 2^(1/3) ~ 1.26 in the NR regime (allow 1.15-1.45)
ratio = R03/R06
assert 1.15 < ratio < 1.5, ratio
assert R03 > R045 > R06, (R03, R045, R06)  # radius decreases with mass

# approaching M_Ch the radius collapses
R13 = m.white_dwarf_radius(1.3*Msun, mu_e=2.0)
print("R(1.3 Msun) km =", R13/1e3)
assert R13 < R06, (R13, R06)
assert R13 < 4e6, R13  # well below low-mass radii
print("WD numbers:", R06/1e3, R03/1e3, R13/1e3, ratio)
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
