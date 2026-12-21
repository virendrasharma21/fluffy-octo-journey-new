import numpy as np
from scipy import integrate, special

gamma = 1.77
n_exp = gamma - 3.0
A = 1.0
# tapered power law: power-law over an inertial range, smooth cutoffs far outside probed r
k_ir, k_uv = 1e-4, 1e2
def P(k):
    return A * k**n_exp * np.exp(-(k/k_uv)**2) * np.exp(-(k_ir/k)**2)

def xi(r, k_min=1e-6, k_max=1e3, lim=6000):
    f = lambda k: k * P(k)
    val, err = integrate.quad(f, k_min, k_max, weight='sin', wvar=r, limit=lim)
    return val/(2*np.pi**2*r), err

def closed(r):
    return (A/(2*np.pi**2))*special.gamma(gamma-1.0)*np.sin(np.pi*(gamma-1.0)/2.0)*r**(-gamma)

# probe separations well inside inertial range: 1/k_uv=0.01 << r << 1/k_ir=1e4
for r in [2.0,5.0,10.0,20.0,50.0]:
    v,err = xi(r); c = closed(r)
    print(f"r={r:5.1f} xi={v:.6e} closed={c:.6e} ratio={v/c:.5f} err={err:.1e}")
v2,_=xi(2); v5,_=xi(5); v10,_=xi(10); v20,_=xi(20)
print(f"slope 2/5={v2/v5:.4f} (exact {(2/5.)**-gamma:.4f})")
print(f"slope 5/10={v5/v10:.4f} (exact {2**gamma:.4f})")
print(f"slope 10/20={v10/v20:.4f} (exact {2**gamma:.4f})")
