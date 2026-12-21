# Neutron/fermion degeneracy pressure via the momentum-space Fermi-sea integral.
f = m.stat_mech_neutron_degeneracy_P

# --- Primary check: nonrelativistic quadrature == n^{5/3} closed form. ---
n = 1e44
closed = (hbar**2 / (5.0 * m_n)) * (3.0 * np.pi**2)**(2.0 / 3.0) * n**(5.0 / 3.0)
got_nr = f(n, m=m_n, relativistic=False)
assert abs(got_nr - closed) / closed < 1e-6, (got_nr, closed)
# numeric anchor for the inline check value (~2.74e32 Pa)
assert abs(got_nr - 2.738e32) / 2.738e32 < 0.05, got_nr

# Backward-compat: default call f(n) (relativistic=True) ~ nonrel here since
# p_F c << m_n c^2 at n=1e44 (mildly relativistic), so within a few percent.
got_default = f(n)
assert abs(got_default - closed) / closed < 0.05, (got_default, closed)

# --- Cross-check: ultrarelativistic limit -> (hbar c/4)(3 pi^2)^{1/3} n^{4/3}. ---
# Use a very high density so p_F c >> m c^2. Relativistic quadrature must match
# the UR closed form to good accuracy.
n_ur = 1e50
P_ur = f(n_ur, m=m_n, relativistic=True)
ur_closed = (hbar * c / 4.0) * (3.0 * np.pi**2)**(1.0 / 3.0) * n_ur**(4.0 / 3.0)
assert abs(P_ur - ur_closed) / ur_closed < 0.05, (P_ur, ur_closed)

# Sanity: relativistic pressure is below nonrelativistic at the same density
# (relativistic softening: v <= p/m).
P_rel = f(n_ur, m=m_n, relativistic=True)
P_nr_high = f(n_ur, m=m_n, relativistic=False)
assert P_rel < P_nr_high, (P_rel, P_nr_high)

print("stat_mech_neutron_degeneracy_P OK", got_nr, P_ur)
