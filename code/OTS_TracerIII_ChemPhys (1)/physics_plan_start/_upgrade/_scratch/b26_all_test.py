Msun = 1.989e30
c = const.c
G = const.G

# ---------------- stress_energy_perfect_fluid ----------------
# Non-relativistic ordering (P << rho c^2) so the textbook identity T^{00} ~ rho c^2 holds.
rho = 1.0e17
P = 1.0e30
T = m.stress_energy_perfect_fluid(rho, P)   # default u=(c,0,0,0), g_inv=diag(-1/c^2,1,1,1)
assert T.shape == (4, 4)
# T^{00} = rho c^2 (energy density) in the P << rho c^2 limit (cross-check)
assert abs(T[0, 0] - rho * c**2) < 1e-3 * rho * c**2
# exact algebraic identity for these defaults: T[0,0] = rho c^2 + P - P/c^2
assert abs(T[0, 0] - (rho * c**2 + P - P / c**2)) < 1e-6 * rho * c**2
# spatial diagonal = P
for i in (1, 2, 3):
    assert abs(T[i, i] - P) < 1e-6 * P
# off-diagonals zero
for i in range(4):
    for j in range(4):
        if i != j:
            assert abs(T[i, j]) < 1e-3
# Invariant trace T = g_{mu nu} T^{mu nu} = -rho c^2 + 3P holds with a 4-velocity normalized
# to g_{mu nu} u^mu u^nu = -c^2; in g_inv=diag(-1/c^2,1,1,1) that is u=(1,0,0,0).
g_inv = np.diag([-1.0 / c**2, 1.0, 1.0, 1.0])
g_low = np.linalg.inv(g_inv)                       # = diag(-c^2,1,1,1)
u_norm = np.array([1.0, 0.0, 0.0, 0.0])
assert abs(np.einsum('ij,i,j->', g_low, u_norm, u_norm) - (-c**2)) < 1.0  # normalization
T_norm = m.stress_energy_perfect_fluid(rho, P, u_up=u_norm, g_inv=g_inv)
trace = np.einsum('ij,ij->', g_low, T_norm)
assert abs(trace - (-rho * c**2 + 3 * P)) < 1e-6 * abs(rho * c**2)
# general frame: feed a boosted 4-velocity, verify the array is the documented bilinear form
u_b = np.array([1.2, 0.1, 0.0, 0.0])
Tb = m.stress_energy_perfect_fluid(rho, P, u_up=u_b, g_inv=g_inv)
expect = (rho + P / c**2) * np.outer(u_b, u_b) + P * g_inv
assert np.allclose(Tb, expect)

# ---------------- tov_equation (full TOV integration) ----------------
# Newtonian n=1 polytrope (Gamma=2, P=K rho^2): radius R = pi sqrt(K/(2 pi G)),
# independent of P_c in the weak-field limit (P_c << rho c^2).
K = 100.0
Gamma = 2.0
R_newt = np.pi * np.sqrt(K / (2.0 * np.pi * G))
R1, M1 = m.tov_equation(1.0e26, K=K, Gamma=Gamma)   # very low central pressure -> Newtonian
assert abs(R1 - R_newt) / R_newt < 0.01              # Lane-Emden n=1 radius recovered to <1%
assert M1 > 0 and R1 > 0
# Relativistic TOV maximum-mass turnover: M(P_c) rises then FALLS as P_c increases.
masses = [m.tov_equation(Pc, K=K, Gamma=Gamma)[1]
          for Pc in (1e30, 1e31, 3e31, 1e32, 1e33)]
imax = int(np.argmax(masses))
assert 0 < imax < len(masses) - 1            # peak is interior -> genuine turnover
assert masses[-1] < masses[imax]             # mass decreases past the maximum

# ---------------- light_deflection_angle ----------------
b = 6.96e8           # R_sun
alpha = m.light_deflection_angle(Msun, b)
alpha_weak = 4 * G * Msun / (c**2 * b)
# Sun grazing ~ 1.75 arcsec = 8.49e-6 rad
assert abs(alpha - 8.49e-6) < 0.05e-6
# matches weak-field closed form to <1%
assert abs(alpha - alpha_weak) / alpha_weak < 0.01
# stronger field: deflection increases super-linearly as b shrinks toward photon sphere
r_s = 2 * G * Msun / c**2
alpha_close = m.light_deflection_angle(Msun, 5.0 * r_s)
assert alpha_close > m.light_deflection_angle(Msun, 50.0 * r_s)

