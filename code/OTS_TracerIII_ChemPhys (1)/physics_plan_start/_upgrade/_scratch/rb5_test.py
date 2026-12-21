# Tests run with oracle globals (G, c, M_sun, R_sun, AU, ...) in namespace, plus m, np, sp, math, const, integrate.

# ---- 1. gr_ppn_shapiro_delay: quadrature must match the log closed form ----
M, b, r1, r2 = M_sun, R_sun, AU, AU
dt = gr_ppn_shapiro_delay(M, r1, r2, b, gamma=1.0)
# Honest integrand is (1+gamma)(GM/c^3)*2/r; integral of 2/sqrt(b^2+l^2) over [-l1,l2]
# = 2*ln((r1+l1)(r2+l2)/b^2). Closed form = (1+gamma)*2GM/c^3 * ln((r1+l1)(r2+l2)/b^2).
l1 = np.sqrt(r1**2 - b**2); l2 = np.sqrt(r2**2 - b**2)
closed = (1.0 + 1.0) * G * M / c**3 * 2.0 * np.log((r1 + l1) * (r2 + l2) / b**2)
assert abs(dt - closed) / abs(closed) < 1e-6, (dt, closed)
# textbook one-way superior-conjunction delay ~2.4e-4 s for these inputs
assert 1e-4 < dt < 5e-4, dt
# gamma=0 (no light bending) halves the delay (prefactor 1 vs 2)
dt0 = gr_ppn_shapiro_delay(M, r1, r2, b, gamma=0.0)
assert abs(dt0 - 0.5 * dt) / dt < 1e-9, (dt0, dt)
# backward-compat: default gamma=1
assert abs(gr_ppn_shapiro_delay(M, r1, r2, b) - dt) < 1e-12

# ---- 2. gw_number_of_cycles: f_high->inf reproduces leading closed form ----
Mc = 1.2 * M_sun
fl = 10.0
N_big = gw_number_of_cycles(fl, Mc, f_high=1e9)  # ~ f_high -> inf
chirp = G * Mc / c**3
closed_inf = (1.0 / (32 * np.pi**(8.0 / 3))) * chirp**(-5.0 / 3) * fl**(-5.0 / 3)
assert abs(N_big - closed_inf) / closed_inf < 1e-3, (N_big, closed_inf)
# default f_high (ISCO) gives O(1e3-1e4) cycles
N_def = gw_number_of_cycles(fl, Mc)
assert 1e3 < N_def < 1e5, N_def
# analytic finite-band cross-check
fh = c**3 / (6.0**1.5 * np.pi * G * (2.0**(6.0/5.0) * Mc))
analytic = (5.0/96.0) * np.pi**(-8.0/3) * chirp**(-5.0/3) * (3.0/5.0) * (fl**(-5.0/3) - fh**(-5.0/3))
assert abs(N_def - analytic) / analytic < 1e-3, (N_def, analytic)

# ---- 3. kerr_isco_retrograde: a*=0 -> 6, a*=1 -> 9, monotone increasing ----
r0 = kerr_isco_retrograde(0.0)
assert abs(r0 - 6.0) < 1e-4, r0
r1k = kerr_isco_retrograde(1.0)
assert abs(r1k - 9.0) < 1e-3, r1k
# monotonic increasing in a*
vals = [kerr_isco_retrograde(a) for a in (0.0, 0.25, 0.5, 0.75, 0.99)]
assert all(vals[i] < vals[i+1] for i in range(len(vals)-1)), vals
# cross-check Bardeen closed form at a*=0.5
a = 0.5
Z1 = 1.0 + (1.0 - a**2)**(1.0/3.0) * ((1.0 + a)**(1.0/3.0) + (1.0 - a)**(1.0/3.0))
Z2 = np.sqrt(3.0*a**2 + Z1**2)
bardeen = 3.0 + Z2 + np.sqrt((3.0 - Z1)*(3.0 + Z1 + 2.0*Z2))
assert abs(kerr_isco_retrograde(0.5) - bardeen) < 1e-4, (kerr_isco_retrograde(0.5), bardeen)

# ---- 4. killing_vector_energy: full contraction == -g_tt p^t for stationary metric ----
rr = sp.symbols('r', positive=True)
t, th, ph = sp.symbols('t theta phi')
rs_sym = sp.symbols('r_s', positive=True)
g = sp.Matrix([
    [-(1 - rs_sym/rr), 0, 0, 0],
    [0, 1/(1 - rs_sym/rr), 0, 0],
    [0, 0, rr**2, 0],
    [0, 0, 0, rr**2*sp.sin(th)**2],
])
# evaluate at r = 4 GM/c^2 = 2 r_s -> g_tt = -(1-1/2) = -1/2
rs_val = 2.0  # geometrized; r=4 -> r_s/r = 1/2
cv = {rs_sym: rs_val, rr: 4.0, th: np.pi/2}
xi_up = [1.0, 0.0, 0.0, 0.0]
p_up = [2.0, 0.0, 0.0, 0.0]
E = killing_vector_energy(g, xi_up, p_up, cv)
gtt = float(g[0, 0].subs(cv))
assert abs(E - (-gtt * 2.0)) < 1e-12, (E, gtt)
assert abs(E - 1.0) < 1e-12, E  # -(-1/2)*2 = 1
# nontrivial: add spatial momentum, check full contraction (diagonal metric)
p_up2 = [2.0, 0.0, 3.0, 0.0]
E2 = killing_vector_energy(g, xi_up, p_up2, cv)
assert abs(E2 - 1.0) < 1e-12, E2  # xi only has time component -> spatial p drops out

# ---- 5. ppn_perihelion_precession: Mercury ~5e-7 rad/orbit, matches weak-field closed form ----
M, a_s, e = M_sun, 5.79e10, 0.2056
dphi = ppn_perihelion_precession(1.0, 1.0, M, a_s, e)
closed = 6 * np.pi * G * M / (a_s * (1 - e**2) * c**2) * (2 + 2*1.0 - 1.0) / 3
assert abs(dphi - closed) / closed < 5e-2, (dphi, closed)  # integral vs leading-order weak field
assert 1e-7 < dphi < 1e-6, dphi
# e->0 (circular) weak field -> 6 pi GM/(a c^2)
dphi_circ = ppn_perihelion_precession(1.0, 1.0, M, a_s, 1e-4)
closed_circ = 6 * np.pi * G * M / (a_s * c**2)
assert abs(dphi_circ - closed_circ) / closed_circ < 5e-2, (dphi_circ, closed_circ)

print("all asserts passed")
