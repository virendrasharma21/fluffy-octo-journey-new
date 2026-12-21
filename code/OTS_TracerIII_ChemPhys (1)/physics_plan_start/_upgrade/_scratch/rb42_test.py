# Tests run with: m (oracle), np, sp, math, const, integrate, and oracle globals
# (G, c, M_sun, k_B, h, hbar, m_e, N_A, ...) all in namespace.

# ---------------------------------------------------------------------------
# 1. Sackur-Tetrode entropy via quadrature for Z_1 + derivative for U
# ---------------------------------------------------------------------------
m_Ar = 39.948 * 1.6605390666e-27  # kg
T = 300.0
V = 0.0224
N = N_A
S = m.stat_mech_sackur_tetrode_fn(N, T, V, m_Ar)

# closed-form cross-check
lam = h / np.sqrt(2 * np.pi * m_Ar * k_B * T)
S_closed = N * k_B * (2.5 + np.log(V / (N * lam**3)))
assert abs(S - S_closed) / abs(S_closed) < 1e-3, (S, S_closed)
# proposed_check: S/(N k_B) ~ 18.6
assert abs(S / (N * k_B) - 18.6) < 0.5, S / (N * k_B)
print("PASS sackur_tetrode S/(Nk)=%.4f  S=%.4g J/K" % (S / (N * k_B), S))

# ---------------------------------------------------------------------------
# 2. Schottky peak temperature via root-find of dC/dx = 0
# ---------------------------------------------------------------------------
E_gap = 1e-21
T_peak = m.stat_mech_schottky_peak_temp(E_gap)
# recover x* = E/(k_B T_peak) ~ 2.3994
x_star = E_gap / (k_B * T_peak)
assert abs(x_star - 2.3994) < 1e-2, x_star
# proposed_check: T_peak ~ 30.2 K
assert abs(T_peak - 30.2) < 1.0, T_peak
# limiting cross-check vs hardcoded 2.4 constant
assert abs(T_peak - E_gap / (2.4 * k_B)) / T_peak < 3e-3, T_peak
print("PASS schottky x*=%.4f T_peak=%.3f K" % (x_star, T_peak))

# ---------------------------------------------------------------------------
# 3. Susceptibility from spatial integral of supplied G(r)
# ---------------------------------------------------------------------------
xi = 1e-9
G = lambda r: (1.0 / r) * np.exp(-r / xi)
chi = m.stat_mech_susceptibility_from_correlation(G, 300.0, dim=3)
chi_closed = 4 * np.pi * xi**2 / (k_B * 300.0)  # INT 4pi r^2 (1/r) e^{-r/xi} = 4 pi xi^2
assert abs(chi - chi_closed) / chi_closed < 1e-3, (chi, chi_closed)
# divergence as xi grows (approaching T_c): chi ~ xi^2
xi2 = 2e-9
G2 = lambda r: (1.0 / r) * np.exp(-r / xi2)
chi2 = m.stat_mech_susceptibility_from_correlation(G2, 300.0, dim=3)
assert chi2 > 3.5 * chi, (chi, chi2)  # ~4x for 2x xi
# backward-compatible scalar path
chi_scalar = m.stat_mech_susceptibility_from_correlation(4 * np.pi * xi**2, 300.0)
assert abs(chi_scalar - chi_closed) / chi_closed < 1e-12
print("PASS susceptibility chi=%.4g  (closed %.4g)" % (chi, chi_closed))

# ---------------------------------------------------------------------------
# 4. Degenerate electron pressure via Fermi-sea momentum integral
# ---------------------------------------------------------------------------
n_lo = 1e30
P_lo = m.white_dwarf_pressure_degenerate(n_lo, relativistic=True)
P_nr = (hbar**2 / (5 * m_e)) * (3 * np.pi**2)**(2.0 / 3) * n_lo**(5.0 / 3)
assert abs(P_lo - P_nr) / P_nr < 0.01, (P_lo, P_nr)  # non-rel match <1%
# ultra-relativistic scaling: P ~ n^(4/3) at high density (8^(4/3)=16).
# At deep ultra-rel densities the local exponent must approach 4/3, so the
# factor-8 pressure ratio must approach 16 from above (it is 8^(5/3)=32 in the
# non-rel limit). Probe two density decades and require monotone approach to 16.
n_a, n_b, n_c = 1e36, 8e36, 8e40  # x_F = p_F c / (m_e c^2) >> 1 at 1e40
r_lo = m.white_dwarf_pressure_degenerate(n_b) / m.white_dwarf_pressure_degenerate(n_a)
r_hi = m.white_dwarf_pressure_degenerate(8 * n_c) / m.white_dwarf_pressure_degenerate(n_c)
assert 16.0 < r_lo < 32.0, r_lo          # crossover regime: between n^(4/3) and n^(5/3)
assert abs(r_hi - 16.0) / 16.0 < 0.02, r_hi  # deep ultra-rel: ratio -> 8^(4/3)=16
ratio = r_hi
# non-rel mode also recovers closed form
P_nrmode = m.white_dwarf_pressure_degenerate(n_lo, relativistic=False)
assert abs(P_nrmode - P_nr) / P_nr < 1e-6, (P_nrmode, P_nr)
print("PASS degenerate_pressure P_lo=%.4g (nr %.4g) UR ratio=%.3f" % (P_lo, P_nr, ratio))

# ---------------------------------------------------------------------------
# 5. Onsager regression: differentiate correlation -> response
# ---------------------------------------------------------------------------
sigma2, tau, beta = 1.0, 1.0, 1.0
C_ou = lambda tt: sigma2 * np.exp(-tt / tau)
chi0 = m.onsager_regression_hypothesis(C_ou, beta, t=0.0, dt=1e-6)
chi1 = m.onsager_regression_hypothesis(C_ou, beta, t=1.0, dt=1e-6)
# chi(t) = beta sigma^2/tau e^{-t/tau}
assert abs(chi0 - 1.0) < 1e-3, chi0
assert abs(chi1 - 1.0 / np.e) < 1e-3, chi1
# backward-compatible scalar path (caller passes dC/dt directly)
chi_scalar2 = m.onsager_regression_hypothesis(-0.5, 2.0)
assert abs(chi_scalar2 - 1.0) < 1e-12, chi_scalar2
print("PASS onsager chi(0)=%.4f chi(1)=%.4f (1/e=%.4f)" % (chi0, chi1, 1 / np.e))

print("ALL RB42 TESTS PASSED")
