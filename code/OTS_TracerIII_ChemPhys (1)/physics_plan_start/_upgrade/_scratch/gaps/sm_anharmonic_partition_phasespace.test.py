# Test sm_anharmonic_partition_phasespace against exact classical limits.
import numpy as np

f = m.sm_anharmonic_partition_phasespace
hbar = m.hbar
k_B = m.k_B
m_e = m.m_e

T = 300.0
omega = 1.0e14

# (1) Harmonic limit lambda=0: Z = k_B T / (hbar*omega) EXACTLY (closed form is the cross-check).
r0 = f(T, omega, 0.0)
Z_exact = k_B * T / (hbar * omega)
assert abs(r0["Z"] - Z_exact) / Z_exact < 1e-9, f"harmonic Z off: {r0['Z']} vs {Z_exact}"

# (2) Equipartition in the harmonic limit: E = k_B T, C_V = k_B, S = k_B(1 + ln(Z_exact)).
assert abs(r0["E"] - k_B * T) / (k_B * T) < 1e-5, f"E != kT: {r0['E']}"
assert abs(r0["C_V"] - k_B) / k_B < 1e-4, f"C_V != k_B: {r0['C_V']}"
S_exact = k_B * (1.0 + np.log(Z_exact))
assert abs(r0["S"] - S_exact) / abs(S_exact) < 1e-4, f"S off: {r0['S']} vs {S_exact}"

# (3) Cross-check Z against the live oracle's closed-form helmholtz free energy F = -kT ln Z.
F_oracle = m.helmholtz_free_energy_from_Z(T, r0["Z"])
assert abs(r0["F"] - F_oracle) < 1e-30, f"F mismatch vs oracle: {r0['F']} vs {F_oracle}"

# (4) Pure-quartic virial limit: take omega tiny so the well is dominated by lambda x^4.
#     Virial theorem for V ~ x^4 gives <PE> = kT/4, plus <KE> = kT/2, so E = (3/4) kT.
lam = 1.0e-7
r_q = f(T, 1.0e6, lam)            # omega^2 stiffness negligible vs quartic at thermal scale
assert abs(r_q["E"] - 0.75 * k_B * T) / (k_B * T) < 5e-3, f"quartic E != 3/4 kT: {r_q['E']/(k_B*T)}"

# (5) Anharmonic stiffening: with lambda>0 at fixed omega, Z and E/kT drop and C_V < k_B.
x_scale = np.sqrt(k_B * T / (m_e * omega**2))
lam2 = 0.5 * m_e * omega**2 / x_scale**2     # quartic ~ harmonic at the thermal turning point
r_a = f(T, omega, lam2)
assert r_a["Z"] < r0["Z"], "anharmonic Z should be smaller than harmonic"
assert r_a["E"] < r0["E"], "anharmonic E should be smaller than harmonic"
assert r_a["C_V"] < k_B, f"anharmonic C_V should be < k_B: {r_a['C_V']/k_B}"

print("harmonic Z =", round(r0["Z"], 6), "| E/kT =", round(r0["E"]/(k_B*T), 6),
      "| C_V/k_B =", round(r0["C_V"]/k_B, 6),
      "| quartic E/kT =", round(r_q["E"]/(k_B*T), 5))
