import numpy as np
A2 = m.qed_g2_two_loop_coefficient()
# Petermann/Sommerfield two-loop coefficient, known to many digits.
assert abs(A2 - (-0.32847896557919367)) < 1e-10, f"A_2 mismatch: {A2}"

# Independent reconstruction of the closed form (zeta(3) from mpmath-free series here).
zeta3 = sum(1.0 / n**3 for n in range(1, 200000))
A2_ref = 197/144 + np.pi**2/12 - (np.pi**2/2)*np.log(2) + 0.75*zeta3
assert abs(A2 - A2_ref) < 1e-8, f"A_2 vs reconstructed: {A2} vs {A2_ref}"

# Physical magnitude of the two-loop piece of a_e = A_2 (alpha/pi)^2.
alpha = const.alpha
a_e_2loop = A2 * (alpha/np.pi)**2
assert -1.9e-6 < a_e_2loop < -1.6e-6, f"a_e two-loop piece out of range: {a_e_2loop}"
print("qed_g2_two_loop_coefficient OK", A2, a_e_2loop)
