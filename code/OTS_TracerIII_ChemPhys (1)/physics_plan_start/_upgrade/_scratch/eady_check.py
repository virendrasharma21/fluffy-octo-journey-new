import numpy as np
from scipy import optimize

# Nondim growth: ghat(alpha) = sigma * N / (f * |Lambda|)
# = sqrt( -(alpha/2 - tanh(alpha/2)) * (alpha/2 - coth(alpha/2)) ) when product < 0
def ghat(alpha):
    a2 = alpha / 2.0
    t = np.tanh(a2)
    cth = 1.0 / np.tanh(a2)
    prod = (a2 - t) * (a2 - cth)
    return np.sqrt(-prod) if prod < 0 else 0.0

alphas = np.linspace(0.01, 3.0, 2000)
g = np.array([ghat(a) for a in alphas])
imax = np.argmax(g)
print("grid peak ghat =", g[imax], "at alpha =", alphas[imax])

res = optimize.minimize_scalar(lambda a: -ghat(a), bounds=(0.5, 2.4), method='bounded')
print("refined peak ghat =", -res.fun, "at alpha =", res.x)

# short-wave cutoff: a/2 = coth(a/2)
def f_cut(a):
    a2 = a / 2.0
    return a2 - 1.0 / np.tanh(a2)
ac = optimize.brentq(f_cut, 1.0, 3.0)
print("short-wave cutoff alpha_c =", ac)

# Also confirm small-alpha and beyond-cutoff -> 0
print("ghat(0.05) =", ghat(0.05), " ghat(2.5) =", ghat(2.5))
