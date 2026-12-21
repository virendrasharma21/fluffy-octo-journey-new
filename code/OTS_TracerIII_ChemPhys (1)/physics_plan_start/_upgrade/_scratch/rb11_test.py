from scipy.integrate import quad as _quad
from scipy.special import gamma as _cgamma

ln2 = math.log(2.0)

# ---- 1. bateman_equations_two_decay: solve_ivp matches closed-form Bateman ----
l1, l2 = ln2 / 8.0, ln2 / 4.0
t = 8.0
N2_ivp = bateman_equations_two_decay(1000.0, l1, l2, t)
N2_cf = 1000.0 * l1 / (l2 - l1) * (math.exp(-l1 * t) - math.exp(-l2 * t))
assert abs(N2_ivp - N2_cf) < 1e-6, (N2_ivp, N2_cf)
assert abs(N2_cf - 250.0) < 1e-6, N2_cf  # analytic value = 250
# limiting case: at t=0 daughter abundance is 0
assert abs(bateman_equations_two_decay(1000.0, l1, l2, 0.0)) < 1e-9
# longer time: daughter eventually decays toward 0 (t -> large)
assert bateman_equations_two_decay(1000.0, l1, l2, 200.0) < N2_ivp

# ---- 2. beta_decay_spectrum_fermi: Fermi integral + Z=0 reduction + Coulomb enhancement ----
mec2 = const.m_e * const.c**2 / (const.e * 1.0e6)
# Z=0 pointwise reproduces old shape
def old_shape(E, Q):
    if E <= 0.0 or E >= Q:
        return 0.0
    pc = math.sqrt(E * (E + 2.0 * mec2))
    return pc * (E + mec2) * (Q - E) ** 2
assert abs(beta_decay_spectrum_fermi(0.3, 1.0, Z=0) - old_shape(0.3, 1.0)) < 1e-9
# endpoints vanish
assert beta_decay_spectrum_fermi(0.0, 1.0, Z=0) == 0.0
assert beta_decay_spectrum_fermi(1.0, 1.0, Z=0) == 0.0
# mode='rate', Z=0 equals analytic phase-space integral
f_rate = beta_decay_spectrum_fermi(0.0, 1.0, Z=0, mode='rate')
f_ref, _ = _quad(lambda E: old_shape(E, 1.0), 0.0, 1.0, limit=200)
assert abs(f_rate - f_ref) / abs(f_ref) < 1e-6, (f_rate, f_ref)
# Coulomb-corrected beta- (Z=20) enhances low-E intensity relative to Z=0 (eta>0 -> F>1)
lowE = 0.05
F_ratio = beta_decay_spectrum_fermi(lowE, 1.0, Z=20, beta_minus=True) / old_shape(lowE, 1.0)
assert F_ratio > 1.0, F_ratio

# ---- 3. coulomb_excitation_probability: sudden limit closed form ----
# sudden limit (omega_fi=0): integral dt/(b^2+v^2 t^2)^{3/2} = 2/(b^2 v) exactly.
Z1, Z2, Elab = 20.0, 50.0, 100.0
B_E2, b = 0.05, 2.0e-14
A_proj = 12.0
P_sudden = coulomb_excitation_probability(Z1, Z2, Elab, B_E2=B_E2, omega_fi=0.0,
                                          b_impact=b, A_proj=A_proj)
e2 = const.e**2 / (4.0 * math.pi * const.epsilon_0)
m_proj = A_proj * const.m_p
v = math.sqrt(2.0 * Elab * 1.0e6 * const.e / m_proj)
Q_E2 = math.sqrt(B_E2) * const.e * 1.0e-28
pref = Z1 * e2 * Q_E2 / const.hbar
P_closed = (pref * (2.0 / (b * b * v))) ** 2
assert abs(P_sudden - P_closed) / P_closed < 1e-5, (P_sudden, P_closed)
# adiabatic limit: large omega_fi*b/v -> strong suppression relative to sudden
P_adiab = coulomb_excitation_probability(Z1, Z2, Elab, B_E2=B_E2, omega_fi=5.0e22,
                                         b_impact=b, A_proj=A_proj)
assert P_adiab < 1e-3 * P_sudden, (P_adiab, P_sudden)

# ---- 4. delbruck_scattering_cross_section: forward value + Z^4, omega^2 scaling ----
r_e = const.e**2 / (4.0 * math.pi * const.epsilon_0 * const.m_e * const.c**2)
mec2_MeV = const.m_e * const.c**2 / (const.e * 1.0e6)
def fwd(Z, E):
    x = E / mec2_MeV
    return (Z * const.alpha)**4 * r_e**2 * x**2
d0 = delbruck_scattering_cross_section(82, 1.0, theta=0.0)
assert abs(d0 - fwd(82, 1.0)) / fwd(82, 1.0) < 1e-9, (d0, fwd(82, 1.0))
# Z^4: Z=164 vs 82 -> 16x (forward differential)
r_Z = delbruck_scattering_cross_section(164, 1.0) / delbruck_scattering_cross_section(82, 1.0)
assert abs(r_Z - 16.0) < 1e-6, r_Z
# omega^2: E=2 vs 1 MeV -> 4x
r_w = delbruck_scattering_cross_section(82, 2.0) / delbruck_scattering_cross_section(82, 1.0)
assert abs(r_w - 4.0) < 1e-6, r_w
# total mode integrates angular distribution; positive and same scaling
tot1 = delbruck_scattering_cross_section(82, 1.0, mode='total')
tot2 = delbruck_scattering_cross_section(164, 1.0, mode='total')
assert tot1 > 0.0 and abs(tot2 / tot1 - 16.0) < 1e-6

# ---- 5. euler_heisenberg_photon_photon: omega^6 + closed-form coefficient via integral ----
def eh_closed(E_eV):
    mec2_eV = const.m_e * const.c**2 / const.e
    x = E_eV / mec2_eV
    return (973.0 / (10125.0 * math.pi)) * const.alpha**2 * r_e**2 * x**6
s5 = euler_heisenberg_photon_photon(5.0)
assert abs(s5 - eh_closed(5.0)) / eh_closed(5.0) < 1e-9, (s5, eh_closed(5.0))
assert 1e-66 < s5 < 1e-64, s5  # ~1e-65 m^2 at 5 eV
# omega^6 scaling: E=10 vs 1 eV -> 1e6x
r6 = euler_heisenberg_photon_photon(10.0) / euler_heisenberg_photon_photon(1.0)
assert abs(r6 - 1.0e6) / 1.0e6 < 1e-6, r6

print("ALL_RB11_OK")
