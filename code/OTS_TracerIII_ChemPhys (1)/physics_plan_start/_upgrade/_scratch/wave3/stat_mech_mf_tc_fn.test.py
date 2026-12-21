import math
# Proposed check: z=6, S=1/2, J=1e-21 J -> k_B Tc = z J S(S+1)/3.
z = 6
J = 1e-21
S = 0.5
Tc = stat_mech_mf_tc_fn(z, J, S)
closed = z * J * S * (S + 1.0) / (3.0 * k_B)   # mean-field Brillouin closed form
assert abs(Tc - closed) / closed < 1e-6, (Tc, closed)
# numeric value ~ 108.6 K
assert abs(Tc - 108.6446) < 1e-2, Tc

# Limiting / closed-form case across spins: solve must equal z J S(S+1)/(3 k_B).
for Sx in (0.5, 1.0, 1.5, 2.5):
    val = stat_mech_mf_tc_fn(z, J, Sx)
    cf = z * J * Sx * (Sx + 1.0) / (3.0 * k_B)
    assert abs(val - cf) / cf < 1e-6, (Sx, val, cf)

# Coordination scaling: Tc must be linear in z (fixed J, S).
t1 = stat_mech_mf_tc_fn(4, J, 0.5)
t2 = stat_mech_mf_tc_fn(8, J, 0.5)
assert abs(t2 / t1 - 2.0) < 1e-9, (t1, t2)

# Default argument is spin-1/2 and matches the explicit S=0.5 call.
assert abs(stat_mech_mf_tc_fn(z, J) - stat_mech_mf_tc_fn(z, J, 0.5)) < 1e-12
print("stat_mech_mf_tc_fn OK", Tc)
