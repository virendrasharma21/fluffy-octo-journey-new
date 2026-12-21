def qft_dimreg_bubble_epsilon_expansion(q2_GeV2, m_GeV, mu_GeV=1.0):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Field Theory', 'Dimensional Regularization']
    function: "Laurent expansion in epsilon (d = 4 - 2*eps) of the one-loop scalar bubble B0(q^2, m, m). The loop integral, after Feynman parametrisation, is the master G(eps) = Gamma(eps) * integral_0^1 dx [Delta(x)/mu^2]^(-eps) with Delta(x) = m^2 - x*(1-x)*q^2. This routine builds Delta(x) symbolically (sympy), evaluates the Feynman-parameter integral of Delta^(-eps) symbolically when possible (closed for q^2 = 0; numeric x-integration of the order-by-order coefficients otherwise), multiplies by the Gamma(eps) = 1/eps - gamma_E + ... expansion, and extracts the 1/eps UV pole residue and the finite (eps^0) part. The genuine epsilon-algebra (the cross term between the 1/eps of Gamma and the -eps*ln Delta of the x-integral) is exactly where careless bookkeeping drops the finite part. The 1/eps residue is always 1; the finite part at q^2 = 0 is -gamma_E - ln(m^2/mu^2)."
    y_as_x: ['qft_scalar_vacuum_polarization_finite']
    :param q2_GeV2: "External momentum invariant q^2 in GeV^2 (0 gives the closed symbolic result; q^2 != 0 integrates the coefficients numerically)"
    :param m_GeV: "Loop mass m in GeV"
    :param mu_GeV: "MS-bar scale mu in GeV (default 1 GeV)"
    :return: "tuple (pole_residue, finite_part): coefficient of 1/eps and of eps^0 in the Laurent series (floats)"
    '''
    eps, x = sp.symbols('epsilon x', positive=True)
    m2 = sp.nsimplify(float(m_GeV) ** 2)
    mu2 = sp.nsimplify(float(mu_GeV) ** 2)
    q2 = sp.nsimplify(float(q2_GeV2))

    Delta = (m2 - x * (1 - x) * q2) / mu2   # dimensionless Delta/mu^2

    if q2 == 0:
        # Delta is x-independent -> integral_0^1 Delta^(-eps) dx = Delta^(-eps); fully symbolic.
        core = sp.gamma(eps) * sp.integrate(Delta ** (-eps), (x, 0, 1))
        ser = sp.expand(sp.series(core, eps, 0, 2).removeO())
        pole = float(ser.coeff(eps, -1))
        finite = float(ser.coeff(eps, 0))
        return (pole, finite)

    # q^2 != 0: expand Delta^(-eps) = 1 - eps*ln(Delta) + eps^2/2*ln(Delta)^2 - ...
    # then integrate each coefficient over x numerically; combine with Gamma(eps).
    lnD = sp.log(Delta)
    # Order-by-order x-integrals I0 = int 1 dx = 1, I1 = int ln(Delta) dx, I2 = int ln(Delta)^2 dx
    f1 = sp.lambdify(x, lnD, 'numpy')
    f2 = sp.lambdify(x, lnD ** 2, 'numpy')
    I0 = 1.0
    I1, _ = integrate.quad(lambda xv: f1(xv), 0.0, 1.0, limit=200)
    I2, _ = integrate.quad(lambda xv: f2(xv), 0.0, 1.0, limit=200)
    # integral_0^1 Delta^(-eps) dx = I0 - eps*I1 + (eps^2/2)*I2 - ...
    xint = I0 - eps * I1 + (eps ** 2 / 2) * I2
    core = sp.gamma(eps) * xint
    ser = sp.expand(sp.series(core, eps, 0, 2).removeO())
    pole = float(ser.coeff(eps, -1))
    finite = float(ser.coeff(eps, 0))
    return (pole, finite)
    # check: q2=0, m=sqrt(2), mu=1 -> (1.0, -gamma_E - ln 2) = (1.0, -1.27036284546).
    #        q2=-3, m=sqrt(2), mu=1 -> pole=1.0, finite = -gamma_E + Pi_fin(-3) = -0.5772157 + (-0.9121001) = -1.4893158.
