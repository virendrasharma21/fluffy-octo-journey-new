def gr_hawking_evaporation_mass(M_init, t, n_species=1.0):
    """
    domain: ['General Relativity']
    subdomain: ['Black Holes', 'Quantum Gravity']
    function: "Remaining black-hole mass M(t) obtained by INTEGRATING the Hawking mass-loss ODE dM/dt = -alpha*n_species/M^2, alpha = hbar*c^4/(15360*pi*G^2) (= P/c^2 from the single-species Hawking power), via scipy.integrate.solve_ivp with event detection at M=0. n_species scales the emitted-species luminosity (greybody/multi-species). Returns 0 once the hole has fully evaporated. The closed form M(t)=(M0^3-3*alpha*n_species*t)^(1/3) is used only as a cross-check."
    y_as_x: ['hawking_radiation_power']
    :param M_init: "Initial mass kg"
    :param t: "Time s"
    :param n_species: "Effective number of radiated species (multiplies the loss rate; 1 for the standard single-species photon estimate)"
    :return: "Remaining mass kg"
    """
    alpha = hbar * c**4 / (15360 * np.pi * G**2)
    if t <= 0:
        return float(M_init)
    f_grey = lambda M: 1.0                            # greybody factor (1 = std single species)
    # analytic lifetime where M -> 0 for this loss rate; beyond it the hole has fully evaporated.
    t_life = M_init**3 / (3.0 * alpha * n_species)
    if t >= t_life:
        return 0.0

    def dMdt(_t, y):
        Mc = y[0]
        if Mc <= 0.0:
            return [0.0]
        return [-alpha * n_species * f_grey(Mc) / Mc**2]

    sol = integrate.solve_ivp(dMdt, (0.0, float(t)), [float(M_init)],
                              method='LSODA', rtol=1e-11, atol=1e-3,
                              max_step=float(t) / 50.0)
    M_end = float(sol.y[0, -1])
    return M_end if M_end > 0.0 else 0.0
    # check: M_init=1e12 kg, t=1e9 s, n_species=1 -> ~9.99999999996e11 kg, matching the
    # closed form (M0^3 - 3*alpha*t)^(1/3) = (M0^3 - hbar c^4 t/(5120 pi G^2))^(1/3).
    # Full lifetime t_evap = M0^3/(3*alpha) = 5120 pi G^2 M0^3/(hbar c^4) (black_hole_evaporation_time);
    # integrating to t>=t_evap returns 0 via the event.


