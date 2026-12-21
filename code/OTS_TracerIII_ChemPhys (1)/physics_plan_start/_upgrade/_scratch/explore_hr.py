import numpy as np
from scipy.optimize import brentq

# Main-sequence L-T relation derived from L=4 pi R^2 sigma T^4 + M-L + M-R relations.
# Solar normalization: T_sun=5772 K, L=Lsun at M=Msun, R=Rsun.
# M-L: L/Lsun = (M/Msun)^a  (a~3.5)
# M-R: R/Rsun = (M/Msun)^xi (xi~0.8 for low-mass MS, ~0.6 upper). Use xi=0.8.
# L = 4 pi R^2 sigma T^4 -> L/Lsun = (R/Rsun)^2 (T/Tsun)^4
# Combine: (M/Msun)^a = (M/Msun)^{2 xi} (T/Tsun)^4
#  => (M/Msun)^{a-2 xi} = (T/Tsun)^4
#  => M/Msun = (T/Tsun)^{4/(a-2 xi)}
#  => L/Lsun = (M/Msun)^a = (T/Tsun)^{4a/(a-2 xi)}
# slope in log: d log L / d log T = 4a/(a-2 xi)
Tsun = 5772.0
a = 3.5
xi = 0.8
slope = 4*a/(a-2*xi)
print("a=3.5, xi=0.8 -> slope =", slope)   # want ~ 8 near solar (CLAUDE: a approx 8)

def logL_of_T(T, a=3.5, xi=0.8):
    s = 4*a/(a-2*xi)
    return s*np.log10(T/Tsun)

for T in [5772, 10000, 3500, 30000]:
    print(f"T={T}: log10(L/Lsun) = {logL_of_T(T):.3f}")

# proposed_check: T=5772 -> ~0 (yes, exactly 0). T=10000 -> ~1.5
print("\ncheck T=10000:", logL_of_T(10000))
# slope ~8 means log10(10000/5772)=0.2386 *8.18 = 1.95 ... too high. Try matching 1.5:
# want slope*0.2386=1.5 -> slope=6.29. slope=4a/(a-2xi). With a=3.5: 14/(3.5-2xi)=6.29 -> 3.5-2xi=2.226 -> xi=0.637
for xi_t in [0.637, 0.7, 0.75, 0.8]:
    s=4*a/(a-2*xi_t); print(f"xi={xi_t}: slope={s:.3f}, logL(10000)={s*np.log10(10000/Tsun):.3f}")
