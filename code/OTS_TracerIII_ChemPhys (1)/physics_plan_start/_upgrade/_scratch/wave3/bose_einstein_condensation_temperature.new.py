def bose_einstein_condensation_temperature(n_density, m_boson, dos_exponent=0.5):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'BEC']
    function: "BEC critical temperature: T_c = (2*pi*hbar^2/(m*k_B)) * (n/zeta(3/2))^(2/3)"
    y_as_x: ['bec_condensate_fraction']
    :param n_density: "Number density in m^-3"
    :param m_boson: "Boson mass in kg"
    :param dos_exponent: "Density-of-states exponent s in the Bose integral x^s/(e^x-1); 0.5 => uniform 3D gas (g_3/2, the textbook case)"
    :return: "BEC critical temperature in kelvin"
    '''
    # Honest object: evaluate the defining Bose-Einstein INTEGRAL that fixes the
    # condensation condition, instead of hard-coding zeta(3/2). The phase-space
    # occupation integral gives
    #   g_{s+1}(1) = (1/Gamma(s+1)) * int_0^inf x^s/(e^x - 1) dx ,
    # which equals the polylog Li_{s+1}(1) = zeta(s+1) (= zeta(3/2) for s=1/2).
    # For the uniform 3D gas n = g_{3/2}(1)/lambda_dB^3 with
    # lambda_dB = h/sqrt(2*pi*m*k_B*T_c), so T_c follows by inverting that relation.
    # A harmonic trap changes the DOS exponent (s != 1/2) and removes the zeta(3/2) prefactor.
    from scipy import integrate as _int
    from scipy import special as _sp

    s = dos_exponent

    def integrand(x):
        # x^s/(e^x - 1); ~ x^{s-1} as x->0, ~ x^s e^{-x} as x->inf. Use expm1 for the
        # small-x cancellation and short-circuit large x to avoid exp overflow.
        if x <= 0.0:
            return 0.0
        if x > 700.0:
            return 0.0
        return x**s / np.expm1(x)

    I, _err = _int.quad(integrand, 0.0, np.inf, limit=200)
    g_sp1 = I / _sp.gamma(s + 1.0)            # = zeta(3/2) for s = 1/2

    # Uniform 3D gas: n = g_{3/2}(1)/lambda_dB^3, lambda_dB = h/sqrt(2*pi*m*k_B*T_c)
    #   => T_c = (h^2/(2*pi*m*k_B)) * (n/g)^(2/3)  [identical to 2*pi*hbar^2/(m*k_B)*(...)].
    T_c = (h**2 / (2.0 * np.pi * m_boson * k_B)) * (n_density / g_sp1)**(2.0 / 3.0)
    return float(T_c)
    # check: s=0.5 -> int_0^inf sqrt(x)/(e^x-1) dx = zeta(3/2)*Gamma(3/2), so
    #        g_{3/2}(1) = I/Gamma(3/2) = 2.61238 = zeta(3/2) (cross-checks the old constant).
    #        Rb-87 (m=1.443e-25 kg), n=1e19 m^-3 -> T_c = 8.583e-8 K (~85.8 nK), matching
    #        the closed form 2*pi*hbar^2/(m k_B) * (n/zeta(3/2))^(2/3).