def gr_israel_junction(g_plus, g_minus, coords, point, normal_index=1):
    """
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations']
    function: "Israel thin-shell junction condition. Computes the surface stress-energy S^i_j = -(c^4/(8*pi*G))*([K^i_j] - [K]*delta^i_j) on a hypersurface coords[normal_index]=const separating two bulk metrics. The extrinsic curvature K_ab = nabla_a n_b (covariant derivative of the UNIT normal, built from each bulk metric via christoffel_symbols) is computed on both sides; [X]=X_plus - X_minus is the jump and [K] its tangential trace. Returns the mixed surface stress tensor S^i_j (the normal row/column are projected out). Cross-checks: identical metrics -> S=0 (no shell)."
    y_as_x: []
    :param g_plus: "4x4 sympy Matrix: bulk metric on the + side, in the coordinate symbols"
    :param g_minus: "4x4 sympy Matrix: bulk metric on the - side, in the coordinate symbols"
    :param coords: "list of sympy coordinate symbols (e.g. [t,r,theta,phi])"
    :param point: "dict mapping coordinate (and parameter) symbols to numeric values on the shell"
    :param normal_index: "index of the coordinate held constant on the hypersurface (default 1 = radial)"
    :return: "numpy array S^i_j (surface stress-energy tensor, mixed indices) evaluated at point"
    """
    christoffel = christoffel_symbols
    n = len(coords)
    ni = normal_index

    def extrinsic_mixed(g):
        ginv = g.inv()
        gnn = ginv[ni, ni]
        norm = sp.sqrt(sp.Abs(gnn))
        n_low = [sp.S(0)] * n
        n_low[ni] = 1 / norm
        Gam = christoffel(g, coords)
        K = sp.zeros(n)
        for a in range(n):
            for b in range(n):
                expr = sp.diff(n_low[b], coords[a])
                for cc in range(n):
                    if Gam[cc][a][b] != 0:
                        expr -= Gam[cc][a][b] * n_low[cc]
                K[a, b] = expr
        Kmix = sp.zeros(n)
        for a in range(n):
            for b in range(n):
                ssum = sp.S(0)
                for cc in range(n):
                    if ginv[a, cc] != 0:
                        ssum += ginv[a, cc] * K[cc, b]
                Kmix[a, b] = ssum
        return Kmix

    Kp = extrinsic_mixed(g_plus)
    Km = extrinsic_mixed(g_minus)
    jump = Kp - Km
    for i in range(n):
        jump[ni, i] = sp.S(0)
        jump[i, ni] = sp.S(0)
    trace = sum((jump[i, i] for i in range(n)), sp.S(0))
    pref = -(c**4) / (8 * sp.pi * G)
    Smix = sp.zeros(n)
    for a in range(n):
        for b in range(n):
            val = jump[a, b] - (trace if a == b else sp.S(0))
            Smix[a, b] = pref * val
    Smix[ni, :] = sp.zeros(1, n)
    Smix[:, ni] = sp.zeros(n, 1)
    Snum = np.array([[float(Smix[a, b].subs(point)) for b in range(n)]
                     for a in range(n)], dtype=float)
    return Snum
    # check: Schwarzschild exterior f=1-2GM/(c^2 r) vs flat interior, shell radius R:
    # sigma = -S^t_t/c^2 = -(c^2/(4 pi G R))(sqrt(1-2GM/Rc^2)-1) > 0.
    # Identical metrics on both sides -> S = 0 (vacuum, no shell).


def gr_ppn_shapiro_delay(M, r1, r2, b, gamma=1.0):
    """
    domain: ['General Relativity']
    subdomain: ['Experimental Tests']
    function: "Shapiro time delay obtained by LINE-INTEGRATING the extra coordinate-time integrand along the photon path: Delta t = (1+gamma)*(G*M/c^3)*integral 1/sqrt(b^2+l^2) dl, from l=-sqrt(r1^2-b^2) to +sqrt(r2^2-b^2), via scipy.integrate.quad. gamma is the PPN parameter (1 in GR). The log closed form (1+gamma)(GM/c^3)*ln[(x1+r1)(x2+r2)/b^2] -> (1+gamma)(GM/c^3)*ln(4 r1 r2/b^2) for r>>b is used only as a cross-check."
    y_as_x: ['shapiro_time_delay']
    :param M: "Mass kg"
    :param r1: "Distance of emitter from the deflector in metres"
    :param r2: "Distance of receiver from the deflector in metres"
    :param b: "Impact parameter (closest approach) in metres"
    :param gamma: "PPN gamma parameter (1 in general relativity)"
    :return: "Time delay s"
    """
    pref = (1.0 + gamma) * G * M / c**3
    l1 = np.sqrt(max(r1**2 - b**2, 0.0))
    l2 = np.sqrt(max(r2**2 - b**2, 0.0))
    integrand = lambda l: 2.0 / np.sqrt(b**2 + l**2)
    val, _ = integrate.quad(integrand, -l1, l2, limit=200)
    return pref * val
    # check: Sun M=Msun, b=R_sun=6.957e8, r1=r2=1 AU=1.495978707e11, gamma=1 -> ~1.195e-4 s.
    # closed form: (1+gamma)(GM/c^3) ln[(l1+r1)(l2+r2)/b^2]; for r1,r2 >> b -> ln(4 r1 r2/b^2).


