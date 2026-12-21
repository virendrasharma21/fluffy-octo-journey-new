import numpy as np
from scipy import integrate, special

gamma = 1.77
n_exp = gamma - 3.0
A = 1.0
P = lambda k: A * k**n_exp

def xi(r, k_min, k_max, lim=4000):
    f = lambda k: k * P(k)
    val, err = integrate.quad(f, k_min, k_max, weight='sin', wvar=r, limit=lim)
    return val / (2*np.pi**2*r), err

def closed(r):
    return (A/(2*np.pi**2))*special.gamma(gamma-1.0)*np.sin(np.pi*(gamma-1.0)/2.0)*r**(-gamma)

for (kmin, kmax) in [(1e-4,1e3),(1e-5,1e4),(1e-6,1e5),(1e-7,1e6)]:
    print(f"--- k in [{kmin:.0e},{kmax:.0e}] ---")
    for r in [5.0,10.0,20.0]:
        v,err = xi(r,kmin,kmax)
        c = closed(r)
        print(f"  r={r:5.1f} xi={v:.6e} closed={c:.6e} ratio={v/c:.5f} err={err:.2e}")
    v5,_=xi(5,kmin,kmax); v10,_=xi(10,kmin,kmax); v20,_=xi(20,kmin,kmax)
    print(f"  slope 5/10={v5/v10:.4f} 10/20={v10/v20:.4f} (exact {2**gamma:.4f})")