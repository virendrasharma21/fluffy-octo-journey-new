import numpy as np
from scipy import integrate, optimize
k_B = 1.380649e-23

def P2(x):
    return 0.5 * (3.0 * x**2 - 1.0)

def F_of_S(S, U, T):
    mm = U * S / (k_B * T)
    num = integrate.quad(lambda x: P2(x) * np.exp(mm * P2(x)), 0.0, 1.0)[0]
    den = integrate.quad(lambda x: np.exp(mm * P2(x)), 0.0, 1.0)[0]
    return num / den

def free_energy(S, U, T):
    mm = U * S / (k_B * T)
    Z = integrate.quad(lambda x: np.exp(mm * P2(x)), 0.0, 1.0)[0]
    return 0.5 * U * S**2 - k_B * T * np.log(Z)

def all_roots(U, T):
    g = lambda S: S - F_of_S(S, U, T)
    grid = np.linspace(1e-3, 0.9995, 400)
    vals = np.array([g(s) for s in grid])
    roots = []
    for i in range(len(grid) - 1):
        if vals[i] * vals[i + 1] < 0.0:
            roots.append(optimize.brentq(g, grid[i], grid[i + 1]))
    return roots

U = 1e-20
print("=== largest root + free-energy comparison ===")
for ratio in [4.30, 4.40, 4.49, 4.541, 4.55, 4.60, 4.70, 4.80, 4.90, 5.0, 6.0, 10.0, 30.0]:
    T = U / (k_B * ratio)
    roots = all_roots(U, T)
    if not roots:
        print(f"ratio={ratio:.3f}  NO ordered root")
        continue
    S_stable = max(roots)  # largest root = stable nematic branch
    f0 = free_energy(0.0, U, T)
    fS = free_energy(S_stable, U, T)
    print(f"ratio={ratio:.3f}  roots={[round(r,4) for r in roots]}  S_stab={S_stable:.4f}  df/kT={(fS-f0)/(k_B*T):+.6f}  ordered_wins={fS<f0}")
