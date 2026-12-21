import numpy as np
import math
from scipy import linalg as _slin

# ---------------- simmons_tunnel_current ----------------
# Rectangular barrier, low voltage. Check (a) WKB T(0) matches closed-form decay,
# (b) ohmic regime: current scales ~linearly in V at small V, (c) positivity.
phi0 = 3.0 * m.e_charge          # 3 eV barrier
d = 1.0e-9                        # 1 nm
A = 1.0e-12                       # m^2

# (a) transmission at E=0 must equal exp(-2 d sqrt(2 m phi0)/hbar) (closed form).
# Reconstruct via the public function at tiny V (window ~ delta -> integral ~ T(0)*eV).
beta_decay = 2.0 * d * math.sqrt(2.0 * m.m_e * phi0) / m.hbar
T0_closed = math.exp(-beta_decay)

# Current at two small voltages -> linearity (J ~ V) in ohmic tunnel regime.
V1, V2 = 0.02, 0.04
J1 = m.simmons_tunnel_current(V1, phi0, d, A)
J2 = m.simmons_tunnel_current(V2, phi0, d, A)
assert J1 > 0 and J2 > 0, "tunnel current must be positive"
# doubling V roughly doubles J at small V (window doubles, T ~ const)
assert abs(J2 / J1 - 2.0) < 0.15, f"low-V ohmic scaling broken: J2/J1={J2/J1}"

# (b) cross-check decay magnitude: J1/(prefactor*eV) ~ T(0) at small V.
prefactor = 4.0 * np.pi * m.m_e * m.e_charge / m.h**3
eV1 = m.e_charge * V1
T_eff = J1 / (A * prefactor * eV1)
# T_eff is an average of T(E) over [0,eV1]; for tiny window it ~ T(0)=T0_closed.
assert abs(math.log(T_eff) - math.log(T0_closed)) < 0.05, \
    f"WKB decay mismatch: T_eff={T_eff:.3e} vs closed {T0_closed:.3e}"

# (c) higher barrier -> much smaller current (sanity of exp suppression).
J_hi = m.simmons_tunnel_current(V1, 5.0 * m.e_charge, d, A)
assert J_hi < J1, "higher barrier must suppress current"

print("simmons_tunnel_current OK", J1, "T_eff", T_eff, "T0", T0_closed)

# ---------------- qm_density_matrix_thermal ----------------
# Two-level diagonal eigenvalue input, beta*Delta = 1.
Delta = 1.0e-21
T_temp = Delta / m.k_B          # so beta*Delta = 1
rho_diag = m.qm_density_matrix_thermal(np.array([0.0, Delta]), T_temp)
p1 = 1.0 / (1.0 + math.exp(-1.0))
p2 = math.exp(-1.0) / (1.0 + math.exp(-1.0))
assert abs(rho_diag[0] - p1) < 1e-9 and abs(rho_diag[1] - p2) < 1e-9, f"diag rho wrong {rho_diag}"
assert abs(rho_diag[0] - 0.7311) < 1e-3, "0.731 check"

# Full Hermitian matrix input: same spectrum diag(0,Delta) -> diagonal rho.
H = np.array([[0.0, 0.0], [0.0, Delta]])
rho_mat = m.qm_density_matrix_thermal(H, T_temp)
# cross-check vs scipy.linalg.expm
beta = 1.0 / (m.k_B * T_temp)
expmH = _slin.expm(-beta * H)
rho_ref = expmH / np.trace(expmH)
assert np.allclose(rho_mat, rho_ref, atol=1e-10), f"matrix rho != expm ref\n{rho_mat}\n{rho_ref}"
assert abs(np.trace(rho_mat) - 1.0) < 1e-12, "trace 1"

# Rotated (non-diagonal) Hamiltonian: rho must still match expm and have unit trace.
theta = 0.6
Q = np.array([[math.cos(theta), -math.sin(theta)], [math.sin(theta), math.cos(theta)]])
H_rot = Q @ H @ Q.T
rho_rot = m.qm_density_matrix_thermal(H_rot, T_temp)
expmHr = _slin.expm(-beta * H_rot)
rho_rot_ref = expmHr / np.trace(expmHr)
assert np.allclose(rho_rot, rho_rot_ref, atol=1e-10), "rotated rho != expm"
assert abs(np.trace(rho_rot) - 1.0) < 1e-12, "rotated trace 1"
# eigenvalues of rho_rot equal the diagonal populations (basis-independent)
ev = np.sort(np.linalg.eigvalsh(rho_rot))
assert abs(ev[1] - p1) < 1e-9 and abs(ev[0] - p2) < 1e-9, "rotated spectrum"

# High-T limit -> maximally mixed I/N.
rho_hot = m.qm_density_matrix_thermal(H, 1.0e9)
assert np.allclose(rho_hot, 0.5 * np.eye(2), atol=1e-6), "T->inf max mixed"

print("qm_density_matrix_thermal OK", rho_diag, "trace", np.trace(rho_mat))
