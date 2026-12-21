def adm_mass(g_ij_func, r_boundary, n_theta=48, n_phi=96):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations', 'ADM']
    function: "ADM mass as a surface integral of spatial-metric derivatives at large radius: M_ADM = (c^2/(16*pi*G))*oint_{S_r} (d_j g_ij - d_i g_jj) n^i dS, where g_ij(x,y,z) is the 3-metric and n^i the outward radial unit normal. Spatial derivatives d_k g_ij are obtained by central finite differences of g_ij_func; the 2-sphere integral uses Gauss-Legendre nodes in cos(theta) and the trapezoid rule in phi. Returns the mass in kg as r_boundary -> infinity."
    y_as_x: ['schwarzschild_radius']
    :param g_ij_func: "Callable (x,y,z)->3x3 numpy array giving the spatial metric g_ij at a Cartesian point (m)"
    :param r_boundary: "Radius of the integration 2-sphere in metres; take large for the asymptotic limit"
    :param n_theta: "Number of Gauss-Legendre nodes in cos(theta) for the polar integral"
    :param n_phi: "Number of azimuthal samples (trapezoid, periodic) for the phi integral"
    :return: "ADM mass M_ADM in kg"
    '''
    mu_nodes, mu_w = np.polynomial.legendre.leggauss(int(n_theta))  # cos(theta) in [-1,1]
    phis = np.linspace(0.0, 2.0 * np.pi, int(n_phi), endpoint=False)
    dphi = 2.0 * np.pi / int(n_phi)
    h = 1e-4 * r_boundary  # finite-difference step (scales with the sphere radius)
    total = 0.0
    for ci, mu in enumerate(mu_nodes):
        sinth = np.sqrt(max(0.0, 1.0 - mu * mu))
        for ph in phis:
            nx = sinth * np.cos(ph)
            ny = sinth * np.sin(ph)
            nz = mu
            n_vec = np.array([nx, ny, nz])
            base = np.array([r_boundary * nx, r_boundary * ny, r_boundary * nz])
            # d_k g_ij via central differences: dg[k] = d g_ij / d x_k
            dg = np.zeros((3, 3, 3))
            for kk in range(3):
                pp = base.copy(); pp[kk] += h
                pm = base.copy(); pm[kk] -= h
                gp = np.asarray(g_ij_func(pp[0], pp[1], pp[2]), dtype=float)
                gm = np.asarray(g_ij_func(pm[0], pm[1], pm[2]), dtype=float)
                dg[kk] = (gp - gm) / (2.0 * h)
            # integrand = sum_{i,j} (d_j g_ij - d_i g_jj) n^i
            integ = 0.0
            for i in range(3):
                term = 0.0
                for j in range(3):
                    term += dg[j][i][j] - dg[i][j][j]
                integ += term * n_vec[i]
            total += integ * (r_boundary ** 2) * mu_w[ci] * dphi
    return (c ** 2 / (16.0 * np.pi * G)) * total
    # check: asymptotic Schwarzschild g_ij=(1+2GM/(c^2 r))delta_ij with M=M_sun at
    # r_boundary=1e6*r_s -> M_ADM ~= M_sun (ratio ~ 1+7e-8, converging as r->inf);
    # flat metric g_ij=delta_ij -> 0. Closed-form cross-check: the prefactor c^2/(16 pi G)
    # (SI, dimensionless g_ij) maps oint(...)dS = 16 pi G M/c^2 back to M.


def christoffel_symbol_schwarzschild_ttr(M, r, theta=None, metric=None, coords=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Christoffel Symbols']
    function: "General Christoffel connection coefficient Gamma^a_{bc} = (1/2) g^{ad}(d_b g_{dc} + d_c g_{db} - d_d g_{bc}), built by symbolically differentiating and inverting an arbitrary metric (via the christoffel_symbols engine). By default it constructs the Schwarzschild metric diag(-(1-r_s/r), 1/(1-r_s/r), r^2, r^2 sin^2 theta) (with c factors so coordinate time is in seconds) and returns the single component Gamma^t_{tr} = GM/(r(r-r_s)c^2) in 1/m, but ANY metric/coords can be supplied to obtain that same component of its connection."
    y_as_x: ['geodesic_equation_schwarzschild']
    :param M: "Central mass in kg (used to build the default Schwarzschild metric)"
    :param r: "Radial coordinate in metres at which to evaluate the connection"
    :param theta: "Polar angle in radians for evaluation (default pi/2, equatorial)"
    :param metric: "Optional 4x4 sympy Matrix metric in the symbols coords; if given, overrides the Schwarzschild default"
    :param coords: "Optional list of 4 sympy coordinate symbols matching metric; required when metric is supplied"
    :return: "Christoffel symbol Gamma^t_{tr} (component [0][0][1]) in m^-1 (float)"
    '''
    th_val = (np.pi / 2.0) if theta is None else float(theta)
    if metric is None:
        t_s, r_s_sym, th_s, ph_s = sp.symbols('t r theta phi', real=True)
        coords = [t_s, r_s_sym, th_s, ph_s]
        rs = 2 * G * M / c ** 2
        f = 1 - rs / r_s_sym
        # coordinate time in seconds: g_tt carries a c^2 so x^0 = t (s)
        metric = sp.Matrix([
            [-f * c ** 2, 0, 0, 0],
            [0, 1 / f, 0, 0],
            [0, 0, r_s_sym ** 2, 0],
            [0, 0, 0, r_s_sym ** 2 * sp.sin(th_s) ** 2],
        ])
        subs = {t_s: 0.0, r_s_sym: float(r), th_s: th_val, ph_s: 0.0}
    else:
        subs = {coords[0]: 0.0, coords[1]: float(r), coords[2]: th_val, coords[3]: 0.0}
    Gamma = christoffel_symbols(metric, coords)
    return float(Gamma[0][0][1].subs(subs))
    # check: Schwarzschild M=M_sun, r=10 r_s, theta=pi/2 -> Gamma^t_{tr} =
    # GM/(r(r-r_s)c^2) matches the closed form; flat (rs=0) metric -> 0;
    # Gamma^r_{theta theta} (component [1][2][2]) of the same metric = -(r-r_s).


