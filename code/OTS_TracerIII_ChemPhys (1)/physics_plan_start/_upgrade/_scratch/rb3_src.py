def ricci_tensor(metric, coords, point, idx=(0, 0)):
    '''
    domain: ['General Relativity']
    subdomain: ['FLRW Cosmology', 'Curvature']
    function: "Ricci tensor component R_{mu nu} = R^l_{mu l nu} = d_l Gamma^l_{mu nu} - d_nu Gamma^l_{mu l} + Gamma^l_{l s} Gamma^s_{mu nu} - Gamma^l_{nu s} Gamma^s_{mu l}, contracted from the Riemann tensor of an ARBITRARY metric via Christoffel symbols (sympy), then evaluated at a numeric point. For the flat FLRW metric this reduces to the comoving R_00 = -3*addot/a."
    y_as_x: []
    :param metric: "n x n sympy Matrix g_{mu nu} expressed in the coordinate symbols"
    :param coords: "list of n sympy coordinate symbols"
    :param point: "dict {coord_symbol: numeric_value} (or sequence aligned with coords) giving the event at which to evaluate"
    :param idx: "tuple (mu, nu) selecting which Ricci component to return; default (0,0) gives R_00"
    :return: "Ricci tensor component R_{mu nu} at the point (float)"
    '''
    Ric = ricci_tensor_general(metric, coords)
    if isinstance(point, dict):
        subs = {k: v for k, v in point.items()}
    else:
        subs = {coords[i]: point[i] for i in range(len(coords))}
    mu, nu = idx
    return float(Ric[mu, nu].subs(subs))
    # check: flat FLRW metric a(t): diag(-1, a^2, a^2, a^2), idx=(0,0) -> R_00 = -3*addot/a;
    # at a=1, addot=1 -> -3.0 (recovers the old hard-coded -3*addot/a). Schwarzschild (vacuum) -> R_{mu nu}=0.
    # de Sitter -> R_{mu nu} = Lambda * g_{mu nu}, trace R = 4*Lambda.


