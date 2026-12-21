import numpy as np

kB = const.k

# 1) proposed_check value: theta_E=300, T=300, N=1 matches closed form.
val = m.sm_einstein_solid_energy(300.0, 300.0, 1.0)
x = 300.0 / 300.0
closed = 3 * 1.0 * kB * 300.0 * (0.5 + 1.0 / (np.exp(x) - 1.0))
assert abs(val - closed) <= 1e-9 * abs(closed) + 1e-30, (val, closed)
assert abs(val - 1.3447e-20) <= 1e-23, val

# 2) Closed-form cross-check across a range of (T, theta_E, N).
for T, thE, N in [(300.0, 300.0, 1.0), (100.0, 428.0, 6.022e23), (50.0, 90.0, 3.0), (1000.0, 200.0, 2.0)]:
    got = m.sm_einstein_solid_energy(T, thE, N)
    xx = thE / T
    exp = 3 * N * kB * thE * (0.5 + 1.0 / (np.exp(xx) - 1.0))
    assert abs(got - exp) <= 1e-7 * abs(exp), (T, thE, N, got, exp)

# 3) Limiting case: high-T Dulong-Petit  U -> 3 N k_B T.
hi = m.sm_einstein_solid_energy(1.0e6, 10.0, 1.0)
dp = 3 * 1.0 * kB * 1.0e6
assert abs(hi - dp) <= 1e-4 * dp, (hi, dp)

# 4) Limiting case: low-T zero-point  U -> 3 N hbar w / 2 = 3 N k_B theta_E / 2.
lo = m.sm_einstein_solid_energy(1.0, 300.0, 1.0)
zp = 3 * 1.0 * kB * 300.0 / 2.0
assert abs(lo - zp) <= 1e-6 * zp, (lo, zp)

print("ok")
