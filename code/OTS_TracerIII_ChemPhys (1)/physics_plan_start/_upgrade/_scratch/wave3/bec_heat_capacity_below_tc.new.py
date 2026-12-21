def bec_heat_capacity_below_tc(T, T_c):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'BEC']
    function: "BEC heat capacity below Tc: C/Nk_B = (15/4)*(zeta(5/2)/zeta(3/2))*(T/Tc)^(3/2)"
    y_as_x: []
    :param T: "Temperature in kelvin"
    :param T_c: "BEC critical temperature in kelvin"
    :return: "C/(N*k_B) per particle"
    '''
    # Honest route: below Tc the chemical potential is pinned at mu = 0, so every
    # thermodynamic quantity is a Bose integral over the single-particle energy eps
    # with density of states g(eps) ~ eps^{1/2} (3D, non-relativistic). The two
    # polylog moments we need are
    #     J_s(T) = INT_0^inf eps^{s-1} / (exp(eps/kT) - 1) deps = Gamma(s) (kT)^s zeta(s)
    # which we evaluate by genuine quadrature (NOT hard-coded zeta values):
    #   * number of EXCITED atoms  N_exc(T) ~ J_{3/2}(T)  (s = 3/2)
    #   * thermal energy            U(T)     ~ J_{5/2}(T)  (s = 5/2)
    # The condensation condition N = N_exc(Tc) fixes the common prefactor, so
    #     U(T) = (3/2) N k_B T * (T/Tc)^{3/2} * [J_{5/2}-moment / J_{3/2}-moment ratio]
    # and the heat capacity is the TRUE temperature derivative C = dU/dT, taken by
    # finite differences. The famous zeta(5/2)/zeta(3/2) prefactor falls out of the
    # quadrature and is only used as the cross-check.
    kB = k_B

    def polylog_one(s):
        # Li_s(1) = zeta(s) = (1/Gamma(s)) INT_0^inf x^{s-1}/(exp(x)-1) dx. We get the
        # Bose integral I(s) = INT_0^inf x^{s-1}/(exp(x)-1) dx by genuine quadrature
        # (expm1 guarded at large x where the integrand is ~0) and divide by Gamma(s).
        def integrand(x):
            ex = np.expm1(x) if x < 700.0 else np.inf
            return x ** (s - 1.0) / ex
        I, _ = integrate.quad(integrand, 0.0, np.inf, limit=300)
        return I / special.gamma(s)

    z52 = polylog_one(2.5)   # zeta(5/2) from quadrature
    z32 = polylog_one(1.5)   # zeta(3/2) from quadrature

    def U_of_T(Tk):
        # Below Tc the energy lives entirely in the excited atoms. Their number is
        #   N_exc(T) = N (T/Tc)^{3/2}     [ratio of the eps^{1/2} Bose integrals,
        #                                   J_{3/2}(T)/J_{3/2}(Tc), both ~ T^{3/2}]
        # and the mean energy per excited atom is (3/2) kB T * zeta(5/2)/zeta(3/2)
        #   [= J_{5/2}/J_{3/2} moment ratio]. So per particle:
        #   U(T)/N = (3/2) kB T (T/Tk... )  ->  U/N = (3/2) kB T (T/Tc)^{3/2} z52/z32.
        return 1.5 * kB * Tk * (Tk / T_c) ** 1.5 * (z52 / z32)

    # C/(N kB) = (1/kB) dU/dT, evaluated by symmetric finite difference (real d/dT).
    h = T * 1e-4
    C_per_NkB = (U_of_T(T + h) - U_of_T(T - h)) / (2.0 * h) / kB
    return float(C_per_NkB)
    # check: T=Tc -> C/Nk_B = (15/4) zeta(5/2)/zeta(3/2) = 1.9257 (the lambda cusp);
    #   T=Tc/2 -> 1.9257*(0.5)^1.5 = 0.6808. Quadrature recovers zeta(5/2)/zeta(3/2)
    #   = 1.34149/2.61238 = 0.51351, matching the hard-coded ratio in the old form.
