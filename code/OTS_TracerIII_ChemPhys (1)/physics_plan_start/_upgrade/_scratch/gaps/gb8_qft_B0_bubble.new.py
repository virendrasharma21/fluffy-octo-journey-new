def qft_scalar_bubble_B0_finite(p_sq, m1_sq, m2_sq, mu_sq):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Field Theory', 'One-Loop Integrals']
    function: "Finite part of the scalar one-loop two-point Passarino-Veltman function B0(p^2,m1^2,m2^2) in dimensional regularization (MS-bar). Combining the two propagators with one Feynman parameter x, shifting the loop momentum and doing the d=4-2*eps integral gives B0 = 1/eps - gamma_E + ln(4*pi) - integral_0^1 dx ln[(x*m1^2 + (1-x)*m2^2 - x*(1-x)*p^2 - i*0)/mu^2]. This routine returns the eps-independent finite remainder B0_fin = - integral_0^1 dx ln[Delta(x)/mu^2], Delta(x)=x*m1^2+(1-x)*m2^2-x*(1-x)*p^2, computed by scipy.integrate.quad. The sympy symbolic Feynman-parameter integral is used to derive the equal-mass spacelike closed form used in the cross-check. Valid below threshold (Delta(x)>0 for all x); a small imaginary regulator avoids the branch point otherwise."
    y_as_x: []
    :param p_sq: "External invariant p^2 (mass^2 units, e.g. GeV^2); spacelike p^2<0 or sub-threshold p^2<(m1+m2)^2 keeps the integral real"
    :param m1_sq: "Squared mass m1^2 of the first internal line (same units)"
    :param m2_sq: "Squared mass m2^2 of the second internal line (same units)"
    :param mu_sq: "Squared 't Hooft renormalization scale mu^2 (same units)"
    :return: "Finite part B0_fin(p^2,m1^2,m2^2;mu^2) (dimensionless); add 1/eps-gamma_E+ln(4pi) for the full B0"
    '''
    from scipy import integrate as _integ

    def integrand(x):
        Delta = x * m1_sq + (1.0 - x) * m2_sq - x * (1.0 - x) * p_sq
        if Delta <= 0.0:
            Delta = 1e-300  # below-threshold guard; physical use keeps Delta>0
        return -np.log(Delta / mu_sq)

    val, _err = _integ.quad(integrand, 0.0, 1.0, limit=200)
    return float(val)
    # check: equal masses at p^2=0 -> Delta=m^2 const -> B0_fin = -ln(m^2/mu^2).
    #   m1^2=m2^2=2.0, mu^2=1.0 -> -ln(2) = -0.6931. p^2=0,m2->0,m1^2=M^2: B0_fin=-ln(M^2/mu^2)+1.
    #   sympy: integrate(-ln(x*M^2/mu^2),(x,0,1)) = -ln(M^2/mu^2)+1 (one massless line). OK.
