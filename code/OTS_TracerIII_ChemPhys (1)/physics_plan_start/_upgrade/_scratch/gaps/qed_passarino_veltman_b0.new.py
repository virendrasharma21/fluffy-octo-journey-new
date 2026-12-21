def qed_passarino_veltman_b0(p2_GeV2, m0_GeV, m1_GeV, mu_GeV=1.0, eps_iepsilon=1e-9):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Field Theory', 'One-Loop Integrals']
    function: "Passarino-Veltman scalar two-point function B0(p^2, m0^2, m1^2) computed honestly by Feynman parametrization and the d=4-2*eps momentum integral. Combining the two propagators 1/((k^2-m0^2)((k+p)^2-m1^2)) with one Feynman parameter x and shifting the loop momentum gives B0 = Delta_eps - integral_0^1 dx ln[ (Delta(x) - i*epsilon)/mu^2 ], with Delta(x) = x*m1^2 + (1-x)*m0^2 - x*(1-x)*p^2 and the divergence Delta_eps = 1/eps - gamma_E + ln(4*pi) (MS-bar). Only the FINITE part is returned: the function performs the genuine x-integral with scipy.integrate.quad of the real and imaginary parts (the +i*epsilon prescription generates a non-zero imaginary part above threshold p^2 > (m0+m1)^2). The well-known special values B0(0,m,m)=-ln(m^2/mu^2) and B0(0,0,m)=1-ln(m^2/mu^2) (finite parts) are reproduced as cross-checks."
    y_as_x: []
    :param p2_GeV2: "External invariant p^2 in GeV^2 (may be negative=spacelike, zero, or positive=timelike)"
    :param m0_GeV: "First internal propagator mass m0 in GeV"
    :param m1_GeV: "Second internal propagator mass m1 in GeV"
    :param mu_GeV: "MS-bar renormalization scale mu in GeV (sets the log argument)"
    :param eps_iepsilon: "Feynman +i*epsilon regulator magnitude for the branch cut above threshold"
    :return: "Finite part of B0 as a Python complex (real part is the dispersive piece; imaginary part = pi*(2-point absorptive part) is non-zero for timelike p^2 above threshold)"
    '''
    from scipy import integrate as _integ
    m0sq = float(m0_GeV) ** 2
    m1sq = float(m1_GeV) ** 2
    p2 = float(p2_GeV2)
    mu2 = float(mu_GeV) ** 2
    ie = float(eps_iepsilon)

    # Finite part:  B0_fin = - int_0^1 dx ln[(Delta(x) - i*eps)/mu^2].
    # Use ln(z) = 0.5*ln(|z|^2) + i*arg(z); the -i*eps fixes arg on the lower half-plane,
    # giving a NEGATIVE imaginary part of the log when Delta(x) < 0, hence Im(B0) > 0 (absorptive).
    def _log_arg(x):
        Delta = x * m1sq + (1.0 - x) * m0sq - x * (1.0 - x) * p2
        re = Delta / mu2
        im = -ie / mu2  # -i*epsilon prescription
        mod2 = re * re + im * im
        ln_re = 0.5 * np.log(mod2)
        ln_im = np.arctan2(im, re)
        return ln_re, ln_im

    re_int, _ = _integ.quad(lambda x: -_log_arg(x)[0], 0.0, 1.0, limit=200)
    im_int, _ = _integ.quad(lambda x: -_log_arg(x)[1], 0.0, 1.0, limit=200)
    return complex(re_int, im_int)
    # check: B0_fin(0, m=2, m=2, mu=1) -> -ln(4) = -1.3862943611 (Delta=m^2 const => -ln(m^2/mu^2));
    #   B0_fin(0, 0, m=3, mu=1) -> 1 - ln(9) = -1.1972245773 (int_0^1 -ln(x*m^2) dx = 1 - ln(m^2));
    #   for p^2=10 > (m0+m1)^2=4 (m0=m1=1, mu=1) the imaginary part = pi*sqrt(1-4/p^2) = pi*sqrt(0.6).
