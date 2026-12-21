Gc = const.G
cc = const.c
m1 = 1.4 * 1.989e30
m2 = 1.4 * 1.989e30
a = 1.0e9

# Circular: numeric vs Peters closed form
P_num = m.gw_energy_loss_quadrupole(m1, m2, a, e_orb=0.0, n_t=4000)
P_peters = (32.0 / 5) * Gc**4 * m1**2 * m2**2 * (m1 + m2) / (cc**5 * a**5)
assert abs(P_num - P_peters) < 1e-2 * P_peters, (P_num, P_peters)
# sanity magnitude ~7e24 W
assert 1e24 < P_num < 1e26, P_num

# Eccentric e=0.5: enhancement factor f(e)
e = 0.5
P_ecc = m.gw_energy_loss_quadrupole(m1, m2, a, e_orb=e, n_t=8000)
f_e = (1 + 73.0/24 * e**2 + 37.0/96 * e**4) / (1 - e**2)**3.5
expected_ecc = P_peters * f_e
assert abs(P_ecc - expected_ecc) < 3e-2 * expected_ecc, (P_ecc, expected_ecc, f_e)

# Another eccentricity e=0.3
e2 = 0.3
P_ecc2 = m.gw_energy_loss_quadrupole(m1, m2, a, e_orb=e2, n_t=8000)
f_e2 = (1 + 73.0/24 * e2**2 + 37.0/96 * e2**4) / (1 - e2**2)**3.5
expected_ecc2 = P_peters * f_e2
assert abs(P_ecc2 - expected_ecc2) < 3e-2 * expected_ecc2, (P_ecc2, expected_ecc2)
print("peters ok", P_num, P_peters, f_e)