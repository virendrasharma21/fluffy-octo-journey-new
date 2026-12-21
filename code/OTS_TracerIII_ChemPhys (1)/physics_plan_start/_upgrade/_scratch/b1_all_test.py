import numpy as np

# ============================================================
# normal_mode_two_masses
# ============================================================
# --- proposed_check: symmetric system k=1, kc=0.5, m=1 -> {1.0, sqrt(2)} ---
w = m.normal_mode_two_masses(1.0, 1.0, 0.5, 1.0, 1.0)
assert w.shape == (2,)
assert abs(w[0] - 1.0) < 1e-9, w
assert abs(w[1] - np.sqrt(2.0)) < 1e-9, w

# --- closed-form cross-check vs the OLD avg +/- sqrt formula (asymmetric) ---
def _closed_form(k1, k2, kc, m1, m2):
    A = (k1 + kc) / m1
    B = (k2 + kc) / m2
    C = kc**2 / (m1 * m2)
    avg = (A + B) / 2.0
    diff = np.sqrt((A - B)**2 / 4.0 + C)
    return np.sort([np.sqrt(avg - diff), np.sqrt(avg + diff)])

for (k1, k2, kc, m1, m2) in [(2.0, 3.0, 1.0, 1.0, 2.0),
                             (5.0, 1.0, 2.5, 0.7, 1.3),
                             (1.0, 1.0, 0.0, 1.0, 1.0)]:
    got = m.normal_mode_two_masses(k1, k2, kc, m1, m2)
    exp = _closed_form(k1, k2, kc, m1, m2)
    assert np.allclose(got, exp, rtol=1e-9, atol=1e-12), (got, exp)

# --- generality: arbitrary 3-DOF generalized eigenproblem via matrix path ---
Kg = np.array([[2.0, -1.0, 0.0],
               [-1.0, 2.0, -1.0],
               [0.0, -1.0, 2.0]])
Mg = np.diag([1.0, 2.0, 3.0])
got3 = m.normal_mode_two_masses(0, 0, 0, 0, 0, K_matrix=Kg, M_matrix=Mg)
ref3 = np.sort(np.sqrt(np.linalg.eigvals(np.linalg.inv(Mg) @ Kg).real))
assert got3.shape == (3,)
assert np.allclose(got3, ref3, rtol=1e-9, atol=1e-12), (got3, ref3)

# fixed-string chain (N=3, all springs k=1, m=1): analytic omega^2 = 2-2cos(j*pi/4)
Kc = np.array([[2.0, -1.0, 0.0], [-1.0, 2.0, -1.0], [0.0, -1.0, 2.0]])
Mc = np.eye(3)
gotc = m.normal_mode_two_masses(0, 0, 0, 0, 0, K_matrix=Kc, M_matrix=Mc)
expc = np.sort([np.sqrt(2 - 2*np.cos(j*np.pi/4)) for j in (1, 2, 3)])
assert np.allclose(gotc, expc, rtol=1e-9, atol=1e-12), (gotc, expc)

# ============================================================
# phase_space_volume_element
# ============================================================
# --- proposed_check: unit-area disk, harmonic oscillator ---
v0 = m.phase_space_volume_element()              # t = 0
assert abs(v0 - 1.0) < 1e-3, v0

vt = m.phase_space_volume_element(t=np.pi / 2)   # quarter rotation
assert abs(vt - 1.0) < 1e-3, vt
assert abs(vt - v0) < 1e-3, (vt, v0)             # Liouville invariance

vt2 = m.phase_space_volume_element(t=3.7)        # arbitrary time
assert abs(vt2 - v0) < 1e-3, (vt2, v0)

# --- custom ensemble: square boundary of area 4, invariant under harmonic flow ---
side = np.linspace(-1.0, 1.0, 200)
qs = np.concatenate([side, np.full_like(side, 1.0), side[::-1], np.full_like(side, -1.0)])
ps = np.concatenate([np.full_like(side, -1.0), side, np.full_like(side, 1.0), side[::-1]])
a0 = m.phase_space_volume_element(qs, ps, t=0.0)
assert abs(a0 - 4.0) < 1e-9, a0
a1 = m.phase_space_volume_element(qs, ps, t=1.234)
assert abs(a1 - 4.0) < 1e-2, a1   # square stays area-4 (rotates) under harmonic flow

# --- generality: custom (anisotropic) Hamiltonian still conserves volume ---
# H = (p^2 + 4 q^2)/2 -> dH/dq = 4 q, dH/dp = p (area-preserving symplectic flow)
dHdq = lambda q, p: 4.0 * q
dHdp = lambda q, p: p
b0 = m.phase_space_volume_element(qs, ps, dHdq=dHdq, dHdp=dHdp, t=0.0)
b1 = m.phase_space_volume_element(qs, ps, dHdq=dHdq, dHdp=dHdp, t=0.9)
assert abs(b1 - b0) < 1e-2, (b1, b0)

print("all asserts passed")
