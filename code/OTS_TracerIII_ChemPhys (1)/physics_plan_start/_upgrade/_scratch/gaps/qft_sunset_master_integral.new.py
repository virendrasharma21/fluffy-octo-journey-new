def qft_sunset_master_integral(p2_GeV2, mu_GeV=1.0, order=0):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Field Theory', 'Two-Loop Master Integrals']
    function: "Massless two-loop SUNSET (sunrise) two-point master integral I(p^2) = double integral d^d k d^d l /[ k^2 (l)^2 (p-k-l)^2 ] (three massless propagators between two points), per-loop measure d^d k/(i*pi^(d/2)), in d=4-2*eps dimensions. The two loop-momentum integrations are done by the chain (bubble-inside-bubble) reduction, giving the exact value I(p^2) = (-p^2)^(d-3) * Gamma(3-d)*Gamma(d/2-1)^3/Gamma(3 d/2-3). The function builds this Gamma-function loop integral SYMBOLICALLY and performs a genuine Laurent (epsilon) expansion with sympy.series of [ (mu^2/(-p^2))^(2 eps) * Gamma(1-eps)^3*Gamma(2 eps-1)/Gamma(3-3 eps) ] -- i.e. real series-residue calculus on the Gamma functions, the step where models drop terms. The integral is only logarithmically divergent (after the overall -p^2), so there is a SINGLE 1/eps pole with exact rational coefficient -1/4; the finite part is L/2 - 13/8 + gamma_E/2 with L = ln(-p^2/mu^2). Returns (pole_coeff, finite_part) (both divided out by the overall factor (-p^2)); spacelike p^2 < 0 (so -p^2 > 0) is assumed."
    y_as_x: []
    :param p2_GeV2: "External invariant p^2 in GeV^2; must be spacelike (p^2 < 0 so that -p^2 > 0)"
    :param mu_GeV: "MS-bar renormalization scale mu in GeV (per-loop (mu^2)^eps factors give the log)"
    :param order: "Highest power of eps to keep in the finite tower (0 returns through the eps^0 finite part)"
    :return: "Tuple (pole_coeff, finite_part): coefficient of 1/eps (exactly -1/4) and the eps^0 finite part, each in units of the overall factor (-p^2) (i.e. I/(-p^2)); both Python floats"
    '''
    minus_p2 = -float(p2_GeV2)
    if minus_p2 <= 0.0:
        raise ValueError("qft_sunset_master_integral requires spacelike p^2 < 0 (so -p^2 > 0).")
    mu2 = float(mu_GeV) ** 2
    L_val = float(np.log(minus_p2 / mu2))

    eps = sp.symbols('epsilon')
    L = sp.symbols('L')
    # Exact two-loop momentum-integral result (coefficient of the overall (-p^2) factor),
    # times the per-loop scale factor (mu^2/(-p^2))^{2 eps} = exp(-2 eps L), L = ln(-p^2/mu^2).
    c_d = sp.gamma(1 - eps)**3 * sp.gamma(2 * eps - 1) / sp.gamma(3 - 3 * eps)
    Ihat = sp.exp(-2 * eps * L) * c_d

    # Genuine Laurent expansion in eps (this is the epsilon-expansion calculus).
    lau = sp.series(Ihat, eps, 0, int(order) + 1).removeO()
    pole_expr = sp.simplify(lau.coeff(eps, -1))         # coefficient of 1/eps
    finite_expr = sp.simplify(lau.coeff(eps, 0))        # eps^0 finite part

    pole_coeff = float(pole_expr)                        # L-independent: exactly -1/4
    finite_part = float(finite_expr.subs(L, L_val))
    return (pole_coeff, finite_part)
    # check: pole_coeff == -0.25 exactly (single log divergence of the massless sunset);
    #   finite at p^2=-mu^2 (L=0): -13/8 + gamma_E/2 = -1.3363921675;
    #   d(finite)/dL = 1/2 = -2*pole (RG consistency): finite(L=ln4)-finite(0) = 0.5*ln4.
