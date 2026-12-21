def qft_sunset_two_loop_d2_external_momentum(pE2, m):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Field Theory', 'Two-Loop Integrals']
    function: "Two-loop equal-mass sunset master integral at non-zero EUCLIDEAN external momentum p_E^2 in d=2 dimensions (UV/IR finite). Both loop momenta are integrated via the alpha/Feynman-parameter (Symanzik) representation: first polynomial U = a1*a2 + a2*a3 + a1*a3 and second polynomial F = p_E^2*(a1*a2*a3) + m^2*U*(a1+a2+a3). At d=2 the powers reduce to S = int_simplex (1/F) da1 da2 with a3 = 1 - a1 - a2 (so Sum a_i = 1 and F = p_E^2*a1*a2*a3 + m^2*U). scipy.integrate (nested quad) performs the genuine 2D parameter integral; at p_E^2=0 it returns m^-2 * (4/sqrt(3))*Cl2(pi/3) and decreases monotonically as p_E^2 grows."
    y_as_x: ['qft_sunset_two_loop_d2_zero_momentum']
    :param pE2: "Euclidean external momentum squared p_E^2 in GeV^2 (>=0; spacelike region)"
    :param m: "Common internal mass m in GeV (all three propagators)"
    :return: "Sunset master integral S_{d=2}(p_E^2; m) in GeV^-2 (Symanzik-parameter double integral)"
    '''
    m2 = m * m

    def integrand(a1, a2):
        a3 = 1.0 - a1 - a2
        U = a1 * a2 + a2 * a3 + a1 * a3
        F = pE2 * a1 * a2 * a3 + m2 * U  # sum a_i = 1 so the m^2 factor (sum) = U*m^2
        if F <= 0.0:
            F = 1e-300
        return 1.0 / F

    def inner(a1):
        v, _ = integrate.quad(lambda a2: integrand(a1, a2), 0.0, 1.0 - a1, limit=200)
        return v

    val, _ = integrate.quad(inner, 0.0, 1.0, limit=200)
    return float(val)
    # check: pE2=0, m=1 -> (4/sqrt(3))*Cl2(pi/3) = 2.3439072386894589 (matches the zero-momentum routine);
    #   pE2=1,m=1 -> ~2.2368; pE2=10,m=1 -> ~1.6534. Monotonically decreasing in pE2; scales ~1/m^2 at pE2=0.
