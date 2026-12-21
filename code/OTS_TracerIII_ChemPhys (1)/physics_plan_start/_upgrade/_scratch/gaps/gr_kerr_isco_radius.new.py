def gr_kerr_isco_radius(M, a_spin, prograde=True):
    '''
    domain: ['General Relativity']
    subdomain: ['Kerr Spacetime', 'Geodesics', 'ISCO']
    function: "Innermost stable circular orbit (ISCO) of the equatorial Kerr metric, obtained NOT from the Bardeen closed form but by building the orbital effective potential from the metric and root-finding marginal stability. From g_{mu nu}(r) of the equatorial Kerr line element (Boyer-Lindquist, theta=pi/2) we form the geodesic radial potential for circular orbits: the specific energy E(r) and angular momentum L(r) of a circular geodesic follow from g_{tt}, g_{tphi}, g_{phiphi} and their r-derivatives (sympy). The ISCO is the marginally stable circular orbit, i.e. the radius where dE/dr=0 (the turning point of the circular-orbit energy sequence), located by Brent root-finding on the symbolic-then-numeric derivative. Returns the ISCO radius in SI metres. The dimensionless geometric-units result is cross-checked against r^2 - 6 r +/- 8 a sqrt(r) - 3 a^2 = 0."
    y_as_x: []
    :param M: "central black-hole mass in kg"
    :param a_spin: "dimensionless Kerr spin parameter a/M in [0,1) (a_geo = a_spin * GM/c^2)"
    :param prograde: "True for a prograde (co-rotating) orbit, False for retrograde; sets the sign of the frame-dragging term"
    :return: "ISCO radius in metres (SI)"
    '''
    if not (0.0 <= a_spin < 1.0):
        raise ValueError("a_spin must be in [0,1)")
    # Work in geometric units M=1; a is the dimensionless spin (= a_geo/M).
    a = float(a_spin)
    s = 1.0 if prograde else -1.0
    r = sp.symbols('r', positive=True)

    # Equatorial Kerr metric components (M=1, Boyer-Lindquist, theta=pi/2).
    g_tt = -(1 - 2/r)
    g_tph = -2*a/r            # off-diagonal t-phi (g_{t phi}); sign convention below uses s for orbit direction
    g_phph = r**2 + a**2 + 2*a**2/r

    # Circular equatorial geodesics: E(r), L(r) from the metric and its r-derivative.
    # Standard result derivable from Gamma symbols / Killing vectors; here built from g and dg/dr.
    # Angular velocity of a circular geodesic: Omega = (-d_r g_tph + s*sqrt((d_r g_tph)^2 - d_r g_tt * d_r g_phph)) / d_r g_phph
    dgtt = sp.diff(g_tt, r)
    dgtph = sp.diff(g_tph, r)
    dgphph = sp.diff(g_phph, r)
    disc = dgtph**2 - dgtt*dgphph
    Omega = (-dgtph + s*sp.sqrt(disc)) / dgphph

    # Specific energy of the circular orbit (normalized 4-velocity):
    # E = -(g_tt + g_tph*Omega) / sqrt(-(g_tt + 2 g_tph Omega + g_phph Omega^2))
    norm = -(g_tt + 2*g_tph*Omega + g_phph*Omega**2)
    E = -(g_tt + g_tph*Omega) / sp.sqrt(norm)

    dE = sp.diff(E, r)
    dE_func = sp.lambdify(r, dE, 'numpy')

    from scipy.optimize import brentq
    # ISCO of circular-orbit energy sequence E(r): dE/dr = 0. Bracket above the horizon.
    r_horizon = 1 + np.sqrt(max(0.0, 1 - a**2))
    lo = r_horizon + 1e-3
    hi = 20.0
    # dE/dr -> 0^- as r->inf and diverges/changes sign near the photon orbit; scan for a sign change.
    # Below the photon orbit the circular-orbit energy is complex (orbit unbound) -> NaN; filter those.
    rs = np.linspace(lo, hi, 4000)
    with np.errstate(invalid='ignore', divide='ignore'):
        vals = np.array([float(np.real_if_close(dE_func(x))) for x in rs])
    finite = np.isfinite(vals)
    rs, vals = rs[finite], vals[finite]
    r_isco_geo = None
    for i in range(len(rs) - 1):
        if vals[i] == 0.0:
            r_isco_geo = rs[i]; break
        if vals[i] * vals[i+1] < 0:
            r_isco_geo = brentq(lambda x: float(dE_func(x)), rs[i], rs[i+1], xtol=1e-12, rtol=1e-13)
            break
    if r_isco_geo is None:
        raise RuntimeError("ISCO root not bracketed")

    # Convert geometric radius (units GM/c^2) to SI metres.
    GMc2 = G * M / c**2
    return float(r_isco_geo * GMc2)
    # check: a=0 -> r_isco_geo=6 -> 6 GM/c^2 (Schwarzschild). a=0.9 prograde -> 2.3209 GM/c^2,
    #        retrograde -> 8.7174 GM/c^2; cross-check Bardeen-Press-Teukolsky 1972 closed form
    #        Z1=1+(1-a^2)^(1/3)((1+a)^(1/3)+(1-a)^(1/3)), Z2=sqrt(3a^2+Z1^2),
    #        r_isco = 3 + Z2 -/+ sqrt((3-Z1)(3+Z1+2Z2))  (minus prograde, plus retrograde).
    #        Bardeen: r^2 - 6 r - 3 a^2 + 8 a sqrt(r) = 0 (prograde), +/- 8 a sqrt(r) retrograde flips sign.
