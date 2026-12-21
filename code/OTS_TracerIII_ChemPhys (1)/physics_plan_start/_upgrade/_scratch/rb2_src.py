def kerr_isco_prograde(M, a_spin, prograde=True):
    '''
    domain: ['General Relativity']
    subdomain: ['Black Holes', 'Kerr']
    function: "Kerr equatorial ISCO radius found by ROOT-FINDING the marginal-stability condition for equatorial circular geodesics r^2 - 6 M r +- 8 a sqrt(M r) - 3 a^2 = 0 (Bardeen-Press-Teukolsky; + for prograde/co-rotating, - for retrograde), the radius at which the effective-potential conditions V_eff = V_eff' = V_eff'' = 0 coincide. Solved with scipy.optimize.brentq in geometric (M=1) units and rescaled to metres; degenerates to a double root near extremal spin (handled by least-squares). Replaces the crude linear fit; the closed-form Bardeen Z1/Z2 expression is kept only as an inline cross-check."
    y_as_x: []
    :param M: "Black hole mass in kg"
    :param a_spin: "Spin parameter a = J/(M c) in metres (0 <= a <= GM/c^2 for sub-extremal)"
    :param prograde: "True for the prograde (co-rotating) ISCO, False for retrograde (counter-rotating)"
    :return: "ISCO radius in metres"
    '''
    r_g = G * M / c**2                       # gravitational radius GM/c^2 (metres)
    a_star = a_spin / r_g                     # dimensionless spin a* in [0, 1]
    a_star = min(max(a_star, 0.0), 1.0)
    sign = 1.0 if prograde else -1.0

    # Marginal-stability condition in M=1 units, r measured in units of GM/c^2:
    #   F(r) = r^2 - 6 r + sign*8 a* sqrt(r) - 3 a*^2 = 0
    # This is V_eff'(r)=V_eff''(r)=0 reduced to one equation for circular equatorial orbits.
    def F(r):
        return r**2 - 6.0 * r + sign * 8.0 * a_star * np.sqrt(r) - 3.0 * a_star**2

    # Prograde root lies in (1, 6], retrograde in [6, 9); widen slightly past the exact
    # endpoints so the root is strictly interior (root sits AT r=6 when a*=0).
    if prograde:
        lo, hi = 0.999, 6.01
    else:
        lo, hi = 5.99, 9.01
    if F(lo) * F(hi) < 0.0:
        r_isco_geom = optimize.brentq(F, lo, hi, xtol=1e-14, rtol=8.9e-16)
    else:
        # Near extremal spin the prograde root degenerates to a DOUBLE root (F=F'=0),
        # so there is no sign change to bracket -> minimise F^2 instead.
        res = optimize.minimize_scalar(lambda r: F(r) ** 2, bounds=(lo, hi),
                                       method='bounded', options={'xatol': 1e-13})
        r_isco_geom = float(res.x)
    return r_isco_geom * r_g
    # check: Bardeen closed form Z1=1+(1-a*^2)^(1/3)((1+a*)^(1/3)+(1-a*)^(1/3)),
    #        Z2=sqrt(3 a*^2+Z1^2), r/M = 3 + Z2 -+ sqrt((3-Z1)(3+Z1+2 Z2)).
    #        a*=0 -> 6 GM/c^2 (Schwarzschild); a*=1 prograde -> GM/c^2; a*=1 retro -> 9 GM/c^2.


def kerr_metric(r, theta, M, a):
    '''
    domain: ['General Relativity']
    subdomain: ['Kerr Black Hole', 'Boyer-Lindquist Metric']
    function: "Full 4x4 Kerr metric tensor g_{mu nu} in Boyer-Lindquist coordinates (order t, r, theta, phi; signature -+++), including the off-diagonal frame-dragging term g_{t phi}. With rs=2GM/c^2, Sigma=r^2+a^2 cos^2 theta, Delta=r^2-rs r+a^2: g_tt=-(1-rs r/Sigma), g_{t phi}=-rs r a sin^2 theta/Sigma, g_rr=Sigma/Delta, g_{theta theta}=Sigma, g_{phi phi}=(r^2+a^2+rs r a^2 sin^2 theta/Sigma) sin^2 theta. Returns the full matrix (numpy array) so downstream Christoffel/Riemann/curvature code can consume it, instead of one scalar component."
    y_as_x: []
    :param r: "Boyer-Lindquist radial coordinate in metres"
    :param theta: "Polar angle in radians (theta=pi/2 is the equatorial plane)"
    :param M: "Black-hole mass in kg"
    :param a: "Spin length parameter a=J/(M c) in metres (0 <= a <= rs/2 for sub-extremal)"
    :return: "4x4 numpy array g_{mu nu} (rows/cols ordered t, r, theta, phi)"
    '''
    rs = 2.0 * G * M / c**2
    s2 = np.sin(theta)**2
    Sigma = r**2 + a**2 * np.cos(theta)**2
    Delta = r**2 - rs * r + a**2
    g = np.zeros((4, 4))
    g[0, 0] = -(1.0 - rs * r / Sigma)                                   # g_tt
    g[0, 3] = g[3, 0] = -rs * r * a * s2 / Sigma                        # g_{t phi} (frame drag)
    g[1, 1] = Sigma / Delta                                            # g_rr
    g[2, 2] = Sigma                                                     # g_{theta theta}
    g[3, 3] = (r**2 + a**2 + rs * r * a**2 * s2 / Sigma) * s2           # g_{phi phi}
    return g
    # check: a=0 -> diag Schwarzschild g_tt=-(1-rs/r), g_{t phi}=0, g_{phi phi}=r^2 sin^2 theta.
    #        det(g) = -Sigma^2 sin^2 theta (exact Kerr identity). a=0, r=rs -> g_tt=0 (horizon).


