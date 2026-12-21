import numpy as np
alpha = const.alpha

# Subtraction condition: Pi_hat(0) = 0 exactly.
assert abs(m.qed_vacuum_polarization_oneloop(0.0)) < 1e-14

# Small-q^2 slope magnitude: |d Pi_hat/d(q^2/m^2)| -> alpha/(15 pi).
# (In this subtraction convention Pi_hat(q^2) = -(2a/pi) int x(1-x) ln[m^2/(m^2-x(1-x)q^2)],
#  so the slope is -alpha/(15 pi); the magnitude is the convention-independent leading term.)
r = 1e-5
slope = m.qed_vacuum_polarization_oneloop(r) / r
assert abs(abs(slope) - alpha/(15*np.pi)) / (alpha/(15*np.pi)) < 1e-3, f"slope {slope}"

# Independent fine-grid quadrature cross-check at a deep spacelike point.
rr = -10.0
xs = np.linspace(0.0, 1.0, 1_000_001)
ref = -(2*alpha/np.pi) * np.trapezoid(xs*(1-xs)*np.log(1.0/(1 - xs*(1-xs)*rr)), xs)
got = m.qed_vacuum_polarization_oneloop(rr)
assert abs(got - ref) < 1e-9, f"deep spacelike mismatch: {got} vs {ref}"

# Monotonicity: deeper spacelike (more negative q^2) -> larger |Pi_hat| (coupling runs).
v_deep = m.qed_vacuum_polarization_oneloop(-100.0)
v_shallow = m.qed_vacuum_polarization_oneloop(-1.0)
assert abs(v_deep) > abs(v_shallow) > 0.0, f"monotonicity failed: {v_deep} {v_shallow}"
print("qed_vacuum_polarization_oneloop OK", slope, got)
