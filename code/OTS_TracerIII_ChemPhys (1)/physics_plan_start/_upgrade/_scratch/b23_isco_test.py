Gc = const.G
cc = const.c
Msun = 1.989e30
M = 10.0 * Msun
r_g = Gc * M / cc**2

# a*=0 -> Schwarzschild ISCO 6 GM/c^2
r0 = m.kerr_isco_prograde(M, 0.0)
assert abs(r0 - 6.0 * r_g) < 1e-9 * 6.0 * r_g, (r0, 6 * r_g)

# a*=1 prograde -> GM/c^2.  At exactly extremal a*=1 this is a DOUBLE root (F=F'=0),
# so brentq precision is intrinsically limited; allow a looser tol at the singular point.
a_ext = r_g  # a = J/(Mc) = GM/c^2 at extremal
r_pro = m.kerr_isco_prograde(M, a_ext, prograde=True)
assert abs(r_pro - 1.0 * r_g) < 1e-4 * r_g, (r_pro, r_g)

# a*=1 retrograde -> 9 GM/c^2
r_ret = m.kerr_isco_prograde(M, a_ext, prograde=False)
assert abs(r_ret - 9.0 * r_g) < 1e-6 * 9.0 * r_g, (r_ret, 9 * r_g)

# Intermediate spin a*=0.5: cross-check against Bardeen closed form
def bardeen(a_star, prograde=True):
    Z1 = 1 + (1 - a_star**2)**(1/3) * ((1 + a_star)**(1/3) + (1 - a_star)**(1/3))
    Z2 = np.sqrt(3 * a_star**2 + Z1**2)
    s = -1.0 if prograde else 1.0
    return 3 + Z2 + s * np.sqrt((3 - Z1) * (3 + Z1 + 2 * Z2))

for astar in [0.1, 0.3, 0.5, 0.7, 0.9, 0.998]:
    a = astar * r_g
    rp = m.kerr_isco_prograde(M, a, prograde=True) / r_g
    rr = m.kerr_isco_prograde(M, a, prograde=False) / r_g
    assert abs(rp - bardeen(astar, True)) < 1e-6, (astar, rp, bardeen(astar, True))
    assert abs(rr - bardeen(astar, False)) < 1e-6, (astar, rr, bardeen(astar, False))

# prograde ISCO must shrink with spin, retrograde must grow
assert m.kerr_isco_prograde(M, 0.9 * r_g, True) < m.kerr_isco_prograde(M, 0.1 * r_g, True)
assert m.kerr_isco_prograde(M, 0.9 * r_g, False) > m.kerr_isco_prograde(M, 0.1 * r_g, False)
print("isco ok", r0 / r_g, r_pro / r_g, r_ret / r_g)
