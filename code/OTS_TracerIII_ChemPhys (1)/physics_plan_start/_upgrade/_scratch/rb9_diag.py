import numpy as np
from scipy import integrate
from scipy import constants as const
alpha = const.alpha
mec2 = 0.51099895
def fermi(Z, E0):
    W0 = E0/mec2+1.0
    def F(W):
        p = np.sqrt(max(W*W-1, 0))
        if p <= 0:
            return 1.0
        eta = alpha*Z*W/p
        x = 2*np.pi*eta
        if abs(x) < 1e-12:
            return 1.0
        return x/(1-np.exp(-x))
    def ig(W):
        p = np.sqrt(max(W*W-1, 0))
        return F(W)*W*p*(W0-W)**2
    f, _ = integrate.quad(ig, 1.0, W0, limit=200)
    return f, W0
for Z, E0, t in [(14, 5.0, 7000.0), (0, 5.0, 1.0), (9, 1.81, 122.0), (11, 3.0, 0.0)]:
    f, W0 = fermi(Z, E0)
    print("Z=%d E0=%.2f W0=%.3f f=%.2f Sargent_W0^5/30=%.2f ft=%.1f" % (Z, E0, W0, f, W0**5/30, f*t))
