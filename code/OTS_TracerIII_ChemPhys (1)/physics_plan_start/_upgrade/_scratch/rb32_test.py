import numpy as np

# ---- qm_quantum_zeno_survival ----
# Two-level H=[[0,1],[1,0]] (V=1, hbar=1), psi0=[1,0], t=pi/2.
# NOTE: oracle hbar is SI; to mimic hbar=1 we scale H so H*t/hbar = H_dimless*t_dimless.
# Easiest: pass H in joules with hbar absorbed. Use H = hbar * H_dimless so H*t/hbar = H_dimless*t.
H_dimless = np.array([[0.0, 1.0], [1.0, 0.0]])
H = m.hbar * H_dimless
psi0 = np.array([1.0, 0.0])
t = np.pi / 2
P1 = m.qm_quantum_zeno_survival(H, psi0, t, 1)
assert abs(P1 - 0.0) < 1e-9, f"Zeno N=1 should be ~0, got {P1}"
P100 = m.qm_quantum_zeno_survival(H, psi0, t, 100)
# expected ~ exp(-(V t)^2 / N) with one-step P~1-(t/N)^2 -> P^N ~ exp(-(pi/2)^2/100)
expected = np.exp(-(np.pi / 2) ** 2 / 100)
assert abs(P100 - expected) < 5e-3, f"Zeno N=100 ~{expected}, got {P100}"
# Monotone freezing: more measurements -> higher survival
P1000 = m.qm_quantum_zeno_survival(H, psi0, t, 1000)
assert P1000 > P100 > P1, "Zeno survival must increase with N"
assert P1000 > 0.99, f"Zeno N=1000 should approach 1, got {P1000}"

# ---- qm_spin_orbit_coupling_hydrogen ----
E_so = m.qm_spin_orbit_coupling_hydrogen(2, 1, 1.5, 1)
# Closed form cross-check: alpha^2 Z^4 Ry_eV /(2 n^3 l(l+1/2)(l+1)) * (j(j+1)-l(l+1)-3/4)/2
LS = (1.5 * 2.5 - 1 * 2 - 0.75) / 2
closed = m.alpha_fs ** 2 * 1 ** 4 * m.Ry_eV / (2 * 2 ** 3 * 1 * 1.5 * 2) * LS
assert abs(E_so - closed) / abs(closed) < 0.02, f"SO E={E_so} vs closed {closed}"
# Standard 2p_3/2 fine-structure SO term (Thomas-corrected) ~ +7.55e-6 eV.
assert abs(E_so - 7.547e-6) / 7.547e-6 < 0.05, f"SO ~7.5e-6 eV, got {E_so}"
# Limiting case: l=0 -> exactly 0
assert m.qm_spin_orbit_coupling_hydrogen(2, 0, 0.5, 1) == 0.0

# ---- second_order_energy_correction ----
# Harmonic oscillator ground state, V = lam*x. Only m=1 contributes.
# E_0^(2) = -lam^2/(2 m omega^2). Use natural units m=omega=hbar=1.
lam = 0.3
# HO eigenfunctions (n=0,1,2) in natural units (m=hbar=omega=1):
import math
def ho(nn):
    from numpy.polynomial.hermite import hermval
    norm = 1.0 / np.sqrt(2 ** nn * math.factorial(nn) * np.sqrt(np.pi))
    coef = np.zeros(nn + 1); coef[nn] = 1.0
    return lambda x: norm * np.exp(-x ** 2 / 2) * hermval(x, coef)
psis = [ho(0), ho(1), ho(2), ho(3)]
Es = [0.5, 1.5, 2.5, 3.5]  # (n+1/2) hbar omega
Vf = lambda x: lam * x
E2 = m.second_order_energy_correction(psis, Es, Vf, 0, (-12, 12))
exact = -lam ** 2 / (2 * 1 * 1 ** 2)  # -lam^2/(2 m omega^2)
assert abs(E2 - exact) < 1e-4, f"HO E0^(2) {E2} vs exact {exact}"
# Sign: ground-state second-order correction is negative
assert E2 < 0

# ---- stark_effect_linear_hydrogen ----
Ef = 1e7
# n=2, parabolic (n1,n2,m): k=n1-n2=1 -> Delta_E = 1.5 e a0 n k E = 3 e a0 E
shift = m.stark_effect_linear_hydrogen(2, 1, 0, 0, Ef)
analytic = 1.5 * m.e_charge * m.a_0 * 2 * (1 - 0) * Ef
assert abs(shift - analytic) / abs(analytic) < 0.02, f"Stark {shift} vs {analytic}"
# Opposite parabolic label -> opposite sign (eigenvalues symmetric about 0)
shift_neg = m.stark_effect_linear_hydrogen(2, 0, 1, 0, Ef)
assert abs(shift_neg + analytic) / abs(analytic) < 0.02, f"Stark- {shift_neg}"

# ---- entanglement_entropy_bipartite ----
bell = np.array([1, 0, 0, 1]) / np.sqrt(2)
S_bell = m.entanglement_entropy_bipartite(bell, 2, 2)
assert abs(S_bell - 1.0) < 1e-9, f"Bell S {S_bell}"
prod = np.array([1, 0, 0, 0], dtype=complex)
S_prod = m.entanglement_entropy_bipartite(prod, 2, 2)
assert abs(S_prod - 0.0) < 1e-9, f"Product S {S_prod}"
part = np.array([np.sqrt(0.9), 0, 0, np.sqrt(0.1)])
S_part = m.entanglement_entropy_bipartite(part, 2, 2)
exp_part = -0.9 * np.log2(0.9) - 0.1 * np.log2(0.1)
assert abs(S_part - exp_part) < 1e-9, f"Partial S {S_part} vs {exp_part}"
# Legacy path: Schmidt coefficients directly
S_legacy = m.entanglement_entropy_bipartite([1 / np.sqrt(2), 1 / np.sqrt(2)])
assert abs(S_legacy - 1.0) < 1e-9, f"Legacy S {S_legacy}"

print("ALL_RB32_TESTS_PASSED")
