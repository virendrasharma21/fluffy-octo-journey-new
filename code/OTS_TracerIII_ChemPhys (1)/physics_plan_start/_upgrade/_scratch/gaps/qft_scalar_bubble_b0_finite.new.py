def qft_scalar_bubble_b0_finite(p2, m1, m2, mu=1.0):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Field Theory', 'One-Loop Integrals']
    function: "Finite part of the Passarino-Veltman scalar two-point (bubble) function B0(p^2, m1, m2). In dimensional regularisation d = 4 - 2*eps the loop integral i/(16*pi^2) * B0 = mu^(2*eps) int d^d k/(2*pi)^d 1/((k^2 - m1^2)((k+p)^2 - m2^2)) gives B0 = 1/eps_bar - int_0^1 dx ln(Delta(x)/mu^2) with Delta(x) = x*m1^2 + (1-x)*m2^2 - x*(1-x)*p^2 - i0 after Feynman parametrisation and Wick rotation. This returns the MS-bar-subtracted finite part B0_fin = -int_0^1 dx ln(Delta(x)/mu^2), computed by scipy.integrate.quad over the Feynman parameter; valid below threshold p^2 < (m1+m2)^2 where Delta>0 and the result is real."
    y_as_x: ['electron_self_energy_one_loop']
    :param p2: "External momentum squared p^2 in GeV^2 (spacelike p2<0 or timelike below threshold)"
    :param m1: "Mass m1 of the first internal line in GeV"
    :param m2: "Mass m2 of the second internal line in GeV"
    :param mu: "Renormalisation scale mu in GeV (default 1.0); B0_fin shifts by -ln(1/mu^2)"
    :return: "Finite part B0_fin(p^2, m1, m2) of the scalar bubble (dimensionless)"
    '''
    m1sq = m1 * m1
    m2sq = m2 * m2
    mu2 = mu * mu

    def integrand(x):
        Delta = x * m1sq + (1.0 - x) * m2sq - x * (1.0 - x) * p2
        if Delta <= 0.0:
            Delta = 1e-300  # guard at/above threshold; integrable log near zeros
        return np.log(Delta / mu2)

    val, _ = integrate.quad(integrand, 0.0, 1.0, limit=200)
    return -float(val)
    # check: B0_fin(0, m, m) = -ln(m^2/mu^2): m1=m2=2, mu=1 -> -ln(4) = -1.38629.
    #   B0_fin(0, m1, m2) = 1 - (m1^2 ln(m1^2/mu^2) - m2^2 ln(m2^2/mu^2))/(m1^2 - m2^2):
    #   m1=2,m2=1,mu=1 -> 1 - (4 ln4 - 0)/3 = 1 - 1.84839 = -0.84839.
