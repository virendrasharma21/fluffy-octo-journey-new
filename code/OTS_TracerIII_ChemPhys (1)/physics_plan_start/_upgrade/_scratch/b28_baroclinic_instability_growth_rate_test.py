# Test: Eady baroclinic instability growth rate via QG eigenvalue solve.
f = 1e-4
N = 1e-2
Lam = 2e-3
H = 1e4

# --- proposed_check: maximizing over wavenumber recovers sigma_max = 0.3098*f*|dU/dz|/N
sig_max = m.baroclinic_instability_growth_rate(f, N, Lam, H)
expected = 0.3098 * f * Lam / N
assert abs(sig_max - expected) < 1e-3 * expected, (sig_max, expected)
# and it is close to the classic 0.31 prefactor (within ~0.1%)
assert abs(sig_max - 0.31 * f * Lam / N) < 2e-3 * (0.31 * f * Lam / N), sig_max

# --- the most-unstable nondimensional wavenumber alpha = k*N*H/f sits near 1.606.
#     Recover the optimal k by scanning sigma(k) and confirm alpha_peak ~ 1.606.
ks = np.linspace(1e-7, 4e-5, 4000)
sigs = np.array([m.baroclinic_instability_growth_rate(f, N, Lam, H, k=kk) for kk in ks])
k_peak = ks[int(np.argmax(sigs))]
alpha_peak = k_peak * N * H / f
assert abs(alpha_peak - 1.606) < 0.02, alpha_peak
assert abs(sigs.max() - expected) < 2e-3 * expected, sigs.max()

# --- closed-form cross-check at a fixed wavenumber (alpha = 1.0).
import math
alpha = 1.0
k1 = alpha * f / (N * H)
a2 = 0.5 * alpha
D = (a2 - math.tanh(a2)) * (a2 - 1.0 / math.tanh(a2))
sig_closed = (f * Lam / N) * math.sqrt(-D)  # D<0 in unstable band
sig_num = m.baroclinic_instability_growth_rate(f, N, Lam, H, k=k1)
assert abs(sig_num - sig_closed) < 1e-9 * sig_closed + 1e-18, (sig_num, sig_closed)
assert abs(sig_closed - 5.021366e-6) < 1e-9, sig_closed  # numeric anchor

# --- limiting cases: sigma -> 0 as k -> 0, and beyond the short-wave cutoff
#     alpha_c ~ 2.399 (where a/2 = coth(a/2)) modes are stable -> sigma = 0.
assert m.baroclinic_instability_growth_rate(f, N, Lam, H, k=0.0) == 0.0
alpha_stable = 3.0
k_stable = alpha_stable * f / (N * H)
assert m.baroclinic_instability_growth_rate(f, N, Lam, H, k=k_stable) < 1e-12

# --- linear scaling in f, |dU/dz| and inverse in N for the max-growth value.
s2 = m.baroclinic_instability_growth_rate(2 * f, N, Lam, H)
assert abs(s2 - 2 * sig_max) < 1e-3 * 2 * sig_max, (s2, sig_max)
s3 = m.baroclinic_instability_growth_rate(f, 2 * N, Lam, H)
assert abs(s3 - 0.5 * sig_max) < 1e-3 * 0.5 * sig_max, (s3, sig_max)

# --- sign/abs robustness: negative shear and negative f give same magnitude.
assert abs(m.baroclinic_instability_growth_rate(-f, N, -Lam, H) - sig_max) < 1e-9 * sig_max

print("eady checks ok: sig_max=%.6e alpha_peak=%.4f" % (sig_max, alpha_peak))