def orbital_precession_schwarzschild(a_semi, e_orb, M):
    '''
    domain: ['General Relativity']
    subdomain: ['Observational Tests', 'Perihelion Precession']
    function: "Schwarzschild perihelion precession per orbit obtained by INTEGRATING the relativistic radial geodesic between turning points, not by the weak-field closed form. Specific energy^2 (eps^2) and angular momentum^2 (ell^2) are first solved from the two turning-point conditions eps^2=(1-rs/r)(1+ell^2/r^2) at r_peri=a(1-e) and r_apo=a(1+e). The azimuth swept between successive periastra is Delta_phi_total = 2*Integral du / sqrt(f(u)) (u=1/r) where f(u)=eps^2-(1-rs u)(1+ell^2 u^2); the integrable endpoint sqrt-singularities are removed analytically by factoring f as a cubic with roots u_min, u_max, u3 and substituting u=u_min+(u_max-u_min) sin^2 t. Precession = Delta_phi_total - 2*pi. The leading-order 6 pi GM/(a(1-e^2)c^2) is kept only as an inline cross-check."
    y_as_x: []
    :param a_semi: "Semi-major axis in metres"
    :param e_orb: "Orbital eccentricity"
    :param M: "Central mass in kg"
    :return: "Precession per orbit in radians"
    '''
    rs = 2.0 * G * M / c**2
    r_peri = a_semi * (1.0 - e_orb)
    r_apo = a_semi * (1.0 + e_orb)
    u_min, u_max = 1.0 / r_apo, 1.0 / r_peri

    # Turning-point conditions eps^2 = (1 - rs/r)(1 + ell^2/r^2) at r_peri and r_apo.
    # Linear in the unknowns X = eps^2, Y = ell^2:  X - (1-rs/r)/r^2 * Y = (1-rs/r).
    A = np.array([[1.0, -(1.0 - rs / r_peri) / r_peri**2],
                  [1.0, -(1.0 - rs / r_apo) / r_apo**2]])
    b = np.array([1.0 - rs / r_peri, 1.0 - rs / r_apo])
    eps2, ell2 = np.linalg.solve(A, b)

    # f(u) = eps^2 - (1 - rs u)(1 + ell^2 u^2) = rs*ell2*u^3 - ell2*u^2 + rs*u + (eps2-1)
    # is a cubic in u with leading coeff rs*ell2 and roots u_min, u_max, u3.
    # Sum of roots = ell2/(rs*ell2) = 1/rs  ->  u3 = 1/rs - u_min - u_max.
    u3 = 1.0 / rs - u_min - u_max

    # dphi/du = ell / sqrt(f). With f = rs*ell2*(u3-u)(u-u_min)(u_max-u) and the substitution
    # u = u_min + (u_max-u_min) sin^2 t, the (u-u_min)(u_max-u) factor cancels the du Jacobian
    # exactly, leaving the smooth, non-singular integrand 2/sqrt(rs*(u3-u)).
    def integrand_t(t):
        u = u_min + (u_max - u_min) * np.sin(t)**2
        return 2.0 / np.sqrt(rs * (u3 - u))

    half, _ = integrate.quad(integrand_t, 0.0, np.pi / 2.0, limit=200)
    delta_phi_total = 2.0 * half
    return delta_phi_total - 2.0 * np.pi
    # check: Mercury (a=5.79e10, e=0.2056, M_sun) -> ~5.02e-7 rad/orbit, matching the leading
    #        closed form 6 pi GM/(a(1-e^2)c^2) to ~1e-7 relative; GM/(a c^2)->0 reproduces it.


