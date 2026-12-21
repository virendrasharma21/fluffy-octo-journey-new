# Test: chapman_enskog_viscosity
# Honest Chapman-Enskog viscosity with the LJ reduced collision integral Omega^(2,2)*(T*)
# computed from the classical scattering integral. Checks: hard-sphere closed form (N2),
# backward-compatible Omega_star override, and LJ argon at T*=1 -> Omega^(2,2)* ~ 1.59.
import warnings
warnings.filterwarnings("ignore")
f = m.chapman_enskog_viscosity
k_B = m.k_B

# --- Hard-sphere N2 limit (epsilon_well=None) -> Omega*=1, closed form ~1.79e-5 Pa s ---
T = 300.0; m_N2 = 4.65e-26; sigma = 3.7e-10
mu_hs = f(T, m_N2, sigma)                      # default: no epsilon -> hard sphere
mu_closed = (5.0/16.0) * np.sqrt(np.pi * m_N2 * k_B * T) / (np.pi * sigma**2 * 1.0)
assert abs(mu_hs - mu_closed) / mu_closed < 1e-12, "default must equal hard-sphere closed form"
assert abs(mu_hs - 1.79e-5) < 1.0e-6, f"mu_hs={mu_hs}, expected ~1.79e-5"

# --- Backward-compatible explicit Omega_star override reproduces old behaviour ---
mu_ov = f(T, m_N2, sigma, Omega_star=1.0)
assert abs(mu_ov - mu_closed) / mu_closed < 1e-12, "Omega_star=1 override must match closed form"
mu_ov2 = f(T, m_N2, sigma, Omega_star=1.5)
assert abs(mu_ov2 - mu_closed / 1.5) / (mu_closed / 1.5) < 1e-12, "Omega_star scales mu as 1/Omega"

# --- LJ argon at T* = 1: back out Omega^(2,2)* from the computed viscosity ---
eps_Ar = 119.8 * k_B          # well depth (K -> J)
sigma_Ar = 3.405e-10
m_Ar = 6.63e-26
T_Ar = 1.0 * 119.8            # so T* = k_B T / eps = 1
mu_lj = f(T_Ar, m_Ar, sigma_Ar, epsilon_well=eps_Ar, potential='LJ')
# Omega = (5/16) sqrt(pi m k_B T) / (pi sigma^2 mu)
Omega_lj = (5.0/16.0) * np.sqrt(np.pi * m_Ar * k_B * T_Ar) / (np.pi * sigma_Ar**2 * mu_lj)
assert 1.45 < Omega_lj < 1.72, f"LJ Omega^(2,2)*(T*=1)={Omega_lj}, expected ~1.59"
# LJ viscosity must be SMALLER than the hard-sphere (Omega*=1) value at this T*
mu_lj_hs = (5.0/16.0) * np.sqrt(np.pi * m_Ar * k_B * T_Ar) / (np.pi * sigma_Ar**2 * 1.0)
assert mu_lj < mu_lj_hs, "attractive LJ raises Omega* above 1, lowering mu vs hard sphere"

# --- Monotonic: Omega^(2,2)* decreases toward 1 as T* grows (high-energy -> hard-sphere-like) ---
T_hi = 50.0 * 119.8           # T* = 50
mu_hi = f(T_hi, m_Ar, sigma_Ar, epsilon_well=eps_Ar, potential='LJ')
Omega_hi = (5.0/16.0) * np.sqrt(np.pi * m_Ar * k_B * T_hi) / (np.pi * sigma_Ar**2 * mu_hi)
assert Omega_hi < Omega_lj, f"Omega* should fall with T*: Omega(T*=50)={Omega_hi} < Omega(T*=1)={Omega_lj}"

print("OK chapman_enskog_viscosity: mu_hs=%.4e Omega_LJ(T*=1)=%.4f Omega(T*=50)=%.4f" % (mu_hs, Omega_lj, Omega_hi))
