from scipy import special as _sp

# --- cosmo_bao_scale ---
rs = m.cosmo_bao_scale()
assert abs(rs - 147.09) < 2.0, rs          # cross-check vs Planck measured 147.09 Mpc
assert 145.0 < rs < 148.0, rs
# higher Omega_b shrinks r_s (sound speed drops)
rs_hi = m.cosmo_bao_scale(Omega_b=0.06)
rs_lo = m.cosmo_bao_scale(Omega_b=0.04)
assert rs_hi < rs < rs_lo, (rs_hi, rs, rs_lo)

# --- cosmo_cmb_first_peak ---
l1 = m.cosmo_cmb_first_peak()
assert abs(l1 - 220.0) < 12.0, l1          # flat LCDM cross-check ~220
# open universe (Omega_L smaller -> Omega_k>0) raises l_1; closed lowers it
l1_open = m.cosmo_cmb_first_peak(Omega_L=0.6)
l1_closed = m.cosmo_cmb_first_peak(Omega_L=0.75)
assert l1_open > l1 > l1_closed, (l1_open, l1, l1_closed)

# --- cosmo_thermal_relic_xsec ---
sv = m.cosmo_thermal_relic_xsec()          # m=100 GeV, target 0.12
assert 1.5e-26 < sv < 3.5e-26, sv          # canonical thermal WIMP value ~2-3e-26
# generality: heavier WIMP needs (slightly) larger <sv>
sv_light = m.cosmo_thermal_relic_xsec(m_chi_GeV=10)
sv_heavy = m.cosmo_thermal_relic_xsec(m_chi_GeV=1000)
assert sv_light < sv < sv_heavy, (sv_light, sv, sv_heavy)
# consistency: feeding sv back through analytic wimp_relic_abundance is order 0.1
oh2_approx = m.wimp_relic_abundance(sv)
assert 0.05 < oh2_approx < 0.30, oh2_approx

# --- d_factor_decay ---
# uniform slab: rho=0.4 over [0, 8.5] -> 3.4
const_rho = lambda l: 0.4
D = m.d_factor_decay(const_rho, 0.0, 8.5)
assert abs(D - 3.4) < 1e-9, D
# zero profile -> 0
assert abs(m.d_factor_decay(lambda l: 0.0, 0.0, 10.0)) < 1e-12
# NFW profile along an offset LOS (impact parameter b), finite positive column
rho_s, r_s_nfw, b = 0.3, 20.0, 8.5
def nfw(l):
    r = np.sqrt(b**2 + l**2)
    x = r / r_s_nfw
    return rho_s / (x * (1 + x)**2)
D_nfw = m.d_factor_decay(nfw, -50.0, 50.0)
assert D_nfw > 0 and np.isfinite(D_nfw), D_nfw
# analytic cross-check of the NFW LOS integral via dense trapezoid
ll = np.linspace(-50.0, 50.0, 200001)
D_trap = np.trapezoid(nfw(ll), ll)
assert abs(D_nfw - D_trap) / D_trap < 1e-3, (D_nfw, D_trap)

# --- galaxy_two_point_correlation ---
# A physical scale-free spectrum P(k)=A k^{gamma-3} over an INERTIAL RANGE (smooth
# IR/UV cutoffs, as any real power spectrum has) reproduces xi ~ r^{-gamma}.
gamma = 1.77
n_exp = gamma - 3.0
A = 1.0
k_ir, k_uv = 1e-4, 1e2          # inertial range 1/k_uv=0.01 << r << 1/k_ir=1e4
P = lambda k: A * k**n_exp * np.exp(-(k / k_uv)**2) * np.exp(-(k_ir / k)**2)
xi_5 = m.galaxy_two_point_correlation(P, 5.0, k_min=1e-6, k_max=1e3, n_grid=6000)
xi_10 = m.galaxy_two_point_correlation(P, 10.0, k_min=1e-6, k_max=1e3, n_grid=6000)
xi_20 = m.galaxy_two_point_correlation(P, 20.0, k_min=1e-6, k_max=1e3, n_grid=6000)
# slope check: xi(r1)/xi(r2) = (r1/r2)^{-gamma}
assert abs((xi_5 / xi_10) - 2.0**gamma) / 2.0**gamma < 0.01, (xi_5 / xi_10, 2.0**gamma)
assert abs((xi_10 / xi_20) - 2.0**gamma) / 2.0**gamma < 0.01, (xi_10 / xi_20, 2.0**gamma)
# absolute closed-form cross-check: xi(r) = (A/(2 pi^2)) Gamma(gamma-1) sin(pi(gamma-1)/2) r^{-gamma}
closed10 = (A / (2 * np.pi**2)) * _sp.gamma(gamma - 1.0) * np.sin(np.pi * (gamma - 1.0) / 2.0) * 10.0**(-gamma)
assert abs(xi_10 - closed10) / abs(closed10) < 0.01, (xi_10, closed10)
# positive correlation on small scales
assert xi_5 > xi_10 > xi_20 > 0
print("PART2_OK")
