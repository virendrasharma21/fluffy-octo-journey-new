# Namespace provides: m, np, sp, math, const, integrate, and all oracle globals
# (G, c, M_sun, R_sun, christoffel_symbols, ricci_scalar_general, kretschmann_scalar_general, ...).

# ---------- 1 & 2: Schwarzschild full metric (g_tt and g_rr both return the 4x4 metric) ----------
M = M_sun
r_s = 2.0 * G * M / c**2
r = 10.0 * r_s
th = np.pi / 2.0

g_tt_fn = schwarzschild_metric_component_gtt(M, r)        # full metric
g_rr_fn = schwarzschild_metric_component_grr(M, r)        # full metric (same object)
assert g_tt_fn.shape == (4, 4) and g_rr_fn.shape == (4, 4), "metric must be 4x4"
assert np.allclose(g_tt_fn, g_rr_fn), "gtt/grr functions must return the same full metric"

# proposed_check: g[0,0] = -0.9, g[1,1] = 1/0.9, g[2,2]=g[3,3]=r^2 (theta=pi/2)
assert abs(g_tt_fn[0, 0] - (-0.9)) < 1e-9, f"g_tt={g_tt_fn[0,0]}"
assert abs(g_rr_fn[1, 1] - 1.0 / 0.9) < 1e-9, f"g_rr={g_rr_fn[1,1]}"
assert abs(g_tt_fn[2, 2] - r**2) < 1e-3 * r**2
assert abs(g_tt_fn[3, 3] - r**2 * np.sin(th)**2) < 1e-3 * r**2

# coordinate-invariant determinant check: det g = -r^4 sin^2 theta
detg = np.linalg.det(g_tt_fn)
assert abs(detg - (-r**4 * np.sin(th)**2)) < 1e-3 * (r**4), f"det={detg}"

# cross-check Schwarzschild relation g_tt * g_rr = -1 at SEVERAL radii
for rr in [3.0 * r_s, 10.0 * r_s, 100.0 * r_s]:
    gm = schwarzschild_metric_component_gtt(M, rr)
    assert abs(gm[0, 0] * gm[1, 1] - (-1.0)) < 1e-10, f"g_tt*g_rr != -1 at r={rr}"

# tensor-engine cross-validation: an assembled SYMBOLIC Schwarzschild metric (built identically)
# is the genuine GR object -> Ricci scalar must vanish (vacuum), Kretschmann must NOT.
t, rs_, ths, phs, M_s = sp.symbols('t r theta phi M', positive=True)
G_s, c_s = sp.symbols('G c', positive=True)
rsch = 2 * G_s * M_s / c_s**2
fsym = 1 - rsch / rs_
metric_sym = sp.diag(-fsym, 1 / fsym, rs_**2, rs_**2 * sp.sin(ths)**2)
R_scalar = ricci_scalar_general(metric_sym, [t, rs_, ths, phs])
assert sp.simplify(R_scalar) == 0, f"Schwarzschild Ricci scalar must be 0, got {R_scalar}"
Kre = kretschmann_scalar_general(metric_sym, [t, rs_, ths, phs])
# K = 48 G^2 M^2 / (c^4 r^6) -> nonzero
Kval = float(Kre.subs({G_s: G, c_s: c, M_s: float(M), rs_: r, ths: th}))
Kexpect = 48.0 * G**2 * float(M)**2 / (c**4 * r**6)
assert abs(Kval - Kexpect) / Kexpect < 1e-9, f"Kretschmann {Kval} vs {Kexpect}"
print("metric OK: det=-r^4 sin^2; g_tt*g_rr=-1; symbolic metric -> R=0, K=48 G^2 M^2/(c^4 r^6)")

# ---------- 3: perfect-fluid stress-energy full tensor ----------
rho = 1.0e18   # kg/m^3 (neutron-star scale)
P = 1.0e34     # Pa
u_up = np.array([c, 0.0, 0.0, 0.0])               # comoving rest frame, u^mu=(c,0,0,0)
# Orthonormal (local-inertial) Minkowski inverse metric eta^{mu nu}=diag(-1,1,1,1):
# in this frame g_{mu nu} u^mu u^nu = -c^2 holds with u^0=c, and the standard textbook
# rest-frame result T^{mu nu}=diag(rho c^2, P, P, P) is reproduced exactly.
g_inv = np.diag([-1.0, 1.0, 1.0, 1.0])
T = stress_energy_perfect_fluid(rho, P, u_up, g_inv)
assert T.shape == (4, 4)
# proposed_check: T^{00}=rho c^2 (energy density), T^{ii}=P (pressure), off-diagonals 0
assert abs(T[0, 0] - rho * c**2) / (rho * c**2) < 1e-12, f"T00={T[0,0]} vs {rho*c**2}"
for i in (1, 2, 3):
    assert abs(T[i, i] - P) / P < 1e-12, f"T{i}{i}={T[i,i]} vs {P}"
