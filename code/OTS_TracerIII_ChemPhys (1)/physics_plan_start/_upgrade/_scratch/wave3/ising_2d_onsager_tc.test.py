# Test: 2D square-lattice Ising critical temperature from the Onsager self-duality
# condition sinh(2Kx)sinh(2Ky)=1, solved by root finding (not the hard-coded constant).
# Isotropic check: J=k_B  ->  2J/k_B = 2  ->  T_c = 2/ln(1+sqrt(2)) ~= 2.2692.
J = k_B
T_c = m.ising_2d_onsager_tc(J)
T_c_closed = 2.0 * J / (k_B * np.log(1.0 + np.sqrt(2.0)))

assert isinstance(T_c, float)
assert T_c > 0.0
assert abs(T_c - 2.0 / np.log(1.0 + np.sqrt(2.0))) < 1e-9, T_c          # numeric value ~2.2692
assert abs(T_c - T_c_closed) / T_c_closed < 1e-10, (T_c, T_c_closed)   # # check cross-validation

# The returned root must actually satisfy the self-duality equation sinh(2K)^2 = 1.
K = J / (k_B * T_c)
assert abs(np.sinh(2.0 * K)**2 - 1.0) < 1e-9, np.sinh(2.0 * K)

# Anisotropic generalisation: passing Jy=J must reproduce the isotropic result exactly.
T_c_aniso = m.ising_2d_onsager_tc(J, Jy=J)
assert abs(T_c_aniso - T_c) / T_c < 1e-12, (T_c_aniso, T_c)

# Genuine anisotropy: Jx = 2*Jy must still satisfy sinh(2Kx)sinh(2Ky)=1 at its T_c,
# and (since one coupling is stronger) order at a HIGHER temperature than isotropic Jy.
Jy = k_B
Jx = 2.0 * k_B
T_c_2 = m.ising_2d_onsager_tc(Jx, Jy=Jy)
Kx = Jx / (k_B * T_c_2)
Ky = Jy / (k_B * T_c_2)
assert abs(np.sinh(2.0 * Kx) * np.sinh(2.0 * Ky) - 1.0) < 1e-9, (Kx, Ky)
T_c_iso_y = m.ising_2d_onsager_tc(Jy)
assert T_c_2 > T_c_iso_y, (T_c_2, T_c_iso_y)

print("ising_2d_onsager_tc OK", T_c, T_c_closed, T_c_2)
