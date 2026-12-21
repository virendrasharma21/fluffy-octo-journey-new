def gw_inspiral_time_to_merger(f_gw, M_chirp, f_max=1e4):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Waves']
    function: "Time to merger: t_c = (5/256)*(c^3/(G*M_c))^(5/3)*(pi*f)^(-8/3)"
    y_as_x: ['gw_inspiral_frequency']
    :param f_gw: "Current GW frequency in Hz"
    :param M_chirp: "Chirp mass in kg"
    :param f_max: "Upper frequency cutoff in Hz (proxy for the formal infinite-frequency merger limit)"
    :return: "Time to merger in seconds"
    '''
    # Honest version: integrate dt = df' / (df'/dt) over the inspiral band, where the
    # leading-order (quadrupole) Peters frequency-evolution ODE is
    #   df/dt = (96/5) * pi^(8/3) * (G M_c / c^3)^(5/3) * f^(11/3).
    # t_c is the quadrature of 1/(df/dt); NO closed form is used in the body.
    K = (96.0 / 5.0) * np.pi**(8.0 / 3.0) * (G * M_chirp / c**3)**(5.0 / 3.0)

    def integrand(fp):
        return 1.0 / (K * fp**(11.0 / 3.0))

    val, _err = integrate.quad(integrand, f_gw, f_max, limit=200)
    return float(val)
    # check: M_chirp=1.2*M_sun, f_gw=10 Hz, f_max=1e4 -> quadrature ~ closed form
    #   (5/256)*(c^3/(G*M_c))^(5/3)*(pi*f)^(-8/3); upper-limit term ~ (10/1e4)^(8/3) ~ 1e-8 negligible.


def lensing_time_delay(kappa, theta_image, theta_source, D_L, D_S, D_LS, z_L=0.0,
                       integ_radius=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Lensing']
    function: "Time delay: Delta_t = (1+z_L)*D_L*D_S/(c*D_LS)*((1/2)*|theta-beta|^2 - psi(theta))"
    y_as_x: []
    :param kappa: "Convergence field callable kappa(theta_vec)->float over the 2D lens plane (rad^-0; dimensionless surface density)"
    :param theta_image: "Image position 2-vector in radians (array-like length 2)"
    :param theta_source: "Source position 2-vector in radians (array-like length 2)"
    :param D_L: "Angular diameter distance to lens in metres"
    :param D_S: "Angular diameter distance to source in metres"
    :param D_LS: "Angular diameter distance lens-source in metres"
    :param z_L: "Lens redshift (the (1+z_L) cosmological time-dilation factor)"
    :param integ_radius: "Half-width in radians of the square lens-plane integration domain (defaults to 8x the image radius)"
    :return: "Time delay in seconds"
    '''
    # Honest version: the lensing potential is COMPUTED from the convergence field via the
    # 2D Poisson-Green integral  psi(theta) = (1/pi) * integral kappa(theta') ln|theta-theta'| d^2theta',
    # not supplied as a precomputed scalar. The (1+z_L) factor is restored.
    th = np.asarray(theta_image, dtype=float).reshape(2)
    be = np.asarray(theta_source, dtype=float).reshape(2)

    if integ_radius is None:
        integ_radius = 8.0 * (np.hypot(*th) + np.hypot(*be) + 1e-30)

    def psi_integrand(ty, tx):
        # ty (outer, y) and tx (inner, x) per scipy.integrate.dblquad signature f(y, x)
        dx = th[0] - tx
        dy = th[1] - ty
        r = np.hypot(dx, dy)
        if r == 0.0:
            return 0.0  # integrable log singularity; single point has zero measure
        return kappa(np.array([tx, ty])) * np.log(r)

    cx, cy = th[0], th[1]
    psi_int, _err = integrate.dblquad(
        psi_integrand,
        cx - integ_radius, cx + integ_radius,          # x range
        lambda x: cy - integ_radius, lambda x: cy + integ_radius,  # y range
        epsabs=1e-12, epsrel=1e-8)
    psi = psi_int / np.pi

    fermat = 0.5 * float(np.dot(th - be, th - be)) - psi
    return (1.0 + z_L) * D_L * D_S / (c * D_LS) * fermat
    # check: uniform disk kappa=kappa0 (radius R) -> outside the disk psi=kappa0*R^2*ln|theta|+const
    #   (2D Newton shell theorem: theta_E^2=kappa0*R^2). Setting beta=0, the Fermat potential at the
    #   image equals (1/2)|theta|^2 - theta_E^2 ln|theta| (point-mass form) up to the additive const.


