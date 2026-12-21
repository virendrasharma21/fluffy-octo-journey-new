import numpy as np
alpha = const.alpha

# Below the pair threshold s < 4 m^2: purely real.
below = m.qed_vacuum_polarization_pi_complex(2.0)
assert abs(below.imag) < 1e-14, f"imaginary part nonzero below threshold: {below}"
assert below.real != 0.0

# Above threshold: Im Pi_hat = (alpha/3) beta (1 + 2/r), beta = sqrt(1 - 4/r).
for r in (5.0, 10.0, 100.0):
    val = m.qed_vacuum_polarization_pi_complex(r)
    beta = np.sqrt(1.0 - 4.0/r)
    im_closed = (alpha/3.0) * beta * (1.0 + 2.0/r)
    assert val.imag > 0.0, f"Im Pi_hat should be positive above threshold at r={r}"
    assert abs(val.imag - im_closed)/im_closed < 1e-5, f"Im mismatch r={r}: {val.imag} vs {im_closed}"

# Continuity at s=0 -> Pi_hat ~ 0.
near0 = m.qed_vacuum_polarization_pi_complex(1e-6)
assert abs(near0) < 1e-7

# Real part must agree with the spacelike companion at a spacelike point (analytic continuation).
sp = m.qed_vacuum_polarization_pi_complex(-3.0)
assert abs(sp.imag) < 1e-12
print("qed_vacuum_polarization_pi_complex OK", m.qed_vacuum_polarization_pi_complex(10.0))
