def kerr_isco_prograde(M, a_spin, prograde=True):
    '''
    domain: ['General Relativity']
    subdomain: ['Black Holes', 'Kerr']
    function: "Kerr equatorial ISCO radius found by ROOT-FINDING the marginal-stability condition for circular geodesics r^2 - 6 M r +- 8 a sqrt(M r) - 3 a^2 = 0 (Bardeen-Press-Teukolsky; + for prograde, - for retrograde), solved with scipy.optimize.brentq in geometric units and rescaled to metres. Replaces the crude linear fit; cross-checked against the closed-form Z1/Z2 Bardeen expression. Exact at a=0 (6GM/c^2), a=M prograde (GM/c^2), a=M retrograde (9GM/c^2)."
    y_as_x: []
    :param M: "Black hole mass in kg"
    :param a_spin: "Spin length parameter a = J/(M c) in metres (0 <= a <= GM/c^2 for sub-extremal)"
    :param prograde: "True for the prograde (co-rotating) ISCO, False for retrograde"
    :return: "ISCO radius in metres"
    '''
    r_g = G * M / c**2                       # gravitational radius GM/c^2 (metres)
    a_star = a_spin / r_g                     # dimensionless spin a* in [0,1]
    a_star = min(max(a_star, 0.0), 1.0)
    sign = 1.0 if prograde else -1.0

    # Marginal-stability condition in M=1 units, variable r (in units of GM/c^2):
    #   F(r) = r^2 - 6 r + sign*8 a* sqrt(r) - 3 a*^2 = 0
    def F(r):
        return r**2 - 6.0 * r + sign * 8.0 * a_star * np.sqrt(r) - 3.0 * a_star**2

    # Brackets: prograde root in [1,6], retrograde root in [6,9]; widen past the exact
    # endpoints so the root is strictly interior (root sits AT r=6 when a*=0).
    if prograde:
        lo, hi = 0.999, 6.01
    else:
        lo, hi = 5.99, 9.01
    if F(lo) * F(hi) < 0.0:
        r_isco_geom = optimize.brentq(F, lo, hi, xtol=1e-14, rtol=8.9e-16)
    else:
        # Near extremal spin the prograde root degenerates to a DOUBLE root (F=F'=0),
        # so there is no sign change to bracket -> minimize F^2 instead.
        res = optimize.minimize_scalar(lambda r: F(r) ** 2, bounds=(lo, hi),
                                       method='bounded',
                                       options={'xatol': 1e-13})
        r_isco_geom = float(res.x)
    return r_isco_geom * r_g
    # check: Bardeen closed form Z1=1+(1-a*^2)^(1/3)((1+a*)^(1/3)+(1-a*)^(1/3)),
    #        Z2=sqrt(3 a*^2+Z1^2), r/M = 3+Z2 -+ sqrt((3-Z1)(3+Z1+2 Z2)).
    #        a*=0 -> 6 GM/c^2; a*=1 prograde -> GM/c^2; a*=1 retrograde -> 9 GM/c^2.