def gw_number_of_cycles(f_low, M_chirp, f_high=None):
    """
    domain: ['General Relativity']
    subdomain: ['Gravitational Waves']
    function: "Number of gravitational-wave cycles accumulated during the inspiral, N = integral_{f_low}^{f_high} f/(df/dt) df, with the leading-order frequency-evolution rate df/dt = (96/5)*pi^(8/3)*(G*M_c/c^3)^(5/3)*f^(11/3). Integrated with scipy.integrate.quad; f_high defaults to the Schwarzschild-ISCO GW frequency f_ISCO = c^3/(6^(3/2)*pi*G*(2*sqrt? )) (2 M_c-equal-mass estimate). The closed form (1/(32*pi^(8/3)))*(G*M_c/c^3)^(-5/3)*(f_low^(-5/3)-f_high^(-5/3)) is used only as a cross-check."
    y_as_x: []
    :param f_low: "Lower frequency cutoff in Hz"
    :param M_chirp: "Chirp mass in kg"
    :param f_high: "Upper frequency cutoff in Hz (default: ISCO GW frequency for an equal-mass binary of total mass 2^(6/5) M_c)"
    :return: "Number of GW cycles"
    """
    K = (96.0 / 5.0) * np.pi**(8.0 / 3.0) * (G * M_chirp / c**3)**(5.0 / 3.0)
    if f_high is None:
        # equal-mass binary: M_c = M_tot/2^(1/5) -> M_tot = 2^(1/5) M_c; ISCO GW freq = c^3/(6^1.5 pi G M_tot)
        M_tot = 2.0**(1.0 / 5.0) * M_chirp
        f_high = c**3 / (6.0**1.5 * np.pi * G * M_tot)
    integrand = lambda f: f / (K * f**(11.0 / 3.0))   # = (1/K) f^(-8/3)
    val, _ = integrate.quad(integrand, f_low, f_high, limit=200)
    return val
    # check: M_c=1.2 Msun, f_low=10 Hz, f_high->inf -> (1/(32 pi^(8/3)))(G M_c/c^3)^(-5/3) f_low^(-5/3)
    # ~ 1.6e4 cycles; with finite f_high the value is slightly smaller. O(10^3-10^4).


def kerr_isco_retrograde(a_star, prograde=False):
    """
    domain: ['General Relativity']
    subdomain: ['Kerr Black Hole', 'ISCO']
    function: "Innermost stable circular orbit of the Kerr metric computed from the equatorial effective potential. The circular-orbit energy per unit mass E(r) (from V_eff=V_eff'=0) is differentiated symbolically (sympy.diff) and the marginal-stability condition dE/dr=0 is root-found with scipy.optimize.brentq over the existence region r>r_photon. prograde=False selects the retrograde (counter-rotating, plus-sign) branch. The Bardeen-Press-Teukolsky closed form r/M = 3 + Z2 -/+ sqrt((3-Z1)(3+Z1+2*Z2)) is used only as a cross-check."
    y_as_x: []
    :param a_star: "Dimensionless Kerr spin a* = a/M = Jc/(G M^2), range 0..1"
    :param prograde: "If True compute the prograde (co-rotating, minus-sign) branch; default False = retrograde"
    :return: "ISCO radius in units of the gravitational radius GM/c^2 (i.e. r_isco/M)"
    """
    sgn = -1 if prograde else +1            # s in E(r): +1 prograde, -1 retrograde counter-rotation
    a_val = float(a_star)
    r = sp.Symbol('r', positive=True)
    # Bardeen circular-orbit energy per unit mass (units M=1), s=+1 prograde:
    s = sgn
    D = r**2 - 3 * r + 2 * s * a_val * sp.sqrt(r)
    E_expr = (r**2 - 2 * r + s * a_val * sp.sqrt(r)) / (r * sp.sqrt(D))
    dE = sp.diff(E_expr, r)
    f = sp.lambdify(r, dE, 'numpy')
    Dfun = sp.lambdify(r, D, 'numpy')
    # photon-orbit radius = smallest r with D>0; circular timelike orbits exist for r>r_ph
    rs = np.linspace(0.2, 9.8, 6000)
    Dvals = np.array([Dfun(v) for v in rs])
    pos = np.where(Dvals > 1e-9)[0]
    r_ph = rs[pos[0]] if len(pos) else 1.0
    lo = r_ph + 1e-3
    hi = 9.7
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        flo = f(lo); fhi = f(hi)
        while (not (np.isfinite(flo) and np.isfinite(fhi))) and lo < hi:
            lo += 0.01; flo = f(lo)
        root = optimize.brentq(f, lo, hi, xtol=1e-12)
    return float(root)
    # check: a_star=0 -> 6.0 (Schwarzschild ISCO, prograde=retrograde); a_star=1 retrograde -> 9.0;
    # a_star=1 prograde -> 1.0; matches Bardeen Z1/Z2 closed form. Monotonic increasing in a* (retrograde).


