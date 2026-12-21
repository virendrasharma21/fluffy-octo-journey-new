# Test for ising_2d_magnetization_onsager: integral-based order parameter vs Yang closed form.
J = k_B  # 1 J/K worth of coupling so 2J/k_B = 2 (clean numbers)
T_c = m.ising_2d_onsager_tc(J)  # Onsager exact T_c (= 2J / (k_B ln(1+sqrt2)))
assert abs(T_c - 2.269185314213022) < 1e-9

# --- proposed_check region: T = 0.9 T_c ---
T = 0.9 * T_c
M = m.ising_2d_magnetization_onsager(T, J)
# Yang closed-form cross-check (this is the # check; the function must NOT return it directly).
K = J / (k_B * T)
s = np.sinh(2.0 * K)
M_closed = (1.0 - s**(-4))**0.125
assert abs(M - M_closed) < 1e-9, (M, M_closed)
# Absolute value: Yang's formula at 0.9 T_c gives 0.89594 (the proposed_check's ~0.94 was a
# loose estimate; the exact order parameter is 0.89594 and the integral reproduces it).
assert abs(M - 0.8959375) < 1e-4, M
assert 0.0 < M < 1.0

# --- limiting case 1: deep in ordered phase T -> 0 => M -> 1 ---
M_lowT = m.ising_2d_magnetization_onsager(0.2 * T_c, J)
assert abs(M_lowT - 1.0) < 1e-6, M_lowT

# --- limiting case 2: at/above T_c the spontaneous magnetization vanishes ---
assert m.ising_2d_magnetization_onsager(T_c, J) == 0.0
assert m.ising_2d_magnetization_onsager(1.5 * T_c, J) == 0.0

# --- closed-form cross-check across the ordered phase (integral == Yang form) ---
for frac in (0.5, 0.7, 0.85, 0.95, 0.99):
    Tt = frac * T_c
    Mi = m.ising_2d_magnetization_onsager(Tt, J)
    Kt = J / (k_B * Tt)
    Mc = (1.0 - np.sinh(2.0 * Kt)**(-4))**0.125
    assert abs(Mi - Mc) < 1e-8, (frac, Mi, Mc)

# Monotonic decrease with T within the ordered phase.
vals = [m.ising_2d_magnetization_onsager(f * T_c, J) for f in (0.5, 0.7, 0.9, 0.99)]
assert all(vals[i] > vals[i + 1] for i in range(len(vals) - 1)), vals
print("ising_2d_magnetization_onsager OK: M(0.9Tc)=", M)
