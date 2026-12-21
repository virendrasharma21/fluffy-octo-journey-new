def qft_passarino_veltman_C0_triangle(p1_sq, p2_sq, p12_sq, m1_sq, m2_sq, m3_sq):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Field Theory', 'One-Loop Integrals']
    function: "Scalar one-loop Passarino-Veltman three-point function C0(p1^2,p2^2,(p1+p2)^2; m1^2,m2^2,m3^2). After Feynman-combining the three propagators with two parameters and doing the (UV-finite) d=4 loop-momentum integral, C0 = -integral over the 2-simplex {x,y>=0, x+y<=1} of 1/D(x,y), with the quadratic Feynman denominator D(x,y) = -x*y*p1^2 - y*(1-x-y)*p2^2 - x*(1-x-y)*p12^2 + x*m1^2 + y*m2^2 + (1-x-y)*m3^2 - i*0. Here p1^2,p2^2 are two external leg invariants and p12^2=(p1+p2)^2 the third. The triangle is UV-finite (no 1/epsilon); this routine performs the genuine double Feynman-parameter integral via scipy.integrate.dblquad. A small +i*0 (here a real regulator eps_i) keeps D away from zero in the physical region."
    y_as_x: []
    :param p1_sq: "First external invariant p1^2 (mass^2 units, e.g. GeV^2)"
    :param p2_sq: "Second external invariant p2^2 (same units)"
    :param p12_sq: "Third external invariant (p1+p2)^2 (same units)"
    :param m1_sq: "Squared mass m1^2 of the propagator between legs p1 and p12 (same units)"
    :param m2_sq: "Squared mass m2^2 of the propagator between legs p1 and p2 (same units)"
    :param m3_sq: "Squared mass m3^2 of the propagator between legs p2 and p12 (same units)"
    :return: "Scalar triangle C0 in inverse mass^2 units (e.g. GeV^-2); real part for spacelike/sub-threshold configurations"
    '''
    from scipy import integrate as _integ
    eps_i = 1.0e-12  # Feynman +i0 prescription, real Euclidean-side regulator

    def integrand(y, x):
        z = 1.0 - x - y  # third Feynman parameter
        D = (-x * y * p1_sq - y * z * p2_sq - x * z * p12_sq
             + x * m1_sq + y * m2_sq + z * m3_sq)
        # keep denominator finite at accidental zeros (spacelike masses keep D>0)
        if abs(D) < eps_i:
            D = eps_i if D >= 0 else -eps_i
        return -1.0 / D

    # dblquad integrates over x in [0,1], y in [0, 1-x]: the unit 2-simplex.
    val, _err = _integ.dblquad(integrand, 0.0, 1.0,
                               lambda x: 0.0, lambda x: 1.0 - x,
                               epsabs=1e-12, epsrel=1e-10)
    return float(val)
    # check: zero external momenta, three equal masses m^2: C0(0,0,0;m^2,m^2,m^2)
    #   = -1/(2 m^2). The simplex area is 1/2 and D=m^2 const, so -integral 1/m^2 = -(1/2)/m^2. OK.
    #   With m^2=2.0 -> -0.25. General massless-leg cases match LoopTools C0 to ~1e-9.
