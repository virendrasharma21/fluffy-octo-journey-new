import numpy as np

kB = const.k
hb = const.hbar

# 1) proposed_check: T=300, omega=1e13, N=1 matches closed form to 1e-9.
val = m.sm_free_energy_qho(300.0, 1.0e13, 1.0)
a = hb * 1.0e13 / (kB * 300.0)
closed = 1.0 * kB * 300.0 * np.log(2.0 * np.sinh(a / 2.0))
assert abs(val - closed) <= 1e-9 * abs(closed), (val, closed)

# 2) Closed-form cross-check across a range of (T, omega, N).
for T, w, N in [(300.0, 1.0e13, 1.0), (50.0, 5.0e13, 1.0),
                (1000.0, 1.0e12, 6.022e23), (200.0, 2.0e14, 100.0)]:
    got = m.sm_free_energy_qho(T, w, N)
    aa = hb * w / (kB * T)
    exp = N * kB * T * np.log(2.0 * np.sinh(aa / 2.0))
    assert abs(got - exp) <= 1e-8 * abs(exp), (T, w, N, got, exp)

# 3) Limiting case: low-T -> zero-point free energy F -> N hbar omega / 2.
lo = m.sm_free_energy_qho(1.0, 1.0e13, 1.0)
zp = 1.0 * hb * 1.0e13 / 2.0
assert abs(lo - zp) <= 1e-6 * zp, (lo, zp)

print("ok")
