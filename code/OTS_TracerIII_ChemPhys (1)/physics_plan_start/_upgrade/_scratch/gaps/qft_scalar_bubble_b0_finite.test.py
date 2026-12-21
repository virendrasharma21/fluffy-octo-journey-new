import numpy as np
f = qft_scalar_bubble_b0_finite

# (1) Equal-mass, zero momentum: B0_fin(0, m, m) = -ln(m^2/mu^2).
m = 2.0
assert abs(f(0.0, m, m, mu=1.0) - (-np.log(m**2 / 1.0))) < 1e-9

# (2) Distinct masses, zero momentum closed form:
#     B0_fin(0, m1, m2) = 1 - (m1^2 ln(m1^2/mu^2) - m2^2 ln(m2^2/mu^2))/(m1^2 - m2^2).
m1, m2, mu = 2.0, 1.0, 1.0
closed = 1.0 - (m1**2 * np.log(m1**2 / mu**2) - m2**2 * np.log(m2**2 / mu**2)) / (m1**2 - m2**2)
assert abs(f(0.0, m1, m2, mu) - closed) < 1e-8, (f(0.0, m1, m2, mu), closed)

# (3) mu-scaling: B0_fin(p2,m1,m2,mu) - B0_fin(p2,m1,m2,1) = +ln(mu^2)
#     because of the -ln(Delta/mu^2) = -ln Delta + ln mu^2 structure.
d = f(0.0, m1, m2, 3.0) - f(0.0, m1, m2, 1.0)
assert abs(d - np.log(3.0**2)) < 1e-8, d

# (4) Symmetry under m1<->m2 at any p2 (Delta symmetric under x->1-x with masses swapped).
assert abs(f(-1.0, 1.3, 2.7) - f(-1.0, 2.7, 1.3)) < 1e-8

# (5) Spacelike (p2<0) result is real and finite; deep-spacelike grows logarithmically.
b_lo = f(-1.0, 1.0, 1.0)
b_hi = f(-100.0, 1.0, 1.0)
assert np.isfinite(b_lo) and np.isfinite(b_hi)
assert b_hi < b_lo  # -ln(Delta) more negative as |p2| grows

print("B0_fin(0,2,2)=%.5f  B0_fin(0,2,1)=%.5f (closed %.5f)" % (f(0,2,2), f(0,2,1), closed))
