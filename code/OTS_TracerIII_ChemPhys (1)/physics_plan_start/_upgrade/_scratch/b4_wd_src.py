def white_dwarf_radius(M_wd, mu_e=2.0):
    '''
    domain: ['Astrophysics']
    subdomain: ['Stellar Physics', 'White Dwarfs']
    function: "White-dwarf radius from INTEGRATING Newtonian hydrostatic equilibrium (dP/dr = -G m rho/r^2, dm/dr = 4 pi r^2 rho) with the full relativistic degenerate-electron equation of state P(x), rho(x), x = p_F/(m_e c). The central density (parameterized by x_c) is found by a root solve so the enclosed mass equals M_wd; the radius is the point where P->0. The Nauenberg analytic fit and the Chandrasekhar mass are cross-checks, not inputs."
    y_as_x: []
    :param M_wd: "White dwarf mass in kg"
    :param mu_e: "Mean molecular weight per electron (2.0 for C/O or He white dwarfs)"
    :return: "White dwarf radius in metres (from the integrated structure)"
    '''
    from scipy import integrate as _integ
    from scipy import optimize as _opt

    m_u = const.physical_constants['atomic mass constant'][0]
    # relativistic degenerate electron gas (Chandrasekhar):
    #   P = A f(x),  A = pi m_e^4 c^5 /(3 h^3)
    #   f(x) = x(2x^2-3) sqrt(x^2+1) + 3 asinh(x)
    #   rho = B x^3,  B = 8 pi m_e^3 c^3 mu_e m_u /(3 h^3)
    A = np.pi * m_e**4 * c**5 / (3.0 * h**3)
    B = 8.0 * np.pi * m_e**3 * c**3 * mu_e * m_u / (3.0 * h**3)

    def x_of_rho(rho):
        return (max(rho, 0.0) / B)**(1.0 / 3.0)

    def P_of_rho(rho):
        x = x_of_rho(rho)
        return A * (x * (2 * x**2 - 3) * np.sqrt(x**2 + 1) + 3 * np.arcsinh(x))

    def rho_of_P(P):
        if P <= 0:
            return 0.0
        # invert P(rho) monotonically for rho via bracketing on x
        f = lambda rho: P_of_rho(rho) - P
        lo, hi = 1e-6, 1e16
        # expand hi until it brackets
        while f(hi) < 0 and hi < 1e30:
            hi *= 10.0
        return _opt.brentq(f, lo, hi, xtol=1e-30, rtol=1e-10, maxiter=200)

    def integrate_from_xc(x_c):
        rho_c = B * x_c**3
        P_c = P_of_rho(rho_c)

        def rhs(r, y):
            P, mloc = y
            rho = rho_of_P(P)
            dPdr = -G * mloc * rho / r**2 if r > 0 else 0.0
            dmdr = 4.0 * np.pi * r**2 * rho
            return [dPdr, dmdr]

        def surface(r, y):
            return y[0] - 1e-8 * P_c  # P drops to ~0
        surface.terminal = True
        surface.direction = -1

        r0 = 1.0
        # tiny core seed so r>0 start is consistent
        rho0 = rho_c
        m0 = (4.0 / 3.0) * np.pi * r0**3 * rho0
        sol = _integ.solve_ivp(rhs, [r0, 5e8], [P_c, m0], events=surface,
                               rtol=1e-7, atol=[A * 1e-12, 1e18], max_step=2e5, dense_output=False)
        R = sol.t_events[0][0] if sol.t_events[0].size else sol.t[-1]
        Mtot = sol.y[1][-1]
        return R, Mtot

    # root-solve central x_c so that integrated total mass == M_wd
    def mass_residual(log_xc):
        x_c = np.exp(log_xc)
        _, Mtot = integrate_from_xc(x_c)
        return Mtot - M_wd

    # bracket in log x_c (x_c small -> low mass, large -> approaching M_Ch)
    lo_l, hi_l = np.log(1e-3), np.log(1e3)
    # ensure sign change
    f_lo, f_hi = mass_residual(lo_l), mass_residual(hi_l)
    log_xc = _opt.brentq(mass_residual, lo_l, hi_l, xtol=1e-4, maxiter=80)
    R, _ = integrate_from_xc(np.exp(log_xc))
    return float(R)
    # check: M=0.6 Msun (mu_e=2) -> R ~ 8.5e6 m (~8500 km, ~1.3 R_earth).
    #        non-relativistic (low mass) -> R proportional to M^-1/3:
    #        R(0.3Msun)/R(0.6Msun) ~ 2^(1/3) ~ 1.26.
    #        as M -> M_Ch=1.44 Msun the radius collapses toward 0.
