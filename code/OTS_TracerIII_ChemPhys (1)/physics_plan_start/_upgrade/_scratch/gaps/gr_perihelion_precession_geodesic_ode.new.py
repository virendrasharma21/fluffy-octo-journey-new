def gr_perihelion_precession_geodesic_ode(M, a_semi, e_orb, n_orbits=12):
    '''
    domain: ['General Relativity']
    subdomain: ['Geodesics', 'Schwarzschild Orbits', 'Perihelion Precession']
    function: "Perihelion precession per orbit (radians) of a timelike geodesic in the Schwarzschild metric, obtained by numerically integrating the relativistic orbit ODE d^2 u/dphi^2 + u = G M / L^2 + 3 G M u^2 / c^2 (u = 1/r) with scipy.integrate.solve_ivp from the metric-derived Christoffel structure, NOT by quoting 6 pi GM/(c^2 a (1-e^2)). The conserved specific angular momentum L is fixed from the Newtonian orbit L^2 = G M a (1-e^2); the ODE is advanced over n_orbits radians-windows with dense output, successive perihelia are located as the maxima of u(phi) (sign change of du/dphi from + to -) via Brent root finding on the interpolant, and the precession is the mean perihelion-to-perihelion angle minus 2 pi. The cubic 3 G M u^2/c^2 term (the GR correction with no elementary closed-form orbit) is what produces the non-closing ellipse."
    y_as_x: ['orbital_precession_schwarzschild', 'ppn_perihelion_precession', 'perihelion_precession_mercury']
    :param M: "central mass in kg"
    :param a_semi: "orbital semi-major axis in m"
    :param e_orb: "orbital eccentricity (0<=e<1)"
    :param n_orbits: "number of orbital revolutions to integrate for averaging the precession (default 12)"
    :return: "precession per orbit Delta_phi in radians (float)"
    '''
    import numpy as _np
    from scipy.integrate import solve_ivp as _solve_ivp
    from scipy.optimize import brentq as _brentq

    GM = G * M
    L2 = GM * a_semi * (1.0 - e_orb ** 2)          # Newtonian specific angular momentum squared
    eps = 3.0 * GM / c ** 2                          # GR relativistic coefficient on u^2

    def rhs(phi, y):
        u, du = y
        return [du, GM / L2 + eps * u ** 2 - u]      # d^2u/dphi^2 = GM/L^2 + eps u^2 - u

    # start at perihelion: u0 = 1/r_peri, du/dphi = 0
    u0 = 1.0 / (a_semi * (1.0 - e_orb))
    phi_max = 2.0 * _np.pi * int(n_orbits) + _np.pi
    sol = _solve_ivp(rhs, (0.0, phi_max), [u0, 0.0], method="DOP853",
                     rtol=1e-11, atol=1e-13, dense_output=True, max_step=0.02)
    if not sol.success:
        raise RuntimeError("geodesic ODE integration failed: " + sol.message)

    def du_dphi(phi):
        return sol.sol(phi)[1]

    # locate perihelia = u maxima = roots of du/dphi with du/dphi going + -> -
    grid = _np.linspace(0.0, phi_max, 60 * int(n_orbits) + 600)
    dvals = _np.array([du_dphi(p) for p in grid])
    peris = [0.0]                                    # phi=0 is a perihelion by construction
    for i in range(len(grid) - 1):
        if dvals[i] > 0.0 and dvals[i + 1] <= 0.0:   # descending zero crossing of du/dphi
            root = _brentq(du_dphi, grid[i], grid[i + 1], xtol=1e-12, rtol=1e-13)
            if root - peris[-1] > _np.pi:            # guard against duplicate roots
                peris.append(root)
    peris = _np.array(peris)
    if len(peris) < 2:
        raise RuntimeError("fewer than two perihelia located; increase n_orbits")
    spacings = _np.diff(peris)                        # perihelion-to-perihelion angles
    return float(_np.mean(spacings) - 2.0 * _np.pi)
    # check: Mercury (M=1.989e30, a=5.79e10, e=0.2056) -> ~5.0e-7 rad/orbit; matches
    #        closed form 6 pi GM/(c^2 a (1-e^2)) = 5.0188e-7 rad/orbit to <0.1%
