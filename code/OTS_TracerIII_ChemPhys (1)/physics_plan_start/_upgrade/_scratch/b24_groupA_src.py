def radial_free_fall_proper_time(r0, M, r_final=0.0):
    '''
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Geodesics']
    function: "Proper time along a radial timelike geodesic (released from rest at r0) by numerically integrating tau = (1/c) * int_{r_final}^{r0} dr / sqrt(r_s/r - r_s/r0), r_s=2GM/c^2. The square-root turning-point singularity at r=r0 is removed by the substitution r=r0-u^2 (integrable). The cycloid closed form (pi/2)(r0/c)sqrt(r0/r_s) for r_final->0 is kept only as a cross-check."
    y_as_x: []
    :param r0: "Starting (rest) radius in metres"
    :param M: "Central mass in kg"
    :param r_final: "Final radius in metres (default 0 -> fall to the singularity)"
    :return: "Proper time elapsed from r0 to r_final in seconds"
    '''
    r_s = 2.0 * G * M / c**2
    # substitution r = r0 - u**2, dr = -2u du removes the 1/sqrt(r0-r) endpoint singularity:
    #   dr / sqrt(r_s/r - r_s/r0) = dr / sqrt(r_s (r0-r)/(r r0))
    #                             = 2 u du * sqrt(r r0 / r_s) / u  (u from sqrt(r0-r) cancels)
    #                             = 2 sqrt(r r0 / r_s) du
    u_hi = np.sqrt(max(r0 - r_final, 0.0))

    def integrand_u(u):
        r = r0 - u * u
        return 2.0 * np.sqrt(r * r0 / r_s)

    val, _ = integrate.quad(integrand_u, 0.0, u_hi, limit=200)
    return val / c
    # check: r0=10 r_s, r_final->0, M=M_sun -> (pi/2)(r0/c)sqrt(r0/r_s)=4.8945e-4 s; full-fall time scales as r0^1.5


def gr_eddington_finkelstein_r(r, M, f_func=None, r_ref=None):
    """
    domain: ['General Relativity']
    subdomain: ['Schwarzschild']
    function: "Tortoise coordinate r*(r) defined by the integral r* = int_{r_ref}^{r} dr'/f(r'), evaluated by quadrature. Default f(r)=1-r_s/f Schwarzschild lapse (r_s=2GM/c^2); a general f_func (Reissner-Nordstrom, Kerr radial lapse) may be supplied, for which the antiderivative is often non-elementary. Schwarzschild closed form r + r_s ln|r/r_s - 1| is used only as a cross-check."
    y_as_x: ['schwarzschild_radius']
    :param r: "Radius in metres (must lie on the same side of the horizon as r_ref)"
    :param M: "Mass in kg (sets the Schwarzschild lapse when f_func is None)"
    :param f_func: "Optional callable f(r')->metric lapse g_tt magnitude; default Schwarzschild 1-r_s/r'"
    :param r_ref: "Reference radius (lower integration limit); default 3*r_s (well outside the horizon)"
    :return: "Tortoise coordinate r* in metres"
    """
    r_s = 2.0 * G * M / c**2
    if f_func is None:
        def f_func(rp):
            return 1.0 - r_s / rp
    if r_ref is None:
        r_ref = 3.0 * r_s

    def integrand(rp):
        return 1.0 / f_func(rp)

    val, _ = integrate.quad(integrand, r_ref, r, limit=200)
    return val
    # check: Schwarzschild M=M_sun, r_ref=1e4 -> r*(1e4)=0; r*(2e4)=2e4-1e4+r_s*ln((2e4/r_s-1)/(1e4/r_s-1))


def gr_circular_velocity(g_tt_func, g_phiphi_func, r0):
    """
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Orbits']
    function: "Circular-orbit (timelike geodesic) speed v_circ/c for an arbitrary static, axisymmetric metric, from the metric coefficients via Omega^2 = -(dg_tt/dr)/(dg_phiphi/dr) and v_circ = Omega*sqrt(g_phiphi/(-g_tt)). The r-derivatives are taken by central finite differences of the supplied callables. Schwarzschild g_tt=-(1-r_s/r), g_phiphi=r^2 reduces to v^2=GM/(r-r_s) as a derived limit."
    y_as_x: ['schwarzschild_effective_potential']
    :param g_tt_func: "Callable g_tt(r) -> time-time metric component (negative, geometrized signature)"
    :param g_phiphi_func: "Callable g_phiphi(r) -> azimuthal metric component (m^2)"
    :param r0: "Areal radius in metres at which to evaluate the circular speed"
    :return: "Dimensionless circular speed v_circ/c"
    """
    h = max(abs(r0) * 1e-6, 1e-3)
    dgtt = (g_tt_func(r0 + h) - g_tt_func(r0 - h)) / (2.0 * h)
    dgpp = (g_phiphi_func(r0 + h) - g_phiphi_func(r0 - h)) / (2.0 * h)
    gtt = g_tt_func(r0)
    gpp = g_phiphi_func(r0)
    omega2 = -dgtt / dgpp
    v_circ = np.sqrt(omega2) * np.sqrt(gpp / (-gtt))
    return float(v_circ)
    # check: Schwarzschild M=M_sun, r=1e7 m -> v_circ/c = sqrt(GM/(r-r_s))/c (=8.42e-2 / c scale)


def gr_bssn_conformal_connection(g_tilde_inv, point):
    '''
    domain: ['General Relativity']
    subdomain: ['Numerical Relativity', 'BSSN']
    function: "BSSN conformal connection functions tilde_Gamma^i = -partial_j tilde_g^{ij}, computed by central finite differencing of the supplied inverse conformal 3-metric field tilde_g^{ij}(x,y,z). This is the derivative DEFINITION promoted to an evolution variable; a constant conformal metric yields zero, a linearly varying one a constant nonzero vector."
    y_as_x: ['bssn_conformal_factor']
    :param g_tilde_inv: "Callable (x,y,z)->3x3 array giving the inverse conformal metric tilde_g^{ij}"
    :param point: "Dict with keys 'x','y','z' giving the evaluation point (metres)"
    :return: "Length-3 numpy array tilde_Gamma^i"
    '''
    x0 = np.array([point['x'], point['y'], point['z']], dtype=float)
    h = 1e-4
    Gam = np.zeros(3)
    for i in range(3):
        for j in range(3):
            xp = x0.copy(); xp[j] += h
            xm = x0.copy(); xm[j] -= h
            gp = np.asarray(g_tilde_inv(xp[0], xp[1], xp[2]), dtype=float)
            gm = np.asarray(g_tilde_inv(xm[0], xm[1], xm[2]), dtype=float)
            d_j = (gp[i, j] - gm[i, j]) / (2.0 * h)
            Gam[i] += -d_j
    return Gam
    # check: constant tilde_g^{ij}=delta -> Gamma=0; tilde_g^{xx}=1+0.1x -> Gamma^x = -0.1, others 0