def geodesic_equation_schwarzschild(r, M, t_dot, r_dot, theta=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Geodesics']
    function: "Time component of the geodesic equation d2t/dtau2 = -2*Gamma^t_{tr}*(dt/dtau)*(dr/dtau), where the connection Gamma^t_{tr} is COMPUTED from the Schwarzschild metric via the general Christoffel engine (symbolic differentiation + matrix inverse of g) rather than hard-coded. The metric diag(-(1-r_s/r)c^2, 1/(1-r_s/r), r^2, r^2 sin^2 theta) is built, its full connection assembled, and the contraction returned."
    y_as_x: []
    :param r: "Schwarzschild radial coordinate in metres"
    :param M: "Central mass in kg"
    :param t_dot: "dt/dtau (coordinate time per proper time, dimensionless)"
    :param r_dot: "dr/dtau in m/s"
    :param theta: "Polar angle in radians (default pi/2, equatorial)"
    :return: "Coordinate-time acceleration d2t/dtau2 in 1/s"
    '''
    th_val = (np.pi / 2.0) if theta is None else float(theta)
    t_s, r_s_sym, th_s, ph_s = sp.symbols('t r theta phi', real=True)
    coords = [t_s, r_s_sym, th_s, ph_s]
    rs = 2 * G * M / c ** 2
    f = 1 - rs / r_s_sym
    metric = sp.Matrix([
        [-f * c ** 2, 0, 0, 0],
        [0, 1 / f, 0, 0],
        [0, 0, r_s_sym ** 2, 0],
        [0, 0, 0, r_s_sym ** 2 * sp.sin(th_s) ** 2],
    ])
    Gamma = christoffel_symbols(metric, coords)
    subs = {t_s: 0.0, r_s_sym: float(r), th_s: th_val, ph_s: 0.0}
    Gamma_t_tr = float(Gamma[0][0][1].subs(subs))
    return -2.0 * Gamma_t_tr * t_dot * r_dot
    # check: M=M_sun, r=1e7 m, t_dot=1, r_dot=1e3 -> matches old closed form
    # -2*(GM/(c^2 r^2)/(1-r_s/r))*t_dot*r_dot; flat (r_s=0) -> Gamma^t_tr=0 -> 0;
    # the computed Gamma^t_{tr} equals (GM/(c^2 r^2))/(1-2GM/(c^2 r)).


def riemann_curvature_tensor(K, g_ac=None, g_bd=None, g_ad=None, g_bc=None,
                             metric=None, coords=None, point=None, idx=(0, 1, 0, 1)):
    '''
    domain: ['General Relativity']
    subdomain: ['Curvature', 'Maximally Symmetric Spaces']
    function: "Lower-index Riemann tensor component R_{abcd} computed from a metric via R^rho_{sigma mu nu} = d_mu Gamma^rho_{nu sigma} - d_nu Gamma^rho_{mu sigma} + Gamma^rho_{mu l}Gamma^l_{nu sigma} - Gamma^rho_{nu l}Gamma^l_{mu sigma} (built from Christoffels of g, then index lowered with g). If a metric and coords are supplied the chosen component idx=(a,b,c,d) is returned at the numeric point; otherwise it falls back to the maximally-symmetric closed form R_{abcd}=K*(g_ac*g_bd - g_ad*g_bc) using the supplied metric components."
    y_as_x: []
    :param K: "Sectional (Gaussian) curvature in 1/m^2 (used only in the maximally-symmetric fallback)"
    :param g_ac: "Metric component g_{ac} (fallback closed form only)"
    :param g_bd: "Metric component g_{bd} (fallback closed form only)"
    :param g_ad: "Metric component g_{ad} (fallback closed form only)"
    :param g_bc: "Metric component g_{bc} (fallback closed form only)"
    :param metric: "Optional n x n sympy Matrix g in the symbols coords; triggers the full curvature computation"
    :param coords: "Optional list of sympy coordinate symbols matching metric"
    :param point: "Optional dict {symbol: value} giving the numeric evaluation point"
    :param idx: "Tuple (a,b,c,d) selecting the lower-index component R_{abcd}"
    :return: "Riemann tensor component R_{abcd} in 1/m^2 (float)"
    '''
    if metric is not None and coords is not None:
        a, b, cc, d = idx
        Rup = riemann_tensor(metric, coords)  # R^rho_{sig mu nu}
        n = len(coords)
        # lower first index: R_{a b c d} = sum_e g_{a e} R^e_{b c d}
        Rl = sp.S(0)
        for e in range(n):
            if metric[a, e] != 0:
                Rl += metric[a, e] * Rup[e][b][cc][d]
        Rl = sp.simplify(Rl)
        if point:
            Rl = Rl.subs(point)
        return float(Rl)
    # maximally-symmetric fallback (closed form retained for cross-validation)
    return K * (g_ac * g_bd - g_ad * g_bc)
    # check: 2-sphere radius a metric diag(a^2, a^2 sin^2 th), idx=(0,1,0,1),
    # theta=pi/2 -> R_{theta phi theta phi}=a^2 sin^2 theta (=a^2 here); flat -> 0;
    # closed-form fallback: sphere R_{1212}=K*g11*g22 with K=1/a^2 reproduces a^2.


def einstein_field_equation(G_comp, g_comp=None, Lambda=0.0,
                            metric=None, coords=None, point=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations', 'Stress-Energy']
    function: "Stress-energy tensor from the Einstein field equations: T_{mu nu} = (c^4/(8*pi*G))*(G_{mu nu} + Lambda*g_{mu nu}). When a metric and coords are supplied, the full Einstein tensor G_{mu nu}=R_{mu nu}-(1/2)R g_{mu nu} is COMPUTED from the metric (Christoffels -> Riemann -> Ricci -> scalar) and the complete 4x4 T_{mu nu} is returned. Otherwise it falls back to the single-component algebra using the supplied G_comp and g_comp."
    y_as_x: []
    :param G_comp: "Einstein tensor component G_munu in 1/m^2 (single-component fallback)"
    :param g_comp: "Metric tensor component g_munu (single-component fallback)"
    :param Lambda: "Cosmological constant in 1/m^2 (default 0)"
    :param metric: "Optional 4x4 sympy Matrix g in the symbols coords; triggers full-tensor computation"
    :param coords: "Optional list of sympy coordinate symbols matching metric"
    :param point: "Optional dict {symbol: value} giving the numeric evaluation point"
    :return: "Stress-energy tensor T_munu in SI (J/m^3 = Pa): a 4x4 numpy array when a metric is given, else a float component"
    '''
    pref = c ** 4 / (8.0 * np.pi * G)
    if metric is not None and coords is not None:
        n = len(coords)
        Gt = einstein_tensor_general(metric, coords)  # sympy Matrix G_{mu nu}
        Tt = sp.simplify(Gt + Lambda * metric)
        if point:
            Tt = Tt.subs(point)
        return pref * np.array([[float(Tt[i, j]) for j in range(n)] for i in range(n)])
    # single-component fallback (closed form retained for cross-validation)
    return pref * (G_comp + (Lambda * g_comp if g_comp is not None else 0.0))
    # check: Schwarzschild metric -> G_{mu nu}=0 -> T=0 (vacuum, all 16 components);
    # Lambda-only with flat g=diag(-1,1,1,1) -> T = -(c^4/(8 pi G))*Lambda*g;
    # fallback: vacuum G_comp=0, Lambda=0 -> 0.


def extrinsic_curvature_embedding(n_normal, nabla_metric=None, g_metric=None,
                                  n_lower=None, coords=None, coord_values=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Differential Geometry']
    function: "Extrinsic curvature of a hypersurface, K_ij = -nabla_i n_j = -(d_i n_j - Gamma^k_{ij} n_k), with the Christoffel symbols Gamma COMPUTED from the metric g (symbolic differentiation + inverse) and n_j the covariant unit normal field. When g_metric, n_lower, coords and coord_values are supplied the full spatial 3x3 K_ij is assembled and evaluated numerically; otherwise it falls back to the single-component placeholder -nabla_metric."
    y_as_x: ['hamiltonian_constraint_adm']
    :param n_normal: "Unit normal vector component (single-component fallback context)"
    :param nabla_metric: "Covariant derivative of normal (single-component fallback value)"
    :param g_metric: "Optional 4x4 sympy Matrix metric in the symbols coords; triggers the full computation"
    :param n_lower: "Optional list of 4 sympy expressions: the covariant normal field n_mu(coords)"
    :param coords: "Optional list of 4 sympy coordinate symbols matching g_metric"
    :param coord_values: "Optional dict {symbol: value} for numeric evaluation"
    :return: "Extrinsic curvature: a 3x3 numpy array K_ij when a metric is given, else a float component"
    '''
    if g_metric is not None and n_lower is not None and coords is not None:
        Gamma = christoffel_symbols(g_metric, coords)
        subs = coord_values or {}
        K = np.zeros((3, 3))
        for i in range(1, 4):
            for j in range(1, 4):
                expr = sp.diff(n_lower[j], coords[i])
                for kk in range(4):
                    if Gamma[kk][i][j] != 0 and n_lower[kk] != 0:
                        expr -= Gamma[kk][i][j] * n_lower[kk]
                expr = sp.simplify(-expr)
                K[i - 1][j - 1] = float(expr.subs(subs)) if subs else float(expr)
        return K
    # single-component fallback
    return -nabla_metric
    # check: static constant-t slice of Schwarzschild with n_mu=(-sqrt(1-r_s/r),0,0,0)
    # -> K_ij = 0 (3x3 zero, static slice is non-expanding); fallback -nabla_metric.


def fr_gravity_field_equation(f_R, R_scalar=None, T_trace=0.0,
                              f_callable=None, R_field=None, coords=None,
                              coord_values=None, g_metric=None, kappa=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Alternative Gravity', 'f(R) Gravity']
    function: "Residual of the f(R) trace field equation 3*Box(f_R) + f_R*R - 2*f(R) - kappa*T, INCLUDING the d'Alembertian term Box(f_R) = g^{mu nu}(d_mu d_nu f_R - Gamma^l_{mu nu} d_l f_R) computed from the metric (Christoffels of g) acting on the scalar f_R(x). f_R=df/dR is obtained by symbolic differentiation of f_callable. When f_callable, R_field, coords, coord_values and g_metric are supplied the full fourth-order residual is returned; otherwise it falls back to the algebraic f_R*R - T_trace."
    y_as_x: []
    :param f_R: "df/dR evaluated at given R (single-component fallback)"
    :param R_scalar: "Ricci scalar (single-component fallback)"
    :param T_trace: "Trace of stress-energy tensor"
    :param f_callable: "Optional callable R->f(R) (a sympy expression in a Symbol R, or python function); differentiated to f_R"
    :param R_field: "Optional sympy expression R(coords) giving the Ricci scalar as a field over coordinates"
    :param coords: "Optional list of sympy coordinate symbols"
    :param coord_values: "Optional dict {symbol: value} for numeric evaluation"
    :param g_metric: "Optional n x n sympy Matrix metric in coords (for Box)"
    :param kappa: "Optional coupling 8 pi G / c^4 multiplying T_trace (defaults to 8 pi G/c^4)"
    :return: "Residual of the trace equation (float)"
    '''
    if (f_callable is not None and R_field is not None and coords is not None
            and g_metric is not None):
        kap = (8.0 * np.pi * G / c ** 4) if kappa is None else kappa
        Rsym = sp.Symbol('R', real=True)
        # build symbolic f(R) and f_R = df/dR, then substitute the field R(x)
        if isinstance(f_callable, sp.Basic):
            f_expr = f_callable
        else:
            f_expr = sp.sympify(f_callable(Rsym))
        fR_of_R = sp.diff(f_expr, Rsym)
        fR_field = fR_of_R.subs(Rsym, R_field)        # f_R as a function of coords
        f_field = f_expr.subs(Rsym, R_field)
        Gamma = christoffel_symbols(g_metric, coords)
        ginv = g_metric.inv()
        n = len(coords)
        box = sp.S(0)
        for mu in range(n):
            for nu in range(n):
                if ginv[mu, nu] == 0:
                    continue
                term = sp.diff(fR_field, coords[mu], coords[nu])
                for lam in range(n):
                    if Gamma[lam][mu][nu] != 0:
                        term -= Gamma[lam][mu][nu] * sp.diff(fR_field, coords[lam])
                box += ginv[mu, nu] * term
        box = sp.simplify(box)
        R_at = R_field
        residual = 3 * box + fR_field * R_at - 2 * f_field - kap * T_trace
        residual = sp.simplify(residual)
        subs = coord_values or {}
        return float(residual.subs(subs)) if subs else float(residual)
    # algebraic fallback (drops Box; closed form retained for cross-validation)
    return f_R * R_scalar - T_trace
    # check: f(R)=R (GR limit), constant R field -> f_R=1, Box f_R=0 ->
    # residual = R - 2R - kappa T = -(R + kappa T); with R chosen = -kappa T (trace of
    # Einstein eq) residual = 0. Non-trivial: f_R=exp(x) field on Minkowski has Box=exp(x).


def gauss_bonnet_topology(R_scalar, R_munu_sq=None, R_munuab_sq=None,
                          metric=None, coords=None, coord_values=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Differential Geometry']
    function: "Gauss-Bonnet scalar G_GB = R^2 - 4*R_{mu nu}R^{mu nu} + R_{mu nu ab}R^{mu nu ab}. When a metric and coords are supplied, R (Ricci scalar), R_{mu nu}R^{mu nu} and the Kretschmann invariant R_{mu nu ab}R^{mu nu ab} are all COMPUTED from the metric (Christoffels -> Riemann -> Ricci -> contractions) and combined; otherwise it falls back to summing the three supplied invariants."
    y_as_x: []
    :param R_scalar: "Ricci scalar (single-value fallback)"
    :param R_munu_sq: "R_munu R^munu contraction (single-value fallback)"
    :param R_munuab_sq: "Riemann squared = Kretschmann (single-value fallback)"
    :param metric: "Optional n x n sympy Matrix metric in the symbols coords; triggers full computation"
    :param coords: "Optional list of sympy coordinate symbols matching metric"
    :param coord_values: "Optional dict {symbol: value} for numeric evaluation"
    :return: "Gauss-Bonnet scalar (float)"
    '''
    if metric is not None and coords is not None:
        n = len(coords)
        ginv = metric.inv()
        Ric = ricci_tensor_general(metric, coords)        # R_{mu nu}
        Rsc = ricci_scalar_general(metric, coords)        # R
        Kret = kretschmann_scalar_general(metric, coords)  # R_{abcd}R^{abcd}
        # Ricci-squared R_{mu nu} R^{mu nu} = sum g^{ma} g^{nb} R_{mn} R_{ab}
        Ric_up = ginv * Ric * ginv                        # R^{mu nu}
        ric_sq = sp.S(0)
        for i in range(n):
            for j in range(n):
                if Ric[i, j] != 0 and Ric_up[i, j] != 0:
                    ric_sq += Ric[i, j] * Ric_up[i, j]
        gb = sp.simplify(Rsc ** 2 - 4 * ric_sq + Kret)
        subs = coord_values or {}
        return float(gb.subs(subs)) if subs else float(gb)
    # single-value fallback (closed form retained for cross-validation)
    return R_scalar ** 2 - 4 * R_munu_sq + R_munuab_sq
    # check: Schwarzschild metric -> R=0, R_munu R^munu=0, so G_GB = Kretschmann =
    # 48 G^2 M^2/(c^4 r^6); evaluate at r=10 r_s and compare; flat -> 0.


def gr_geodesic_deviation(R_abcd, xi_separation=None, u_velocity=None,
                          g_metric=None, coords=None, point=None, u=None, xi=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Differential Geometry', 'Geodesics']
    function: "Geodesic-deviation (tidal) acceleration D^2 xi^a/dtau^2 = -R^a_{bcd} u^b xi^c u^d, with the full Riemann tensor R^a_{bcd} COMPUTED from a metric (Christoffels -> Riemann) and the index contraction performed via numpy.einsum over the numeric 4-velocity u and separation xi. When g_metric, coords, point, u and xi are supplied the 4-vector relative acceleration is returned; otherwise it falls back to the single-component scalar R_abcd*xi*u^2."
    y_as_x: ['gravitational_wave_strain_inspiral']
    :param R_abcd: "Riemann tensor component (single-component fallback)"
    :param xi_separation: "Separation vector component (single-component fallback)"
    :param u_velocity: "4-velocity component (single-component fallback)"
    :param g_metric: "Optional 4x4 sympy Matrix metric in the symbols coords; triggers full computation"
    :param coords: "Optional list of 4 sympy coordinate symbols matching g_metric"
    :param point: "Optional dict {symbol: value} giving the numeric evaluation event"
    :param u: "Optional length-4 numeric 4-velocity u^a = dx^a/dtau"
    :param xi: "Optional length-4 numeric separation vector xi^a"
    :return: "Relative acceleration: a length-4 numpy array when a metric is given, else a float"
    '''
    if g_metric is not None and coords is not None and u is not None and xi is not None:
        n = len(coords)
        Rup = riemann_tensor(g_metric, coords)  # R^rho_{sig mu nu}
        subs = point or {}
        Rn = np.zeros((n, n, n, n))
        for A in range(n):
            for B in range(n):
                for Cc in range(n):
                    for D in range(n):
                        e = Rup[A][B][Cc][D]
                        if e != 0:
                            Rn[A][B][Cc][D] = float(e.subs(subs)) if subs else float(e)
        u_arr = np.asarray(u, dtype=float)
        xi_arr = np.asarray(xi, dtype=float)
        # D^2 xi^a/dtau^2 = -R^a_{bcd} u^b xi^c u^d
        return -np.einsum('abcd,b,c,d->a', Rn, u_arr, xi_arr, u_arr)
    # single-component fallback (closed form retained for cross-validation)
    return R_abcd * xi_separation * u_velocity ** 2
    # check: Schwarzschild (G=c=1), M=1, r=10M, static observer u=(1/sqrt(1-2M/r),0,0,0):
    # radial xi=(0,1,0,0) -> a^r = -R^r_{trt}(u^t)^2 = +2M/r^3 = +2e-3 (stretching; the f in
    # R^r_{trt}=-2M f/r^3 cancels (u^t)^2=1/f); transverse xi=(0,0,1,0) -> a^theta = -M/r^3 =
    # -1e-3 (compression); radial stretch = -2x transverse; flat metric -> 0 vector.
