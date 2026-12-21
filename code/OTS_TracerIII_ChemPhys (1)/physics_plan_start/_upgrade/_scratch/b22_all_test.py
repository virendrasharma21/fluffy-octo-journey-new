import math
G = m.G; c = m.c

# ============================================================
# 1. adm_mass : surface integral of metric derivatives
# ============================================================
M_sun = 1.98847e30
def g_ij_func(x, y, z):
    r = math.sqrt(x * x + y * y + z * z)
    phi = 2.0 * G * M_sun / (c ** 2 * r)
    return (1.0 + phi) * np.eye(3)
r_s = 2 * G * M_sun / c ** 2
M_adm = m.adm_mass(g_ij_func, 1e6 * r_s)
assert abs(M_adm / M_sun - 1.0) < 0.02, (M_adm, M_sun)          # proposed_check: ~ M_sun
assert abs(M_adm - M_sun) < 1e-5 * M_sun                        # actually ~1e-7 accurate
# moderate radius is also accurate (asymptotic limit recovers M_sun)
M_adm2 = m.adm_mass(g_ij_func, 1e5 * r_s)
assert abs(M_adm2 / M_sun - 1.0) < 1e-5, M_adm2 / M_sun
# flat metric -> 0
def flat(x, y, z):
    return np.eye(3)
assert abs(m.adm_mass(flat, 1e6 * r_s)) < 1e18, m.adm_mass(flat, 1e6 * r_s)  # ~0 vs 1e30 scale
assert abs(m.adm_mass(flat, 1e6 * r_s)) < 1e-3 * M_sun

# ============================================================
# 2. christoffel_symbol_schwarzschild_ttr : general connection
# ============================================================
M = M_sun
r = 10 * r_s
got = m.christoffel_symbol_schwarzschild_ttr(M, r)
expected = G * M / (r * (r - r_s) * c ** 2)   # old closed form
assert abs(got - expected) < 1e-12 * abs(expected) + 1e-30, (got, expected)
# flat (rs=0) via custom flat metric -> Gamma^t_tr = 0
ts, rs_s, ths, phs = sp.symbols('t r theta phi', real=True)
flat_metric = sp.diag(-c ** 2, 1, rs_s ** 2, rs_s ** 2 * sp.sin(ths) ** 2)
# This is flat spatial part but spherical; Gamma^t_tr should be 0 (g_tt constant)
got_flat = m.christoffel_symbol_schwarzschild_ttr(M, r, coords=[ts, rs_s, ths, phs],
                                                  metric=flat_metric)
assert abs(got_flat) < 1e-25, got_flat
# Gamma^r_thth = -(r-r_s) cross check (component [1][2][2]) on default metric
t2, r2, th2, ph2 = sp.symbols('t r theta phi', real=True)
rs_val = 2 * G * M / c ** 2
f2 = 1 - rs_val / r2
met2 = sp.Matrix([[-f2 * c ** 2, 0, 0, 0], [0, 1 / f2, 0, 0],
                  [0, 0, r2 ** 2, 0], [0, 0, 0, r2 ** 2 * sp.sin(th2) ** 2]])
Gam2 = m.christoffel_symbols(met2, [t2, r2, th2, ph2])
g_r_thth = float(Gam2[1][2][2].subs({r2: r}))
assert abs(g_r_thth - (-(r - rs_val))) < 1e-6 * abs(r), (g_r_thth, -(r - rs_val))

# ============================================================
# 3. geodesic_equation_schwarzschild : computed connection contraction
# ============================================================
r3 = 1e7
t_dot, r_dot = 1.0, 1.0e3
got3 = m.geodesic_equation_schwarzschild(r3, M_sun, t_dot, r_dot)
rs3 = 2 * G * M_sun / c ** 2
f3 = 1 - rs3 / r3
G_t_tr = (G * M_sun / (c ** 2 * r3 ** 2)) / f3
expected3 = -2.0 * G_t_tr * t_dot * r_dot
assert abs(got3 - expected3) < 1e-9 * abs(expected3) + 1e-30, (got3, expected3)
# Larger r_dot scales linearly
got3b = m.geodesic_equation_schwarzschild(r3, M_sun, t_dot, 2.0e3)
assert abs(got3b - 2.0 * got3) < 1e-9 * abs(got3), (got3b, got3)

