def gr_kerr_kretschmann_numeric(M, r, theta, a, h=1.0e-3):
    '''
    domain: ['General Relativity']
    subdomain: ['Curvature Invariants', 'Kerr Black Hole', 'Tensor Calculus']
    function: "Kretschmann curvature invariant K = R_{abcd} R^{abcd} of the rotating Kerr black hole, computed by FULL numerical tensor calculus at a Boyer-Lindquist point (no closed form in the body). The 4x4 Kerr metric g_{mu nu}(t,r,theta,phi) (signature -+++ , including the off-diagonal frame-dragging term g_{t phi}) is built from kerr_metric in SI units (rs=2GM/c^2); its first and second partial derivatives are taken by central finite differences; the Christoffel symbols Gamma^l_{ij}=1/2 g^{lm}(d_i g_{mj}+d_j g_{mi}-d_m g_{ij}) and their derivatives d_k Gamma are assembled (using dg^{-1}=-g^{-1}(dg)g^{-1}); the Riemann tensor R^rho_{sigma mu nu}=d_mu Gamma^rho_{nu sigma}-d_nu Gamma^rho_{mu sigma}+Gamma^rho_{mu l}Gamma^l_{nu sigma}-Gamma^rho_{nu l}Gamma^l_{mu sigma} is formed; the first index is lowered with g and all four raised with g^{-1} on the second copy via numpy.einsum, and the 4-index contraction K=R_{abcd}R^{abcd} is performed. Captures genuine tidal curvature of the rotating metric, finite everywhere outside the r=0, theta=pi/2 ring singularity. The known result 48 (GM/c^2)^2(r^6-15 r^4 a^2 cos^2 th+15 r^2 a^4 cos^4 th-a^6 cos^6 th)/Sigma^6 (SI; the geometric mass GM/c^2 has units of length) appears ONLY as the inline cross-check, where Sigma=r^2+a^2 cos^2 th."
    y_as_x: ['kerr_metric']
    :param M: "Black-hole mass in kg"
    :param r: "Boyer-Lindquist radial coordinate in metres (outside the outer horizon)"
    :param theta: "Polar angle in radians (theta=pi/2 is the equatorial plane)"
    :param a: "Spin length parameter a=J/(M c) in metres (0 <= a <= GM/c^2 sub-extremal)"
    :param h: "Relative coordinate step for the central finite differences (default 1e-3); the radial step is h*max(|r|,1) metres, the angular step is h radians"
    :return: "Kretschmann scalar K = R_{abcd} R^{abcd} in m^-4 (always >= 0 outside the singularity)"
    '''
    r = float(r); theta = float(theta); a = float(a); M = float(M)
    # Coordinate vector x = (t, r, theta, phi); only r, theta dependence is dynamical.
    x0 = np.array([0.0, r, theta, 0.0], dtype=float)
    # Independent finite-difference steps: scale the radial step to r so the relative
    # step is well-conditioned; keep an absolute angular step.
    hr = h * max(abs(r), 1.0)
    hth = h
    steps = np.array([1.0, hr, hth, 1.0])  # t, phi steps unused (metric is stationary/axisymmetric)

    def gfun(x):
        # Reuse the oracle's full Kerr metric (numpy 4x4, signature -+++, SI units).
        return np.asarray(kerr_metric(x[1], x[2], M, a), dtype=float)

    def dg(mu, x):
        if mu in (0, 3):  # stationary + axisymmetric: d_t g = d_phi g = 0 exactly
            return np.zeros((4, 4))
        xp = x.copy(); xm = x.copy()
        xp[mu] += steps[mu]; xm[mu] -= steps[mu]
        return (gfun(xp) - gfun(xm)) / (2.0 * steps[mu])

    def d2g(mu, nu, x):
        if mu in (0, 3) or nu in (0, 3):
            return np.zeros((4, 4))
        if mu == nu:
            xp = x.copy(); xm = x.copy()
            xp[mu] += steps[mu]; xm[mu] -= steps[mu]
            return (gfun(xp) - 2.0 * gfun(x) + gfun(xm)) / (steps[mu] ** 2)
        xpp = x.copy(); xpm = x.copy(); xmp = x.copy(); xmm = x.copy()
        xpp[mu] += steps[mu]; xpp[nu] += steps[nu]
        xpm[mu] += steps[mu]; xpm[nu] -= steps[nu]
        xmp[mu] -= steps[mu]; xmp[nu] += steps[nu]
        xmm[mu] -= steps[mu]; xmm[nu] -= steps[nu]
        return (gfun(xpp) - gfun(xpm) - gfun(xmp) + gfun(xmm)) / (4.0 * steps[mu] * steps[nu])

    g = gfun(x0)
    ginv = np.linalg.inv(g)
    dgs = [dg(mu, x0) for mu in range(4)]
    dginv = [-ginv @ dgs[k] @ ginv for k in range(4)]  # d_k g^{-1} = -g^{-1} (d_k g) g^{-1}
    d2 = {(mu, nu): d2g(mu, nu, x0) for mu in range(4) for nu in range(4)}

    # Christoffel symbols Gamma[l][i][j].
    Gam = np.zeros((4, 4, 4))
    for l in range(4):
        for i in range(4):
            for j in range(4):
                s = 0.0
                for mm in range(4):
                    s += ginv[l, mm] * (dgs[i][mm, j] + dgs[j][mm, i] - dgs[mm][i, j])
                Gam[l, i, j] = 0.5 * s

    # Derivatives of the connection: dGam[k][l][i][j] = d_k Gamma^l_{ij}.
    def dGam(k):
        out = np.zeros((4, 4, 4))
        for l in range(4):
            for i in range(4):
                for j in range(4):
                    s = 0.0
                    for mm in range(4):
                        term = dgs[i][mm, j] + dgs[j][mm, i] - dgs[mm][i, j]
                        d2term = d2[(k, i)][mm, j] + d2[(k, j)][mm, i] - d2[(k, mm)][i, j]
                        s += dginv[k][l, mm] * term + ginv[l, mm] * d2term
                    out[l, i, j] = 0.5 * s
        return out
    dGams = [dGam(k) for k in range(4)]

    # Riemann tensor R^rho_{sigma mu nu}.
    R = np.zeros((4, 4, 4, 4))
    for rho in range(4):
        for sig in range(4):
            for mu in range(4):
                for nu in range(4):
                    t = dGams[mu][rho, nu, sig] - dGams[nu][rho, mu, sig]
                    for l in range(4):
                        t += Gam[rho, mu, l] * Gam[l, nu, sig] - Gam[rho, nu, l] * Gam[l, mu, sig]
                    R[rho, sig, mu, nu] = t

    # Lower first index with g; raise all four on the second copy with g^{-1}; contract.
    Rl = np.einsum('ae,ebcd->abcd', g, R)
    Rup = np.einsum('ae,bf,cg,dh,efgh->abcd', ginv, ginv, ginv, ginv, Rl)
    K = float(np.einsum('abcd,abcd->', Rl, Rup))
    return K
    # check: SI units (kerr_metric uses rs=2GM/c^2, so the geometric mass is GM/c^2, a length).
    #        Closed form (Henry 2000; Kerr Kretschmann scalar):
    #          K = 48 (GM/c^2)^2 (r^6 - 15 r^4 a^2 cos^2 th + 15 r^2 a^4 cos^4 th - a^6 cos^6 th)/Sigma^6
    #        with Sigma = r^2 + a^2 cos^2 th. a=0 reduces to Schwarzschild K = 48 G^2 M^2/(c^4 r^6).
    #        Finite-difference tensor calculus matches this to ~1e-5 relative for r >~ few*GM/c^2.
