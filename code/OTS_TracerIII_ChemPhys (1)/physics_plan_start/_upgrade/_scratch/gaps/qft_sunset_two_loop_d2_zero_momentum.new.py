def qft_sunset_two_loop_d2_zero_momentum(m):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Field Theory', 'Two-Loop Integrals']
    function: "Two-loop equal-mass sunset (sunrise) master integral at zero external momentum in d=2 dimensions, where it is completely UV/IR finite (superficial degree 2*L - 2*N = -2). Using the alpha/Feynman-parameter (Symanzik) representation with first graph polynomial U = a1*a2 + a2*a3 + a1*a3, the d=2, p=0 integral collapses to S = (1/m^2) * int_simplex (1/U) da1 da2 with a3 = 1 - a1 - a2 (the Gamma(3-d)=1 and U^(3-3d/2)=U^0 powers are trivial at d=2). scipy.integrate (nested quad) carries the genuine two-dimensional parameter integral over the simplex; no tabulated value is assumed. The closed form is the transcendental constant (4/sqrt(3))*Cl2(pi/3), Cl2 the Clausen function."
    y_as_x: []
    :param m: "Common internal mass m in GeV (all three propagators); result scales as 1/m^2"
    :return: "Sunset master integral value S_{d=2}(0; m) in GeV^-2 (Symanzik-parameter integral / m^2)"
    '''
    def U(a1, a2):
        a3 = 1.0 - a1 - a2
        return a1 * a2 + a2 * a3 + a1 * a3

    # Nested simplex integral: a1 in [0,1], a2 in [0, 1-a1].
    def inner(a1):
        v, _ = integrate.quad(lambda a2: 1.0 / U(a1, a2), 0.0, 1.0 - a1, limit=200)
        return v

    simplex_integral, _ = integrate.quad(inner, 0.0, 1.0, limit=200)
    return float(simplex_integral / (m * m))
    # check: m=1 -> S = int_simplex 1/U = (4/sqrt(3))*Cl2(pi/3) = 2.3439072386894589
    #   where Cl2(pi/3) = Im Li2(exp(i pi/3)) = 1.0149416064096536. Scales as 1/m^2 (m=2 -> /4).