# ============================================================
# 4. riemann_curvature_tensor : computed R_{abcd}
# ============================================================
a_sym, th_s, ph_s = sp.symbols('a theta phi', positive=True)
g2 = sp.Matrix([[a_sym ** 2, 0], [0, a_sym ** 2 * sp.sin(th_s) ** 2]])
coords2 = [th_s, ph_s]
# R_{theta phi theta phi} = a^2 sin^2 theta ; at a=2, theta=pi/2 -> 4
Rcomp = m.riemann_curvature_tensor(0.0, metric=g2, coords=coords2,
                                   point={a_sym: 2.0, th_s: math.pi / 2}, idx=(0, 1, 0, 1))
assert abs(Rcomp - 4.0) < 1e-9, Rcomp                          # a^2 sin^2(pi/2)=4
# at theta=pi/6 -> a^2 * (1/2)^2 = 4*0.25 = 1.0
Rcomp2 = m.riemann_curvature_tensor(0.0, metric=g2, coords=coords2,
                                    point={a_sym: 2.0, th_s: math.pi / 6}, idx=(0, 1, 0, 1))
assert abs(Rcomp2 - 1.0) < 1e-9, Rcomp2
# flat 2D metric -> 0
flat2 = sp.eye(2)
xx, yy = sp.symbols('x y', real=True)
assert abs(m.riemann_curvature_tensor(0.0, metric=flat2, coords=[xx, yy],
                                      point={xx: 1.0, yy: 1.0}, idx=(0, 1, 0, 1))) < 1e-12
# closed-form fallback: sphere R_{1212}=K*g11*g22 with K=1/a^2, a=2: g11=4,g22(theta=pi/2)=4 ->
#   K*g_ac*g_bd = (1/4)*4*4=4, minus K*g_ad*g_bc=0 -> 4
fb = m.riemann_curvature_tensor(1.0 / 4.0, g_ac=4.0, g_bd=4.0, g_ad=0.0, g_bc=0.0)
assert abs(fb - 4.0) < 1e-12, fb

# ============================================================
# 5. einstein_field_equation : full T_{mu nu} from metric
# ============================================================
# Schwarzschild vacuum -> T = 0 (4x4)
tt, rr, thh, phh, Msym = sp.symbols('t r theta phi M', positive=True)
fS = 1 - 2 * Msym / rr   # G=c=1 geometric units for this structural test
gS = sp.Matrix([[-fS, 0, 0, 0], [0, 1 / fS, 0, 0],
                [0, 0, rr ** 2, 0], [0, 0, 0, rr ** 2 * sp.sin(thh) ** 2]])
coordsS = [tt, rr, thh, phh]
T = m.einstein_field_equation(0.0, metric=gS, coords=coordsS,
                              point={Msym: 1.0, rr: 10.0, thh: math.pi / 2})
assert T.shape == (4, 4)
assert np.max(np.abs(T)) < 1e-6, T                              # vacuum -> 0
# Lambda-only with flat metric: T = -(c^4/8piG) Lambda g
flatM = sp.diag(-1, 1, 1, 1)
tl, xl, yl, zl = sp.symbols('t x y z', real=True)
Lam = 1.0e-52
Tl = m.einstein_field_equation(0.0, metric=flatM, coords=[tl, xl, yl, zl], Lambda=Lam)
pref = c ** 4 / (8.0 * np.pi * G)
g_np = np.diag([-1.0, 1.0, 1.0, 1.0])
expected_Tl = pref * Lam * g_np   # G=0 + Lambda*g
assert np.max(np.abs(Tl - expected_Tl)) < 1e-6 * (np.max(np.abs(expected_Tl)) + 1e-30), (Tl, expected_Tl)
# fallback single component: vacuum -> 0
assert abs(m.einstein_field_equation(0.0, g_comp=1.0, Lambda=0.0)) < 1e-30

