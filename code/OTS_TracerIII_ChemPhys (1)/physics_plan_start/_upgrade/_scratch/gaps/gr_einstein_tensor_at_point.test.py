# --- Non-vacuum check: flat de Sitter FLRW, a(t)=exp(H t) -> Ricci scalar R = 12 H^2. ---
t, x, y, z = sp.symbols('t x y z', real=True)
H = 2.0
a = sp.exp(H * t)
g_dS = sp.diag(-1, a**2, a**2, a**2)
G_dS, R_dS = m.gr_einstein_tensor_at_point(g_dS, [t, x, y, z],
                                           {t: 0.0, x: 0.0, y: 0.0, z: 0.0})
assert abs(R_dS - 12.0 * H**2) < 1e-9, (R_dS, 12.0 * H**2)
# Einstein tensor must be a real, NONZERO 4x4 matrix here (de Sitter is a matter/Lambda source).
assert G_dS.shape == (4, 4)
assert np.max(np.abs(G_dS)) > 1.0
# de Sitter G_{tt} = +3 H^2 (with this signature/units), spatial G_{ii} isotropic.
assert abs(G_dS[0, 0] - 3.0 * H**2) < 1e-9, G_dS[0, 0]

# --- Vacuum check: Schwarzschild -> G_{mu nu}=0 and R=0 (computed, not hardcoded). ---
tt, r, th, ph = sp.symbols('t r theta phi', positive=True)
Mbh = m.M_sun
f = 1 - 2 * m.G * Mbh / (m.c**2 * r)
g_s = sp.Matrix([[-f, 0, 0, 0], [0, 1 / f, 0, 0],
                 [0, 0, r**2, 0], [0, 0, 0, r**2 * sp.sin(th)**2]])
rs = 2.0 * m.G * Mbh / m.c**2
G_s, R_s = m.gr_einstein_tensor_at_point(g_s, [tt, r, th, ph],
                                         {tt: 0.0, r: 5.0 * rs, th: math.pi / 2, ph: 0.0})
assert np.max(np.abs(G_s)) < 1e-3, G_s          # machine-zero (curvature scales like 1/r^2)
assert abs(R_s) < 1e-6, R_s
print("gr_einstein_tensor_at_point OK: R_deSitter=%.6f  Gtt=%.6f  |G_schw|max=%.3e"
      % (R_dS, G_dS[0, 0], np.max(np.abs(G_s))))
