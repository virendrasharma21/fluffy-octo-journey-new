def gr_schwarzschild_kretschmann_tensor(M, r, theta=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Curvature Invariants', 'Schwarzschild', 'Tensor Calculus']
    function: "Kretschmann curvature invariant K = R_{abcd} R^{abcd} of the Schwarzschild metric, COMPUTED by full tensor calculus: the metric diag(-(1-r_s/r)c^2, 1/(1-r_s/r), r^2, r^2 sin^2 theta) is built symbolically, its Christoffel symbols are formed by differentiating the metric, the Riemann tensor R^rho_{sigma mu nu} is assembled (more derivatives of the connection), the first index is lowered with g and all four raised with g^{-1} on the second copy, and the 4-index contraction is performed via the general engine (kretschmann_scalar_general). The Ricci scalar is computed by the same chain and returned as a DERIVED vacuum check (R~0). Nonzero K with vanishing R proves genuine tidal curvature, not a coordinate artifact. No closed form is used in the body; 48 G^2 M^2/(c^4 r^6) appears only as the inline cross-check."
    y_as_x: ['kretschmann_scalar_general', 'ricci_scalar_general', 'christoffel_symbols', 'riemann_tensor']
    :param M: "Black-hole mass in kg"
    :param r: "Areal (Schwarzschild) radius in metres, r > r_s = 2GM/c^2"
    :param theta: "Polar angle in radians (default pi/2, equatorial); K is theta-independent for Schwarzschild"
    :return: "Tuple (K, R) where K is the Kretschmann scalar R_{abcd}R^{abcd} in m^-4 and R is the (derived ~0) Ricci scalar in m^-2"
    '''
    th_val = (np.pi / 2.0) if theta is None else float(theta)
    t_, r_, th_, ph_ = sp.symbols('t r theta phi', positive=True)
    coords = [t_, r_, th_, ph_]
    rs = 2 * G * M / c ** 2
    f = 1 - rs / r_
    # Full 4x4 Lorentzian Schwarzschild metric (signature -+++), c kept explicit in g_tt.
    metric = sp.Matrix([
        [-f * c ** 2, 0, 0, 0],
        [0, 1 / f, 0, 0],
        [0, 0, r_ ** 2, 0],
        [0, 0, 0, r_ ** 2 * sp.sin(th_) ** 2],
    ])
    # Tensor-calculus chain (NOT a closed form): Christoffel -> Riemann -> lower/raise -> contract.
    K_expr = kretschmann_scalar_general(metric, coords)
    R_expr = ricci_scalar_general(metric, coords)  # derived vacuum check
    subs = {r_: float(r), th_: th_val}
    K = float(K_expr.subs(subs))
    R = float(R_expr.subs(subs))
    return (K, R)
    # check: M=M_sun, r=1e7 m, theta=pi/2 -> K computed via tensor engine equals
    #        48*G**2*M_sun**2/(c**4*r**6) (closed form, cross-check only) to ~1e-9 rel;
    #        Ricci scalar R ~ 0 (vacuum, derived). The c^2 in g_tt cancels in the invariant K,
    #        so K depends only on G,M,c through 48 G^2 M^2/(c^4 r^6).
