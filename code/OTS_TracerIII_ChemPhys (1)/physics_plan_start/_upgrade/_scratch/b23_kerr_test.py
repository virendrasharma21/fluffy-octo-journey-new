Gc = const.G
cc = const.c
Msun = 1.989e30
M = 5.0 * Msun
rs = 2.0 * Gc * M / cc**2

# a=0 -> diagonal Schwarzschild metric
r = 5.0 * rs
th = 1.1
g0 = m.kerr_metric(r, th, M, 0.0)
assert g0.shape == (4, 4)
assert abs(g0[0, 0] - (-(1.0 - rs / r))) < 1e-12 * abs(g0[0, 0]), g0[0, 0]
assert abs(g0[0, 3]) < 1e-30, g0[0, 3]                      # no frame dragging at a=0
assert abs(g0[1, 1] - 1.0 / (1.0 - rs / r)) < 1e-9 * g0[1, 1], g0[1, 1]
assert abs(g0[2, 2] - r**2) < 1e-6 * r**2, g0[2, 2]
assert abs(g0[3, 3] - r**2 * np.sin(th)**2) < 1e-6 * g0[3, 3], g0[3, 3]

# a=0, r=rs -> g_tt = 0 (horizon)
g_hor = m.kerr_metric(rs, np.pi / 2, M, 0.0)
assert abs(g_hor[0, 0]) < 1e-9, g_hor[0, 0]

# Spinning case: off-diagonal frame-dragging term must be nonzero & symmetric
a = 0.7 * (rs / 2)
gk = m.kerr_metric(r, th, M, a)
assert abs(gk[0, 3]) > 0, gk[0, 3]
assert abs(gk[0, 3] - gk[3, 0]) < 1e-30, (gk[0, 3], gk[3, 0])

# Kerr determinant identity: det(g) = -Sigma^2 sin^2(theta)
Sigma = r**2 + a**2 * np.cos(th)**2
det = np.linalg.det(gk)
expected_det = -Sigma**2 * np.sin(th)**2
assert abs(det - expected_det) < 1e-6 * abs(expected_det), (det, expected_det)

# Cross-check vacuum: assemble the SAME metric symbolically and verify Ricci scalar = 0.
rsym, thsym = sp.symbols('r theta', positive=True)
Msym = sp.Symbol('M', positive=True)
asym = sp.Symbol('a', nonnegative=True)
rs_s = 2 * sp.Symbol('Gc', positive=True) * Msym / sp.Symbol('cc', positive=True)**2
# use geometric form: set rs symbol directly to keep expression small
rs_sym = sp.Symbol('rs', positive=True)
Sig = rsym**2 + asym**2 * sp.cos(thsym)**2
Delt = rsym**2 - rs_sym * rsym + asym**2
s2 = sp.sin(thsym)**2
gtt = -(1 - rs_sym * rsym / Sig)
gtp = -rs_sym * rsym * asym * s2 / Sig
grr = Sig / Delt
gthth = Sig
gpp = (rsym**2 + asym**2 + rs_sym * rsym * asym**2 * s2 / Sig) * s2
gmat = sp.Matrix([[gtt, 0, 0, gtp],
                  [0, grr, 0, 0],
                  [0, 0, gthth, 0],
                  [gtp, 0, 0, gpp]])
R = m.ricci_scalar_general(gmat, [sp.Symbol('t'), rsym, thsym, sp.Symbol('phi')])
assert sp.simplify(R) == 0, R
print("kerr ok", det, expected_det, "Ricci scalar =", R)
