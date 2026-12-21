import numpy as np

# ---- 1. expectation_value_momentum_well: integral of -hbar^2 psi'' ----
v = expectation_value_momentum_well(1, 1e-9)
closed = 1**2 * np.pi**2 * hbar**2 / (1e-9)**2
assert abs(v - closed) / closed < 1e-4, ("well n=1", v, closed)
v3 = expectation_value_momentum_well(3, 2e-9)
closed3 = 9 * np.pi**2 * hbar**2 / (2e-9)**2
assert abs(v3 - closed3) / closed3 < 1e-4, ("well n=3", v3, closed3)

# ---- 2. von_neumann_entropy: diagonalize Hermitian rho ----
# maximally mixed I/2 -> ln 2
S_mix = von_neumann_entropy(np.eye(2) / 2.0)
assert abs(S_mix - np.log(2)) < 1e-9, ("mixed", S_mix)
# pure off-diagonal rho = [[1/2,1/2],[1/2,1/2]] -> 0 after diagonalization
rho_pure = np.array([[0.5, 0.5], [0.5, 0.5]], dtype=complex)
assert abs(von_neumann_entropy(rho_pure)) < 1e-9, ("pure off-diag", von_neumann_entropy(rho_pure))
# back-compat: eigenvalues array
assert abs(von_neumann_entropy([0.5, 0.5]) - np.log(2)) < 1e-9
# complex Hermitian (Bell reduced in rotated basis): still ln 2
H = np.array([[0.5, 0.0 + 0.0j], [0.0, 0.5]])
U = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
rho_rot = U @ H @ U.conj().T
assert abs(von_neumann_entropy(rho_rot) - np.log(2)) < 1e-9

# ---- 3. stark_effect_quadratic_hydrogen: Dalgarno-Lewis integral ----
E = 1e7
dE = stark_effect_quadratic_hydrogen(1, E)
# dimensionally-correct SI closed form: alpha_pol = (9/2) * 4 pi eps0 a0^3
closed_stark = -0.5 * (4.5 * 4 * np.pi * epsilon_0 * a_0**3) * E**2
assert abs(dE - closed_stark) / abs(closed_stark) < 1e-4, ("stark", dE, closed_stark)
# recover alpha_vol = 9/2 a0^3 from returned shift
alpha_pol = -2 * dE / E**2
alpha_vol = alpha_pol / (4 * np.pi * epsilon_0 * a_0**3)
assert abs(alpha_vol - 4.5) < 1e-4, ("alpha_vol", alpha_vol)

# ---- 4. clebsch_gordan_special: full Racah/3j ----
assert abs(clebsch_gordan_special(0.5, 0.5, 0, 0.5, -0.5, 0) - 1 / np.sqrt(2)) < 1e-9
assert abs(clebsch_gordan_special(1, 1, 2, 0, 0, 0) - np.sqrt(2 / 3)) < 1e-9
# selection rules -> 0
assert clebsch_gordan_special(0.5, 0.5, 0, 0.5, 0.5, 0) == 0.0  # M != m1+m2
assert clebsch_gordan_special(0.5, 0.5, 3, 0.5, -0.5, 0) == 0.0  # triangle violated
# stretched state <1 1;1 1|2 2> = 1
assert abs(clebsch_gordan_special(1, 1, 2, 1, 1, 2) - 1.0) < 1e-9

# ---- 5. lamb_shift_hydrogen_leading: Bethe-log QED expression ----
f = lamb_shift_hydrogen_leading()
assert 1.0e9 < f < 1.06e9, ("lamb", f)               # ~1039-1057 MHz band
assert abs(f - 1039.31e6) / 1039.31e6 < 1e-3, ("lamb value", f)
# Z scaling: self-energy ~ Z^4 * ln(1/(Z alpha)^2)
f_he = lamb_shift_hydrogen_leading(Z=2)
assert f_he > f * 8, ("Z scaling", f_he, f)

print("ALL_LOCAL_ASSERTS_OK")
