# Test cm_lindhard_dielectric_function: the zero-T Fermi-sea integral must reproduce the
# INDEPENDENT closed-form static Lindhard function epsilon(q,0)=1+(kappa^2/q^2) F(q/2kF),
# the Thomas-Fermi long-wavelength limit, and the Drude/plasmon high-frequency limit.
import numpy as np

f = m.cm_lindhard_dielectric_function
hbar = m.hbar
m_e = m.m_e
e_charge = m.e_charge
epsilon_0 = m.epsilon_0

n = 8.5e28                                   # ~ copper conduction-electron density (m^-3)
kF = (3.0 * np.pi**2 * n)**(1.0 / 3.0)
EF = hbar**2 * kF**2 / (2.0 * m_e)
gEF = m_e * kF / (np.pi**2 * hbar**2)        # free-electron DOS at E_F
kappa2 = e_charge**2 * gEF / epsilon_0       # Thomas-Fermi screening wavevector^2


def F_lindhard(x):                           # closed-form Lindhard correction factor
    return 0.5 + (1.0 - x**2) / (4.0 * x) * np.log(abs((1.0 + x) / (1.0 - x)))


# (1) Static epsilon(q,0) vs closed-form 1 + (kappa^2/q^2) F(q/2kF) at several q.
#     Must be > 1 (screening), with vanishing imaginary part (no static Landau damping).
for qfac in (0.3, 0.6, 1.2):
    q = qfac * kF
    eps = f(q, 0.0, n, eta_frac=1e-5)
    x = q / (2.0 * kF)
    eps_cf = 1.0 + (kappa2 / q**2) * F_lindhard(x)
    rel = abs(eps.real - eps_cf) / eps_cf
    assert eps.real > 1.0, f"static eps must exceed 1 (screening) at q/kF={qfac}: {eps.real}"
    assert rel < 2e-3, f"static eps off at q/kF={qfac}: {eps.real} vs {eps_cf} (rel {rel:.2e})"
    assert abs(eps.imag) < 1e-2 * eps.real, f"static Im should ~0 at q/kF={qfac}: {eps.imag}"

# (2) Thomas-Fermi long-wavelength limit: as q->0, F->1 so epsilon(q,0) ~ 1 + kappa^2/q^2 (>> 1).
q_small = 0.05 * kF
eps0 = f(q_small, 0.0, n, eta_frac=1e-5).real
tf = 1.0 + kappa2 / q_small**2
assert eps0 > 1.0, f"Thomas-Fermi static eps must exceed 1: {eps0}"
assert abs(eps0 - tf) / tf < 5e-3, f"Thomas-Fermi limit off: {eps0} vs {tf}"

# Cross-check the TF screening wavevector against the live oracle's screening length.
lam_TF = m.thomas_fermi_screening_length(n)
# oracle uses kappa^2 = 1/lambda^2 = (3 n e^2)/(2 eps_0 E_F) = e^2 g(E_F)/eps_0 (same DOS)
assert abs(1.0 / lam_TF**2 - kappa2) / kappa2 < 1e-9, "kappa^2 mismatch vs oracle screening length"

# (3) High-frequency (plasmon) limit: omega >> q v_F -> Re epsilon ~ 1 - omega_p^2/omega^2.
omega_p = np.sqrt(n * e_charge**2 / (epsilon_0 * m_e))
q_hi = 0.02 * kF
for fac in (3.0, 5.0):
    om = fac * omega_p
    eps_hi = f(q_hi, om, n, eta_frac=1e-5).real
    drude = 1.0 - omega_p**2 / om**2
    assert abs(eps_hi - drude) / abs(drude) < 1e-2, f"high-freq eps off: {eps_hi} vs {drude}"

# (4) Direct check that chi0 = (1 - eps) q^2 eps_0 / e^2 reproduces the exact static Lindhard
#     chi0 = -g(E_F) F(x) (sign: chi0 < 0, polarizability of the electron gas).
q = 0.6 * kF
eps = f(q, 0.0, n, eta_frac=1e-6)
chi0_num = (1.0 - eps.real) * q**2 * epsilon_0 / e_charge**2
chi0_cf = -gEF * F_lindhard(q / (2.0 * kF))
assert chi0_num < 0.0, f"Lindhard chi0 must be negative: {chi0_num}"
assert abs(chi0_num - chi0_cf) / abs(chi0_cf) < 1e-3, f"chi0 off: {chi0_num} vs {chi0_cf}"

eps_show = f(0.6 * kF, 0.0, n, eta_frac=1e-5).real
eps_hi_show = f(q_hi, 3.0 * omega_p, n, eta_frac=1e-5).real
print("Lindhard static eps(0.6kF) =", round(eps_show, 4),
      "| TF limit eps(0.05kF) =", round(eps0, 2),
      "| high-w eps =", round(eps_hi_show, 5),
      "(Drude", round(1.0 - omega_p**2 / (3.0 * omega_p)**2, 5), ")")