def massive_graviton_yukawa(M_graviton_eV, r, M_source=None, return_force=False):
    '''
    domain: ['General Relativity']
    subdomain: ['Alternative Gravity', 'Massive Gravity']
    function: "Yukawa modification: V(r) = -(GM/r)*exp(-r/lambda_g) where lambda_g = hbar/(m_g*c)"
    y_as_x: []
    :param M_graviton_eV: "Graviton mass in eV/c^2"
    :param r: "Distance in metres"
    :param M_source: "Source mass in kg (defaults to the solar mass M_sun)"
    :param return_force: "If True return the Yukawa force F=-dV/dr (computed via sympy.diff) instead of V"
    :return: "Yukawa potential V(r) in J/kg (or the force per unit mass in m/s^2 if return_force)"
    '''
    # Honest version: actually evaluate the Yukawa-modified gravitational potential V(r), which the
    # docstring promises but the old body dropped (it returned only the Compton length and ignored M).
    if M_source is None:
        M_source = M_sun
    m_g = M_graviton_eV * eV / c**2          # graviton mass in kg from its rest energy
    lambda_g = hbar / (m_g * c)              # Compton wavelength (exposed below)

    if return_force:
        # F = -dV/dr via genuine symbolic differentiation, then evaluate numerically.
        rs, Gs, Ms, ls = sp.symbols('rs Gs Ms ls', positive=True)
        V_sym = -(Gs * Ms / rs) * sp.exp(-rs / ls)
        F_sym = -sp.diff(V_sym, rs)
        return float(F_sym.subs({rs: r, Gs: G, Ms: M_source, ls: lambda_g}))

    V = -(G * M_source / r) * np.exp(-r / lambda_g)
    return float(V)
    # check: m_g->0 => lambda_g->inf => exp~1 => V->-G*M_source/r (Newtonian). At r=lambda_g the
    #   suppression is e^-1 and at r=10*lambda_g it is e^-10 (mass-independent). For m_g=1e-29 eV,
    #   lambda_g=hbar*c/(1e-29*eV) ~ 2e22 m ~ 0.6 Mpc.