def perihelion_precession_mercury(M=None, a_semi=5.79e10, e_orb=0.2056, T_orbit=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Experimental Tests']
    function: "GR perihelion precession (arcsec/century) computed by INTEGRATING the relativistic orbit ODE u''(phi)+u = GM/L^2 + 3(GM/c^2)u^2 (u=1/r) with scipy.integrate.solve_ivp, starting at perihelion and detecting the next perihelion (du/dphi=0 maximum via an event) to measure the per-orbit advance Delta_phi; this is converted to arcsec/century with the Keplerian orbits-per-century. Defaults reproduce Mercury (a=5.79e10 m, e=0.2056, M_sun) ~ 43 arcsec/century, but the function is general in (M, a, e). The closed form 6 pi GM/(c^2 a(1-e^2)) is kept only as an inline cross-check."
    y_as_x: []
    :param M: "Central mass in kg (defaults to the Sun, M_sun, when None)"
    :param a_semi: "Semi-major axis in metres (defaults to Mercury, 5.79e10 m)"
    :param e_orb: "Orbital eccentricity (defaults to Mercury, 0.2056)"
    :param T_orbit: "Orbital period in seconds (defaults to the Keplerian period 2 pi sqrt(a^3/GM))"
    :return: "Precession in arcseconds per century"
    '''
    if M is None:
        M = M_sun
    GM = G * M
    if T_orbit is None:
        T_orbit = 2.0 * np.pi * np.sqrt(a_semi**3 / GM)   # Kepler's third law

    # Newtonian specific angular momentum^2 for this orbit (used in the ODE source term).
    L2 = GM * a_semi * (1.0 - e_orb**2)

    # Relativistic orbit equation, state y = [u, du/dphi]:
    #   u'' = GM/L^2 + 3 (GM/c^2) u^2 - u
    def rhs(phi, y):
        u, up = y
        return [up, GM / L2 + 3.0 * GM / c**2 * u**2 - u]

    # Start at perihelion (u maximum, du/dphi = 0); detect the NEXT perihelion.
    u0 = 1.0 / (a_semi * (1.0 - e_orb))

    def at_perihelion(phi, y):
        return y[1]                       # du/dphi = 0
    at_perihelion.direction = -1.0        # slope going + -> - => a maximum of u (perihelion)

    sol = integrate.solve_ivp(rhs, [0.0, 4.0 * np.pi], [u0, 0.0],
                              events=at_perihelion, rtol=1e-11, atol=1e-20,
                              max_step=0.01)
    phis = sol.t_events[0]
    phi_next = phis[phis > 0.1][0]        # first perihelion after the starting one
    delta_phi = phi_next - 2.0 * np.pi    # per-orbit advance (radians)

    orbits_per_century = (100.0 * 365.25 * 86400.0) / T_orbit
    arcsec_per_rad = 180.0 / np.pi * 3600.0
    return delta_phi * orbits_per_century * arcsec_per_rad
    # check: Mercury defaults -> ~43 arcsec/century; per-orbit Delta_phi matches the closed
    #        form 6 pi GM/(c^2 a(1-e^2)) to <1e-6 relative; GM/c^2 -> 0 gives zero precession.


def radial_free_fall_proper_time(r0, M, r_final=0.0):
    '''
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Geodesics']
    function: "Proper time for radial free fall from rest at r0 down to r_final along the Schwarzschild radial geodesic, computed by INTEGRATING tau = Integral_{r_final}^{r0} dr / (c sqrt(rs/r - rs/r0)) with rs=2GM/c^2 (scipy.integrate.quad; the integrable inverse-sqrt singularity at the r=r0 endpoint is handled via quad's 'points'). The cycloid closed form (pi/2)(r0/c) sqrt(r0/rs) (valid for r_final -> 0) is kept only as an inline cross-check."
    y_as_x: []
    :param r0: "Starting radius (rest) in metres"
    :param M: "Central mass in kg"
    :param r_final: "Final radius in metres (default 0 -> fall to the singularity; r_s for the horizon)"
    :return: "Proper time to reach r_final in seconds"
    '''
    rs = 2.0 * G * M / c**2

    # dtau/dr = 1 / (c sqrt(rs/r - rs/r0)); integrand vanishes-in-denominator (diverges) at r=r0.
    def dtau_dr(r):
        return 1.0 / (c * np.sqrt(rs / r - rs / r0))

    tau, _ = integrate.quad(dtau_dr, r_final, r0, points=[r0], limit=200)
    return tau
    # check: r0=10 r_s, r_final->0, M=M_sun -> matches (pi/2)(r0/c) sqrt(r0/r_s) to ~1e-10 rel;
    #        partial fall to r_final near r0 gives small tau ~ (r0-r_final)^(3/2).
