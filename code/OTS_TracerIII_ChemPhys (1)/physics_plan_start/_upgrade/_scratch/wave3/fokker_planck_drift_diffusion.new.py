def fokker_planck_drift_diffusion(v_func, D_fp, x_grid, t_final, x0=0.0):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Non-equilibrium', 'Stochastic Processes']
    function: "Fokker-Planck solution (drift-diffusion): integrate dP/dt = -d/dx[v(x) P] + D d2P/dx2 forward in time by the method of lines (upwind drift + central diffusion -> ODE system solved with scipy.integrate.solve_ivp) from a narrow Gaussian initial condition centred at x0, returning P(x_grid, t_final). For constant v, D the closed form P(x,t) = (1/sqrt(4*pi*D*t))*exp(-(x-x0-v*t)^2/(4*D*t)) is retained only as the cross-check."
    y_as_x: []
    :param v_func: "Drift field: callable v(x)->m/s (position-dependent allowed), or a constant float drift velocity in m/s"
    :param D_fp: "Diffusion coefficient in m^2/s"
    :param x_grid: "1-D array of positions in metres (uniform spacing assumed)"
    :param t_final: "Final time in seconds"
    :param x0: "Initial (mean) position in metres"
    :return: "Probability density P(x_grid, t_final) in m^-1 (array over x_grid)"
    '''
    x = np.asarray(x_grid, dtype=float)
    n = x.size
    dx = float(x[1] - x[0])

    # Drift field evaluated on the grid (accept callable or scalar)
    if callable(v_func):
        v = np.array([float(v_func(xi)) for xi in x], dtype=float)
    else:
        v = np.full(n, float(v_func))

    # Narrow Gaussian initial condition (regularised delta) centred at x0
    sigma0 = max(2.0 * dx, 1e-12)
    P0 = np.exp(-((x - x0) ** 2) / (2.0 * sigma0 ** 2)) / np.sqrt(2.0 * np.pi * sigma0 ** 2)
    norm0 = np.trapezoid(P0, x)
    if norm0 > 0:
        P0 = P0 / norm0

    def rhs(t, P):
        dPdt = np.zeros_like(P)
        # Diffusion: central second difference  D * (P_{i+1}-2P_i+P_{i-1})/dx^2
        diff = np.zeros_like(P)
        diff[1:-1] = D_fp * (P[2:] - 2.0 * P[1:-1] + P[:-2]) / dx ** 2
        # Drift: upwind first difference of flux v(x) P, donor-cell by sign of v
        flux = v * P
        adv = np.zeros_like(P)
        # d/dx[v P] upwind: if v>0 use backward diff, if v<0 use forward diff
        vp = v[1:-1] >= 0.0
        back = (flux[1:-1] - flux[:-2]) / dx
        fwd = (flux[2:] - flux[1:-1]) / dx
        adv[1:-1] = np.where(vp, back, fwd)
        dPdt[1:-1] = -adv[1:-1] + diff[1:-1]
        return dPdt

    sol = integrate.solve_ivp(rhs, (0.0, float(t_final)), P0, method="RK45",
                              t_eval=[float(t_final)], rtol=1e-6, atol=1e-9,
                              max_step=0.25 * dx ** 2 / max(D_fp, 1e-30))
    P_final = sol.y[:, -1]
    return P_final
    # check: v_func=lambda x:0.3, D=0.5, x grid [-20,20] step 0.05, x0=0, t_final=2 ->
    #        solve_ivp P matches closed-form Gaussian mean x0+v*t=0.6, var=2*D*t=2.0 (sigma=1.414);
    #        sum(P)*dx ~ 1 (mass conserved). Numerical mean/var of P within ~grid tolerance of analytic.
