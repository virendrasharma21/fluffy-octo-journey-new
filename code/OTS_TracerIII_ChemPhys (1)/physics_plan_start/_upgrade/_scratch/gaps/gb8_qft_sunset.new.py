def qft_sunset_twoloop_equal_mass_d2(m_sq, mu_sq=1.0):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Field Theory', 'Two-Loop Integrals']
    function: "Two-loop equal-mass sunset (sunrise) self-energy master integral at zero external momentum in d=2 dimensions, S2(0) = integral d^2k d^2l / (2pi)^4 * 1/[(k^2+m^2)(l^2+m^2)((k+l)^2+m^2)]. The d=2 sunset is completely UV- and IR-finite and is dimension-shift related to the finite part of the physical d=4 sunset. Feynman-combining the three propagators introduces two parameters on the 2-simplex; with Symanzik polynomials U=x1*x2+x2*x3+x3*x1 and F(p=0)=m^2*(x1+x2+x3)*U, the L=2,N=3,d=2 parametric master collapses (Gamma(N-L*d/2)=Gamma(1)=1, U^0) to S2(0) = (4*pi)^(-2)/m^2 * integral_simplex dx1 dx2 1/U. This routine evaluates that genuine 2D Feynman-parameter integral with scipy.integrate.dblquad. The simplex integral equals the exact constant 4*Cl2(pi/3)/sqrt(3) (Clausen function / Gieseking's constant), the hallmark of the maximally-symmetric Bloch-Wigner dilogarithm point."
    y_as_x: []
    :param m_sq: "Common squared mass m^2 of the three internal lines (mass^2 units, e.g. GeV^2)"
    :param mu_sq: "Squared renormalization scale mu^2 used only for the (4*pi*mu^2)^... normalization carry; default 1.0 leaves the bare (4pi)^-2/m^2 prefactor"
    :return: "Sunset master S2(0) in (mass^2)^(d-3)=1/mass^2 units (e.g. GeV^-2), in the (4pi)^-2 normalization"
    '''
    from scipy import integrate as _integ

    def integrand(x2, x1):
        x3 = 1.0 - x1 - x2          # third Feynman parameter on the simplex
        U = x1 * x2 + x2 * x3 + x3 * x1   # first Symanzik polynomial of the sunset
        if U <= 0.0:
            return 0.0
        return 1.0 / U

    simplex_int, _err = _integ.dblquad(integrand, 0.0, 1.0,
                                       lambda x1: 0.0, lambda x1: 1.0 - x1,
                                       epsabs=1e-12, epsrel=1e-11)
    prefactor = (1.0 / (4.0 * np.pi) ** 2) * (mu_sq / mu_sq) / m_sq  # (4pi)^-2 / m^2
    return float(prefactor * simplex_int)
    # check: integral_simplex 1/U = 4*Cl2(pi/3)/sqrt(3) = 2.3439072386894589 exactly
    #   (Clausen Cl2(pi/3)=Gieseking's constant 1.0149416...). For m^2=1, mu^2=1:
    #   S2(0) = (4pi)^-2 * 2.343907... = 2.343907.../157.9137 = 0.0148429. Scales as 1/m^2.
