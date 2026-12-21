# Test gr_kerr_kretschmann_scalar via genuine tensor calculus against the Boyer-Lindquist
# closed form K = 48 M_g^2 (u^3 - 15 u^2 v + 15 u v^2 - v^3)/(u+v)^6, u=r^2, v=a^2 cos^2(theta),
# M_g = G M/c^2 (geometric mass). The closed form is an INDEPENDENT cross-check only.
G = m.G; c = m.c; M_sun = m.M_sun
M = M_sun
rs = 2.0 * G * M / c**2

def kerr_K_closed(r, theta, a):
    u = r**2
    v = a**2 * math.cos(theta)**2
    Mg = G * M / c**2
    return 48.0 * Mg**2 * (u**3 - 15.0*u**2*v + 15.0*u*v**2 - v**3) / (u + v)**6

# (1) Rotating case, off-equatorial: full non-diagonal Kerr.
r1, th1, a1 = 1.0e7, 0.9, 0.5 * rs
K1, ric1 = m.gr_kerr_kretschmann_scalar(M, r1, th1, a1)
Kc1 = kerr_K_closed(r1, th1, a1)
assert K1 > 0.0, f"K must be positive, got {K1}"
rel1 = abs(K1 - Kc1) / abs(Kc1)
assert rel1 < 1e-9, f"Kerr K={K1} vs closed {Kc1}, rel {rel1}"
# Ricci must be ~0 (vacuum) even for a != 0: ric1 is the dimensionless max|Ricci|/max|Riemann|.
assert ric1 < 1e-9, f"Kerr is vacuum: Ricci/Riemann={ric1} should be ~0"

# (2) Equatorial rotating case.
r2, th2, a2 = 8.0e6, math.pi/2, 0.7 * rs
K2, ric2 = m.gr_kerr_kretschmann_scalar(M, r2, th2, a2)
Kc2 = kerr_K_closed(r2, th2, a2)
assert abs(K2 - Kc2) / abs(Kc2) < 1e-9, f"equatorial Kerr K={K2} vs {Kc2}"
assert ric2 < 1e-9, f"vacuum Ricci/Riemann check failed: {ric2}"

# (3) a -> 0 must recover Schwarzschild 48 G^2 M^2/(c^4 r^6).
r3 = 1.2e7
K3, _ = m.gr_kerr_kretschmann_scalar(M, r3, math.pi/2, 0.0)
K3_schw = 48.0 * G**2 * M**2 / (c**4 * r3**6)
assert abs(K3 - K3_schw) / K3_schw < 1e-9, f"a=0 must give Schwarzschild: {K3} vs {K3_schw}"

print(f"OK Kerr Kretschmann: K(a=0.5rs,off-eq)={K1:.6e} (closed {Kc1:.6e}, rel {rel1:.1e}); "
      f"max|Ricci|={ric1:.2e}; a->0 -> Schwarzschild {K3:.6e}")
