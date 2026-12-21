def qft_sunset_twoloop_equalmass(m_GeV, dim=2):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Field Theory', 'Two-Loop Integrals']
    function: "Two-loop equal-mass sunset (sunrise / three-banana) master integral at zero external momentum p^2 = 0, evaluated in d = 2 where it is ultraviolet-finite (no 1/eps subtractions). Using the position-space (Bessel) representation, the d = 2 massive scalar propagator is G(x) = (1/(2*pi)) K_0(m|x|), so the vacuum sunset S = integral d^2x G(x)^3 = (1/(2*pi))^3 * 2*pi * integral_0^inf r K_0(m r)^3 dr = (1/(2*pi)^2) * (1/m^2) * integral_0^inf t K_0(t)^3 dt. The remaining one-dimensional Bessel moment integral_0^inf t K_0(t)^3 dt is genuinely transcendental (an elliptic / L-function period) and is done numerically (scipy.integrate.quad to t -> infinity). Its exact value is the Clausen number Cl_2(pi/3)/sqrt(3) = 0.585977..., so S(p=0) = Cl_2(pi/3)/(sqrt(3)*(2*pi)^2*m^2). This is the canonical case where naive eps-expansion/subtraction bookkeeping fails because the answer is not a polylogarithm."
    y_as_x: []
    :param m_GeV: "Common mass m of the three internal lines, in GeV (sunset scales as 1/m^2 in d=2)"
    :param dim: "Spacetime dimension d; only d = 2 (the finite case) is implemented (default 2)"
    :return: "Two-loop equal-mass sunset master S(p^2=0) in d=2, in GeV^-2 (natural units)"
    '''
    if int(dim) != 2:
        raise ValueError("only d = 2 (UV-finite sunset) is implemented")
    m2 = float(m_GeV) ** 2

    # One-dimensional Bessel moment B = integral_0^inf t K_0(t)^3 dt (genuine improper integral).
    # special.k0 underflows for large t (K0 ~ sqrt(pi/2t) e^-t), so split the range for accuracy.
    def integrand(t):
        return t * special.k0(t) ** 3

    B1, _ = integrate.quad(integrand, 0.0, 20.0, limit=400)
    B2, _ = integrate.quad(integrand, 20.0, np.inf, limit=400)
    B = B1 + B2

    S = B / ((2.0 * np.pi) ** 2 * m2)
    return float(S)
    # check: integral_0^inf t K0(t)^3 dt = Cl_2(pi/3)/sqrt(3) = 0.5859768097 (Clausen / Watson-type period).
    #   m=1 -> S = 0.5859768097/(2 pi)^2 = 0.01484296599. m=2 -> S/4 of that = 0.003710741.
