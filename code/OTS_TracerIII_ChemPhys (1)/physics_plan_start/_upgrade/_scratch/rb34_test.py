import numpy as np

# ---- budding_transition ----
# c0=0: any R -> 8*pi*kappa; kappa=1e-19 -> 2.51e-18 J
E1 = m.budding_transition(1e-19)
assert abs(E1 - 8 * np.pi * 1e-19) / (8 * np.pi * 1e-19) < 1e-6, E1
assert abs(E1 - 2.513e-18) / 2.513e-18 < 1e-3, E1
# scale invariance: two different R give same E
Ea = m.budding_transition(1e-19, R=2.0)
Eb = m.budding_transition(1e-19, R=5e-7)
assert abs(Ea - Eb) / Ea < 1e-6, (Ea, Eb)
# nonzero c0 breaks R-independence
Ec1 = m.budding_transition(1e-19, R=1.0, c0=0.5)
Ec2 = m.budding_transition(1e-19, R=2.0, c0=0.5)
assert abs(Ec1 - Ec2) / Ec1 > 1e-3, (Ec1, Ec2)

# ---- depletion_interaction_ao ----
Rc, Rp, np_, T = 1e-6, 5e-8, 1e21, 300.0
# h=0 contact -> matches -n_p kT pi (Rc+Rp)^2 (2 Rp/3)
W0 = m.depletion_interaction_ao(Rc, Rp, np_, T, 0.0)
W0_closed = -np_ * k_B * T * np.pi * (Rc + Rp) ** 2 * (2 * Rp / 3)
assert abs(W0 - W0_closed) / abs(W0_closed) < 1e-6, (W0, W0_closed)
# h >= 2*Rp -> 0
assert m.depletion_interaction_ao(Rc, Rp, np_, T, 2 * Rp) == 0.0
assert m.depletion_interaction_ao(Rc, Rp, np_, T, 3 * Rp) == 0.0
# monotonic rise to 0 over [0, 2Rp] (W negative, magnitude decreasing)
hs = np.linspace(0, 2 * Rp, 6)[:-1]
Ws = [m.depletion_interaction_ao(Rc, Rp, np_, T, hh) for hh in hs]
assert all(Ws[i + 1] > Ws[i] for i in range(len(Ws) - 1)), Ws
# cross-check the integrated-overlap closed form at intermediate h:
# V_overlap(h) = pi*Reff^2*(2*Rp/3)*(1 - h/(2*Rp))^3
hmid = Rp
Reffm = Rc + Rp
W_closed_mid = -np_ * k_B * T * np.pi * Reffm ** 2 * (2 * Rp / 3) * (1 - hmid / (2 * Rp)) ** 3
Wmid = m.depletion_interaction_ao(Rc, Rp, np_, T, hmid)
assert abs(Wmid - W_closed_mid) / abs(W_closed_mid) < 1e-6, (Wmid, W_closed_mid)

# ---- kratky_porod_wlc ----
lp, L = 5e-8, 1e-5
R2 = m.kratky_porod_wlc(lp, L)
R2_closed = 2 * lp * L * (1 - (lp / L) * (1 - np.exp(-L / lp)))
assert abs(R2 - R2_closed) / R2_closed < 1e-6, (R2, R2_closed)
assert abs(R2 - 1e-12) / 1e-12 < 0.1, R2
# L>>lp -> 2 lp L (random coil)
Rrc = m.kratky_porod_wlc(1e-9, 1e-5)
assert abs(Rrc - 2 * 1e-9 * 1e-5) / (2 * 1e-9 * 1e-5) < 1e-3, Rrc
# L<<lp -> L^2 (rigid rod)
Rrod = m.kratky_porod_wlc(1e-3, 1e-8)
assert abs(Rrod - (1e-8) ** 2) / (1e-8) ** 2 < 1e-3, Rrod

# ---- membrane_fluctuation_spectrum ----
kap, Tm, q = 1e-19, 300.0, 1e6
# sigma=0 spectrum recovers kT/(kappa q^4)
S0 = m.membrane_fluctuation_spectrum(kap, Tm, q)
assert abs(S0 - k_B * Tm / (kap * q ** 4)) / (k_B * Tm / (kap * q ** 4)) < 1e-9, S0
# with tension the spectrum includes sigma q^2 -> smaller amplitude
S_t = m.membrane_fluctuation_spectrum(kap, Tm, q, sigma_tension=1e-6)
assert S_t < S0, (S_t, S0)
assert abs(S_t - k_B * Tm / (kap * q ** 4 + 1e-6 * q ** 2)) / S_t < 1e-9, S_t
# integrated <h^2> matches analytic log formula
sig = 1e-6
qmin = 2 * np.pi / 10e-6
qmax = 2 * np.pi / 5e-9
A = (2 * np.pi / qmin) ** 2
h2 = m.membrane_fluctuation_spectrum(kap, Tm, q, sigma_tension=sig,
                                     return_rms=True, q_min=qmin, q_max=qmax, area=A)
h2_closed = A * k_B * Tm / (4 * np.pi * sig) * np.log(
    (qmax ** 2 * (kap * qmin ** 2 + sig)) / (qmin ** 2 * (kap * qmax ** 2 + sig)))
assert abs(h2 - h2_closed) / abs(h2_closed) < 1e-6, (h2, h2_closed)

# ---- nematic_defect_core_energy ----
EL = m.nematic_defect_core_energy(1e-11, 1, 1e-5, 1e-9)
EL_closed = np.pi * 1e-11 * 1 ** 2 * np.log(1e-5 / 1e-9)
assert abs(EL - EL_closed) / EL_closed < 1e-6, (EL, EL_closed)
assert abs(EL - 2.9e-10) / 2.9e-10 < 0.05, EL
# R=r_c -> 0 (+E_core)
EL0 = m.nematic_defect_core_energy(1e-11, 1, 1e-6, 1e-6, E_core=1e-12)
assert abs(EL0 - 1e-12) < 1e-18, EL0
# half-integer defect s=1/2 -> quarter energy of s=1
EL_half = m.nematic_defect_core_energy(1e-11, 0.5, 1e-5, 1e-9)
assert abs(EL_half - 0.25 * EL) / EL_half < 1e-6, (EL_half, EL)

print("ALL_TESTS_PASSED")
