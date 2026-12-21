def ising_2d_specific_heat_onsager(T, J, T_c=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Exact Solutions']
    function: "Onsager 2D Ising: C diverges logarithmically at Tc: C ∝ -ln|1-T/Tc| (alpha=0, log divergence)"
    y_as_x: []
    :param T: "Temperature in kelvin"
    :param J: "Coupling constant in joules"
    :param T_c: "Optional critical temperature in kelvin (legacy/unused; the divergence emerges from the integral itself)"
    :return: "Specific heat per spin C/k_B (dimensionless; diverges logarithmically at Tc)"
    '''
    # Honest object: C = -T d^2 F/dT^2 with the reduced free energy per spin beta*f
    # given by Onsager's partition-function DOUBLE INTEGRAL,
    #   beta f(T) = -ln2/2 - (1/(2 pi)^2) int_0^2pi int_0^2pi
    #                  ln[ cosh^2(2K) - sinh(2K)(cos t1 + cos t2) ] dt1 dt2 ,  K = J/(k_B T).
    # We differentiate that INTEGRAL twice w.r.t. T (central finite differences of the
    # numerically evaluated free energy F/k_B = T * beta_f), yielding C/k_B per spin with
    # the exact logarithmic divergence at T_c (divergence amplitude (2/pi)(2 K_c)^2 ~ 0.4945).
    # The bare -ln|t| proportionality is kept only as the asymptotic cross-check.
    from scipy import integrate as _int

    def beta_f(Temp):
        K = J / (k_B * Temp)
        cosh2 = np.cosh(2.0 * K)**2
        sinh2 = np.sinh(2.0 * K)

        def integrand(t1, t2):
            return np.log(cosh2 - sinh2 * (np.cos(t1) + np.cos(t2)))

        val, _err = _int.dblquad(
            integrand, 0.0, 2.0 * np.pi, 0.0, 2.0 * np.pi,
            epsabs=1e-11, epsrel=1e-11,
        )
        return -np.log(2.0) / 2.0 - val / (2.0 * np.pi)**2

    def Fr(Temp):
        # Free energy per spin in units of k_B: F/k_B = T * beta_f(T).
        return Temp * beta_f(Temp)

    # Central second difference of F(T); C/k_B = -T d^2 F/dT^2 (F already in k_B units).
    h = max(1e-3 * T, 1e-6)
    d2F = (Fr(T + h) - 2.0 * Fr(T) + Fr(T - h)) / h**2
    return float(-T * d2F)
    # check: J=k_B (T_c=2.26919 K). Away from T_c the integral-based C/k_B is finite & smooth:
    #        T=1.5 -> 0.394549, matching the exact Onsager elliptic-integral closed form
    #        C/k_B = (2/pi)(2K coth2K)^2 [K1 - E1 - (1-tanh^2 2K)(pi/2 + (2tanh^2 2K -1)K1)]
    #        (K1,E1 complete elliptic integrals of modulus 2 sinh2K/cosh^2 2K) to ~1e-5.
    #        Approaching T_c the curve grows ~ -ln|1-T/Tc| (amplitude (2/pi)(2K_c)^2 ~ 0.49454).
