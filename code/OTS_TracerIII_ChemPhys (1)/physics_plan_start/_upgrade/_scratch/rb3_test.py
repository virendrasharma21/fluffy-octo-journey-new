# Tests for rbatch_003 (General Relativity). namespace has: m, np, sp, math, const,
# integrate, and all oracle globals (G, c, M_sun, ...).

G = m.G
c = m.c
M_sun = m.M_sun

# ---------------------------------------------------------------- ricci_tensor
# flat FLRW metric a(t): diag(-1, a^2, a^2, a^2); R_00 = -3 addot/a.
t, x, y, z = sp.symbols('t x y z', real=True)
a = sp.Function('a')(t)
g_flrw = sp.diag(-1, a**2, a**2, a**2)
coords = [t, x, y, z]
# build a concrete a(t) so addot is well defined: pick a(t)=t^(2/3) at t such that a=1, addot=1?
# Easier: use symbolic and substitute a=1, a' s.t. addot=1. R_00 = -3*addot/a.
# Use a(t) = A*t (so addot=0) won't test; instead set a(t)=cosh(t): addot=cosh(t)=a => R_00=-3.
a2 = sp.cosh(t)
g2 = sp.diag(-1, a2**2, a2**2, a2**2)
R00 = m.ricci_tensor(g2, coords, {t: 0.0, x: 0.0, y: 0.0, z: 0.0}, idx=(0, 0))
# at t=0: a=1, addot=cosh(0)=1 -> R_00 = -3*1/1 = -3
assert abs(R00 - (-3.0)) < 1e-6, f"ricci_tensor FLRW R00={R00}"
# limiting/extra check: Minkowski -> R_00 = 0
g_mink = sp.diag(-1, 1, 1, 1)
R00m = m.ricci_tensor(g_mink, coords, {t: 0.0, x: 0.0, y: 0.0, z: 0.0}, idx=(0, 0))
assert abs(R00m) < 1e-9, f"ricci_tensor Minkowski R00={R00m}"
print("ricci_tensor OK", R00, R00m)

# ---------------------------------------------------- weyl_tensor_definition
# FLRW (conformally flat) -> Weyl identically 0. Use closed scale factor a(t)=cosh(t).
Cw = m.weyl_tensor_definition(g2, coords, {t: 0.3, x: 0.0, y: 0.0, z: 0.0}, d_dim=4)
assert np.max(np.abs(Cw)) < 1e-8, f"Weyl FLRW max|C|={np.max(np.abs(Cw))}"
# Schwarzschild: Ricci=0 so Weyl == fully-lowered Riemann. Check one nonzero component.
# Use geometric units G=c=1, M=1, evaluate at r=4, theta=pi/2.
tt, rr, th, ph = sp.symbols('t r theta phi', real=True)
Msym = 1
f = 1 - 2 * Msym / rr
g_sch = sp.diag(-f, 1 / f, rr**2, rr**2 * sp.sin(th)**2)
cs = [tt, rr, th, ph]
pt = {tt: 0.0, rr: 4.0, th: float(sp.pi / 2), ph: 0.0}
Cs = m.weyl_tensor_definition(g_sch, cs, pt, d_dim=4)
# fully-lowered Riemann from the helper (since Ricci=0, C should equal it)
Rup = m.riemann_tensor(g_sch, cs)
n = 4
Rl = np.zeros((n, n, n, n))
gm = g_sch
for A in range(n):
    for B in range(n):
        for Cc in range(n):
            for D in range(n):
                s = sp.S(0)
                for e in range(n):
                    if gm[A, e] != 0:
                        s += gm[A, e] * Rup[e][B][Cc][D]
                v = s.subs(pt)
                Rl[A, B, Cc, D] = float(v) if v != 0 else 0.0
assert np.max(np.abs(Cs - Rl)) < 1e-6, f"Weyl Schwarzschild != Riemann, diff={np.max(np.abs(Cs-Rl))}"
# Weyl must be nonzero in Schwarzschild (tidal curvature)
assert np.max(np.abs(Cs)) > 1e-6, "Weyl Schwarzschild should be nonzero"
print("weyl_tensor_definition OK", float(np.max(np.abs(Cs))))

