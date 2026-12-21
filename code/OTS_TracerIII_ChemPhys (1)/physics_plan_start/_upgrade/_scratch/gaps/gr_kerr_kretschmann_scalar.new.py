def gr_kerr_kretschmann_scalar(M, r, theta, a):
    '''
    domain: ['General Relativity']
    subdomain: ['Curvature Invariants', 'Kerr Black Hole', 'Tensor Calculus']
    function: "Kretschmann curvature invariant K = R_{abcd} R^{abcd} of the rotating Kerr metric (Boyer-Lindquist), COMPUTED by genuine 4D tensor calculus: the full non-diagonal Kerr metric (with frame-dragging g_{t phi} off-diagonal block) is built symbolically, its Christoffel symbols are formed by symbolic differentiation of the metric (sympy.diff, no closed form), the Riemann tensor R^rho_{sigma mu nu} is assembled from derivatives of the connection plus the quadratic Gamma-Gamma terms, then the components are evaluated numerically, the metric inverse is taken with numpy, the first Riemann index is lowered and all four raised, and the four-index contraction K = R_{abcd} R^{abcd} is performed with numpy.einsum. The Ricci tensor R_{mu nu} (a numerical contraction R^rho_{mu rho nu}) is returned as a DERIVED vacuum check: it is ~0 even for a != 0, while K != 0 captures the true tidal curvature of the rotating hole. The rotating case removes the Schwarzschild simplifications (the metric is non-diagonal and theta-dependent). No closed form appears in the body; the Boyer-Lindquist closed form 48 M_g^2 (r^6 - 15 r^4 (a cos th)^2 + 15 r^2 (a cos th)^4 - (a cos th)^6)/Sigma^6 (M_g=GM/c^2, Sigma=r^2+a^2 cos^2 th) is only the inline cross-check."
    y_as_x: ['kerr_metric', 'christoffel_symbols', 'riemann_tensor', 'kretschmann_scalar_general']
    :param M: "Black-hole mass in kg"
    :param r: "Boyer-Lindquist radial coordinate in metres (outside the outer horizon r > GM/c^2 + sqrt((GM/c^2)^2 - a^2))"
    :param theta: "Polar angle in radians (theta=pi/2 equatorial). K is theta-dependent for a != 0"
    :param a: "Spin length parameter a = J/(M c) in metres (0 <= a <= GM/c^2 sub-extremal; a=0 recovers Schwarzschild)"
    :return: "Tuple (K, ricci_over_riemann) where K is the Kretschmann scalar R_{abcd}R^{abcd} in m^-4 and ricci_over_riemann is max|R_{mu nu}| divided by the largest |R^rho_{sig mu nu}| Riemann-component scale -- a dimensionless DERIVED vacuum check that is ~0 (machine roundoff) even for a != 0"
    '''
    n = 4
    t_, r_, th_, ph_ = sp.symbols('t r theta phi', real=True)
    coords = [t_, r_, th_, ph_]
    rs = 2.0 * G * M / c ** 2
    a_v = float(a)
    s2 = sp.sin(th_) ** 2
    ct2 = sp.cos(th_) ** 2
    Sigma = r_ ** 2 + a_v ** 2 * ct2
    Delta = r_ ** 2 - rs * r_ + a_v ** 2
    # Full Kerr metric in Boyer-Lindquist coords (signature -+++), with the off-diagonal
    # frame-dragging term g_{t phi}; c kept explicit in the t-rows so K has units m^-4.
    g = sp.Matrix([
        [-(1 - rs * r_ / Sigma) * c ** 2, 0, 0, -rs * r_ * a_v * s2 * c / Sigma],
        [0, Sigma / Delta, 0, 0],
        [0, 0, Sigma, 0],
        [-rs * r_ * a_v * s2 * c / Sigma, 0, 0, (r_ ** 2 + a_v ** 2 + rs * r_ * a_v ** 2 * s2 / Sigma) * s2],
    ])
    ginv = g.inv()
    # Christoffel^l_{ij} via symbolic differentiation of the metric (NO simplify -> fast & exact).
    Gam = [[[sp.S(0)] * n for _ in range(n)] for _ in range(n)]
    for l in range(n):
        for i in range(n):
            for j in range(n):
                ss = sp.S(0)
                for mu in range(n):
                    if ginv[l, mu] == 0:
                        continue
                    ss += ginv[l, mu] * (sp.diff(g[mu, j], coords[i])
                                         + sp.diff(g[mu, i], coords[j])
                                         - sp.diff(g[i, j], coords[mu]))
                Gam[l][i][j] = ss / 2
    # Riemann R^rho_{sig mu nu} = d_mu Gamma^rho_{nu sig} - d_nu Gamma^rho_{mu sig}
    #                              + Gamma^rho_{mu l} Gamma^l_{nu sig} - Gamma^rho_{nu l} Gamma^l_{mu sig}
    pt = {r_: float(r), th_: float(theta)}
    Rup = np.zeros((n, n, n, n))
    for rho in range(n):
        for sig in range(n):
            for mu in range(n):
                for nu in range(n):
                    term = sp.diff(Gam[rho][nu][sig], coords[mu]) - sp.diff(Gam[rho][mu][sig], coords[nu])
                    for lam in range(n):
                        term += Gam[rho][mu][lam] * Gam[lam][nu][sig] - Gam[rho][nu][lam] * Gam[lam][mu][sig]
                    Rup[rho, sig, mu, nu] = float(term.subs(pt))
    g_n = np.array(g.subs(pt)).astype(np.float64)
    ginv_n = np.array(ginv.subs(pt)).astype(np.float64)
    # Lower the first index then raise all four on the second copy; contract.
    Rlow = np.einsum('ae,ebcd->abcd', g_n, Rup)                                # R_{abcd}
    Rfull = np.einsum('ae,bf,cg,dh,efgh->abcd', ginv_n, ginv_n, ginv_n, ginv_n, Rlow)  # R^{abcd}
    K = float(np.einsum('abcd,abcd->', Rlow, Rfull))
    # Ricci R_{sig nu} = R^rho_{sig rho nu} (derived vacuum check; ~0 even for a != 0).
    # Normalise by the Riemann-component scale so the check is dimensionless (m^-2 / m^-2).
    Ric = np.einsum('rsrn->sn', Rup)
    riemann_scale = float(np.max(np.abs(Rup)))
    ricci_over_riemann = float(np.max(np.abs(Ric))) / riemann_scale if riemann_scale > 0 else 0.0
    return (K, ricci_over_riemann)
    # check: M=M_sun, r=1e7, theta=0.9, a=0.5*rs -> K (tensor engine) matches the Boyer-Lindquist
    #        closed form 48 (GM/c^2)^2 (u^3-15u^2 v+15 u v^2-v^3)/(u+v)^6 with u=r^2, v=a^2 cos^2 th,
    #        to ~1e-12 rel; ricci_over_riemann ~ 1e-13 (vacuum). a=0 reduces to 48 G^2 M^2/(c^4 r^6).
