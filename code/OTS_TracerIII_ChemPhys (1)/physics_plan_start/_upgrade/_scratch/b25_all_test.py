import numpy as np, sympy as sp, math

Msun = 1.98892e30
AU = 1.495978707e11
Rsun = 6.957e8
c = m.c
G = m.G
hbar = m.hbar

# ---------- 1. gr_hawking_evaporation_mass ----------
alpha = hbar * c**4 / (15360 * math.pi * G**2)
M0, t = 1e12, 1e9
got = m.gr_hawking_evaporation_mass(M0, t)
closed = (M0**3 - 3 * alpha * t)**(1.0 / 3.0)
assert abs(got - closed) / closed < 1e-7, (got, closed)
# fully evaporated past lifetime -> 0
t_evap = m.black_hole_evaporation_time(M0)
assert m.gr_hawking_evaporation_mass(M0, 2 * t_evap) == 0.0
# n_species scaling: 2 species evaporate faster
assert m.gr_hawking_evaporation_mass(M0, t, n_species=2.0) < got
print('hawking ok', got)

# ---------- 2. gr_israel_junction ----------
t_, r_, th_, ph_ = sp.symbols('t r theta phi', positive=True)
M_s = sp.symbols('M_s', positive=True)
coords = [t_, r_, th_, ph_]
f_ext = 1 - 2 * G * M_s / (c**2 * r_)
g_plus = sp.diag(-f_ext, 1 / f_ext, r_**2, r_**2 * sp.sin(th_)**2)
g_minus = sp.diag(sp.Integer(-1), sp.Integer(1), r_**2, r_**2 * sp.sin(th_)**2)
Rval = 1e9
pt = {r_: Rval, th_: math.pi / 2, M_s: Msun}
S = m.gr_israel_junction(g_plus, g_minus, coords, pt)
sigma = -S[0, 0] / c**2
sigma_exp = -(c**2 / (4 * math.pi * G * Rval)) * (math.sqrt(1 - 2 * G * Msun / (c**2 * Rval)) - 1)
assert abs(sigma - sigma_exp) / sigma_exp < 1e-6, (sigma, sigma_exp)
assert sigma > 0
# vacuum: identical metrics -> S = 0
S0 = m.gr_israel_junction(g_plus, g_plus, coords, pt)
assert np.max(np.abs(S0)) < 1e-3
print('israel ok', sigma, sigma_exp)

# ---------- 3. gr_ppn_shapiro_delay ----------
dt = m.gr_ppn_shapiro_delay(Msun, AU, AU, Rsun, gamma=1.0)
# closed form with exact integral endpoints
l1 = math.sqrt(AU**2 - Rsun**2)
closed_sh = (1 + 1.0) * G * Msun / c**3 * math.log((l1 + AU) * (l1 + AU) / Rsun**2)
assert abs(dt - closed_sh) / closed_sh < 1e-6, (dt, closed_sh)
assert abs(dt - 1.195e-4) / 1.195e-4 < 0.05, dt
# gamma scaling: gamma=0 halves the delay
assert abs(m.gr_ppn_shapiro_delay(Msun, AU, AU, Rsun, gamma=0.0) - dt / 2) / (dt / 2) < 1e-9
print('shapiro ok', dt)

# ---------- 4. gw_number_of_cycles ----------
Mc = 1.2 * Msun
N_inf = m.gw_number_of_cycles(10.0, Mc, f_high=1e12)   # near-infinite upper cutoff
closed_N = (1.0 / (32 * math.pi**(8.0 / 3.0))) * (G * Mc / c**3)**(-5.0 / 3.0) * 10.0**(-5.0 / 3.0)
assert abs(N_inf - closed_N) / closed_N < 1e-4, (N_inf, closed_N)
N_def = m.gw_number_of_cycles(10.0, Mc)                # default ISCO cutoff
assert 1e3 < N_def < 1e5, N_def
assert N_def < N_inf                                   # finite cutoff -> fewer cycles
print('gw cycles ok', N_def, N_inf, closed_N)

# ---------- 5. kerr_isco_retrograde ----------
def bardeen(astar, sgn):
    Z1 = 1 + (1 - astar**2)**(1/3) * ((1 + astar)**(1/3) + (1 - astar)**(1/3))
    Z2 = math.sqrt(3 * astar**2 + Z1**2)
    return 3 + Z2 - sgn * math.sqrt((3 - Z1) * (3 + Z1 + 2 * Z2))
