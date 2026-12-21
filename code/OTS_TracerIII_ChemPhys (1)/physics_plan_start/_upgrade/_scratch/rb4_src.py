def gr_bssn_conformal_connection(g_tilde_inv, point):
    '''
    domain: ['General Relativity']
    subdomain: ['Numerical Relativity', 'BSSN']
    function: "BSSN conformal connection: tilde_Gamma^i = -d_j*tilde_g^ij (promoted to evolution variable)"
    y_as_x: ['bssn_conformal_factor']
    :param g_tilde_inv: "Inverse conformal 3-metric as a callable (x,y,z)->3x3 array tilde_g^{ij}"
    :param point: "dict with keys 'x','y','z' giving the spatial point of evaluation"
    :return: "Conformal connection vector tilde_Gamma^i (length-3 numpy array)"
    '''
    import numpy as np
    x0 = float(point['x']); y0 = float(point['y']); z0 = float(point['z'])
    base = np.array(g_tilde_inv(x0, y0, z0), dtype=float)
    scale = max(abs(x0), abs(y0), abs(z0), 1.0)
    hstep = 1e-6 * scale
    coords0 = [x0, y0, z0]
    # central finite difference of each inverse-metric component wrt each spatial coord
    dg = np.zeros((3, 3, 3))  # dg[j][i][k] = d_j tilde_g^{ik}
    for j in range(3):
        cp = list(coords0); cm = list(coords0)
        cp[j] += hstep; cm[j] -= hstep
        gp = np.array(g_tilde_inv(*cp), dtype=float)
        gm = np.array(g_tilde_inv(*cm), dtype=float)
        dg[j] = (gp - gm) / (2.0 * hstep)
    # tilde_Gamma^i = -sum_j d_j tilde_g^{ij}
    tilde_Gamma = np.array([-sum(dg[j][i][j] for j in range(3)) for i in range(3)])
    return tilde_Gamma
    # check: constant tilde_g^{ij}=delta^{ij} -> [0,0,0]; tilde_g^{ij}=delta^{ij}*(1+0.1*x) ->
    #        tilde_Gamma^0 = -d_x(1+0.1 x) = -0.1, others 0 (general: -sum_j d_j tilde_g^{ij})


def gr_eddington_finkelstein_r(t_ef, r, M, f_func=None, r_ref=None):
    """
    domain: ['General Relativity']
    subdomain: ['Schwarzschild']
    function: "EF coords: v = t+r+r_s*ln|r/r_s-1| (ingoing). Regular at horizon."
    y_as_x: ['schwarzschild_radius']
    :param t_ef: "EF time coordinate (carried through for the ingoing null coordinate v)"
    :param r: "Radius m"
    :param M: "Mass kg"
    :param f_func: "Optional callable r->metric function f(r); default Schwarzschild 1-r_s/r"
    :param r_ref: "Optional lower integration bound for r* (default: same side, r itself if None gives r_s offset handling)"
    :return: "Tortoise coordinate r* = integral_{r_ref}^{r} dr'/f(r') by quadrature"
    """
    import numpy as np
    from scipy import integrate
    r_s = 2 * G * M / c**2
    if f_func is None:
        def f_func(rr):
            return 1.0 - r_s / rr
    # default reference: a point on the same side of the horizon as r
    if r_ref is None:
        r_ref = 1e4 if r > r_s else 0.5 * r_s
    integrand = lambda rp: 1.0 / f_func(rp)
    # quad over [r_ref, r]; both endpoints kept on the same side of the horizon (integrand smooth there)
    val, _ = integrate.quad(integrand, r_ref, r, limit=200)
    return float(val)
    # check: Schwarzschild M=M_sun (r_s=2*G*M_sun/c^2~2953 m), r_ref=r=1e4 -> 0;
    #        r=2e4, r_ref=1e4 -> equals (2e4-1e4) + r_s*ln((2e4/r_s-1)/(1e4/r_s-1)) (closed form)


def gr_geodesic_circular_velocity(M, r, g_tt_func=None, g_phiphi_func=None):
    """
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Orbits']
    function: "v_circ = sqrt(GM/(r-r_s)) for Schwarzschild"
    y_as_x: ['schwarzschild_effective_potential']
    :param M: "Mass kg"
    :param r: "Radius m"
    :param g_tt_func: "Optional callable r->g_tt(r) (SI, with c^2 factor); default Schwarzschild -(1-r_s/r)*c^2"
    :param g_phiphi_func: "Optional callable r->g_phiphi(r); default Schwarzschild r^2"
    :return: "Circular velocity m/s"
    """
    import numpy as np
    r_s = 2 * G * M / c**2
    if g_tt_func is None:
        def g_tt_func(rr):
            return -(1.0 - r_s / rr) * c**2
    if g_phiphi_func is None:
        def g_phiphi_func(rr):
            return rr**2
    # local angular velocity from metric derivatives: Omega^2 = -(dg_tt/dr)/(dg_phiphi/dr)
    scale = max(abs(r), 1.0)
    hstep = 1e-6 * scale
    dgtt = (g_tt_func(r + hstep) - g_tt_func(r - hstep)) / (2.0 * hstep)
    dgpp = (g_phiphi_func(r + hstep) - g_phiphi_func(r - hstep)) / (2.0 * hstep)
    Omega2 = -dgtt / dgpp
    if Omega2 <= 0:
        return 0.0
    Omega = np.sqrt(Omega2)
    gtt = g_tt_func(r); gpp = g_phiphi_func(r)
    if gtt >= 0:
        return 0.0
    # locally-measured circular speed beta = Omega*sqrt(g_phiphi/(-g_tt)) (dimensionless
    # when g_tt carries the c^2 factor); multiply by c to return m/s.
    beta = Omega * np.sqrt(gpp / (-gtt))
    v = beta * c
    return float(v) if r > r_s else 0.0
    # check: Schwarzschild M=M_sun, r=1e7 -> sqrt(G*M_sun/(r-r_s)); derived from metric r-derivatives
    #        (closed-form cross-check v^2 = GM/(r-r_s))