# ============================================================
# 6. extrinsic_curvature_embedding : K_ij from metric
# ============================================================
te, re, the, phe, Me = sp.symbols('t r theta phi M', positive=True)
rse = 2 * G * Me / c ** 2
fe = 1 - rse / re
gE = sp.Matrix([[-fe * c ** 2, 0, 0, 0], [0, 1 / fe, 0, 0],
                [0, 0, re ** 2, 0], [0, 0, 0, re ** 2 * sp.sin(the) ** 2]])
coordsE = [te, re, the, phe]
n_lower = [-sp.sqrt(fe) * c, 0, 0, 0]  # covariant normal (lapse), static slice
Kij = m.extrinsic_curvature_embedding(None, g_metric=gE, n_lower=n_lower, coords=coordsE,
                                      coord_values={Me: M_sun, re: 10 * r_s, the: math.pi / 2})
assert Kij.shape == (3, 3)
assert np.max(np.abs(Kij)) < 1e-10, Kij                         # static slice -> 0
# fallback
assert abs(m.extrinsic_curvature_embedding(1.0, nabla_metric=0.7) - (-0.7)) < 1e-30

# ============================================================
# 7. fr_gravity_field_equation : trace residual WITH Box term
# ============================================================
# Non-trivial Box: Minkowski, f(R)=R^2/2 so f_R=R; choose R(x)=exp(x) field.
# Box f_R = Box exp(x) on Minkowski = +exp(x). At x=0 -> 1.
# residual = 3*Box + f_R*R - 2*f - kappa*T
#  f_R = R = exp(x); f = R^2/2 = exp(2x)/2; at x=0: f_R=1, f=0.5, Box=1
#  residual = 3*1 + 1*1 - 2*0.5 - kappa*T = 3 + 1 - 1 - kappa*T = 3 (T=0)
tM, xM, yM, zM = sp.symbols('t x y z', real=True)
coordsFR = [tM, xM, yM, zM]
gFR = sp.diag(-1, 1, 1, 1)
Rsym = sp.Symbol('R', real=True)
f_expr = Rsym ** 2 / 2
R_field = sp.exp(xM)
res = m.fr_gravity_field_equation(None, f_callable=f_expr, R_field=R_field,
                                  coords=coordsFR, g_metric=gFR,
                                  coord_values={tM: 0.0, xM: 0.0, yM: 0.0, zM: 0.0},
                                  T_trace=0.0, kappa=1.0)
assert abs(res - 3.0) < 1e-9, res
# GR limit f(R)=R, constant R field -> f_R=1, Box=0 -> residual = R - 2R - kappa T = -(R+kappa T)
R_const = sp.Symbol('Rc')  # use a numeric constant field
res_gr = m.fr_gravity_field_equation(None, f_callable=Rsym, R_field=sp.Float(5.0),
                                     coords=coordsFR, g_metric=gFR,
                                     coord_values={tM: 0.0, xM: 0.0, yM: 0.0, zM: 0.0},
                                     T_trace=2.0, kappa=1.0)
# residual = 3*0 + 1*5 - 2*5 - 1*2 = 5 - 10 - 2 = -7 = -(R + kappa T) = -(5+2)=-7
assert abs(res_gr - (-7.0)) < 1e-9, res_gr
# fallback algebraic
assert abs(m.fr_gravity_field_equation(2.0, R_scalar=3.0, T_trace=1.0) - (2.0 * 3.0 - 1.0)) < 1e-30

# ============================================================
# 8. gauss_bonnet_topology : computed invariants
# ============================================================
# Schwarzschild (G=c=1) -> R=0, Ric_sq=0, GB = Kretschmann = 48 M^2/r^6
tg, rg, thg, phg, Mg = sp.symbols('t r theta phi M', positive=True)
fg = 1 - 2 * Mg / rg
gG = sp.Matrix([[-fg, 0, 0, 0], [0, 1 / fg, 0, 0],
                [0, 0, rg ** 2, 0], [0, 0, 0, rg ** 2 * sp.sin(thg) ** 2]])
