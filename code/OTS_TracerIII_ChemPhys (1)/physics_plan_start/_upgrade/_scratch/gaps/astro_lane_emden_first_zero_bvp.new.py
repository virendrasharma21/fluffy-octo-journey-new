def astro_lane_emden_first_zero_bvp(n_index, xi_start=1e-6, xi_max=20.0, n_eval=20000):
    '''
    domain: ['Astrophysics']
    subdomain: ['Stellar Structure', 'Polytropes', 'Lane-Emden']
    function: "Integrates the Lane-Emden equation for a polytrope of index n, (1/xi^2) d/dxi(xi^2 dtheta/dxi) = -theta^n, written as the first-order system theta' = phi, phi' = -theta^n - (2/xi) phi, from the regular centre (theta=1, theta'=0) outward with scipy.integrate.solve_ivp (RK45) and a zero-crossing event theta(xi)=0 to locate the first root xi_1 (the dimensionless stellar surface). It returns xi_1, the surface derivative theta'(xi_1), and the dimensionless mass coefficient -xi_1^2 theta'(xi_1) that fixes the polytrope's mass and the central-to-mean density ratio rho_c/<rho> = -xi_1 / (3 theta'(xi_1)). A genuine ODE boundary-value problem: closed forms exist only for n=0,1,5."
    y_as_x: []
    :param n_index: "Polytropic index n (>=0; finite surface requires n<5)"
    :param xi_start: "Small starting radius to avoid the 1/xi singularity at the centre (default 1e-6)"
    :param xi_max: "Maximum dimensionless radius to integrate to (default 20)"
    :param n_eval: "Dense output resolution (default 20000)"
    :return: "dict with 'xi_1' (first zero), 'dtheta_dxi_surface', 'mass_coeff' (= -xi_1^2 theta'(xi_1)), 'rho_ratio' (rho_c/<rho>)"
    '''
    n = float(n_index)
    # Series start near the centre removes the coordinate singularity: theta ~ 1 - xi^2/6.
    theta0 = 1.0 - xi_start ** 2 / 6.0
    phi0 = -xi_start / 3.0

    def rhs(xi, y):
        th, phi = y
        th_c = max(th, 0.0)            # clamp inside the star; integration stops at the surface event
        return [phi, -th_c ** n - (2.0 / xi) * phi]

    def surface(xi, y):
        return y[0]                   # theta = 0 marks the stellar surface
    surface.terminal = True
    surface.direction = -1

    t_eval = np.linspace(xi_start, xi_max, n_eval)
    sol = integrate.solve_ivp(rhs, (xi_start, xi_max), [theta0, phi0], method="RK45",
                              events=surface, t_eval=t_eval, rtol=1e-11, atol=1e-13)
    if sol.t_events[0].size == 0:
        # No surface (e.g. n>=5): theta never reaches 0 within xi_max.
        return {"xi_1": float("inf"), "dtheta_dxi_surface": float(sol.y[1, -1]),
                "mass_coeff": float("nan"), "rho_ratio": float("nan")}
    xi_1 = float(sol.t_events[0][0])
    phi_surf = float(sol.y_events[0][0][1])
    mass_coeff = -xi_1 ** 2 * phi_surf
    rho_ratio = -xi_1 / (3.0 * phi_surf)
    return {"xi_1": xi_1, "dtheta_dxi_surface": phi_surf,
            "mass_coeff": float(mass_coeff), "rho_ratio": float(rho_ratio)}
    # check: n=1 -> theta(xi)=sin(xi)/xi, so xi_1 = pi (3.14159), theta'(pi) = -1/pi, mass_coeff = pi,
    #        rho_c/<rho> = (pi^2)/3 ~ 3.2899.  n=0 -> theta = 1 - xi^2/6, xi_1 = sqrt(6) ~ 2.4495,
    #        mass_coeff = sqrt(6)^2 * (sqrt(6)/3) = 2*sqrt(6) ~ 4.8990, rho_ratio = 1.
    #        n=3 (Eddington standard model) -> xi_1 ~ 6.897, mass_coeff ~ 2.018, rho_ratio ~ 54.18.