def gr_hawking_evaporation_mass(M_init, t, n_species=1):
    """
    domain: ['General Relativity']
    subdomain: ['Black Holes', 'Quantum Gravity']
    function: "M(t) = (M_0^3-3*hbar*c^4*t/(5120*pi*G^2))^(1/3)"
    y_as_x: ['hawking_radiation_power']
    :param M_init: "Initial mass kg"
    :param t: "Time s"
    :param n_species: "Effective number of radiated species scaling the loss rate (default 1)"
    :return: "Remaining mass kg (0 if fully evaporated)"
    """
    import numpy as np
    from scipy import integrate
    # mass-loss ODE dM/dt = -alpha*n_species/M^2, alpha = hbar c^4/(15360 pi G^2)
    alpha = hbar * c**4 / (15360.0 * np.pi * G**2) * n_species
    t_evap = M_init**3 / (3.0 * alpha)
    if t >= t_evap:
        return 0.0
    def rhs(tt, MM):
        m = max(MM[0], 1e-30)
        return [-alpha / m**2]
    def hit_zero(tt, MM):
        return MM[0] - 1e-30
    hit_zero.terminal = True
    hit_zero.direction = -1
    sol = integrate.solve_ivp(rhs, [0.0, t], [float(M_init)], events=hit_zero,
                              rtol=1e-9, atol=1.0, dense_output=True, max_step=t / 50.0 if t > 0 else None)
    if sol.t_events[0].size > 0 and sol.t_events[0][0] <= t:
        return 0.0
    return float(max(sol.y[0, -1], 0.0))
    # check: M_init=1e12, t=1e9, n_species=1 -> matches (M0^3 - 3*alpha*t)^(1/3) with
    #        alpha = hbar c^4/(15360 pi G^2); lifetime t_evap = 5120 pi G^2 M0^3/(hbar c^4)


def gr_israel_junction(K_plus, K_minus, S_surface, g_plus=None, g_minus=None,
                       coords=None, normal_idx=1, point=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations']
    function: "Israel junction: [K_ij]-[K]*h_ij = -8*pi*G/c^4*S_ij (thin shell formalism)"
    y_as_x: []
    :param K_plus: "Extrinsic curvature from + (scalar fallback path)"
    :param K_minus: "Extrinsic curvature from - (scalar fallback path)"
    :param S_surface: "Surface stress-energy (scalar fallback path)"
    :param g_plus: "Optional bulk metric (sympy Matrix) on the + side for the tensor computation"
    :param g_minus: "Optional bulk metric (sympy Matrix) on the - side"
    :param coords: "Optional list of sympy coordinate symbols for the bulk metrics"
    :param normal_idx: "Index of the coordinate held fixed on the shell (the normal direction); default 1 (r)"
    :param point: "Optional dict {coord_symbol: value} at which to evaluate the surface stress tensor"
    :return: "Surface stress tensor S_ij (numpy array) when metrics given, else scalar jump K_plus-K_minus"
    '''
    import numpy as np
    import sympy as sp
    if g_plus is None or g_minus is None or coords is None:
        # backward-compatible scalar fallback
        return K_plus - K_minus

    def extrinsic_curvature(metric):
        n = len(coords)
        Gamma = christoffel_symbols(metric, coords)
        nidx = normal_idx
        gnn = metric[nidx, nidx]
        nrm = sp.sqrt(sp.Abs(gnn))  # lowered unit normal component n_{nidx}, |n^a n_a|=1
        tang = [k for k in range(n) if k != nidx]
        K = sp.zeros(len(tang))
        # K_ij = -e^a_i e^b_j nabla_a n_b ; for coordinate hypersurface and diagonal-normal:
        # nabla_i n_j = -Gamma^{nidx}_{ij} n_{nidx}  =>  K_ij = Gamma^{nidx}_{ij} * n_{nidx}
        for ii, i in enumerate(tang):
            for jj, j in enumerate(tang):
                K[ii, jj] = sp.simplify(Gamma[nidx][i][j] * nrm)
        return K, [metric[t, t] for t in tang], tang

    Kp, hdiag, tang = extrinsic_curvature(g_plus)
    Km, _, _ = extrinsic_curvature(g_minus)
    h = sp.diag(*hdiag)            # induced metric on tangent directions (diagonal case)
    hinv = h.inv()
    jumpK = sp.simplify(Kp - Km)   # [K_ij]
    trace = sp.simplify((hinv * jumpK).trace())  # [K] = h^{ij}[K_ij]
    Sij = sp.simplify(-(c**4 / (8 * sp.pi * G)) * (jumpK - trace * h))
    if point is not None:
        subs = {k: v for k, v in point.items()}
        Sij = sp.Matrix(Sij).subs(subs)
        return np.array([[float(Sij[a, b]) for b in range(Sij.shape[1])]
                         for a in range(Sij.shape[0])], dtype=float)
    return Sij
    # check: equal K both sides -> S_ij=0. Static dust shell radius R, Schwarzschild exterior
    #        f=1-2GM/(R c^2) / flat interior f=1: surface energy density
    #        sigma = -(c^2/(4 pi G R))(sqrt(1-2GM/Rc^2)-1) > 0 (standard thin-shell result)