# ---------------- shapiro_time_delay ----------------
AU = 1.495978707e11
dt = m.shapiro_time_delay(Msun, AU, AU, b)   # one-way, emitter & receiver at 1 AU
r_s = 2 * G * Msun / c**2
dt_closed = (2 * r_s / c) * np.log(4 * AU * AU / b**2)   # = (4GM/c^3) ln(4 r1 r2 / b^2)
# weak-field cross-check to ~2%
assert abs(dt - dt_closed) / dt_closed < 0.02
# order of magnitude ~ 6e-5 s one-way
assert 2e-5 < dt < 2e-4

# ---------------- bssn_conformal_factor ----------------
phi0, til0 = m.bssn_conformal_factor(np.diag([1.0, 1.0, 1.0]))
assert abs(phi0) < 1e-12
assert np.allclose(til0, np.eye(3))
phi1, til1 = m.bssn_conformal_factor(np.diag([4.0, 4.0, 4.0]))
assert abs(phi1 - (1.0 / 12.0) * np.log(64.0)) < 1e-12
# conformal metric is unimodular
assert abs(np.linalg.det(til1) - 1.0) < 1e-10
# non-diagonal check: det(tilde)=1 for a general SPD metric
G3 = np.array([[2.0, 0.3, 0.1], [0.3, 1.5, 0.2], [0.1, 0.2, 1.2]])
phi2, til2 = m.bssn_conformal_factor(G3)
assert abs(np.linalg.det(til2) - 1.0) < 1e-10

# ---------------- de_sitter_precession ----------------
# GP-B: polar LEO ~ 7027 km radius, circular orbit; Earth mass
M_earth = 5.972e24
a_orb = 7.027e6
omega = np.sqrt(G * M_earth / a_orb**3)
Omega_dS = m.de_sitter_precession(M_earth, a_orb, omega)
# closed form (fixed, no stray /2): 1.5 G M omega /(c^2 a)
Omega_closed = 1.5 * G * M_earth * omega / (c**2 * a_orb)
assert abs(Omega_dS - Omega_closed) / Omega_closed < 1e-3
# convert to arcsec/yr; GP-B geodetic ~ 6.6 arcsec/yr
arcsec_per_yr = Omega_dS * (365.25 * 86400.0) * (180.0 / np.pi) * 3600.0
assert 6.0 < arcsec_per_yr < 7.2

# ---------------- flrw_metric_scale_factor_radiation ----------------
a0 = 1.0
t0 = 1.0e10
# Omega_r=1, H0 default = 1/(2 t0): a(t)/a0 = (t/t0)^{1/2}
a_t = m.flrw_metric_scale_factor_radiation(a0, 4.0 * t0, t0)
assert abs(a_t - a0 * (4.0)**0.5) < 1e-4   # ratio should be 2
a_t2 = m.flrw_metric_scale_factor_radiation(a0, 9.0 * t0, t0)
assert abs(a_t2 - 3.0) < 1e-4

# ---------------- flrw_metric_scale_factor_lambda ----------------
H = 2.0e-18
a_lam = m.flrw_metric_scale_factor_lambda(1.0, 1.0 / H, H)   # H*t = 1 -> e
assert abs(a_lam - np.e) < 1e-6
a_lam2 = m.flrw_metric_scale_factor_lambda(2.0, 2.0 / H, H)  # a0=2, Ht=2 -> 2 e^2
assert abs(a_lam2 - 2.0 * np.e**2) < 1e-5

# ---------------- gw_inspiral_time_to_merger ----------------
Mc = 1.2 * Msun
f_gw = 10.0
tc = m.gw_inspiral_time_to_merger(f_gw, Mc, f_max=1.0e6)
tc_closed = (5.0 / 256) * (c**3 / (G * Mc))**(5.0 / 3) * (np.pi * f_gw)**(-8.0 / 3)
# f_max large -> matches closed form well
assert abs(tc - tc_closed) / tc_closed < 1e-3
# sanity magnitude (seconds)
assert tc > 0
