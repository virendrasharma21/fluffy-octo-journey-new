def nonlinear_lorenz_largest_lyapunov(sigma_lorenz=10.0, rho_lorenz=28.0,
                                      beta_lorenz=8.0/3.0, t_transient=40.0,
                                      t_total=2000.0, n_renorm_steps=20000,
                                      seed=0):
    '''
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Chaos']
    function: "Largest Lyapunov exponent of the Lorenz attractor by the Benettin algorithm: integrate the 3D state x' = sigma(y-x), y' = x(rho-z)-y, z' = xy - beta z TOGETHER with one tangent (variational) vector delta' = J(x(t)) delta where J is the analytic Jacobian; over many short intervals dt the tangent vector is evolved by solve_ivp, its growth factor recorded as ln|delta(dt)|/|delta(0)|, and the vector renormalised to unit length (Gram-Schmidt for a single vector). lambda_max = (1/T) * sum ln(growth) once the transient has been discarded. No closed form exists; the value emerges from the long-time average of exponential stretching."
    y_as_x: []
    :param sigma_lorenz: "Prandtl number sigma (default 10.0)"
    :param rho_lorenz: "Rayleigh ratio rho (default 28.0, classic chaotic regime)"
    :param beta_lorenz: "Geometric factor beta (default 8/3)"
    :param t_transient: "Time integrated before measuring, to land on the attractor (default 40.0)"
    :param t_total: "Total measurement time over which the log-stretch is averaged (default 2000.0)"
    :param n_renorm_steps: "Number of renormalisation intervals; dt = t_total/n (default 20000)"
    :param seed: "RNG seed for the initial tangent vector (default 0)"
    :return: "Largest Lyapunov exponent lambda_max in 1/time units (float)"
    '''
    sigma, rho, beta = float(sigma_lorenz), float(rho_lorenz), float(beta_lorenz)

    def flow(t, s):
        x, y, z = s
        return [sigma * (y - x), x * (rho - z) - y, x * y - beta * z]

    def jac(s):
        x, y, z = s
        return np.array([[-sigma,   sigma, 0.0],
                         [rho - z, -1.0,  -x ],
                         [y,        x,    -beta]])

    def state_tangent(t, w):
        # w = [x, y, z, dx, dy, dz]; evolve state and one tangent vector together.
        s = w[:3]
        d = w[3:]
        ds = flow(t, s)
        dd = jac(s) @ d
        return [ds[0], ds[1], ds[2], dd[0], dd[1], dd[2]]

    # Land on the attractor first (discard transient).
    s0 = np.array([1.0, 1.0, 1.0])
    sol0 = integrate.solve_ivp(flow, (0.0, t_transient), s0,
                               method="RK45", rtol=1e-9, atol=1e-12,
                               dense_output=False)
    s = sol0.y[:, -1].copy()

    rng = np.random.default_rng(seed)
    d = rng.standard_normal(3)
    d /= np.linalg.norm(d)

    dt = t_total / n_renorm_steps
    log_sum = 0.0
    for _ in range(n_renorm_steps):
        w0 = np.concatenate([s, d])
        sol = integrate.solve_ivp(state_tangent, (0.0, dt), w0,
                                  method="RK45", rtol=1e-9, atol=1e-12)
        wf = sol.y[:, -1]
        s = wf[:3]
        d_new = wf[3:]
        growth = np.linalg.norm(d_new)
        log_sum += np.log(growth)
        d = d_new / growth          # renormalise tangent vector to unit length
    lam = log_sum / (n_renorm_steps * dt)
    return float(lam)
    # check: defaults (sigma=10, rho=28, beta=8/3) -> lambda_max ~ 0.906 (Benettin/Wolf canonical),
    #        accept 0.85..0.96. Sum of the three exponents must equal trace(J) = -(sigma+1+beta) = -13.667,
    #        so a positive ~0.9 here is the signature of chaos (one positive, one ~0, one strongly negative).
