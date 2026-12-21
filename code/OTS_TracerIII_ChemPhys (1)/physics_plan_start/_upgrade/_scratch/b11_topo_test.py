# QWZ / Qi-Wu-Zhang two-band Chern model
sx = np.array([[0, 1], [1, 0]], complex)
sy = np.array([[0, -1j], [1j, 0]], complex)
sz = np.array([[1, 0], [0, -1]], complex)

def qwz(M):
    def H(kx, ky):
        d = (np.sin(kx) * sx + np.sin(ky) * sy +
             (M - np.cos(kx) - np.cos(ky)) * sz)
        return d
    return H

# --- chern_number_hall_conductance ---
C, sig = m.chern_number_hall_conductance(qwz(1.0), nk=60, band=0)
assert C == -1, f"topological Chern wrong: {C}"
assert abs(sig - (-1.0) * m.e_charge**2 / m.h) < 1e-30, f"sigma_xy mismatch {sig}"
C2, sig2 = m.chern_number_hall_conductance(qwz(3.0), nk=60, band=0)
assert C2 == 0, f"trivial Chern should be 0, got {C2}"
# sign flip with mass sign: M=-1 gives upper-mass region -> C=+1
C3, _ = m.chern_number_hall_conductance(qwz(-1.0), nk=60, band=0)
assert C3 == 1, f"sign-flipped Chern should be +1, got {C3}"

# --- anomalous_hall_conductivity_berry --- (integral Omega/2pi = C, in e^2/h units)
s_berry = m.anomalous_hall_conductivity_berry(qwz(1.0), n_occ=1, nkx=60, nky=60)
assert abs(s_berry - (-1.0)) < 1e-2, f"berry sigma_xy (e^2/h) wrong: {s_berry}"
s_berry_triv = m.anomalous_hall_conductivity_berry(qwz(3.0), n_occ=1, nkx=60, nky=60)
assert abs(s_berry_triv) < 1e-2, f"trivial berry should be ~0: {s_berry_triv}"

# --- anomalous_hall_conductivity_intrinsic --- (sign opposite => +1)
s_intr = m.anomalous_hall_conductivity_intrinsic(qwz(1.0), occupied=1, n_grid=60)
assert abs(s_intr - 1.0) < 1e-2, f"intrinsic sigma_xy (e^2/h) wrong: {s_intr}"
s_intr_triv = m.anomalous_hall_conductivity_intrinsic(qwz(3.0), occupied=1, n_grid=60)
assert abs(s_intr_triv) < 1e-2, f"trivial intrinsic should be ~0: {s_intr_triv}"

print("topo OK", C, sig, C2, C3, s_berry, s_intr)