coordsG = [tg, rg, thg, phg]
GB = m.gauss_bonnet_topology(0.0, metric=gG, coords=coordsG,
                             coord_values={Mg: 1.0, rg: 10.0 * 2.0, thg: math.pi / 2})  # r=10 r_s=20M
# 48 M^2 / r^6 with M=1, r=20
expected_GB = 48.0 * 1.0 ** 2 / 20.0 ** 6
assert abs(GB - expected_GB) < 1e-9 * abs(expected_GB) + 1e-30, (GB, expected_GB)
# flat -> 0
GBf = m.gauss_bonnet_topology(0.0, metric=sp.diag(-1, 1, 1, 1),
                              coords=[tg, rg, thg, phg], coord_values={rg: 1.0, thg: 1.0})
assert abs(GBf) < 1e-9, GBf
# fallback
assert abs(m.gauss_bonnet_topology(2.0, R_munu_sq=1.0, R_munuab_sq=3.0) - (4.0 - 4.0 + 3.0)) < 1e-30

# ============================================================
# 9. gr_geodesic_deviation : full tensor contraction
# ============================================================
td, rd, thd, phd, Md = sp.symbols('t r theta phi M', positive=True)
fd = 1 - 2 * Md / rd  # G=c=1
gD = sp.Matrix([[-fd, 0, 0, 0], [0, 1 / fd, 0, 0],
                [0, 0, rd ** 2, 0], [0, 0, 0, rd ** 2 * sp.sin(thd) ** 2]])
coordsD = [td, rd, thd, phd]
pt = {Md: 1.0, rd: 10.0, thd: math.pi / 2}
ut = 1.0 / math.sqrt(1 - 2 * 1.0 / 10.0)
u_static = [ut, 0.0, 0.0, 0.0]
# radial separation: a^r = -R^r_{trt}(u^t)^2 = +2M/r^3 because (u^t)^2 = 1/f cancels
# the f in R^r_{trt} = -2M f/r^3 (static-observer normalization). At r=10M -> +2e-3 (stretch).
acc_r = m.gr_geodesic_deviation(0.0, g_metric=gD, coords=coordsD, point=pt,
                                u=u_static, xi=[0.0, 1.0, 0.0, 0.0])
assert acc_r.shape == (4,)
expect_ar = 2.0 * 1.0 / 10.0 ** 3           # +2M/r^3 = 0.002
assert abs(acc_r[1] - expect_ar) < 1e-9, (acc_r[1], expect_ar)
assert acc_r[1] > 0                                              # stretching
assert abs(acc_r[1] - 2e-3) < 1e-4                              # proposed_check magnitude ~2e-3
# transverse separation: a^theta = -M/r^3 = -1e-3 (compression), (u^t)^2 f cancellation again
acc_th = m.gr_geodesic_deviation(0.0, g_metric=gD, coords=coordsD, point=pt,
                                 u=u_static, xi=[0.0, 0.0, 1.0, 0.0])
expect_ath = -1.0 * 1.0 / 10.0 ** 3         # -M/r^3 = -0.001
assert abs(acc_th[2] - expect_ath) < 1e-9, (acc_th[2], expect_ath)
assert acc_th[2] < 0                                            # compression
# tidal pattern: radial stretch is exactly -2x transverse compression (Schwarzschild)
assert abs(acc_r[1] + 2.0 * acc_th[2]) < 1e-9
# flat metric -> 0 vector
xf, yf, zf, tf = sp.symbols('x y z t', real=True)
gflat = sp.diag(-1, 1, 1, 1)
accf = m.gr_geodesic_deviation(0.0, g_metric=gflat, coords=[tf, xf, yf, zf],
                               point={tf: 0, xf: 1, yf: 1, zf: 1},
                               u=[1.0, 0, 0, 0], xi=[0.0, 1.0, 0, 0])
assert np.max(np.abs(accf)) < 1e-12, accf
# fallback scalar
assert abs(m.gr_geodesic_deviation(2.0, xi_separation=3.0, u_velocity=2.0) - (2.0 * 3.0 * 4.0)) < 1e-30

print("ALL B22 ASSERTIONS PASSED")