# --------------------------------------------------------- isco_schwarzschild
rg = G * M_sun / c**2
# a=0 -> 6 GM/c^2
r0 = m.isco_schwarzschild(M_sun, a_spin=0.0)
assert abs(r0 - 6 * rg) / (6 * rg) < 1e-4, f"ISCO a=0 -> {r0/rg} GM/c^2 (expect 6)"
# a*=1 prograde -> 1 GM/c^2 ; retrograde -> 9 GM/c^2
r1p = m.isco_schwarzschild(M_sun, a_spin=1.0, prograde=True)
r1r = m.isco_schwarzschild(M_sun, a_spin=1.0, prograde=False)
assert abs(r1p / rg - 1.0) < 0.05, f"ISCO a*=1 prograde -> {r1p/rg} (expect 1)"
assert abs(r1r / rg - 9.0) < 0.1, f"ISCO a*=1 retro -> {r1r/rg} (expect 9)"
# a*=0.9 prograde -> ~2.32 GM/c^2
r9 = m.isco_schwarzschild(M_sun, a_spin=0.9, prograde=True)
assert abs(r9 / rg - 2.321) < 0.05, f"ISCO a*=0.9 prograde -> {r9/rg} (expect ~2.32)"
print("isco_schwarzschild OK", r0 / rg, r1p / rg, r1r / rg, r9 / rg)

# ------------------------------------------ flrw_metric_scale_factor_matter
# matter-only: a(t)/a_0 = (t/t_0)^(2/3). a_0=1, t_0=1, t=8 -> 8^(2/3)=4.
av = m.flrw_metric_scale_factor_matter(1.0, 8.0, 1.0, Omega_m=1.0)
assert abs(av - 4.0) / 4.0 < 1e-4, f"FLRW matter a(8)={av} (expect 4)"
# de Sitter: Omega_L=1 -> a = a_0 exp(H0 (t-t_0)). H0=0.1, t_0=0, t=10 -> e^1.
ade = m.flrw_metric_scale_factor_matter(1.0, 10.0, 0.0, H0=0.1, Omega_m=0.0, Omega_L=1.0)
assert abs(ade - np.e) / np.e < 1e-4, f"FLRW de Sitter a={ade} (expect e)"
# radiation-only: a propto t^(1/2). With H0=(1/2)/t_0 matched: a(t)/a_0=(t/t_0)^(1/2).
arad = m.flrw_metric_scale_factor_matter(1.0, 4.0, 1.0, H0=0.5, Omega_m=0.0, Omega_r=1.0)
assert abs(arad - 2.0) / 2.0 < 1e-4, f"FLRW radiation a(4)={arad} (expect 2)"
print("flrw_metric_scale_factor_matter OK", av, ade, arad)

# ------------------------------ gr_binary_pulsar_periastron_advance
# Hulse-Taylor PSR B1913+16
M_tot = 2.83 * M_sun
P_b = 27907.0
e = 0.617
rate = m.gr_binary_pulsar_periastron_advance(M_tot, P_b, e)
# PN closed form per orbit / P_b
a_kep = (G * M_tot * (P_b / (2 * np.pi))**2)**(1.0 / 3.0)
pn_rate = 6 * np.pi * G * M_tot / (c**2 * a_kep * (1 - e**2)) / P_b
assert rate > 0, f"periastron advance non-positive: {rate}"
# quadrature must match PN within a few percent
assert abs(rate - pn_rate) / pn_rate < 0.05, f"periastron quad={rate} vs PN={pn_rate}"
# magnitude ~2.34e-9 rad/s
assert abs(rate - 2.34e-9) / 2.34e-9 < 0.1, f"periastron rate {rate} (expect ~2.34e-9)"
print("gr_binary_pulsar_periastron_advance OK", rate, pn_rate)
