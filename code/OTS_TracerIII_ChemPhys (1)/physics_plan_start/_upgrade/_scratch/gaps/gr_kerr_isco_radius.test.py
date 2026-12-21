def bardeen_isco_geo(a, prograde=True):
    # Bardeen, Press & Teukolsky 1972 closed form (M=1), dimensionless r/M.
    Z1 = 1 + (1 - a**2)**(1/3) * ((1 + a)**(1/3) + (1 - a)**(1/3))
    Z2 = math.sqrt(3*a**2 + Z1**2)
    if prograde:
        return 3 + Z2 - math.sqrt((3 - Z1)*(3 + Z1 + 2*Z2))
    else:
        return 3 + Z2 + math.sqrt((3 - Z1)*(3 + Z1 + 2*Z2))

GMc2 = G * M_sun / c**2

# a=0 must give exactly Schwarzschild 6 GM/c^2.
r0 = gr_kerr_isco_radius(M_sun, 0.0)
assert abs(r0 / GMc2 - 6.0) < 1e-6, r0 / GMc2

# Prograde, a=0.9 : compare to Bardeen closed form.
a = 0.9
r_pro = gr_kerr_isco_radius(M_sun, a, prograde=True) / GMc2
r_pro_exp = bardeen_isco_geo(a, prograde=True)
assert abs(r_pro - r_pro_exp) < 1e-3, (r_pro, r_pro_exp)

# Retrograde, a=0.9 : larger radius, compare to Bardeen.
r_ret = gr_kerr_isco_radius(M_sun, a, prograde=False) / GMc2
r_ret_exp = bardeen_isco_geo(a, prograde=False)
assert abs(r_ret - r_ret_exp) < 1e-3, (r_ret, r_ret_exp)

# Physical ordering: prograde ISCO inside Schwarzschild inside retrograde.
assert r_pro < 6.0 < r_ret

print('Kerr ISCO (GM/c^2): a=0 ->%.4f ; a=0.9 pro ->%.4f (Bardeen %.4f) ; retro ->%.4f (Bardeen %.4f)'
      % (r0/GMc2, r_pro, r_pro_exp, r_ret, r_ret_exp))