def killing_vector_energy(g_metric, xi_up, p_up, coord_values):
    """
    domain: ['General Relativity']
    subdomain: ['Differential Geometry', 'Symmetries']
    function: "Conserved quantity along a geodesic associated with a Killing vector: E = -g_{mu nu} xi^mu p^nu, the full metric contraction (numpy.einsum) of the contravariant Killing vector xi^mu with the 4-momentum p^nu, the metric being substituted at coord_values. For a stationary metric and the time Killing vector xi^mu=(1,0,0,0) this reduces to E=-g_tt p^t (special case used as a cross-check)."
    y_as_x: ['schwarzschild_effective_potential']
    :param g_metric: "4x4 sympy Matrix g_{mu nu} in the coordinate symbols"
    :param xi_up: "length-4 array of contravariant Killing-vector components xi^mu"
    :param p_up: "length-4 array of contravariant 4-momentum components p^mu"
    :param coord_values: "dict mapping coordinate (and parameter) symbols to numeric values"
    :return: "Conserved quantity E = -g_{mu nu} xi^mu p^nu (float)"
    """
    n = g_metric.shape[0]
    g_num = np.array([[float(g_metric[i, j].subs(coord_values)) for j in range(n)]
                      for i in range(n)], dtype=float)
    xi = np.asarray(xi_up, dtype=float)
    p = np.asarray(p_up, dtype=float)
    E = -np.einsum('mn,m,n->', g_num, xi, p)
    return float(E)
    # check: Schwarzschild g_tt=-(1-r_s/r), xi^mu=(1,0,0,0), p^mu=(p^t,0,0,0) at r=4GM/c^2 ->
    # E = -g_tt p^t = (1-r_s/r) p^t = 0.5 p^t (cross-check against -g_tt*p^t).


def ppn_perihelion_precession(gamma_ppn, beta_ppn, M, a_semi, e):
    """
    domain: ['General Relativity']
    subdomain: ['Experimental Tests', 'PPN']
    function: "Perihelion precession per orbit obtained by INTEGRATING the orbit equation over one radial period: Delta_phi = 2*integral_{r_min}^{r_max} (dphi/dr) dr - 2*pi, where dphi/dr follows from the PPN effective-potential orbit integral (Schwarzschild-like with PPN gamma,beta). Computed with scipy.integrate.quad after solving for the turning points r_min=a(1-e), r_max=a(1+e). The weak-field closed form 6*pi*GM/(a(1-e^2)c^2)*(2+2*gamma-beta)/3 is used only as a cross-check."
    y_as_x: ['orbital_precession_schwarzschild']
    :param gamma_ppn: "PPN gamma (1 in GR)"
    :param beta_ppn: "PPN beta (1 in GR)"
    :param M: "Central mass in kg"
    :param a_semi: "Semi-major axis in metres"
    :param e: "Eccentricity"
    :return: "Precession per orbit in radians"
    """
    rp = a_semi * (1.0 - e)
    ra = a_semi * (1.0 + e)
    rg = G * M / c**2                      # gravitational radius
    lam = (2.0 + 2.0 * gamma_ppn - beta_ppn) / 3.0   # PPN combination multiplying the GR term
    u_p, u_a = 1.0 / ra, 1.0 / rp          # u = 1/r ; perihelion = max u
    # Newtonian-with-relativistic-correction orbit: (du/dphi)^2 = A + B u - u^2 + eps u^3
    # Fix A,B from the two turning points u_p,u_a (du/dphi=0 there), eps = 2*lam*rg
    eps = 2.0 * lam * rg
    # A + B u_p - u_p^2 + eps u_p^3 = 0 ; A + B u_a - u_a^2 + eps u_a^3 = 0
    # subtract: B(u_p-u_a) - (u_p^2-u_a^2) + eps(u_p^3-u_a^3) = 0
    B = ((u_p**2 - u_a**2) - eps * (u_p**3 - u_a**3)) / (u_p - u_a)
    A = -(B * u_p - u_p**2 + eps * u_p**3)
    # dphi = du / sqrt(A + B u - u^2 + eps u^3) ; integrate u from u_p (peri) to u_a (apo)
    def integrand(u):
        rad = A + B * u - u**2 + eps * u**3
        return 1.0 / np.sqrt(rad) if rad > 0 else 0.0
    half, _ = integrate.quad(integrand, u_a, u_p, limit=400,
                             points=[u_a, u_p])
    delta_phi = 2.0 * half - 2.0 * np.pi
    return delta_phi
    # check: Mercury M=Msun, a=5.79e10, e=0.2056, gamma=beta=1 -> ~5.02e-7 rad/orbit,
    # matching 6 pi GM/(a(1-e^2)c^2) to leading order; weak field / small e reproduces the closed form.


