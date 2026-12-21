def qft_scalar_bubble_dimreg_pole_and_finite(p_sq, m1_sq, m2_sq, mu_sq, scheme='MSbar'):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Field Theory', 'One-Loop Integrals']
    function: "Dimensionally-regularized scalar one-loop bubble B0(p^2,m1^2,m2^2) decomposed into its 1/epsilon pole residue and finite part via the genuine d=4-2*epsilon Feynman-parameter integral B0 = Gamma(epsilon) * integral_0^1 dx (Delta(x)/mu^2)^(-epsilon), Delta(x)=x*m1^2+(1-x)*m2^2-x*(1-x)*p^2. The epsilon-Laurent expansion of the integrand is performed symbolically with sympy (Gamma(epsilon)*(Delta/mu^2)^(-epsilon) = 1/epsilon - gamma_E + ln(mu^2/Delta) + O(epsilon)), giving pole residue = integral_0^1 1 dx = 1 and an epsilon^0 density -gamma_E + ln(mu^2/Delta) integrated numerically with scipy.integrate.quad over the Feynman parameter. scheme='MSbar' drops the universal -gamma_E+ln(4*pi) constant; scheme='MS' keeps -gamma_E; scheme='full' adds ln(4*pi) too. Returns (pole_residue, finite_part)."
    y_as_x: []
    :param p_sq: "External invariant p^2 (mass^2 units; spacelike/sub-threshold keeps the finite part real)"
    :param m1_sq: "Squared mass m1^2 of the first internal line (same units)"
    :param m2_sq: "Squared mass m2^2 of the second internal line (same units)"
    :param mu_sq: "Squared renormalization scale mu^2 (same units)"
    :param scheme: "'MSbar' (default, finite = -int ln(Delta/mu^2)), 'MS' (adds -gamma_E), or 'full' (adds -gamma_E+ln4pi)"
    :return: "Tuple (pole_residue, finite_part): coefficient of 1/epsilon and the epsilon^0 part of B0"
    '''
    from scipy import integrate as _integ
    eps = sp.symbols('eps')
    Dlt, mu2s = sp.symbols('Delta mu2', positive=True)
    # symbolic eps-Laurent expansion of the dim-reg integrand
    integrand_sym = sp.gamma(eps) * (Dlt / mu2s) ** (-eps)
    pole_density = sp.limit(eps * integrand_sym, eps, 0)            # = 1 (per dx)
    finite_density = (sp.series(integrand_sym, eps, 0, 1).removeO()
                      - pole_density / eps)                         # ln(mu2/Delta) - EulerGamma
    pole_residue = float(sp.integrate(pole_density, (sp.symbols('x'), 0, 1)))  # = 1.0

    gammaE = float(sp.EulerGamma)

    def finite_integrand(xv):
        Delta = xv * m1_sq + (1.0 - xv) * m2_sq - xv * (1.0 - xv) * p_sq
        if Delta <= 0.0:
            Delta = 1e-300
        base = np.log(mu_sq / Delta)         # MSbar density (the -gammaE handled per scheme below)
        return base

    base_int, _err = _integ.quad(finite_integrand, 0.0, 1.0, limit=200)
    finite = base_int                        # = -int ln(Delta/mu^2) dx  (MSbar)
    if scheme == 'MS':
        finite += -gammaE
    elif scheme == 'full':
        finite += -gammaE + np.log(4.0 * np.pi)
    elif scheme != 'MSbar':
        raise ValueError("scheme must be 'MSbar', 'MS', or 'full'")
    return (pole_residue, float(finite))
    # check: pole residue = 1 always. MSbar finite, equal masses m^2 at p^2=0: Delta=m^2 ->
    #   finite = -ln(m^2/mu^2). m1^2=m2^2=2, mu^2=1 -> (1.0, -ln2=-0.6931). 'full' scheme adds
    #   -gammaE+ln4pi=1.953 -> finite~1.260. Matches Peskin Pi2 structure / LoopTools B0 1/eps coeff.
