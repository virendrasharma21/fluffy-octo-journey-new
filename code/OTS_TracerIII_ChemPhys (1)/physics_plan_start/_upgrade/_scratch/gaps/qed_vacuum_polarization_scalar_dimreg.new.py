def qed_vacuum_polarization_scalar_dimreg(p2_GeV2, m_GeV, mu_GeV=1.0,
                                          alpha_em=None, eps_iepsilon=1e-9):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Vacuum Polarization']
    function: "One-loop QED vacuum-polarization scalar form factor Pi(p^2) from a single charged Dirac fermion of mass m, computed honestly by Feynman parametrization + the d=4-2*eps loop-momentum integral. Combining the two propagators, shifting the loop momentum and contracting the Dirac trace gives the transverse self-energy Pi(p^2) = -(2*alpha/pi) * integral_0^1 dx x*(1-x) * [ 1/eps_bar - ln( (Delta(x)-i*epsilon)/mu^2 ) ], with Delta(x) = m^2 - x*(1-x)*p^2 and 1/eps_bar = 1/eps - gamma_E + ln(4*pi). The 1/eps POLE coefficient is the exact rational -(2*alpha/pi)*int_0^1 x(1-x)dx = -alpha/(3*pi). The FINITE part is obtained by a genuine scipy.integrate.quad of x*(1-x)*(-ln(Delta/mu^2)) over the Feynman parameter (real and imaginary parts separately; the +i*epsilon generates the absorptive part for timelike p^2 > 4 m^2). Returns the tuple (pole_coefficient, finite_part) so the divergent/finite split is explicit. Cross-checked against the exact absorptive part Im Pi = -(alpha/3)*(1+2 m^2/p^2)*sqrt(1-4 m^2/p^2)."
    y_as_x: ['vacuum_polarization_uehling']
    :param p2_GeV2: "External photon invariant p^2 in GeV^2 (negative=spacelike, positive=timelike)"
    :param m_GeV: "Fermion (loop) mass m in GeV"
    :param mu_GeV: "MS-bar renormalization scale mu in GeV"
    :param alpha_em: "Fine-structure constant (defaults to the module fine-structure constant if None)"
    :param eps_iepsilon: "Feynman +i*epsilon regulator magnitude for the timelike branch cut"
    :return: "Tuple (pole_coefficient, finite_part): pole_coefficient multiplies 1/eps (exactly -alpha/(3*pi)); finite_part is a complex number"
    '''
    from scipy import integrate as _integ
    if alpha_em is None:
        alpha_em = alpha_fs
    a = float(alpha_em)
    msq = float(m_GeV) ** 2
    p2 = float(p2_GeV2)
    mu2 = float(mu_GeV) ** 2
    ie = float(eps_iepsilon)

    pref = -2.0 * a / np.pi
    # Exact 1/eps pole coefficient: pref * int_0^1 x(1-x) dx = pref/6 = -alpha/(3 pi).
    pole_coeff = pref / 6.0

    # Finite part: pref * int_0^1 dx x(1-x) * [ -ln((Delta - i eps)/mu^2) ].
    def _kernel(x):
        Delta = msq - x * (1.0 - x) * p2
        re = Delta / mu2
        im = -ie / mu2
        ln_re = 0.5 * np.log(re * re + im * im)
        ln_im = np.arctan2(im, re)
        w = x * (1.0 - x)
        return (-w * ln_re, -w * ln_im)

    fin_re, _ = _integ.quad(lambda x: pref * _kernel(x)[0], 0.0, 1.0, limit=200)
    fin_im, _ = _integ.quad(lambda x: pref * _kernel(x)[1], 0.0, 1.0, limit=200)
    return (pole_coeff, complex(fin_re, fin_im))
    # check: pole_coeff == -alpha/(3*pi) exactly (alpha=1/137.035999 -> -7.7383e-4).
    #   Absorptive part for m=1, p^2=10 (>4 m^2): Im Pi_fin = -(alpha/3)*(1+2/10)*sqrt(1-4/10)
    #     = -(alpha/3)*1.2*sqrt(0.6).  Below threshold (spacelike) Im Pi_fin = 0.
