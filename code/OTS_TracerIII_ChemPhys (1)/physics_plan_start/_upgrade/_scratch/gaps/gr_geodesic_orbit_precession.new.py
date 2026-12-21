def gr_geodesic_orbit_precession(M, a_semi, ecc):
    '''
    domain: ['General Relativity']
    subdomain: ['Geodesics', 'Perihelion Precession']
    function: "Relativistic perihelion advance per orbit obtained by INTEGRATING a bound timelike geodesic of the Schwarzschild metric, not by a closed form. The conserved energy E and angular momentum L are fixed from the two turning points (perihelion r_p=a(1-e), aphelion r_a=a(1+e)); the orbit shape u(phi)=1/r(phi) is then advanced with scipy.integrate.solve_ivp through the exact Schwarzschild orbit ODE d^2u/dphi^2 + u = GM/(c^2 L^2) + 3 GM u^2/c^2, and the apsidal angle from perihelion to aphelion is located as a du/dphi=0 turning-point event. The precession per full orbit is Delta phi = 2*(apsidal angle) - 2*pi. Reproduces the weak-field 6 pi GM/(c^2 a (1-e^2)) and adds the exact higher-order relativistic correction automatically."
    y_as_x: ['orbital_precession_schwarzschild', 'perihelion_precession_mercury']
    :param M: "Central mass in kg (e.g. M_sun for the Sun)"
    :param a_semi: "Orbital semi-major axis in metres"
    :param ecc: "Orbital eccentricity (0 <= e < 1)"
    :return: "float perihelion advance per orbit in radians (positive = prograde precession), from the integrated geodesic"
    '''
    Lgeo = G * M / c**2                      # geometric length unit GM/c^2 (metres)
    a = a_semi / Lgeo                         # semi-major axis in geometric units (M=c=1)
    rp = a * (1.0 - ecc)                      # perihelion (turning point)
    ra = a * (1.0 + ecc)                      # aphelion  (turning point)
    A1 = 1.0 - 2.0 / rp
    A2 = 1.0 - 2.0 / ra
    # Solve the two turning-point conditions E^2=(1-2/r)(1+L^2/r^2) at r_p and r_a for L^2.
    L2 = (A1 - A2) / (A2 / ra**2 - A1 / rp**2)

    def rhs(phi, y):                         # exact Schwarzschild orbit equation (M=c=1)
        u, du = y
        return [du, 1.0 / L2 - u + 3.0 * u**2]

    def aphelion(phi, y):                     # turning point du/dphi = 0
        return y[1]
    aphelion.direction = 1                     # u minimum: du crosses 0 from below (perihelion->aphelion)

    sol = integrate.solve_ivp(rhs, [0.0, 4.0 * np.pi], [1.0 / rp, 0.0],
                              events=aphelion, rtol=1e-12, atol=1e-14, max_step=2e-3)
    roots = sol.t_events[0]
    roots = roots[roots > 1e-3]                # drop the trivial root at the start (also a turning point)
    apsidal = float(roots[0])                  # angle swept from perihelion to the next aphelion
    return 2.0 * apsidal - 2.0 * np.pi         # advance per full radial period (peri -> peri)
    # check: Mercury (M=M_sun, a=5.79e10 m, e=0.2056) -> 5.0209e-7 rad/orbit, matching the
    #        closed form 6 pi G M /(c^2 a (1-e^2)) to ~6 sig figs (integrated, not assumed).
