import numpy as np

# ---------------------------------------------------------------------------
# survival_probability_absorbing_boundary : 1D diffusion PDE with absorbing BC
# ---------------------------------------------------------------------------
def _erf_ref(x0, D, t, L):
    return float(special.erf((L - x0) / (2.0 * np.sqrt(D * t))))

# 1. Well-resolved regimes: PDE matches the erf method-of-images closed form.
cases = [(0.0, 1.0, 1.0, 1.0),
         (0.0, 1.0, 0.25, 1.0),
         (0.2, 2.0, 0.5, 1.5)]
for (x0, D, t, L) in cases:
    S = m.survival_probability_absorbing_boundary(x0, D, t, L)
    ref = _erf_ref(x0, D, t, L)
    assert 0.0 <= S <= 1.0, S
    assert abs(S - ref) < 5e-5, (x0, D, t, L, S, ref)

# 2. Proposed_check point t=0.01: erf(5) ~ 1.0, barely any absorption.
S_early = m.survival_probability_absorbing_boundary(0.0, 1.0, 0.01, 1.0)
assert S_early > 0.99, S_early

# 3. Mid-time value t=1 is ~0.5205 (erf(0.5)); tighten the headline number.
S1 = m.survival_probability_absorbing_boundary(0.0, 1.0, 1.0, 1.0)
assert abs(S1 - 0.5204998778) < 1e-4, S1

# 4. Monotone decay: survival decreases as time increases.
S_a = m.survival_probability_absorbing_boundary(0.0, 1.0, 0.2, 1.0)
S_b = m.survival_probability_absorbing_boundary(0.0, 1.0, 2.0, 1.0)
assert S_a > S_b, (S_a, S_b)

# 5. Starting closer to the absorbing boundary lowers survival at fixed t.
S_far = m.survival_probability_absorbing_boundary(0.0, 1.0, 0.5, 1.0)
S_near = m.survival_probability_absorbing_boundary(0.5, 1.0, 0.5, 1.0)
assert S_near < S_far, (S_near, S_far)

# 6. t=0 limit: full survival.
assert m.survival_probability_absorbing_boundary(0.0, 1.0, 0.0, 1.0) == 1.0
