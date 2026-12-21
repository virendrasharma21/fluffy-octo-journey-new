def gr_ppn_shapiro_delay(M, r1, r2, b, gamma=1.0):
    """
    domain: ['General Relativity']
    subdomain: ['Experimental Tests']
    function: "dt = (1+gamma)*GM/c^3 * line-integral of 2/sqrt(b^2+l^2) dl along the photon path from -sqrt(r1^2-b^2) to +sqrt(r2^2-b^2); closed form (1+gamma)*GM/c^3*ln(4r1r2/b^2). gamma=1 in GR."
    y_as_x: ['shapiro_time_delay']
    :param M: "Mass"
    :param r1: "Distance 1"
    :param r2: "Distance 2"
    :param b: "Impact parameter"
    :param gamma: "PPN gamma (1 in GR)"
    :return: "Time delay s"
    """
    from scipy import integrate as _integrate
    pref = (1.0 + gamma) * G * M / c**3
    # photon travels along a straight line at impact parameter b; l measured from
    # the point of closest approach. r(l) = sqrt(b^2 + l^2). The extra (Shapiro)
    # coordinate time is dt = (1+gamma)(GM/c^3) * integral 2/r(l) dl.
    l1 = float(np.sqrt(max(r1**2 - b**2, 0.0)))
    l2 = float(np.sqrt(max(r2**2 - b**2, 0.0)))
    integrand = lambda l: 2.0 / np.sqrt(b**2 + l**2)
    val, _ = _integrate.quad(integrand, -l1, l2, limit=200)
    return float(pref * val)
    # check: M=M_sun, b=R_sun=6.957e8, r1=r2=AU=1.496e11, gamma=1 -> ~2.4e-4 s (round trip ~ this each leg);
    # closed form cross-check: pref*ln((r1+l1)(r2+l2)/b^2) ~ pref*ln(4 r1 r2 / b^2). quadrature must match the log.


