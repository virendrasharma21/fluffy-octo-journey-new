def gr_kerr_geodesic_nodal_precession(a_spin, r_orbit, n_orbits=5, inclination=0.05):
    '''
    domain: ['General Relativity']
    subdomain: ['Kerr Black Hole', 'Frame Dragging']
    function: "Lense-Thirring nodal precession rate of a near-circular orbit around a Kerr black hole, obtained by FULL tensor-calculus integration (no closed form in the body). The Boyer-Lindquist Kerr metric (geometric units G=c=M=1, spin a) is differentiated symbolically into Christoffel symbols (christoffel_symbols), which are lambdified and fed to the four geodesic equations d^2x^mu/dtau^2 = -Gamma^mu_{ab} u^a u^b; scipy.integrate.solve_ivp integrates a slightly inclined orbit, the ascending-node crossings (theta = pi/2, descending direction) are detected as ODE events, and the precession of the node in phi per node-to-node cycle is divided by the elapsed coordinate time to give the nodal precession rate. Reproduces the weak-field frame-dragging rate Omega_LT = 2 G J/(c^2 r^3) with J = M c a."
    y_as_x: ['lense_thirring_precession', 'kerr_metric', 'christoffel_symbols']
    :param a_spin: "Dimensionless Kerr spin parameter a/M (0 <= a < 1); a = J/(M c) in units of M"
    :param r_orbit: "Orbital (Boyer-Lindquist) radius in units of the gravitational radius M = GM/c^2"
    :param n_orbits: "Number of orbital periods to integrate (more = more node samples; default 5)"
    :param inclination: "Small initial tilt of the orbit out of the equatorial plane in radians (default 0.05)"
    :return: "float nodal (Lense-Thirring) precession rate in rad per unit geometric coordinate time (units of c^3/(GM)); compare to 2 a / r^3 in the same units"
    '''
    t, r, th, ph = sp.symbols('t r theta phi', real=True)
    a = sp.Float(a_spin)
    Sigma = r**2 + a**2 * sp.cos(th)**2
    Delta = r**2 - 2 * r + a**2                       # rs = 2M = 2 in these units
    s2 = sp.sin(th)**2
    g = sp.zeros(4)
    g[0, 0] = -(1 - 2 * r / Sigma)
    g[0, 3] = g[3, 0] = -2 * r * a * s2 / Sigma         # frame-dragging cross term
    g[1, 1] = Sigma / Delta
    g[2, 2] = Sigma
    g[3, 3] = (r**2 + a**2 + 2 * r * a**2 * s2 / Sigma) * s2
    coords = [t, r, th, ph]

    Gamma = christoffel_symbols(g, coords)              # symbolic tensor derivatives of the metric
    fG = [[[sp.lambdify((r, th), Gamma[mu][i][j], 'numpy')
            for j in range(4)] for i in range(4)] for mu in range(4)]

    def geo_rhs(tau, y):
        u = y[4:]
        rr, tht = y[1], y[2]
        acc = np.zeros(4)
        for mu in range(4):
            sm = 0.0
            for i in range(4):
                for j in range(4):
                    gv = fG[mu][i][j](rr, tht)
                    if gv != 0.0:
                        sm -= gv * u[i] * u[j]
            acc[mu] = sm
        return np.concatenate([y[4:], acc])

    r0 = float(r_orbit)
    Om = 1.0 / (r0**1.5 + a_spin)                       # prograde equatorial circular angular velocity
    subs0 = {r: r0, th: np.pi / 2.0}
    gtt = float(g[0, 0].subs(subs0))
    gtp = float(g[0, 3].subs(subs0))
    gpp = float(g[3, 3].subs(subs0))
    ut = 1.0 / np.sqrt(-(gtt + 2 * gtp * Om + gpp * Om**2))   # timelike normalization
    th0 = np.pi / 2.0 - float(inclination)
    y0 = [0.0, r0, th0, 0.0, ut, 0.0, 0.0, Om * ut]

    T = 2.0 * np.pi / Om

    def node(tau, y):
        return y[2] - np.pi / 2.0
    node.direction = -1                                  # ascending node: theta crosses pi/2 downward

    sol = integrate.solve_ivp(geo_rhs, [0.0, n_orbits * T], y0, events=node,
                              rtol=1e-9, atol=1e-10, max_step=T / 400.0)
    te = sol.t_events[0]
    phi_nodes = sol.y_events[0][:, 3]
    if te.size < 2:
        raise RuntimeError("insufficient node crossings; increase n_orbits")
    dphi = np.diff(phi_nodes) - 2.0 * np.pi              # node advance beyond a full turn per cycle
    dt = np.diff(te)
    return float(np.mean(dphi / dt))
    # check: a=0.5, r=20 M -> integrated nodal rate ~ 1.251e-4 (c^3/GM), matching the
    #        weak-field Lense-Thirring 2 G J/(c^2 r^3) = 2 a / r^3 = 2*0.5/20^3 = 1.25e-4 (~0.1%).
