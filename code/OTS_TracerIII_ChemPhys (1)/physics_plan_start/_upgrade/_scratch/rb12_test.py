# ---- fission_fragment_kinetic_energy ----
Et, E1, E2 = fission_fragment_kinetic_energy(38, 95, 54, 139, r0=1.8e-15)
# Sr-95 / Xe-139 Coulomb scission energy ~168.5 MeV, in the measured 165-185 MeV band
assert 165.0 < Et < 185.0, Et
assert abs(Et - 168.49) < 1.0, Et
# momentum-conservation split: E1/E2 = A2/A1, and E1+E2 = E_total
assert abs((E1 / E2) - (139.0 / 95.0)) < 1e-9, (E1, E2)
assert abs((E1 + E2) - Et) < 1e-9, (E1, E2, Et)
# closed-form cross-check: 1.43996 MeV.fm * Z1 Z2 / (r0_fm (A1^1/3 + A2^1/3))
d_fm = 1.8 * (95.0 ** (1.0 / 3.0) + 139.0 ** (1.0 / 3.0))
Et_cf = 1.43996 * 38 * 54 / d_fm
assert abs(Et - Et_cf) < 0.5, (Et, Et_cf)
# limiting case: equal-mass symmetric split -> E1 == E2
Es, Es1, Es2 = fission_fragment_kinetic_energy(46, 117, 46, 117, r0=1.8e-15)
assert abs(Es1 - Es2) < 1e-9, (Es1, Es2)

# ---- neutrino_oscillation_three_flavor ----
import numpy as np
t12 = np.arcsin(np.sqrt(0.307)); t13 = np.arcsin(np.sqrt(0.022)); t23 = np.arcsin(np.sqrt(0.55))
dcp = -np.pi / 2; dm21 = 7.4e-5; dm31 = 2.5e-3; L = 1300.0; E = 2.0
# default call = electron survival P_ee ~ 0.929
Pee = neutrino_oscillation_three_flavor(t12, t23, t13, dcp, dm21, dm31, L, E)
assert abs(Pee - 0.9289) < 5e-3, Pee
# unitarity: rows of the probability matrix sum to 1
for a in range(3):
    s = sum(neutrino_oscillation_three_flavor(t12, t23, t13, dcp, dm21, dm31, L, E, a, b) for b in range(3))
    assert abs(s - 1.0) < 1e-9, (a, s)
# CP violation: appearance probability flips with delta_cp -> -delta_cp
Pp = neutrino_oscillation_three_flavor(t12, t23, t13, dcp, dm21, dm31, L, E, 0, 1)
Pm = neutrino_oscillation_three_flavor(t12, t23, t13, -dcp, dm21, dm31, L, E, 0, 1)
assert abs(Pp - Pm) > 1e-3, (Pp, Pm)
# two-flavor limit: theta13=0, dm21=0 -> P(mu->mu)=1-sin^2(2 t23) sin^2(1.27 dm31 L/E)
Pmm = neutrino_oscillation_three_flavor(t12, t23, 0.0, dcp, 0.0, dm31, L, E, 1, 1)
D31 = 1.27 * dm31 * L / E
assert abs(Pmm - (1 - np.sin(2 * t23) ** 2 * np.sin(D31) ** 2)) < 1e-9, Pmm

# ---- touschek_lifetime ----
rate = touschek_lifetime(6000.0, 1e10, 200e-6, 20e-6, 5e-3, 30e-6, 0.01)
# realistic storage-ring rate ~3.46e-4 s^-1 (tau ~ 2890 s)
assert abs(rate - 3.463e-4) < 0.2e-4, rate
assert 1.0 / rate > 1000.0, 1.0 / rate  # lifetime well above a kilosecond
# limiting case: larger momentum acceptance -> longer lifetime (smaller rate)
rate_big = touschek_lifetime(6000.0, 1e10, 200e-6, 20e-6, 5e-3, 30e-6, 0.02)
assert rate_big < rate, (rate_big, rate)
# C(xi) -> 0 as xi -> inf: drive sigma_xp tiny so xi is huge -> rate collapses
rate_inf = touschek_lifetime(6000.0, 1e10, 200e-6, 20e-6, 5e-3, 1e-9, 0.01)
assert rate_inf < 1e-12, rate_inf

print("ALL_ASSERTS_OK")
