# ---- mhd_anomalous_resistivity_estimate ----
# (1) Direct nu_eff path == proposed_check, and the two closed forms agree to machine precision.
n_e = 1e19
omega_pe = np.sqrt(n_e * e_charge**2 / (epsilon_0 * m_e))
nu_eff = 1e6
eta = m.mhd_anomalous_resistivity_estimate(omega_pe, nu_eff)
eta_closed = m_e * nu_eff / (n_e * e_charge**2)        # equivalent closed form
assert abs(eta - eta_closed) / eta_closed < 1e-12, (eta, eta_closed)
assert abs(eta - nu_eff / (epsilon_0 * omega_pe**2)) / eta < 1e-12
assert abs(eta - 3.549e-6) / 3.549e-6 < 2e-3, eta       # numeric magnitude check

# (2) Genuine spectrum-integral path: flat |E(k)|^2 = E0^2 on [0, k_De].
#     Then W = eps0*E0^2*k_De/2 (analytic value of the quad integral). Choose E0^2 so that
#     the dimensionless turbulence level W/(n_e k_B T_e) = target, giving nu_eff = target*omega_pe.
T_e = 1e6
v_th_e = np.sqrt(k_B * T_e / m_e)
k_De = omega_pe / v_th_e
target = 1e-5
W_target = target * n_e * k_B * T_e
E0_sq = W_target * 2.0 / (epsilon_0 * k_De)             # makes the flat-spectrum integral hit W_target
spec = lambda kk: E0_sq
eta_int = m.mhd_anomalous_resistivity_estimate(omega_pe, nu_eff=None, spectrum_func=spec,
                                               n_e=n_e, T_e=T_e)
nu_expected = target * omega_pe
eta_int_closed = nu_expected / (epsilon_0 * omega_pe**2)
assert abs(eta_int - eta_int_closed) / eta_int_closed < 1e-6, (eta_int, eta_int_closed)
# also equals m_e*nu_expected/(n_e e^2)
assert abs(eta_int - m_e * nu_expected / (n_e * e_charge**2)) / eta_int < 1e-6

# (3) Default k_max = k_De: integrating a flat spectrum with explicit k_max=k_De matches the default.
eta_def = m.mhd_anomalous_resistivity_estimate(omega_pe, spectrum_func=spec, n_e=n_e, T_e=T_e, k_max=k_De)
assert abs(eta_def - eta_int) / eta_int < 1e-9

print("rb16 mhd_anomalous_resistivity_estimate OK", eta, eta_int)
