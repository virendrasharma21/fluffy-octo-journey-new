def schwarzschild_metric_component_gtt(M, r, theta=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Metric']
    function: "Schwarzschild g_tt: -(1 - r_s/r) where r_s = 2GM/c^2"
    y_as_x: ['gravitational_time_dilation', 'gravitational_redshift']
    :param M: "Mass in kg"
    :param r: "Radial coordinate in metres"
    :param theta: "Polar angle in radians (defaults to equatorial plane pi/2); fixes the angular block of the full metric"
    :return: "Full 4x4 Schwarzschild metric g_{mu nu} (numpy array, signature -+++) in coordinates (t,r,theta,phi); g_tt is entry [0,0]"
    '''
    import numpy as _np
    if theta is None:
        theta = _np.pi / 2.0
    r_s = 2.0 * G * M / c**2
    f = 1.0 - r_s / r
    g = _np.zeros((4, 4), dtype=float)
    g[0, 0] = -f
    g[1, 1] = 1.0 / f
    g[2, 2] = r**2
    g[3, 3] = (r**2) * _np.sin(theta)**2
    return g
    # check: M=M_sun, r=10*r_s, theta=pi/2 -> g[0,0]=-(1-0.1)=-0.9, g[1,1]=1/0.9, det = -r^4 sin^2 theta;
    #        cross-check g[0,0]*g[1,1] = -1 (Schwarzschild g_tt*g_rr relation) at all r.


def schwarzschild_metric_component_grr(M, r, theta=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Metric']
    function: "Schwarzschild g_rr: 1/(1 - r_s/r)"
    y_as_x: []
    :param M: "Mass in kg"
    :param r: "Radial coordinate in metres"
    :param theta: "Polar angle in radians (defaults to equatorial plane pi/2); fixes the angular block of the full metric"
    :return: "Full 4x4 Schwarzschild metric g_{mu nu} (numpy array, signature -+++) in coordinates (t,r,theta,phi); g_rr is entry [1,1], diverging at r_s"
    '''
    import numpy as _np
    if theta is None:
        theta = _np.pi / 2.0
    r_s = 2.0 * G * M / c**2
    f = 1.0 - r_s / r
    g = _np.zeros((4, 4), dtype=float)
    g[0, 0] = -f
    g[1, 1] = 1.0 / f
    g[2, 2] = r**2
    g[3, 3] = (r**2) * _np.sin(theta)**2
    return g
    # check: r=10*r_s -> g[1,1]=1/0.9 ~ 1.111; product g[0,0]*g[1,1] = -1 at all r (Schwarzschild relation),
    #        g[1,1] -> +inf as r -> r_s (coordinate singularity, derived feature).


def stress_energy_perfect_fluid(rho, P, u_up, g_inv, c_light=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations']
    function: "Perfect fluid: T^{mu nu} = (rho + P/c^2)*u^mu*u^nu + P*g^{mu nu}"
    y_as_x: ['tov_equation']
    :param rho: "Mass density in kg/m^3 (rest-mass / energy density divided by c^2)"
    :param P: "Pressure in Pa"
    :param u_up: "Contravariant 4-velocity u^mu (length-4 array); normalised g_{mu nu} u^mu u^nu = -c^2"
    :param g_inv: "Inverse (contravariant) metric g^{mu nu} as a 4x4 array"
    :param c_light: "Speed of light in m/s (defaults to module constant c)"
    :return: "Full contravariant stress-energy tensor T^{mu nu} (4x4 numpy array)"
    '''
    import numpy as _np
    cc = c if c_light is None else c_light
    u = _np.asarray(u_up, dtype=float)
    gi = _np.asarray(g_inv, dtype=float)
    T = (rho + P / cc**2) * _np.outer(u, u) + P * gi
    return T
    # check: comoving rest frame u^mu=(c,0,0,0), orthonormal Minkowski g_inv=diag(-1,1,1,1)
    #        (g_{mu nu} u^mu u^nu = -c^2): T^{00}=rho*c^2 (energy density),
    #        T^{11}=T^{22}=T^{33}=P, off-diagonals 0; trace g_{mu nu} T^{mu nu} = -rho*c^2 + 3P.


def tov_equation(P_c, K, Gamma, r_max=2.0e4, n_eval=4000):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations', 'Compact Objects']
    function: "TOV: dP/dr = -(G/c^2)*(rho*c^2+P)*(M+4*pi*r^3*P/c^2)/(r*(r-2*G*M/c^2))"
    y_as_x: ['tov_limit']
    :param P_c: "Central pressure in Pa"
    :param K: "Polytropic constant in SI (P = K*rho^Gamma, rho in kg/m^3)"
    :param Gamma: "Polytropic adiabatic exponent (dimensionless)"
    :param r_max: "Maximum integration radius in metres (safety cap; integration stops earlier at the surface P=0)"
    :param n_eval: "Number of radial sample points for the integrator"
    :return: "Tuple (R, M_total): stellar radius in metres and total gravitational mass in kg, from integrating the coupled TOV + mass-continuity ODE system to the surface"
    '''
    import numpy as _np
    from scipy.integrate import solve_ivp

    def rho_of_P(P):
        # invert the polytrope P = K rho^Gamma
        return (max(P, 0.0) / K) ** (1.0 / Gamma)

    def rhs(r, y):
        P, Mr = y
        if P <= 0.0:
            return [0.0, 0.0]
        rho = rho_of_P(P)
        # local TOV slope (the single-step formula, kept as the integrand)
        denom = r * (r - 2.0 * G * Mr / c**2)
        dPdr = -(G / c**2) * (rho * c**2 + P) * (Mr + 4.0 * _np.pi * r**3 * P / c**2) / denom
        dMdr = 4.0 * _np.pi * r**2 * rho
        return [dPdr, dMdr]

    def surface(r, y):
        # terminal event: pressure drops to a tiny fraction of central pressure
        return y[0] - 1.0e-10 * P_c
    surface.terminal = True
    surface.direction = -1

    r0 = 1.0  # start just off the centre to avoid the 1/r singularity (M~0 there)
    rho_c = rho_of_P(P_c)
    M0 = (4.0 / 3.0) * _np.pi * r0**3 * rho_c
    sol = solve_ivp(rhs, (r0, r_max), [P_c, M0], events=surface,
                    rtol=1e-8, atol=[1e-6 * P_c, 1e10], max_step=r_max / n_eval,
                    dense_output=False)
    if sol.t_events[0].size > 0:
        R = float(sol.t_events[0][0])
        M_total = float(sol.y_events[0][0][1])
    else:
        R = float(sol.t[-1])
        M_total = float(sol.y[1][-1])
    return (R, M_total)
    # check: Newtonian n=1 (Gamma=2) polytrope has central-density-independent radius
    #        R_newt = pi*sqrt(K/(2*pi*G)); a soft-relativistic NS-scale integration recovers R ~ few*1e3-1e4 m,
    #        M ~ O(1) M_sun, both finite and positive; M_total/R consistent with compactness < 1/2.


def light_deflection_angle(M, b_impact):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Lensing']
    function: "Weak-field light deflection: alpha = 4*G*M/(c^2*b)"
    y_as_x: ['einstein_ring_radius']
    :param M: "Lens mass in kg"
    :param b_impact: "Impact parameter in metres"
    :return: "Deflection angle in radians, from integrating the null-geodesic bending integral in the Schwarzschild metric"
    '''
    import numpy as _np
    from scipy.optimize import brentq
    from scipy.integrate import quad

    r_s = 2.0 * G * M / c**2

    # Closest approach r_0 solves 1/b^2 = (1 - r_s/r_0)/r_0^2.
    # Work in r-space (well-conditioned): f(r) = (1 - r_s/r)/r^2 - 1/b^2 has its physical
    # root (largest r_0) between the photon sphere 1.5 r_s and ~b. f>0 at the photon-sphere
    # peak, f<0 near b; if b is below the capture limit b_crit = sqrt(27/4) r_s ~ 2.598 r_s
    # there is no turning point (the photon is captured) and the deflection diverges.
    def f(r):
        return (1.0 - r_s / r) / r**2 - 1.0 / b_impact**2
    r_lo = 1.5 * r_s * (1.0 + 1e-9)
    if f(r_lo) <= 0.0:
        raise ValueError("impact parameter below photon capture limit (~2.598 r_s): deflection diverges")
    r0 = brentq(f, r_lo, b_impact * (1.0 + 1e-4), rtol=1e-14, maxiter=300)
    u0 = 1.0 / r0

    # Bending integral (substitute u = 1/r so dr = -du/u^2):
    #   alpha = 2 * int_{0}^{u0} du / sqrt(1/b^2 - (1 - r_s u) u^2) - pi.
    # The integrand has an integrable inverse-sqrt singularity at the turning point u0.
    # Substitute u = u0 sin(theta), theta in [0, pi/2]: du = u0 cos(theta) d(theta) and the
    # cos(theta) factor cancels the sqrt zero at u0, giving a finite integrand at the endpoint.
    def integrand(theta):
        u = u0 * _np.sin(theta)
        rad = 1.0 / b_impact**2 - (1.0 - r_s * u) * u**2
        if rad <= 0.0:
            return 0.0  # endpoint theta -> pi/2: cos(theta) -> 0 faster, limit is finite
        return u0 * _np.cos(theta) / _np.sqrt(rad)

    val, _ = quad(integrand, 0.0, _np.pi / 2.0, limit=400)
    alpha = 2.0 * val - _np.pi
    return alpha
    # check: Sun M=1.989e30 kg, b=R_sun=6.957e8 m -> alpha ~ 8.49e-6 rad = 1.75 arcsec
    #        (matches weak-field 4GM/(c^2 b) to ~1e-3 relative); as b -> 1.5*r_s the integral
    #        diverges (alpha -> inf, photon sphere, no closed form).
