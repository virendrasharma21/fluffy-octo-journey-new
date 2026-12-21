# Test: absorption_cross_section_line (Lorentzian lineshape + sum-rule integral)
sig = m.absorption_cross_section_line

f_osc = 0.4162        # Lyman-alpha oscillator strength
nu0 = 2.466e15        # Hz (Ly-alpha)
gamma_nat = 6.27e8    # Hz (natural FWHM, ~A21)

# (1) Band-integrated cross-section equals the analytic sum-rule value, independent of gamma.
S = sig(f_osc, nu0, gamma_nat)
S_analytic = e_charge**2 * f_osc / (4.0 * epsilon_0 * m_e * c)   # = pi r_e c f_osc
assert np.isclose(S, S_analytic, rtol=1e-5), f"integrated cross-section: got {S}, expected {S_analytic}"

# Independent classical-electron-radius form: pi * r_e * c * f_osc
r_e = e_charge**2 / (4.0 * np.pi * epsilon_0 * m_e * c**2)
S_re = np.pi * r_e * c * f_osc
assert np.isclose(S, S_re, rtol=1e-5), f"pi r_e c form: got {S}, expected {S_re}"

# (2) Integral is independent of the linewidth gamma (Lorentzian is area-normalized).
S_wide = sig(f_osc, nu0, 10.0 * gamma_nat)
assert np.isclose(S_wide, S, rtol=1e-5), "integrated cross-section must not depend on gamma"

# (3) Peak value at line center scales as f_osc / gamma_nat.
prefactor = e_charge**2 / (4.0 * epsilon_0 * m_e * c)
peak = sig(f_osc, nu0, gamma_nat, nu_grid=np.array([nu0]))[0]
peak_expected = prefactor * f_osc * (2.0 / (np.pi * gamma_nat))
assert np.isclose(peak, peak_expected, rtol=1e-8), f"peak sigma: got {peak}, expected {peak_expected}"

# Halving gamma doubles the peak (with f fixed).
peak_half = sig(f_osc, nu0, gamma_nat / 2.0, nu_grid=np.array([nu0]))[0]
assert np.isclose(peak_half / peak, 2.0, rtol=1e-8), "peak must scale as 1/gamma"

# (4) Numerically integrating sigma(nu) over a wide grid recovers S (consistency of profile & integral).
nu = np.linspace(nu0 - 5e4 * gamma_nat, nu0 + 5e4 * gamma_nat, 4_000_001)
S_grid = integrate.trapezoid(sig(f_osc, nu0, gamma_nat, nu_grid=nu), nu)
assert np.isclose(S_grid, S, rtol=2e-3), f"grid integral {S_grid} vs S {S}"

print("PASS absorption_cross_section_line", S, S_analytic, peak)
