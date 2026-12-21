# Test qm_schrodinger_1d_fd_eigensolver against the two analytically-solvable limits
# (harmonic oscillator, infinite square well) and the qualitative double-well structure.
import numpy as np

f = m.qm_schrodinger_1d_fd_eigensolver
hbar = m.hbar
m_e = m.m_e
eV = m.eV

# (1) Quantum harmonic oscillator: E_n = hbar*omega*(n + 1/2), exact closed form is the # check only.
omega = 1.0e15
x0 = np.sqrt(hbar / (m_e * omega))                      # oscillator length scale
L = 10.0 * x0                                           # enclose the forbidden tails
E_qho = f(lambda x: 0.5 * m_e * omega**2 * x**2,
          -L, L, n_levels=6, n_grid=6001)
E_exact = np.array([hbar * omega * (n + 0.5) for n in range(6)])
rel = np.abs(E_qho - E_exact) / E_exact
assert np.all(rel < 1e-4), f"QHO spectrum off: rel err = {rel}"

# (2) Infinite square well of width L=1 nm: E_n = n^2 pi^2 hbar^2 / (2 m L^2).
Lw = 1.0e-9
E_box = f(lambda x: 0.0, 0.0, Lw, n_levels=5, n_grid=6001)
E_box_exact = np.array([n**2 * np.pi**2 * hbar**2 / (2 * m_e * Lw**2) for n in range(1, 6)])
relb = np.abs(E_box - E_box_exact) / E_box_exact
assert np.all(relb < 1e-4), f"square-well spectrum off: rel err = {relb}"

# (3) Eigenvalues come out sorted and ascending.
assert np.all(np.diff(E_qho) > 0), "energies not ascending"

# (4) Eigenfunctions are returned normalized: integral |psi_0|^2 dx = 1.
E2, psi, x = f(lambda x: 0.5 * m_e * omega**2 * x**2,
               -L, L, n_levels=3, n_grid=6001, return_states=True)
norm0 = np.trapezoid(psi[:, 0]**2, x)
assert abs(norm0 - 1.0) < 1e-6, f"psi_0 not normalized: {norm0}"
# Ground state of a symmetric well has no interior node; first excited has exactly one.
nodes0 = np.sum(np.diff(np.sign(psi[10:-10, 0])) != 0)
nodes1 = np.sum(np.diff(np.sign(psi[10:-10, 1])) != 0)
assert nodes0 == 0 and nodes1 == 1, f"node count wrong: {nodes0}, {nodes1}"

# (5) Symmetric double well V = V0((x/a)^2 - 1)^2 must yield a near-degenerate tunneling
#     doublet (E1 - E0) much smaller than the gap up to the next pair (E2 - E1).
a = 2.0e-10
V0 = 3.0 * eV
Edw = f(lambda x: V0 * ((x / a)**2 - 1.0)**2, -8e-10, 8e-10, n_levels=4, n_grid=6001)
split01 = Edw[1] - Edw[0]
gap12 = Edw[2] - Edw[1]
assert split01 < gap12, f"no tunneling doublet: split={split01/eV} gap={gap12/eV}"

print("QHO E0..E2 (eV) =", np.round(E_qho[:3] / eV, 5),
      "| box E0 (eV) =", round(E_box[0] / eV, 5),
      "| dwell split (eV) =", round(split01 / eV, 6))
