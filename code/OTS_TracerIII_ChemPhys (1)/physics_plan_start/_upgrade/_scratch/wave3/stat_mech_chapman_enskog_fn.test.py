import numpy as np

kB = const.k

# 1) proposed_check: Argon hard sphere, m=6.63e-26 kg, sigma=3.4e-10 m, T=300 K.
val = m.stat_mech_chapman_enskog_fn(300.0, 6.63e-26, 3.4e-10)
closed = (5.0 / 16.0) * np.sqrt(np.pi * 6.63e-26 * kB * 300.0) / (np.pi * (3.4e-10) ** 2)
assert abs(val - closed) <= 1e-9 * abs(closed), (val, closed)
assert abs(val - 2.527e-5) <= 0.05e-5, val  # closed-form CE hard-sphere value ~2.5e-5 Pa s

# 2) Closed-form cross-check (hard sphere, Omega*=1) over a range of inputs.
for T, mm, sig in [(300.0, 6.63e-26, 3.4e-10), (500.0, 4.65e-26, 3.6e-10),
                   (200.0, 5.31e-26, 2.8e-10), (1000.0, 6.63e-26, 3.4e-10)]:
    got = m.stat_mech_chapman_enskog_fn(T, mm, sig)
    exp = (5.0 / 16.0) * np.sqrt(np.pi * mm * kB * T) / (np.pi * sig ** 2)
    assert abs(got - exp) <= 1e-8 * abs(exp), (T, mm, sig, got, exp)

# 3) Temperature scaling: mu ~ sqrt(T) for hard sphere.
m1 = m.stat_mech_chapman_enskog_fn(300.0, 6.63e-26, 3.4e-10)
m2 = m.stat_mech_chapman_enskog_fn(1200.0, 6.63e-26, 3.4e-10)
assert abs(m2 / m1 - 2.0) <= 1e-6, (m1, m2)  # T x4 -> mu x2

# 4) General-potential path runs and yields a positive, finite, correction-sized viscosity.
#    Use a soft repulsive inverse-power wall V(r) = eps*(sigma/r)^12 (purely repulsive).
eps = 120.0 * kB  # Argon-like well depth scale used as repulsion strength
sig = 3.4e-10
def Vrep(r):
    return eps * (sig / r) ** 12
mu_pot = m.stat_mech_chapman_enskog_fn(300.0, 6.63e-26, sig, potential=Vrep)
assert np.isfinite(mu_pot) and mu_pot > 0.0, mu_pot
# soft repulsion -> within a factor ~2 of the hard-sphere value (transport xsec same order)
mu_hs = m.stat_mech_chapman_enskog_fn(300.0, 6.63e-26, sig)
assert 0.3 * mu_hs < mu_pot < 3.0 * mu_hs, (mu_pot, mu_hs)

print("ok")