def gw_number_of_cycles(f_low, M_chirp, f_high=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Waves']
    function: "Number of GW cycles N = integral_{f_low}^{f_high} f/(df/dt) df with df/dt=(96/5)pi^(8/3)(G M_c/c^3)^(5/3) f^(11/3); leading-order closed form (1/(32 pi^(8/3)))(G M_c/c^3)^(-5/3) f_low^(-5/3) as f_high->inf."
    y_as_x: []
    :param f_low: "Lower frequency cutoff in Hz"
    :param M_chirp: "Chirp mass in kg"
    :param f_high: "Upper frequency cutoff in Hz (default: ISCO of an equal-mass binary M=2^(6/5) M_c)"
    :return: "Number of GW cycles"
    '''
    from scipy import integrate as _integrate
    chirp = (G * M_chirp / c**3)  # seconds
    if f_high is None:
        # ISCO GW frequency for total mass M_tot; for an equal-mass binary M_tot = 2^(6/5) M_c.
        M_tot = 2.0**(6.0 / 5.0) * M_chirp
        f_high = c**3 / (6.0**1.5 * np.pi * G * M_tot)
    # df/dt for the leading (Newtonian/quadrupole) inspiral; N = int f/(df/dt) df.
    dfdt = lambda f: (96.0 / 5.0) * np.pi**(8.0 / 3.0) * chirp**(5.0 / 3.0) * f**(11.0 / 3.0)
    integrand = lambda f: f / dfdt(f)
    # The integrand ~ f^(-8/3) decays over many decades; integrate in log-frequency
    # (f = e^x, df = f dx) so the steep power law is well-sampled by adaptive quadrature.
    integrand_log = lambda x: integrand(np.exp(x)) * np.exp(x)
    val, _ = _integrate.quad(integrand_log, np.log(f_low), np.log(f_high), limit=300)
    return float(val)
    # check: f_high->inf gives (1/(32 pi^(8/3))) chirp^(-5/3) f_low^(-5/3);
    # M_c=1.2 M_sun, f_low=10 Hz -> O(10^3-10^4) cycles. Closed form analytic = (5/96/pi^(8/3))*chirp^(-5/3)*(3/5)*(f_low^(-5/3)-f_high^(-5/3)).


def kerr_isco_retrograde(a_star):
    '''
    domain: ['General Relativity']
    subdomain: ['Kerr Black Hole', 'ISCO']
    function: "Retrograde (counter-rotating) ISCO radius found from the marginal-stability condition of equatorial Kerr circular geodesics: differentiate the Bardeen circular-orbit energy E(r) and root-find dE/dr=0 (sympy.diff + brentq). Cross-check the Bardeen closed form r/M=3+Z2+sqrt((3-Z1)(3+Z1+2Z2)). a*=a/M=Jc/(GM^2)."
    y_as_x: []
    :param a_star: "Dimensionless Kerr spin a* = a/M = Jc/(G M^2), range 0..1"
    :return: "Retrograde ISCO radius in units of the gravitational radius GM/c^2 (i.e. r_isco/M)"
    '''
    from scipy import optimize as _optimize
    a = float(a_star)
    # Equatorial Kerr circular-geodesic specific energy (Bardeen 1972, geometrized M=1).
    # Retrograde branch = lower sign (a -> -a). The ISCO is the marginally stable
    # circular orbit, i.e. the extremum of E(r): dE/dr = 0.
    r = sp.symbols('r', positive=True)
    s = -1  # retrograde
    num = r**sp.Rational(3, 2) - 2 * sp.sqrt(r) + s * a
    den = r**sp.Rational(3, 4) * sp.sqrt(r**sp.Rational(3, 2) - 3 * sp.sqrt(r) + 2 * s * a)
    E = num / den
    dE = sp.diff(E, r)
    dE_f = sp.lambdify(r, dE, 'numpy')
    # retrograde ISCO lies in [6, 9] for a* in [0,1]; bracket generously.
    lo, hi = 6.0 - 1e-6, 9.5
    # ensure sign change; fall back to Bardeen closed form bracket if needed
    f_lo, f_hi = float(dE_f(lo)), float(dE_f(hi))
    if f_lo == 0.0:
        r_isco = lo
    else:
        if f_lo * f_hi > 0:
            hi = 10.0
        r_isco = float(_optimize.brentq(lambda x: float(dE_f(x)), lo, hi, xtol=1e-12))
    return r_isco
    # check: a_star=0 -> 6.0 (Schwarzschild ISCO); a_star=1 retrograde -> 9.0; monotonically increasing in a*.
    # Bardeen closed form cross-check: Z1=1+(1-a^2)^(1/3)*((1+a)^(1/3)+(1-a)^(1/3)); Z2=sqrt(3a^2+Z1^2);
    # r/M = 3 + Z2 + sqrt((3-Z1)(3+Z1+2Z2)).


def killing_vector_energy(g_metric, xi_up, p_up, coord_values):
    '''
    domain: ['General Relativity']
    subdomain: ['Differential Geometry', 'Symmetries']
    function: "Killing-vector conserved quantity via full metric contraction E = -g_{mu nu} xi^mu p^nu (numpy.einsum over the metric evaluated at the point). For a stationary metric xi^mu=(1,0,0,0) this reduces to E=-g_tt p^t."
    y_as_x: ['schwarzschild_effective_potential']
    :param g_metric: "4x4 sympy Matrix metric g_{mu nu} in the coordinate symbols"
    :param xi_up: "length-4 array of contravariant Killing-vector components xi^mu"
    :param p_up: "length-4 array of contravariant 4-momentum components p^mu"
    :param coord_values: "dict {coord_symbol: value} substituted into the metric"
    :return: "Conserved energy"
    '''
    g_num = np.array(
        [[float(g_metric[i, j].subs(coord_values)) for j in range(4)] for i in range(4)],
        dtype=float)
    xi = np.asarray(xi_up, dtype=float)
    p = np.asarray(p_up, dtype=float)
    E = -np.einsum('mn,m,n->', g_num, xi, p)
    return float(E)
    # check: Schwarzschild g_tt=-(1-r_s/r), r_s=2GM/c^2, at r=4GM/c^2 -> g_tt=-1/2; xi^mu=(1,0,0,0),
    # p^mu=(2.0,0,0,0) -> E = -g_tt*p^t = 0.5*2.0 = 1.0 (matches -g_tt p^t cross-check).


def ppn_perihelion_precession(gamma_ppn, beta_ppn, M, a_semi, e):
    '''
    domain: ['General Relativity']
    subdomain: ['Experimental Tests', 'PPN']
    function: "Perihelion precession as the orbit integral delta_phi = 2*integral_{r_p}^{r_a} (dphi/dr) dr - 2*pi over one radial period, from the PPN effective-potential orbit equation; weak-field closed form (6 pi GM/(a(1-e^2)c^2))*(2+2 gamma-beta)/3 as cross-check."
    y_as_x: ['orbital_precession_schwarzschild']
    :param gamma_ppn: "PPN gamma (1 in GR)"
    :param beta_ppn: "PPN beta (1 in GR)"
    :param M: "Central mass in kg"
    :param a_semi: "Semi-major axis in metres"
    :param e: "Eccentricity"
    :return: "Precession per orbit in radians"
    '''
    from scipy import integrate as _integrate
    rs = 2.0 * G * M / c**2  # Schwarzschild radius (m)
    rp = a_semi * (1.0 - e)  # pericentre
    ra = a_semi * (1.0 + e)  # apocentre
    up = 1.0 / rp            # turning point in u = 1/r (largest u)
    ua = 1.0 / ra            # turning point in u = 1/r (smallest u)
    g = (2.0 + 2.0 * gamma_ppn - beta_ppn)

    # PPN orbit equation in u = 1/r:  (du/dphi)^2 = G(u) = alpha + b*u - u^2 + delta*u^3.
    # The relativistic cubic term controls the apsidal advance. For Schwarzschild the
    # exact coefficient is r_s; the PPN generalisation scales the precession by g/3,
    # i.e. delta = r_s * (2+2*gamma-beta)/3 = (2/3)*g*(GM/c^2).
    delta = rs * g / 3.0
    # G(u) has three real roots; two are the physical turning points ua, up. Matching
    # the u^2 coefficient (-1) fixes the third root: delta*(ua+up+u3) = 1.
    u3 = 1.0 / delta - ua - up
    # On [ua, up] the cubic factorises as G(u) = delta*(up-u)*(u-ua)*(u3-u) >= 0.
    def Gfun(u):
        return delta * (up - u) * (u - ua) * (u3 - u)

    # The apsidal angle is Delta = integral_{ua}^{up} du / sqrt(G(u)); inverse-square-root
    # endpoint singularities are removed by u = um + amp*sin(psi).
    um = 0.5 * (up + ua)
    amp = 0.5 * (up - ua)

    def integrand_psi(psi):
        u = um + amp * np.sin(psi)
        gu = Gfun(u)
        if gu <= 0.0:
            return 0.0
        # du = amp*cos(psi) dpsi; the cos cancels the sqrt(turning-point) singularity.
        return amp * np.cos(psi) / np.sqrt(gu)

    half, _ = _integrate.quad(integrand_psi, -np.pi / 2, np.pi / 2, limit=400)
    delta_phi = 2.0 * half - 2.0 * np.pi
    return float(delta_phi)
    # check: Mercury M=M_sun, a=5.79e10, e=0.2056, gamma=beta=1 -> ~5.0e-7 rad/orbit
    # (43 arcsec/century over ~415 orbits). Weak-field closed form: 6*pi*G*M/(a*(1-e^2)*c^2)*(2+2*gamma-beta)/3.
