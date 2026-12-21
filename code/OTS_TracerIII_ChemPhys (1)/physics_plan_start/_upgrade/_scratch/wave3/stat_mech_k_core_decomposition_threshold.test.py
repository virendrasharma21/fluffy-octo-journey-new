import math
# Proposed check: k=3 ER -> c_3 ~ 3.351 (discontinuous), k=2 -> c=1 (continuous).
c3 = stat_mech_k_core_decomposition_threshold(3)
assert abs(c3 - 3.3509) < 5e-3, c3

# Default argument (no-arg call) is k=3.
assert abs(stat_mech_k_core_decomposition_threshold() - c3) < 1e-12

# k=2 ordinary percolation onset is exactly c=1 (continuous transition).
c2 = stat_mech_k_core_decomposition_threshold(2)
assert abs(c2 - 1.0) < 1e-9, c2

# Higher k against the Pittel-Spencer-Wormald / Dorogovtsev-Goltsev-Mendes values.
expected = {4: 5.1486, 5: 6.7992, 6: 8.3649}
for k, cexp in expected.items():
    cv = stat_mech_k_core_decomposition_threshold(k)
    assert abs(cv - cexp) < 5e-3, (k, cv, cexp)

# Limiting / closed-form cross-check: at the k=3 threshold the order parameter Q*
# and core-fraction jump must satisfy the self-consistency Q* = P[Pois(c3 Q*) >= 2]
# and reproduce the known discontinuous jump ~ 0.268 in the core fraction.
from scipy import special, optimize
# recover Q* by solving the tangency directly as an independent check
m = 2  # k-1
def survive(lam):
    return special.gammainc(m, lam)
def pmf(j, lam):
    return math.exp(-lam) * lam**j / math.gamma(j + 1.0)
def tang(x):
    Q = min(max(abs(x[0]), 1e-9), 1.0); c = abs(x[1])
    return [survive(c*Q) - Q, c*pmf(m-1, c*Q) - 1.0]
xs = optimize.fsolve(tang, [0.5, 3.35])
Qs, cs = abs(xs[0]), abs(xs[1])
assert abs(cs - c3) < 1e-3, (cs, c3)
core_jump = special.gammainc(3, cs * Qs)  # P[Pois(cQ) >= 3]
assert abs(core_jump - 0.268) < 5e-3, core_jump
assert abs(Qs - 0.535) < 5e-3, Qs

# Monotonic: c_threshold increases with k.
seq = [stat_mech_k_core_decomposition_threshold(k) for k in (3, 4, 5, 6)]
assert all(seq[i] < seq[i+1] for i in range(len(seq)-1)), seq
print("stat_mech_k_core_decomposition_threshold OK", c3, core_jump)
