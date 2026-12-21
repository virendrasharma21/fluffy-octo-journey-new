import numpy as np
from scipy import optimize

def sigma_of_alpha_via_roots(alpha, f, N, Lam, H):
    """Solve the Eady quadratic for complex phase speed c via numpy.roots,
    return growth sigma = k * Im(c), k = alpha*f/(N*H)."""
    a2 = alpha / 2.0
    t = np.tanh(a2)
    cth = 1.0 / np.tanh(a2)
    D = (a2 - t) * (a2 - cth)
    LH = Lam * H
    # quadratic c^2 - (Lam H) c + (Lam^2 H^2/4 - Lam^2 H^2/alpha^2 * D) = 0
    coeffs = [1.0, -LH, (LH**2) / 4.0 - (LH**2) / (alpha**2) * D]
    roots = np.roots(coeffs)
    ci = np.max(np.abs(np.imag(roots)))
    k = alpha * f / (N * H)
    return k * ci

# pick physical-ish params
f = 1e-4; N = 1e-2; Lam = 2e-3; H = 1e4
ghat_closed = lambda a: (np.sqrt(-((a/2 - np.tanh(a/2))*(a/2 - 1/np.tanh(a/2))))
                         if (a/2 - np.tanh(a/2))*(a/2 - 1/np.tanh(a/2)) < 0 else 0.0)

for a in [0.5, 1.0, 1.606, 2.0, 2.3]:
    s_roots = sigma_of_alpha_via_roots(a, f, N, Lam, H)
    s_closed = (f * Lam / N) * ghat_closed(a)
    print(f"alpha={a:5.3f}  roots={s_roots:.6e}  closed={s_closed:.6e}  rel.diff={abs(s_roots-s_closed)/s_closed:.2e}")

# maximize over alpha (scan k via alpha)
res = optimize.minimize_scalar(lambda a: -sigma_of_alpha_via_roots(a, f, N, Lam, H),
                               bounds=(0.3, 2.39), method='bounded')
sig_max = -res.fun
print("sigma_max (roots) =", sig_max, " at alpha =", res.x)
print("0.3098*f*Lam/N    =", 0.3098 * f * Lam / N)
print("old 0.31*f*Lam/N  =", 0.31 * f * Lam / N)
print("rel diff vs 0.3098:", abs(sig_max - 0.3098*f*Lam/N)/(0.3098*f*Lam/N))