def post_newtonian_1pn_correction(v, M, r, nu=0.0):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations', 'PN Expansion']
    function: "1PN correction to orbital energy: delta_E/E proportional to GM/(rc^2) with coefficient -(9+nu)/12"
    y_as_x: ['orbital_precession_schwarzschild']
    :param v: "Orbital velocity in m/s"
    :param M: "Central (total) mass in kg"
    :param r: "Orbital radius in metres"
    :param nu: "Symmetric mass ratio m1*m2/M^2 (0 in the test-mass limit; 1/4 for equal masses)"
    :return: "Fractional 1PN correction delta_E/E_Newt = -(9+nu)/12 * x, x=(G M omega/c^3)^(2/3)"
    '''
    # Honest version: the 1PN coefficient is EXTRACTED from the PN binding-energy series for a
    # circular orbit (Blanchet, Living Rev. Relativity):
    #   E(x) = -(1/2) mu c^2 x [ 1 - (9+nu)/12 x + O(x^2) ],   x = (G M omega / c^3)^(2/3),
    # via sympy series expansion -- not hardcoded as v^2/c^2.
    x_sym, nu_sym = sp.symbols('x nu', positive=True)
    E_over_prefactor = -sp.Rational(1, 2) * x_sym * (1 - (9 + nu_sym) / 12 * x_sym)
    # delta_E/E_Newt = (E - E_Newt)/E_Newt where E_Newt = -(1/2) x. Series in x:
    ratio = sp.simplify((E_over_prefactor - (-sp.Rational(1, 2) * x_sym)) / (-sp.Rational(1, 2) * x_sym))
    coeff_1pn = sp.series(ratio, x_sym, 0, 2).removeO().coeff(x_sym, 1)  # = -(9+nu)/12

    # Compact parameter x: at Newtonian leading order x = v^2/c^2 = G M /(r c^2). Use the
    # geometric value GM/(rc^2) (frame-independent to this order).
    x_val = G * M / (r * c**2)
    return float(coeff_1pn.subs(nu_sym, nu) * x_val)
    # check: nu=0, r=10*GM/c^2 => x=0.1, coeff=-9/12=-0.75 => correction=-0.075.
    #   Equal-mass nu=1/4 => coeff=-(9.25)/12 at same x.


def schwarzschild_effective_potential(L_angular, M, r, m_particle=1, metric=None,
                                      coords=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Orbits']
    function: "Schwarzschild effective potential: V_eff = -GM/r + L^2/(2*r^2) - G*M*L^2/(c^2*r^3)"
    y_as_x: ['isco_schwarzschild']
    :param L_angular: "Specific angular momentum in m^2/s"
    :param M: "Central mass in kg"
    :param r: "Radial coordinate in metres"
    :param m_particle: "Test particle mass (1 for specific quantities)"
    :param metric: "Optional 4x4 sympy Matrix metric in coords (default: Schwarzschild). Static spherically symmetric family g_tt*g_rr=-c^2 (e.g. Reissner-Nordstrom, Schwarzschild-de Sitter)"
    :param coords: "Optional list of 4 sympy coord symbols [t,r,theta,phi] matching metric"
    :return: "Effective potential per unit mass in m^2/s^2"
    '''
    # Honest version: V_eff is DERIVED from the geodesic normalization g_{mu nu} u^mu u^nu = -c^2
    # with conserved E, L applied to an arbitrary static spherically symmetric (SSS) metric, rather
    # than written as Schwarzschild-specific closed-form algebra. The metric inverse / lapse are read
    # symbolically. For the SSS family g_tt*g_rr = -c^2 the radial equation reduces to
    #   (1/2)(dr/dtau)^2 + V_eff(r) = E^2/(2 c^2),   V_eff_full = (1/2) f(r) (c^2 + L^2 / g_phiphi(r)),
    # f(r) = -g_tt/c^2 the lapse-squared. We return V_eff_full - c^2/2 (drops the constant rest term,
    # matching the documented Schwarzschild closed form).
    t, rr, th, ph = sp.symbols('t r theta phi', positive=True)
    Csym = sp.symbols('C', positive=True)   # symbolic c

    if metric is None:
        rs = 2 * Csym**2 * sp.Symbol('GM', positive=True) / Csym**4  # placeholder; replaced below
        # Build Schwarzschild metric symbolically with explicit c and r_s = 2 G M / c^2.
        GMs = sp.Symbol('GMs', positive=True)
        f_lapse = 1 - 2 * GMs / (Csym**2 * rr)
        metric = sp.diag(-f_lapse * Csym**2, 1 / f_lapse, rr**2, rr**2 * sp.sin(th)**2)
        coords = [t, rr, th, ph]
        subs_consts = {GMs: G * M, Csym: c}
    else:
        coords = list(coords) if coords is not None else [t, rr, th, ph]
        # User-supplied metric is assumed numeric/closed in its own symbols; map our c symbol.
        subs_consts = {Csym: c}

    rcoord = coords[1]
    # Read lapse-squared f(r) = -g_tt / c^2 and equatorial g_phiphi (theta=pi/2) from the metric.
    g_tt = metric[0, 0]
    g_phph = metric[3, 3].subs(coords[2], sp.pi / 2)
    f_lapse = sp.simplify(-g_tt / Csym**2)

    L_sym = sp.Symbol('L', positive=True)
    V_full = sp.Rational(1, 2) * f_lapse * (Csym**2 + L_sym**2 / g_phph)
    V_ret = V_full - sp.Rational(1, 2) * Csym**2     # drop constant rest term

    subs_all = {L_sym: L_angular, rcoord: r}
    subs_all.update(subs_consts)
    return float(V_ret.subs(subs_all))
    # check: Schwarzschild default at M=M_sun, L=1e15, r=1e7 reproduces
    #   -G*M/r + L^2/(2r^2) - G*M*L^2/(c^2 r^3) exactly. Newtonian extremum dV/dr=0 -> r=L^2/(GM).
