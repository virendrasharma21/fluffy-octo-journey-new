import math

eps0 = const.epsilon_0
ee = const.e

# ---------------- pbe_exchange_correlation ----------------
# grad_n = 0 -> exactly the LDA (Dirac) value.
n_up = 5.0e28
n_dn = 5.0e28
n_tot = n_up + n_dn
lda = (-(3.0 / 4) * (3 * n_tot / np.pi) ** (1.0 / 3) * ee ** 2 / (4 * np.pi * eps0)) * n_tot
val0 = m.pbe_exchange_correlation(n_up, n_dn, 0.0, 0.0)
assert abs(val0 - lda) < 1e-9 * abs(lda), (val0, lda)

# Large gradient -> F_x saturates to 1+kappa = 1.804 (so |val| ~ 1.804 * |LDA|).
big = 1.0e43          # s ~ 3500, deep in the saturation regime
val_big = m.pbe_exchange_correlation(n_up, n_dn, big, 0.0)
ratio = val_big / lda
assert abs(ratio - 1.804) < 1e-3, ratio

# Intermediate gradient: enhancement strictly between 1 and 1.804 -> |val| > |LDA|.
# All values negative, so more-enhanced => more negative: lda*1.804 < val_mid < lda.
val_mid = m.pbe_exchange_correlation(n_up, n_dn, 5.0e38, 5.0e38)
assert lda * 1.804 < val_mid < lda, (val_mid, lda)

# Explicit F_x cross-check at a chosen s.
n_t = 1.0e29
grad = 2.0e38
kF = (3 * np.pi ** 2 * n_t) ** (1.0 / 3)
s = grad / (2 * kF * n_t)
Fx = 1 + 0.804 - 0.804 / (1 + 0.21951 * s ** 2 / 0.804)
eps_lda = -(3.0 / 4) * (3 * n_t / np.pi) ** (1.0 / 3) * ee ** 2 / (4 * np.pi * eps0)
expect = n_t * eps_lda * Fx
got = m.pbe_exchange_correlation(n_t / 2, n_t / 2, grad / 2, grad / 2)
assert abs(got - expect) < 1e-6 * abs(expect), (got, expect)

# ---------------- comp_ewald_real_fn (full Ewald) ----------------
L = 1.0e-9
charges = np.array([ee, -ee])
positions = np.array([[0.0, 0.0, 0.0],
                      [0.5e-9, 0.5e-9, 0.5e-9]])
# Total energy must be (approximately) independent of the splitting parameter alpha.
base_alpha = 3.0 / L
energies = []
for fac in (0.7, 1.0, 1.3):
    a = base_alpha * fac
    E = m.comp_ewald_real_fn(charges, positions, L, a, n_real=4, k_max=10)
    energies.append(E)
energies = np.array(energies)
spread = (energies.max() - energies.min()) / abs(np.mean(energies))
assert spread < 0.01, (energies, spread)

# Energy of this NaCl-like pair lattice should be negative (attractive Madelung).
assert np.mean(energies) < 0, energies

# Per-ion energy normalized by Coulomb scale e^2/(4 pi eps0 d), d = nn distance L/2,
# should be of order the NaCl Madelung constant (~ -1.7476) within a factor.
d_nn = L / 2.0
coul = ee ** 2 / (4 * np.pi * eps0 * d_nn)
madelung_like = np.mean(energies) / coul   # total for 2 ions
per_ion = madelung_like / 2.0 * 2.0        # report scale
assert -3.0 < madelung_like < 0.0, madelung_like

# Trivial check: zero charges -> zero energy.
z = m.comp_ewald_real_fn(np.array([0.0, 0.0]), positions, L, base_alpha, n_real=2, k_max=4)
assert abs(z) < 1e-30, z
