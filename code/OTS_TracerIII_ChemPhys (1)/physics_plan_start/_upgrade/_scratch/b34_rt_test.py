import numpy as np

L = 60.0
zlo, zhi = -L/2, L/2
rho_h, rho_l = 2.0, 1.0
atwood = (rho_h-rho_l)/(rho_h+rho_l)
k = 1.0
g = 1.0

print("Atwood g*k*A =", g*k*atwood)
for w_trans in [0.5, 0.2, 0.1, 0.05]:
    def rho_p(z, w=w_trans):
        return 0.5*(rho_h+rho_l) + 0.5*(rho_h-rho_l)*np.tanh(z/w)
    def B0(z):
        return 0.0
    g2 = m.rayleigh_taylor_mhd_growth(rho_p, B0, k, g, (zlo, zhi), n_grid=1200)
    print(f"w_trans={w_trans}: gamma^2={g2:.5f}")

# magnetic stabilization with realistic tiny B near threshold
# threshold: (k B)^2/mu0 = g k (rho_h-rho_l)  -> B_thr = sqrt(mu0 g (rho_h-rho_l)/k)
B_thr = np.sqrt(m.mu_0 * g * (rho_h-rho_l) / k)
print("B_thr (factor-1 formula) =", B_thr)
def rho_s(z):
    return 0.5*(rho_h+rho_l) + 0.5*(rho_h-rho_l)*np.tanh(z/0.1)
for frac in [0.0, 0.5, 1.0, 1.5]:
    Bval = frac*B_thr
    def Bf(z, Bval=Bval):
        return Bval
    g2 = m.rayleigh_taylor_mhd_growth(rho_s, Bf, k, g, (zlo, zhi), n_grid=1200)
    mterm = (k*Bval)**2/m.mu_0
    print(f"B={Bval:.4e} (={frac}xthr): gamma^2={g2:.5f}  Mk-term={mterm:.4f}")
