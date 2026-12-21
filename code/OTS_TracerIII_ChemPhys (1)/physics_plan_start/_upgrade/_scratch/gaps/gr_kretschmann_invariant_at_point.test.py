# Schwarzschild metric (SI units), Kretschmann K = 48 (GM/c^2)^2 / r^6 = 12 rs^2 / r^6.
t, r, th, ph = sp.symbols('t r theta phi', positive=True)
M = m.M_sun
rs = 2.0 * m.G * M / m.c**2          # Schwarzschild radius (m)
f = 1 - 2 * m.G * M / (m.c**2 * r)
g = sp.Matrix([
    [-f, 0, 0, 0],
    [0, 1 / f, 0, 0],
    [0, 0, r**2, 0],
    [0, 0, 0, r**2 * sp.sin(th)**2],
])
r0 = 10.0 * rs
K_num = m.gr_kretschmann_invariant_at_point(g, [t, r, th, ph],
                                            {t: 0.0, r: r0, th: math.pi / 2, ph: 0.0})
K_closed = 48.0 * (m.G * M / m.c**2)**2 / r0**6   # = 12 rs^2 / r0^6
assert abs(K_num - K_closed) / K_closed < 1e-6, (K_num, K_closed)
# Vacuum cross-check: Ricci scalar of the SAME metric vanishes (numerically, the float-coefficient
# expression does not cancel structurally) while the Kretschmann tidal curvature stays nonzero.
R_scalar = m.ricci_scalar_general(g, [t, r, th, ph])
R_at_pt = float(sp.N(R_scalar.subs({r: r0, th: math.pi / 2})))
assert abs(R_at_pt) < 1e-6 * K_closed, R_at_pt    # Ricci ~ machine zero on the curvature scale
assert K_num > 0.0
print("gr_kretschmann_invariant_at_point OK: K=%.6e  closed=%.6e" % (K_num, K_closed))
