eps0 = const.epsilon_0
mu0 = const.mu_0
cc = const.c
g = np.diag([-1.0, 1.0, 1.0, 1.0])
Ex = 5.0e5  # V/m
# SI field-tensor convention: F_{0i} = E_i/c, F_{ij} = -eps_ijk B_k
F = np.zeros((4, 4))
F[0, 1] = -Ex / cc
F[1, 0] = Ex / cc
T = m.gr_stress_energy_em(F, g)
# Energy density T^{00} = eps0 E^2 / 2
expected_T00 = eps0 * Ex**2 / 2.0
assert abs(T[0, 0] - expected_T00) < 1e-9 * expected_T00, (T[0, 0], expected_T00)
# Maxwell stresses: tension -eps0E^2/2 along the field, +eps0E^2/2 transverse
assert abs(T[1, 1] + expected_T00) < 1e-9 * expected_T00, T[1, 1]
assert abs(T[2, 2] - expected_T00) < 1e-9 * expected_T00, T[2, 2]
assert abs(T[3, 3] - expected_T00) < 1e-9 * expected_T00, T[3, 3]
# off-diagonals zero for a pure static E field
for i in range(4):
    for j in range(4):
        if i != j:
            assert abs(T[i, j]) < 1e-9 * expected_T00 + 1e-12, (i, j, T[i, j])
# Traceless in 4D: g_{mu nu} T^{mu nu} = 0
trace = np.einsum('mn,mn->', g, T)
assert abs(trace) < 1e-9 * expected_T00, trace

# Add a magnetic component B_z (spatial F_{xy} = -B_z): energy density gains B^2/(2 mu0),
# and a Poynting momentum flux T^{0y} = E_x B_z/(mu0 c) appears.
Bz = 0.01  # tesla
F2 = F.copy()
F2[1, 2] = -Bz
F2[2, 1] = Bz
T2 = m.gr_stress_energy_em(F2, g)
expected_energy = eps0 * Ex**2 / 2.0 + Bz**2 / (2.0 * mu0)
assert abs(T2[0, 0] - expected_energy) < 1e-9 * expected_energy, (T2[0, 0], expected_energy)
expected_poynting = Ex * Bz / (mu0 * cc)
assert abs(T2[0, 2] - expected_poynting) < 1e-9 * abs(expected_poynting), (T2[0, 2], expected_poynting)
trace2 = np.einsum('mn,mn->', g, T2)
assert abs(trace2) < 1e-9 * expected_energy, trace2
print("em ok", T[0, 0], expected_T00, T2[0, 0], expected_energy)