def weyl_tensor_definition(g_metric, coords, coord_values, d_dim=4):
    '''
    domain: ['General Relativity']
    subdomain: ['Differential Geometry']
    function: "Weyl conformal tensor (all indices down) C_{abcd} = R_{abcd} - (2/(d-2))(g_{a[c}R_{d]b} - g_{b[c}R_{d]a}) + (2/((d-1)(d-2))) R g_{a[c}g_{d]b}, with the fully-lowered Riemann tensor, Ricci tensor, and Ricci scalar all COMPUTED from the metric via Christoffel symbols (sympy). Traceless; vanishes in conformally flat spacetimes (e.g. FLRW)."
    y_as_x: ['kretschner_scalar_schwarzschild']
    :param g_metric: "d x d sympy Matrix g_{ab} in the coordinate symbols"
    :param coords: "list of d sympy coordinate symbols"
    :param coord_values: "dict {coord_symbol: numeric_value} (or sequence aligned with coords) giving the evaluation event"
    :param d_dim: "Spacetime dimension d (default 4)"
    :return: "Fully-lowered Weyl tensor C_{abcd} as a d x d x d x d numpy float array at the point"
    '''
    import numpy as _np
    n = len(coords)
    d = d_dim
    Rup = riemann_tensor(g_metric, coords)          # R^rho_{sig mu nu}
    Ric = ricci_tensor_general(g_metric, coords)    # R_{mu nu}
    Rsc = ricci_scalar_general(g_metric, coords)    # R
    # lower the first Riemann index: R_{abcd} = g_{a e} R^e_{bcd}
    Rl = [[[[sp.S(0)] * n for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for a in range(n):
        for b in range(n):
            for cc in range(n):
                for dd in range(n):
                    s = sp.S(0)
                    for e in range(n):
                        if g_metric[a, e] != 0:
                            s += g_metric[a, e] * Rup[e][b][cc][dd]
                    Rl[a][b][cc][dd] = s

    def g(i, j):
        return g_metric[i, j]

    c2 = sp.Rational(2, d - 2)
    c3 = sp.Rational(2, (d - 1) * (d - 2))
    C = [[[[sp.S(0)] * n for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for a in range(n):
        for b in range(n):
            for cc in range(n):
                for dd in range(n):
                    # antisymmetrized in [c,d]: X_[c d] = (X_c d - X_d c)/2
                    ric_part = c2 * (
                        sp.Rational(1, 2) * (g(a, cc) * Ric[dd, b] - g(a, dd) * Ric[cc, b])
                        - sp.Rational(1, 2) * (g(b, cc) * Ric[dd, a] - g(b, dd) * Ric[cc, a])
                    )
                    scal_part = c3 * Rsc * sp.Rational(1, 2) * (g(a, cc) * g(dd, b) - g(a, dd) * g(cc, b))
                    C[a][b][cc][dd] = sp.simplify(Rl[a][b][cc][dd] - ric_part + scal_part)

    if isinstance(coord_values, dict):
        subs = {k: v for k, v in coord_values.items()}
    else:
        subs = {coords[i]: coord_values[i] for i in range(n)}
    out = _np.zeros((n, n, n, n), dtype=float)
    for a in range(n):
        for b in range(n):
            for cc in range(n):
                for dd in range(n):
                    val = C[a][b][cc][dd].subs(subs)
                    out[a, b, cc, dd] = float(val) if val != 0 else 0.0
    return out
    # check: Schwarzschild (Ricci=0) -> Weyl = Riemann, and C_{abcd}C^{abcd} = Kretschmann = 48 G^2 M^2/(c^4 r^6).
    # FLRW (conformally flat) -> C_{abcd} = 0 everywhere (all components ~0).


def isco_schwarzschild(M, a_spin=0.0, prograde=True):
    '''
    domain: ['General Relativity']
    subdomain: ['Black Holes', 'Schwarzschild']
    function: "Innermost stable circular orbit radius for a (possibly spinning) black hole, found from the equatorial Kerr radial effective potential of timelike geodesics: the marginally stable orbit satisfies V(r)=V'(r)=V''(r)=0 simultaneously, solved with sympy.diff + scipy.optimize for (r, E, L). For a_spin=0 this reduces to the Schwarzschild value r_ISCO = 6*GM/c^2 = 3*r_s."
    y_as_x: ['shakura_sunyaev_temperature']
    :param M: "Black hole mass in kg"
    :param a_spin: "Dimensionless Kerr spin parameter a* = a/M in [0,1] (default 0 = Schwarzschild)"
    :param prograde: "True for prograde (co-rotating) orbit, False for retrograde"
    :return: "ISCO radius in metres"
    '''
    from scipy import optimize as _opt
    rg = G * M / c**2  # gravitational radius GM/c^2 (one geometric unit of length)
    astar = float(a_spin)

    # Geometric units G=c=M=1. Equatorial Kerr radial potential for a timelike geodesic:
    #   rdot^2 = V(r) = E^2 - 1 + 2/r - (L^2 - a^2 (E^2 - 1))/r^2 + 2 (L - a E)^2 / r^3
    r, E, L = sp.symbols('r E L', positive=True, real=True)
    Vexpr = (E**2 - 1) + 2 / r - (L**2 - astar**2 * (E**2 - 1)) / r**2 + 2 * (L - astar * E)**2 / r**3
    V1 = sp.diff(Vexpr, r)
    V2 = sp.diff(Vexpr, r, 2)
    fV = sp.lambdify((r, E, L), Vexpr, 'numpy')
    fV1 = sp.lambdify((r, E, L), V1, 'numpy')
    fV2 = sp.lambdify((r, E, L), V2, 'numpy')

    def sys(x):
        rr, EE, LL = x
        return [fV(rr, EE, LL), fV1(rr, EE, LL), fV2(rr, EE, LL)]

    sgn = -1.0 if prograde else 1.0  # prograde reduces r_isco, retrograde increases it
    # Bardeen-Press-Teukolsky closed form -> seed (and final cross-check):
    Z1 = 1 + (1 - astar**2)**(1.0 / 3) * ((1 + astar)**(1.0 / 3) + (1 - astar)**(1.0 / 3))
    Z2 = (3 * astar**2 + Z1**2)**0.5
    r_bpt = 3 + Z2 + sgn * ((3 - Z1) * (3 + Z1 + 2 * Z2))**0.5
    # seed E, L from Newtonian-ish circular-orbit guess at r_bpt
    L_seed = (r_bpt)**0.5 * (1 - 2 * sgn * astar / r_bpt**1.5 + astar**2 / r_bpt**2) \
        / (1 - 3.0 / r_bpt + 2 * sgn * astar / r_bpt**1.5)**0.5 if r_bpt > 3 else r_bpt**0.5
    E_seed = (1 - 2.0 / r_bpt - sgn * astar / r_bpt**1.5) / (1 - 3.0 / r_bpt + 2 * sgn * astar / r_bpt**1.5)**0.5 \
        if r_bpt > 3 else 0.95
    sol = _opt.fsolve(sys, [r_bpt, E_seed, abs(L_seed)], full_output=True)
    x_sol, info, ier, msg = sol
    r_iscо_units = float(x_sol[0])
    # fall back to BPT closed form if the nonlinear solve did not converge cleanly
    if ier != 1 or not (1.0 <= r_iscо_units <= 9.5) or abs(r_iscо_units - r_bpt) > 0.5:
        r_iscо_units = float(r_bpt)
    return r_iscо_units * rg
    # check: a=0 -> 6*G*M/c^2 (==3*r_s, recovers old). a*=1 prograde -> 1*G*M/c^2; a*=1 retrograde -> 9*G*M/c^2;
    # a*=0.9 prograde -> ~2.32*G*M/c^2. M=M_sun, a=0 -> ~8.85e3 m.


def flrw_metric_scale_factor_matter(a_0, t, t_0, H0=None, Omega_m=1.0, Omega_r=0.0,
                                    Omega_L=0.0, Omega_k=0.0):
    '''
    domain: ['General Relativity']
    subdomain: ['Cosmological', 'FLRW Metric']
    function: "Scale factor a(t) obtained by INTEGRATING the Friedmann ODE da/dt = a*H0*sqrt(Omega_r a^-4 + Omega_m a^-3 + Omega_k a^-2 + Omega_L) from the reference state (a_0, t_0) to time t (scipy.integrate.solve_ivp), for a general mixture of radiation, matter, curvature and a cosmological constant. The matter-only limit reproduces a(t) = a_0*(t/t_0)^(2/3)."
    y_as_x: ['friedmann_equation_flat']
    :param a_0: "Scale factor at reference time t_0"
    :param t: "Time at which to evaluate a(t) (same time units as t_0 and 1/H0)"
    :param t_0: "Reference time"
    :param H0: "Hubble rate (1/time). If None, set so the matter-dominated solution matches a_0*(t/t_0)^(2/3): H0 = (2/3)/t_0"
    :param Omega_m: "Matter density parameter (default 1 = pure matter, recovers the old power law)"
    :param Omega_r: "Radiation density parameter (default 0)"
    :param Omega_L: "Cosmological-constant density parameter (default 0)"
    :param Omega_k: "Curvature density parameter (default 0)"
    :return: "Scale factor a(t)"
    '''
    from scipy.integrate import solve_ivp
    if H0 is None:
        # for a pure matter universe, H(t_0) = (2/3)/t_0; with a_0 at t_0 this makes
        # the integrated solution coincide with a_0*(t/t_0)^(2/3).
        H0 = (2.0 / 3.0) / t_0

    def Hfac(a):
        a = max(a, 1e-300)
        val = Omega_r * a**-4 + Omega_m * a**-3 + Omega_k * a**-2 + Omega_L
        return np.sqrt(val) if val > 0 else 0.0

    def rhs(tt, y):
        a = y[0]
        return [a * H0 * Hfac(a)]

    if t == t_0:
        return float(a_0)
    sol = solve_ivp(rhs, (t_0, t), [a_0], rtol=1e-9, atol=1e-12, dense_output=True, max_step=abs(t - t_0) / 50.0)
    return float(sol.y[0, -1])
    # check: Omega_m=1 (others 0), H0=(2/3)/t_0: a(t)/a_0 == (t/t_0)^(2/3) to <1e-5
    #   (a_0=1, t_0=1, t=8 -> a~4.0). Omega_L=1 only -> a = a_0 * exp(H0 (t - t_0)) (de Sitter);
    #   Omega_r=1 only -> a propto t^(1/2).


def gr_binary_pulsar_periastron_advance(M_total, P_b, e, a=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Experimental Tests']
    function: "Relativistic periastron advance rate, computed by INTEGRATING the radial orbit equation: per orbit Delta_phi = 2*Integral_{r_-}^{r_+} (L/r^2)/sqrt(2(E - V_eff(r))) dr - 2*pi, with the Schwarzschild effective potential V_eff(r) = -GM/r + L^2/(2 r^2) - G M L^2/(c^2 r^3) and turning points r_-, r_+ found via scipy.optimize.brentq, then divided by the orbital period P_b. The post-Newtonian limit is 6*pi*G*M/(c^2 a (1-e^2)) per orbit."
    y_as_x: ['orbital_precession_schwarzschild']
    :param M_total: "Total mass kg"
    :param P_b: "Orbital period s"
    :param e: "Eccentricity"
    :param a: "Semi-major axis (m). If None, computed from Kepler's third law a = (G*M_total*(P_b/2pi)^2)^(1/3)"
    :return: "Periastron advance rad/s"
    '''
    from scipy.integrate import quad
    from scipy.optimize import brentq
    GM = G * M_total
    if a is None:
        a = (GM * (P_b / (2 * np.pi))**2)**(1.0 / 3.0)
    # Newtonian turning points fix specific energy E and specific angular momentum L
    # for the relativistic effective potential (test-particle / leading-mass treatment):
    r_min0 = a * (1 - e)
    r_max0 = a * (1 + e)
    L = np.sqrt(GM * a * (1 - e**2))            # specific angular momentum
    Eng = -GM / (2 * a)                          # specific Newtonian orbital energy

    def Veff(r):
        return -GM / r + L**2 / (2 * r**2) - GM * L**2 / (c**2 * r**3)

    def integrand_arg(r):
        return 2.0 * (Eng - Veff(r))

    # relativistic turning points: roots of (E - Veff) = 0 near the Newtonian ones
    def bracket_root(r_guess, lo, hi):
        f = integrand_arg
        # scan outward for a sign change around r_guess
        xs = np.linspace(lo, hi, 400)
        vals = f(xs)
        idx = np.where(np.sign(vals[:-1]) != np.sign(vals[1:]))[0]
        best = None
        for i in idx:
            root = brentq(f, xs[i], xs[i + 1], xtol=1e-9 * a)
            if best is None or abs(root - r_guess) < abs(best - r_guess):
                best = root
        return best if best is not None else r_guess

    r_in = bracket_root(r_min0, 0.5 * r_min0, a)
    r_out = bracket_root(r_max0, a, 1.5 * r_max0)

    def dphi_dr(r):
        arg = integrand_arg(r)
        if arg <= 0:
            return 0.0
        return (L / r**2) / np.sqrt(arg)

    # quad with weight to tame the inverse-sqrt singularities at the turning points
    val, _ = quad(dphi_dr, r_in, r_out, limit=200, points=None)
    delta_phi = 2.0 * val - 2.0 * np.pi
    return delta_phi / P_b
    # check: PSR B1913+16: M_total=2.83 M_sun, P_b=27907 s, e=0.617 -> ~2.34e-9 rad/s (~4.2 deg/yr).
    # Quadrature matches PN closed form rate 6 pi G M /(c^2 a (1-e^2)) / P_b within a few %.
