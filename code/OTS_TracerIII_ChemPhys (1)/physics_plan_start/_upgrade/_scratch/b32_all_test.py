# ---- string_tension_qcd ----
# Cornell slope path: V(r) = -0.5/r + 0.18 r  -> dV/dr at r=5 = 0.18 + 0.5/25 = 0.20
V = lambda r: -0.5 / r + 0.18 * r
slope = m.string_tension_qcd(V_of_r=V, r_large=5.0)
assert abs(slope - 0.20) < 1e-6, slope
# large-r limit: slope -> linear coefficient 0.18 as r -> inf (Coulomb term dies)
assert abs(m.string_tension_qcd(V_of_r=V, r_large=1e6) - 0.18) < 1e-6
# literal fallback path: 0.44 GeV/fm / 0.197327 = 2.2298 GeV^2
assert abs(m.string_tension_qcd() - 2.2298012943) < 1e-6, m.string_tension_qcd()
# linearity of slope extraction on a pure-linear potential
assert abs(m.string_tension_qcd(V_of_r=lambda r: 0.9 * r, r_large=3.0) - 0.9) < 1e-6

# ---- thomson_scattering_cross_section ----
sig = m.thomson_scattering_cross_section()
r_e = const.physical_constants['classical electron radius'][0]
closed = (8 * np.pi / 3) * r_e**2
# proposed_check value ~ 6.652e-29 m^2 and exact closed form (8pi/3)r_e^2
assert abs(sig - closed) / closed < 1e-7, (sig, closed)
assert abs(sig - 6.652458705e-29) / 6.652458705e-29 < 1e-7, sig
# Klein-Nishina differential form at low energy -> Thomson limit (use the oracle's KN func)
kn_diff = lambda th: m.klein_nishina_cross_section(1.0e-3 * m.eV, th)  # 1 meV photon: deep Thomson regime
sig_kn = m.thomson_scattering_cross_section(diff_xsec_func=kn_diff)
assert abs(sig_kn - closed) / closed < 1e-3, (sig_kn, closed)
# high-energy KN total falls below Thomson (sanity of integral on a non-trivial integrand)
kn_hi = lambda th: m.klein_nishina_cross_section(10.0 * m.m_e * m.c**2, th)
sig_hi = m.thomson_scattering_cross_section(diff_xsec_func=kn_hi)
assert sig_hi < 0.3 * closed, sig_hi

# ---- transition_radiation_threshold ----
gamma = 1000.0
omega_p = 30.0 * m.eV / m.hbar
W = m.transition_radiation_threshold(gamma, omega_p, n_interfaces=1)
W_closed = (m.alpha_fs / 3.0) * gamma * m.hbar * omega_p  # closed form (alpha/3) gamma hbar omega_p
assert abs(W - W_closed) / W_closed < 1e-6, (W, W_closed)
# numerical value ~ 73 eV per interface (proposed_check intent; note: stated "70 keV" is off by 1000x)
W_eV = W / m.eV
assert abs(W_eV - 73.0) < 1.0, W_eV
# default omega_p (30 eV) matches the explicit call
assert abs(m.transition_radiation_threshold(gamma) - W) / W < 1e-9
# linear scaling in gamma and in n_interfaces
W2 = m.transition_radiation_threshold(2000.0, omega_p, n_interfaces=1)
assert abs(W2 / W - 2.0) < 1e-9, W2 / W
W3 = m.transition_radiation_threshold(gamma, omega_p, n_interfaces=5)
assert abs(W3 / W - 5.0) < 1e-9, W3 / W

print("all assertions passed")
