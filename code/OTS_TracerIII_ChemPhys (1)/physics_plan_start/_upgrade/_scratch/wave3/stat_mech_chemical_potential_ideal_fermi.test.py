# ---- stat_mech_chemical_potential_ideal_fermi ----
# Real calculus: particle-number conservation N(mu,T)=N(E_F,0) via root-find on a
# Fermi-Dirac integral.  Cross-check vs the Sommerfeld low-T expansion.
import numpy as np

E_F = 5.0 * eV  # a typical metallic Fermi energy in joules

# (1) Low T: k_B T / E_F = 0.05 -> Sommerfeld mu/E_F = 1 - (pi^2/12) tau^2
tau = 0.05
T = tau * E_F / k_B
mu = m.stat_mech_chemical_potential_ideal_fermi(E_F, T)
sommerfeld = E_F * (1.0 - np.pi**2 / 12.0 * tau**2)
assert abs(mu / E_F - 0.997944) < 1e-3, (mu / E_F)
assert abs(mu - sommerfeld) < abs(sommerfeld) * 1e-4, (mu, sommerfeld)

# (2) High-ish T: tau = 0.5 -> full integral well below the expansion (breakdown).
tau2 = 0.5
T2 = tau2 * E_F / k_B
mu2 = m.stat_mech_chemical_potential_ideal_fermi(E_F, T2)
sommerfeld2 = E_F * (1.0 - np.pi**2 / 12.0 * tau2**2)  # ~0.7944 E_F (expansion)
assert mu2 / E_F < 0.86, (mu2 / E_F)        # genuinely depressed by the real integral
assert mu2 / E_F < sommerfeld2 / E_F, (mu2 / E_F, sommerfeld2 / E_F)
assert 0.70 < mu2 / E_F < 0.85, (mu2 / E_F)

# (3) T -> 0 limit recovers the Fermi energy exactly.
mu0 = m.stat_mech_chemical_potential_ideal_fermi(E_F, 1e-6)
assert abs(mu0 - E_F) < E_F * 1e-3, (mu0, E_F)

# (4) Independent direct check of number conservation at the returned mu (tau=0.05),
#     using the same dimensionless DOS integral with a=1/2.
from scipy import integrate
a = 0.5
mu_t = mu / E_F
def occ(eps):
    x = (eps - mu_t) / tau
    return eps**a / (np.exp(np.clip(x, -700, 700)) + 1.0)
N_at_mu, _ = integrate.quad(occ, 0.0, mu_t + 60 * tau + 40, limit=200)
assert abs(N_at_mu - 1.0 / (a + 1.0)) < 1e-6, (N_at_mu, 1.0 / (a + 1.0))

print("stat_mech_chemical_potential_ideal_fermi OK", mu / E_F, mu2 / E_F)
