# ---- beta_decay_spectrum_fermi ----
m_e_c2 = const.m_e * const.c**2 / (const.e * 1.0e6)  # MeV
Q = 1.0

# Z=0: endpoints vanish, interior positive
assert m.beta_decay_spectrum_fermi(0.0, Q, 0) == 0.0
assert abs(m.beta_decay_spectrum_fermi(Q, Q, 0)) < 1e-12
mid = m.beta_decay_spectrum_fermi(0.5, Q, 0)
assert mid > 0.0, mid

# Z=0 spectrum reproduces the OLD bare shape exactly
def old_shape(E, Q):
    if E <= 0.0 or E >= Q:
        return 0.0
    p_c = np.sqrt(E * (E + 2.0 * m_e_c2))
    return p_c * (E + m_e_c2) * (Q - E)**2
for E in (0.1, 0.3, 0.5, 0.7, 0.9):
    assert abs(m.beta_decay_spectrum_fermi(E, Q, 0) - old_shape(E, Q)) < 1e-9, E

# Z=0 Fermi integral equals direct quad of the bare shape
f0 = m.beta_decay_spectrum_fermi(0.0, Q, 0, mode='rate')
f0_ref, _ = integrate.quad(lambda E: old_shape(E, Q), 0.0, Q, limit=300)
assert abs(f0 - f0_ref) / f0_ref < 1e-6, (f0, f0_ref)

# Z=20 beta-: Coulomb function F>1 at low E -> low-energy intensity ENHANCED vs Z=0.
E_low = 0.05
N_low_Z0 = m.beta_decay_spectrum_fermi(E_low, Q, 0)
N_low_Z20 = m.beta_decay_spectrum_fermi(E_low, Q, 20, A=48)
ratio_low = N_low_Z20 / N_low_Z0    # = F(20, E_low) > 1
assert ratio_low > 1.5, ratio_low

# enhancement is larger at low E than at high E (Coulomb pile-up at threshold)
E_hi = 0.8
ratio_hi = (m.beta_decay_spectrum_fermi(E_hi, Q, 20, A=48)
            / m.beta_decay_spectrum_fermi(E_hi, Q, 0))
assert ratio_low > ratio_hi, (ratio_low, ratio_hi)

# Fermi integral for Z=20 (beta-) is enhanced relative to Z=0
f20 = m.beta_decay_spectrum_fermi(0.0, Q, 20, mode='rate', A=48)
assert f20 > f0, (f20, f0)

# F itself: at small alpha*Z it should be close to 1 (continuity to Z=0)
N_tiny = m.beta_decay_spectrum_fermi(0.5, Q, 1, A=3)
assert abs(N_tiny / old_shape(0.5, Q) - 1.0) < 0.5, N_tiny
print("g2 ok", f0, f20, ratio_low, ratio_hi)
