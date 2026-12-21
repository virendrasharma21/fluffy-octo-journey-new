import math
import numpy as np

# ---------- density_matrix_purity ----------
# Maximally mixed qubit rho = I/2 -> gamma = 1/2
rho_mix = np.array([[0.5, 0.0], [0.0, 0.5]], dtype=complex)
assert abs(density_matrix_purity(rho_mix) - 0.5) < 1e-12
# Pure coherent superposition |+><+| with large off-diagonals -> gamma = 1
rho_plus = np.array([[0.5, 0.5], [0.5, 0.5]], dtype=complex)
g_plus = density_matrix_purity(rho_plus)
assert abs(g_plus - 1.0) < 1e-12
# Cross-check (Hermitian): Tr(rho^2) == sum |rho_ij|^2
assert abs(g_plus - np.sum(np.abs(rho_plus) ** 2)) < 1e-12
# Limiting/legacy: 1-D populations (eigenvalues) still work -> [1,0] pure
assert abs(density_matrix_purity([1.0, 0.0]) - 1.0) < 1e-12
assert abs(density_matrix_purity([0.5, 0.5]) - 0.5) < 1e-12

# ---------- finite_square_well_bound_states ----------
# Build V0 so that z0 = 10 exactly: z0 = sqrt(2 m V0) L /(2 hbar)
L = 1e-9
m = m_e
def V0_for_z0(z0):
    return (2.0 * hbar * z0 / L) ** 2 / (2.0 * m)
n10 = finite_square_well_bound_states(V0_for_z0(10.0), L, m)
assert n10 == 7, n10
assert n10 == int(2 * 10.0 / math.pi) + 1
# z0 just below pi/2 -> exactly 1 bound state
n1 = finite_square_well_bound_states(V0_for_z0(1.5), L, m)
assert n1 == 1, n1
# Limiting case: lowest bound energy approaches infinite-well E1 as V0 -> inf (large z0)
cnt, energies = finite_square_well_bound_states(V0_for_z0(200.0), L, m, return_energies=True)
E1_inf = math.pi ** 2 * hbar ** 2 / (2.0 * m * L ** 2)
assert abs(energies[0] - E1_inf) / E1_inf < 0.02, (energies[0], E1_inf)

# ---------- probability_current_1d ----------
k = 5e9
# Plane wave psi = exp(i k x) -> j = hbar k / m
j_plane = probability_current_1d(lambda x: np.exp(1j * k * x), x0=0.0, m=m_e)
assert abs(j_plane - hbar * k / m_e) / (hbar * k / m_e) < 1e-5, j_plane
# Standing/real wave psi = cos(k x) -> j = 0
j_stand = probability_current_1d(lambda x: np.cos(k * x), x0=0.123e-9, m=m_e)
assert abs(j_stand) < 1e-6 * (hbar * k / m_e), j_stand
# sympy expression path
xs = sp.Symbol('xx', real=True)
j_sym = probability_current_1d(sp.exp(sp.I * k * xs), x0=0.0, m=m_e)
assert abs(j_sym - hbar * k / m_e) / (hbar * k / m_e) < 1e-6
# Legacy numeric path still works: psi=1, dpsi=i k -> j = hbar k/m
j_leg = probability_current_1d(1.0 + 0j, 1j * k, m_e)
assert abs(j_leg - hbar * k / m_e) / (hbar * k / m_e) < 1e-12

# ---------- qm_free_particle_dispersion ----------
kk = 1e10
E = qm_free_particle_dispersion(kk, m_e)
assert abs(E - hbar ** 2 * kk ** 2 / (2 * m_e)) / E < 1e-12
vg = qm_free_particle_dispersion(kk, m_e, return_group_velocity=True)
assert abs(vg - 1.157676e6) / 1.157676e6 < 1e-4, vg
# group velocity = 2 * phase velocity; closed form hbar k/m
assert abs(vg - hbar * kk / m_e) / vg < 1e-9
# supplied dispersion: omega = hbar k^2/(2m) -> derivative matches
vg2 = qm_free_particle_dispersion(kk, m_e, return_group_velocity=True,
                                  dispersion=lambda q: hbar * q ** 2 / (2 * m_e))
assert abs(vg2 - hbar * kk / m_e) / vg < 1e-4

# ---------- qm_hydrogen_radial_probability_max ----------
# n=2, l=1 -> r_mp = 4 a_0 exactly (circular orbit n^2 a_0)
r21 = qm_hydrogen_radial_probability_max(2, 1)
assert abs(r21 - 4 * a_0) / (4 * a_0) < 1e-9, r21
assert abs(r21 - 2.117e-10) / 2.117e-10 < 1e-3
# n=2, l=0 (2s): global/outer peak at ~5.236 a_0 (NOT the crude 3 a_0 placeholder)
r20 = qm_hydrogen_radial_probability_max(2, 0)
assert abs(r20 / a_0 - 5.2360679) < 1e-3, r20 / a_0
# n=1, l=0 ground state -> r_mp = a_0 (Bohr radius)
r10 = qm_hydrogen_radial_probability_max(1, 0)
assert abs(r10 - a_0) / a_0 < 1e-9, r10
# Z scaling: He+ (Z=2), 2p -> 4 a_0 / Z = 2 a_0
r21z2 = qm_hydrogen_radial_probability_max(2, 1, Z=2)
assert abs(r21z2 - 2 * a_0) / (2 * a_0) < 1e-9, r21z2

print("all asserts passed")