T_off = T - np.diag(np.diag(T))
assert np.allclose(T_off, 0.0), "off-diagonals must vanish in rest frame"
# trace cross-check: g_{mu nu} T^{mu nu} = -rho c^2 + 3 P  (g_down = eta = diag(-1,1,1,1))
g_down = np.diag([-1.0, 1.0, 1.0, 1.0])
trace = np.sum(g_down * T)   # sum_{mu nu} g_{mu nu} T^{mu nu} (diagonal)
assert abs(trace - (-rho * c**2 + 3.0 * P)) / (rho * c**2) < 1e-12, f"trace={trace}"
print(f"stress-energy OK: T00=rho c^2, Tii=P, trace=-rho c^2+3P={trace:.4e}")

# ---------- 4: TOV integrated stellar structure ----------
# Gamma=2 (n=1) polytrope: Newtonian Lane-Emden radius R_newt = pi*sqrt(K/(2 pi G)),
# independent of central density -> low central pressure must recover it.
R_target = 1.2e4
K = (R_target / np.pi)**2 * 2.0 * np.pi * G
R_newt = np.pi * np.sqrt(K / (2.0 * np.pi * G))
R_low, M_low = tov_equation(1.0e30, K, 2.0)         # low Pc -> near-Newtonian
comp_low = G * M_low / (R_low * c**2)
assert comp_low < 0.05, f"low-Pc compactness should be small, got {comp_low}"
assert abs(R_low - R_newt) / R_newt < 0.02, f"Newtonian-limit radius {R_low} vs {R_newt}"
assert 0.0 < M_low and M_low < M_sun, f"M_low={M_low/M_sun} Msun"
# higher central pressure -> more mass, more compact, still finite & physical
R_hi, M_hi = tov_equation(1.0e33, K, 2.0)
assert M_hi > M_low, "raising central pressure must raise mass"
assert R_hi < R_newt and R_hi > 0.0, "GR corrections shrink the star below Newtonian radius"
assert G * M_hi / (R_hi * c**2) < 0.5, "compactness must respect the GR bound < 1/2"
print(f"TOV OK: low-Pc R={R_low:.4e} m (Rnewt={R_newt:.4e}), M={M_low/M_sun:.4f} Msun; "
      f"hi-Pc R={R_hi:.4e} m, M={M_hi/M_sun:.4f} Msun, comp={G*M_hi/(R_hi*c**2):.3e}")

# ---------- 5: light deflection via null-geodesic bending integral ----------
alpha = light_deflection_angle(M_sun, R_sun)
arcsec = alpha * 206265.0
# proposed_check: ~8.49e-6 rad = 1.75 arcsec; matches weak-field 4GM/(c^2 b)
weak = 4.0 * G * M_sun / (c**2 * R_sun)
assert abs(alpha - 8.49e-6) < 0.02e-6, f"alpha={alpha}"
assert abs(arcsec - 1.75) < 0.01, f"arcsec={arcsec}"
assert abs(alpha - weak) / weak < 1e-3, f"weak-field cross-check failed: {alpha} vs {weak}"
# weak-field limit: very large b -> exactly 4GM/(c^2 b)
r_s = 2.0 * G * M_sun / c**2
a_far = light_deflection_angle(M_sun, 1.0e6 * r_s)
w_far = 4.0 * G * M_sun / (c**2 * 1.0e6 * r_s)
assert abs(a_far - w_far) / w_far < 1e-4, f"far-field {a_far} vs {w_far}"
# strong-field: approaching photon-sphere capture limit -> deflection grows large (no closed form)
a_strong = light_deflection_angle(M_sun, 2.7 * r_s)
assert a_strong > 2.0, f"near photon sphere alpha should be large, got {a_strong}"
# below capture limit -> diverges (raises)
captured = False
try:
    light_deflection_angle(M_sun, 2.0 * r_s)
except ValueError:
    captured = True
assert captured, "below photon capture limit must raise (divergent deflection)"
print(f"deflection OK: Sun alpha={alpha:.4e} rad = {arcsec:.4f} arcsec; far-field->4GM/c^2b; strong-field diverges")

print("ALL RB6 TESTS PASSED")
