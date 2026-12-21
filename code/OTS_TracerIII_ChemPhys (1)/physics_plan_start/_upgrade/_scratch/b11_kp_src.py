def kronig_penney_condition(P_param, ka, a=1.0, m=m_e, band=0):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Electronic Band Theory', 'Kronig-Penney Model']
    function: "Kronig-Penney band energy: solve the transcendental relation P*sin(alpha*a)/(alpha*a)+cos(alpha*a)=cos(ka), alpha=sqrt(2*m*E)/hbar, for E of the requested allowed band at Bloch phase ka. Free-electron limit P->0 gives E=hbar^2 k^2/(2m); P->infinity gives the square-well levels alpha*a=n*pi."
    y_as_x: ['nearly_free_electron_gap']
    :param P_param: "Kronig-Penney parameter P = m*V0*b*a/hbar^2 (dimensionless)"
    :param ka: "Bloch phase ka (dimensionless, typically 0 to pi)"
    :param a: "Lattice period a in metres (default 1.0)"
    :param m: "Carrier mass in kg (default electron mass)"
    :param band: "Band index (0 = lowest allowed band)"
    :return: "Band energy E_band(ka) in joules"
    '''
    from scipy import optimize

    rhs = np.cos(ka)

    def f(x):  # x = alpha*a ; LHS of the K-P relation
        return P_param * np.sin(x) / x + np.cos(x)

    def g(x):
        return f(x) - rhs

    # The allowed band energies are the successive roots in x = alpha*a > 0 of
    # f(x) = cos(ka). Collect every sign change of g on a fine grid, refine each
    # with brentq, and return the (band)-th smallest positive root. This is robust
    # in the gapless P->0 limit (roots of cos x = cos(ka) -> band 0 is x = ka).
    x_max = (band + 3) * np.pi
    xs = np.linspace(1e-7, x_max, 400000)
    gv = g(xs)
    roots = []
    sign = np.sign(gv)
    for idx in range(len(xs) - 1):
        if sign[idx] == 0:
            roots.append(xs[idx])
        elif sign[idx] * sign[idx + 1] < 0:
            roots.append(optimize.brentq(g, xs[idx], xs[idx + 1], xtol=1e-13, rtol=1e-14))
    # de-duplicate near-coincident roots (tangent touchings counted once)
    roots = sorted(roots)
    uniq = []
    for r in roots:
        if not uniq or r - uniq[-1] > 1e-6:
            uniq.append(r)
    if band >= len(uniq):
        raise ValueError(f"band {band} not found; only {len(uniq)} band solutions located up to alpha*a={x_max:.2f}")
    x_root = uniq[band]
    alpha = x_root / a
    E = (hbar * alpha)**2 / (2.0 * m)
    return float(E)
    # check: P->0, band=0 -> x=ka -> E=hbar^2 k^2/(2m) exactly. P=2pi, a=5e-10, ka=0 -> E_0 ~ few eV
    #        with alpha*a near first allowed root (~1.9 rad). P->inf -> alpha*a -> n*pi (square well).