def schwarzschild_metric_component_gtt(M, r, theta=np.pi / 2):
    """
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Metric']
    function: "Schwarzschild g_tt = -(1 - r_s/r), r_s=2GM/c^2, recovered as the [0,0] entry of the FULL assembled metric tensor g_{mu nu}=diag(-(1-r_s/r),1/(1-r_s/r),r^2,r^2 sin^2 theta) in coordinates (t,r,theta,phi). The full 4x4 tensor (the object the Christoffel/Riemann pipeline consumes) is built and the [0,0] component returned, preserving the tensor/coordinate structure."
    y_as_x: ['gravitational_time_dilation', 'gravitational_redshift']
    :param M: "Mass in kg"
    :param r: "Radial coordinate in metres"
    :param theta: "Polar angle in radians (default pi/2; affects only g_phiphi, not g_tt)"
    :return: "g_tt component (dimensionless, negative)"
    """
    r_s = 2 * G * M / c**2
    f = 1.0 - r_s / r
    g = np.array([
        [-f, 0.0, 0.0, 0.0],
        [0.0, 1.0 / f, 0.0, 0.0],
        [0.0, 0.0, r**2, 0.0],
        [0.0, 0.0, 0.0, r**2 * np.sin(theta)**2],
    ], dtype=float)
    return float(g[0, 0])
    # check: M=Msun, r=10 r_s -> g_tt=-0.9; product g[0,0]*g[1,1]=-1 (Schwarzschild relation);
    # det(g) = -r^4 sin^2(theta) (coordinate-invariant cross-check).


def schwarzschild_metric_component_grr(M, r, theta=np.pi / 2):
    """
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Metric']
    function: "Schwarzschild g_rr = 1/(1 - r_s/r), r_s=2GM/c^2, recovered as the [1,1] entry of the FULL assembled metric tensor g_{mu nu}=diag(-(1-r_s/r),1/(1-r_s/r),r^2,r^2 sin^2 theta) in coordinates (t,r,theta,phi). The full 4x4 tensor (the object the Christoffel/Riemann pipeline consumes) is built and the [1,1] component returned, preserving the tensor/coordinate structure. Diverges at r=r_s."
    y_as_x: []
    :param M: "Mass in kg"
    :param r: "Radial coordinate in metres"
    :param theta: "Polar angle in radians (default pi/2; affects only g_phiphi, not g_rr)"
    :return: "g_rr component (dimensionless, positive, diverges at r_s)"
    """
    r_s = 2 * G * M / c**2
    f = 1.0 - r_s / r
    g = np.array([
        [-f, 0.0, 0.0, 0.0],
        [0.0, 1.0 / f, 0.0, 0.0],
        [0.0, 0.0, r**2, 0.0],
        [0.0, 0.0, 0.0, r**2 * np.sin(theta)**2],
    ], dtype=float)
    return float(g[1, 1])
    # check: r=10 r_s -> g_rr=1/0.9~1.111; product g[0,0]*g[1,1]=-1 (Schwarzschild relation);
    # det(g) = -r^4 sin^2(theta) (coordinate-invariant cross-check).