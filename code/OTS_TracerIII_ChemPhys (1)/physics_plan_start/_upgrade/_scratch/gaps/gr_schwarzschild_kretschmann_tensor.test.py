# Test gr_schwarzschild_kretschmann_tensor against the closed form 48 G^2 M^2/(c^4 r^6).
# The function computes K purely by tensor calculus (Christoffel->Riemann->contract);
# the closed form here is an INDEPENDENT cross-check, never used in the body.
G = m.G; c = m.c; M_sun = m.M_sun
M = M_sun
r = 1.0e7  # metres, well outside r_s ~ 2953 m
K, R = m.gr_schwarzschild_kretschmann_tensor(M, r, theta=math.pi / 2)
K_closed = 48.0 * G**2 * M**2 / (c**4 * r**6)
assert K > 0.0, f"Kretschmann must be positive, got {K}"
rel = abs(K - K_closed) / K_closed
assert rel < 1e-9, f"K={K} vs closed {K_closed}, rel err {rel}"
# Ricci scalar is a derived vacuum result: must be ~0 (curved spacetime, K!=0, but Ricci-flat).
assert abs(R) < 1e-9 * K_closed + 1e-12, f"Schwarzschild is vacuum: R should be ~0, got {R}"
# theta-independence (equatorial vs off-equatorial give the same K for Schwarzschild).
K2, _ = m.gr_schwarzschild_kretschmann_tensor(M, r, theta=0.7)
assert abs(K2 - K) / K < 1e-9, f"K must be theta-independent: {K} vs {K2}"
print(f"OK Schwarzschild Kretschmann: K={K:.6e} m^-4 (closed {K_closed:.6e}), R={R:.3e}")
