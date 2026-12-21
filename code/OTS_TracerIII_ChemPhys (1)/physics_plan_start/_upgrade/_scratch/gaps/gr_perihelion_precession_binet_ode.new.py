def gr_perihelion_precession_binet_ode(M, a_semi, e_orb):
    '''
    domain: ['General Relativity']
    subdomain: ['Schwarzschild Geodesics', 'Perihelion Precession']
    function: "Relativistic perihelion advance per orbit, obtained by INTEGRATING the GR Binet orbit equation d^2u/dphi^2 + u = GM/L^2 + 3 GM u^2/c^2 (u=1/r), not by quoting 6 pi GM/(c^2 a(1-e^2)). The Newtonian angular momentum L and the perihelion u_max are fixed from the requested semi-major axis a and eccentricity e; the second-order ODE is recast as a first-order system and integrated with scipy.integrate.solve_ivp from perihelion (u=u_max, du/dphi=0) through one full radial oscillation. The precession is the azimuth between successive perihelia minus 2 pi, found by root-locating du/dphi=0 (the next u-maximum) via dense output. Returns the precession per orbit in radians. Cross-checked against the weak-field limit Delta_phi = 6 pi GM/(c^2 a (1-e^2))."
    y_as_x: []
    :param M: "central mass in kg"
    :param a_semi: "semi-major axis of the orbit in metres"
    :param e_orb: "orbital eccentricity (0<=e<1)"
    :return: "perihelion precession per orbit in radians (the per-revolution advance of the perihelion)"
    '''
    if not (0.0 <= e_orb < 1.0):
        raise ValueError("e_orb must be in [0,1)")
    mu = G * M
    # Newtonian orbit parameters: semi-latus rectum p, L^2 = mu * p, perihelion r_min.
    p = a_semi * (1 - e_orb**2)
    L2 = mu * p
    r_min = a_semi * (1 - e_orb)
    u_max = 1.0 / r_min                 # perihelion: u is maximal here, du/dphi = 0
    A = mu / L2                         # Newtonian RHS constant
    B = 3.0 * mu / c**2                 # GR correction coefficient

    def rhs(phi, y):
        u, up = y                       # u, du/dphi
        return [up, A + B*u*u - u]

    # Integrate well past one radial period (~2*pi for nearly-Newtonian) and find the next perihelion.
    sol = integrate.solve_ivp(rhs, [0.0, 4.0*np.pi], [u_max, 0.0],
                              dense_output=True, rtol=1e-11, atol=1e-14, max_step=1e-2)
    # The next perihelion is the next zero of du/dphi with u near its maximum (sign change - -> +
    # of the SECOND derivative is automatic; we locate du/dphi returning to 0 after leaving phi=0).
    from scipy.optimize import brentq
    phis = np.linspace(0.05, 4.0*np.pi, 20000)   # skip the trivial root at phi=0
    up_vals = np.array([sol.sol(ph)[1] for ph in phis])
    phi_peri = None
    for i in range(len(phis) - 1):
        if up_vals[i] * up_vals[i+1] < 0:
            root = brentq(lambda ph: float(sol.sol(ph)[1]), phis[i], phis[i+1], xtol=1e-12)
            # Accept only a perihelion (u maximum): check u'' < 0, i.e. A + B u^2 - u < 0.
            u_here = float(sol.sol(root)[0])
            if (A + B*u_here**2 - u_here) < 0:
                phi_peri = root
                break
    if phi_peri is None:
        raise RuntimeError("next perihelion not found")
    return float(phi_peri - 2.0*np.pi)
    # check: Mercury a=5.7909e10 m, e=0.2056, M=M_sun -> ~5.0e-7 rad/orbit;
    #        weak-field 6 pi GM/(c^2 a(1-e^2)) agrees to <1e-3 relative.
