# Schwarzschild metric in geometric units G=c=1, M=1.
t, r, th, ph, M = sp.symbols('t r theta phi M', positive=True)
f = 1 - 2*M/r
g = sp.diag(-f, 1/f, r**2, r**2*sp.sin(th)**2)
coords = [t, r, th, ph]
subs = {M: 1, r: 10, th: sp.pi/2}

out = gr_curvature_invariants_from_metric(g, coords, subs)

# Vacuum: Ricci scalar and Einstein tensor vanish (DERIVED, not hardcoded).
assert abs(out['ricci_scalar']) < 1e-9, out['ricci_scalar']
assert out['max_abs_einstein'] < 1e-9, out['max_abs_einstein']
for row in out['ricci_tensor']:
    for v in row:
        assert abs(v) < 1e-9, v

# Kretschmann K = 48 M^2 / r^6 (G=c=1) = 48 / 1e6 = 4.8e-5.
K_expected = 48.0 * 1.0**2 / 10.0**6
assert abs(out['kretschmann'] - K_expected) / K_expected < 1e-9, (out['kretschmann'], K_expected)

print('Schwarzschild: R=%.3e, |G|_max=%.3e, K=%.6e (expected %.6e)' %
      (out['ricci_scalar'], out['max_abs_einstein'], out['kretschmann'], K_expected))
