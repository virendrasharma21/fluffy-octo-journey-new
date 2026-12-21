# ---- cmb_lensing_potential ----
# Thin screen: constant potential Phi0 over a narrow shell [chi_l, chi_l+dl], chi_s behind it.
chi_s = 14000.0  # Mpc (units arbitrary, consistent with chi)
chi_l = 7000.0
dl = 10.0
Phi0 = 1e-5

def Phi_screen(chi):
    return Phi0 if (chi_l <= chi <= chi_l + dl) else 0.0

psi = m.cmb_lensing_potential(Phi_screen, chi_s, n_grid=2000, break_points=[chi_l, chi_l + dl])
# analytic single-screen: psi ~ -2*Phi0*(chi_s - chi_l)/(chi_l*chi_s)*dl evaluated at shell midpoint
chi_mid = chi_l + dl / 2
psi_analytic = -2.0 * Phi0 * (chi_s - chi_mid) / (chi_mid * chi_s) * dl
assert abs(psi - psi_analytic) < abs(psi_analytic) * 1e-3, (psi, psi_analytic)

# zero potential -> zero
assert abs(m.cmb_lensing_potential(lambda chi: 0.0, chi_s)) < 1e-20

# constant potential everywhere: psi = -2*Phi0/chi_s * integral_0^chi_s (chi_s-chi)/chi dchi diverges at 0,
# so use a regular smooth field that grows linearly: closed-form sanity via fine numpy quadrature
def Phi_lin(chi):
    return 1e-6 * (chi / chi_s)  # ~ chi, kills the 1/chi singularity

psi_lin = m.cmb_lensing_potential(Phi_lin, chi_s, n_grid=2000)
import numpy as np
cg = np.linspace(chi_s * 1e-9, chi_s, 400000)
integ = -2.0 * (1e-6 * (cg / chi_s)) * (chi_s - cg) / (cg * chi_s)
psi_ref = np.trapezoid(integ, cg)
assert abs(psi_lin - psi_ref) < abs(psi_ref) * 1e-3, (psi_lin, psi_ref)
print("cmb_lensing_potential OK", psi, psi_analytic)

# ---- cosmo_distance_modulus ----
mu = m.cosmo_distance_modulus(0.1, H0=70.0, Omega_m=0.3, Omega_L=0.7)
assert abs(mu - 38.3) < 0.3, mu  # proposed_check ~38.4
mu1 = m.cosmo_distance_modulus(1.0, H0=70.0, Omega_m=0.3, Omega_L=0.7)
assert 43.8 < mu1 < 44.5, mu1  # proposed_check ~44.1
# low-z cross-check vs Hubble law + distance_modulus(d_L in Mpc)
from scipy import constants as const
z = 1e-3
mu_lo = m.cosmo_distance_modulus(z, H0=70.0, Omega_m=0.3, Omega_L=0.7)
H0_SI = 70.0 * 1e3 / const.parsec / 1e6
dL_lo_Mpc = (const.c * z / H0_SI) / (const.parsec * 1e6)  # c z / H0 in Mpc (low-z)
mu_lo_ref = m.distance_modulus(dL_lo_Mpc)
assert abs(mu_lo - mu_lo_ref) < 0.01, (mu_lo, mu_lo_ref)
print("cosmo_distance_modulus OK", mu, mu1)

# ---- nfw_enclosed_mass ----
import numpy as np
rho_s, r_s = 1e-21, 3e19
M = m.nfw_enclosed_mass(rho_s, r_s, r_s)
M_closed = 4 * np.pi * rho_s * r_s**3 * (np.log(2) - 0.5)
assert abs(M - M_closed) < abs(M_closed) * 1e-4, (M, M_closed)
# another radius
r2 = 5 * r_s
M2 = m.nfw_enclosed_mass(rho_s, r_s, r2)
x = r2 / r_s
M2_closed = 4 * np.pi * rho_s * r_s**3 * (np.log(1 + x) - x / (1 + x))
assert abs(M2 - M2_closed) < abs(M2_closed) * 1e-4, (M2, M2_closed)
# consistency with the existing nfw_rotation_curve (uses same closed form)
vc = m.nfw_rotation_curve(rho_s, r_s, r2)
vc_ref = np.sqrt(const.G * M2 / r2)
assert abs(vc - vc_ref) < abs(vc_ref) * 1e-3, (vc, vc_ref)
print("nfw_enclosed_mass OK", M, M_closed)