assert abs(m.kerr_isco_retrograde(0.0) - 6.0) < 1e-5
assert abs(m.kerr_isco_retrograde(1.0) - 9.0) < 1e-4
assert abs(m.kerr_isco_retrograde(0.5) - bardeen(0.5, +1)) < 1e-4
assert abs(m.kerr_isco_retrograde(0.9) - bardeen(0.9, +1)) < 1e-4
# prograde branch
assert abs(m.kerr_isco_retrograde(1.0, prograde=True) - 1.0) < 0.1
assert abs(m.kerr_isco_retrograde(0.5, prograde=True) - bardeen(0.5, -1)) < 1e-4
# monotonic increasing in a* (retrograde)
assert m.kerr_isco_retrograde(0.9) > m.kerr_isco_retrograde(0.5) > m.kerr_isco_retrograde(0.0)
print('kerr isco ok', m.kerr_isco_retrograde(0.5), m.kerr_isco_retrograde(1.0))

# ---------- 6. killing_vector_energy ----------
rE = sp.symbols('r', positive=True)
r_s_sym = 2 * G * M_s / c**2
g_schw = sp.diag(-(1 - r_s_sym / rE), 1 / (1 - r_s_sym / rE), rE**2, rE**2 * sp.sin(th_)**2)
r_val = 4 * G * Msun / c**2
cv = {rE: r_val, th_: math.pi / 2, M_s: Msun}
p_t = 1.7
E = m.killing_vector_energy(g_schw, [1.0, 0.0, 0.0, 0.0], [p_t, 0.0, 0.0, 0.0], cv)
g_tt = -(1 - (2 * G * Msun / c**2) / r_val)
E_cross = -g_tt * p_t                          # = (1-r_s/r) p^t = 0.5 p^t
assert abs(E - E_cross) < 1e-9, (E, E_cross)
assert abs(E - 0.5 * p_t) < 1e-9, E            # r=4GM/c^2 -> 1-r_s/r = 1-2/4 = 0.5
print('killing ok', E, E_cross)

# ---------- 7. ppn_perihelion_precession ----------
a_merc = 5.79e10; e_merc = 0.2056
dphi = m.ppn_perihelion_precession(1.0, 1.0, Msun, a_merc, e_merc)
closed_pp = 6 * math.pi * G * Msun / (a_merc * (1 - e_merc**2) * c**2) * (2 + 2 * 1.0 - 1.0) / 3
assert abs(dphi - closed_pp) / closed_pp < 1e-3, (dphi, closed_pp)   # leading-order agreement
assert abs(dphi - 5.02e-7) / 5.02e-7 < 0.05, dphi
# small-eccentricity weak field reproduces 6 pi GM/(a c^2)
a2 = 5.79e10; e2 = 1e-4
dphi2 = m.ppn_perihelion_precession(1.0, 1.0, Msun, a2, e2)
weak = 6 * math.pi * G * Msun / (a2 * c**2)
assert abs(dphi2 - weak) / weak < 1e-3, (dphi2, weak)
print('precession ok', dphi, closed_pp)

# ---------- 8/9. schwarzschild metric components ----------
r10 = 10 * (2 * G * Msun / c**2)
gtt = m.schwarzschild_metric_component_gtt(Msun, r10)
grr = m.schwarzschild_metric_component_grr(Msun, r10)
assert abs(gtt - (-0.9)) < 1e-9, gtt
assert abs(grr - (1.0 / 0.9)) < 1e-9, grr
assert abs(gtt * grr - (-1.0)) < 1e-12, gtt * grr      # Schwarzschild relation g_tt g_rr = -1
# component agrees with old scalar formula at several radii
for rr in [3e9, 7e9, 5e10]:
    r_s = 2 * G * Msun / c**2
    assert abs(m.schwarzschild_metric_component_gtt(Msun, rr) - (-(1 - r_s / rr))) < 1e-9
    assert abs(m.schwarzschild_metric_component_grr(Msun, rr) - (1.0 / (1 - r_s / rr))) < 1e-9
print('schwarzschild components ok', gtt, grr)

print('ALL CHECKS PASSED')
