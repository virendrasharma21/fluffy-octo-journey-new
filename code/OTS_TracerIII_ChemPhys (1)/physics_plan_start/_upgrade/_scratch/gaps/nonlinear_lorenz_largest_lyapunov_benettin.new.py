def nonlinear_lorenz_largest_lyapunov_benettin(sigma_lorenz=10.0, rho_lorenz=28.0,
                                               beta_lorenz=8.0 / 3.0,
                                               t_renorm=0.5, n_renorm=4000, n_transient=200):
    '''
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Chaos', 'Lyapunov Spectrum']
    function: "Largest Lyapunov exponent of the Lorenz system dx/dt=sigma(y-x), dy/dt=x(rho-z)-y, dz/dt=xy-beta z, computed by Benettin's algorithm. The full nonlinear state ODE and one tangent (variational) vector delta obeying d(delta)/dt = J(state)*delta with the exact analytic Jacobian J are integrated TOGETHER with scipy.integrate.solve_ivp over many short windows of length t_renorm. After each window the tangent vector's growth factor ||delta|| is accumulated as log(||delta||) and delta is renormalised to unit length (single-vector Gram-Schmidt). The leading Lyapunov exponent is lambda_1 = (1/(N*t_renorm)) * sum_k log(||delta_k||). Genuine chaos: there is no closed form; lambda_1 > 0 quantifies exponential sensitivity to initial conditions."
    y_as_x: []
    :param sigma_lorenz: "Prandtl number (default 10)"
    :param rho_lorenz: "Rayleigh ratio (default 28)"
    :param beta_lorenz: "Geometric factor (default 8/3)"
    :param t_renorm: "Time between successive Gram-Schmidt renormalisations (default 0.5)"
    :param n_renorm: "Number of renormalisation windows (default 4000)"
    :param n_transient: "Leading windows discarded so the orbit settles on the attractor (default 200)"
    :return: "Largest Lyapunov exponent lambda_1 (1/time)"
    '''
    s, r, b = float(sigma_lorenz), float(rho_lorenz), float(beta_lorenz)

    def jac(state):
        x, y, z = state
        return np.array([[-s, s, 0.0],
                         [r - z, -1.0, -x],
                         [y, x, -b]])

    def rhs(t, w):
        x, y, z = w[:3]
        d = w[3:]
        fx = s * (y - x)
        fy = x * (r - z) - y
        fz = x * y - b * z
        dd = jac((x, y, z)) @ d
        return np.concatenate(([fx, fy, fz], dd))

    state = np.array([1.0, 1.0, 1.0])
    delta = np.array([1.0, 0.0, 0.0])
    log_sum = 0.0
    count = 0
    for k in range(n_renorm + n_transient):
        w0 = np.concatenate((state, delta))
        sol = integrate.solve_ivp(rhs, (0.0, t_renorm), w0, method="RK45",
                                  rtol=1e-10, atol=1e-12)
        wf = sol.y[:, -1]
        state = wf[:3]
        d = wf[3:]
        norm = np.linalg.norm(d)
        delta = d / norm                      # renormalise the tangent vector to unit length
        if k >= n_transient:
            log_sum += np.log(norm)
            count += 1
    lam1 = log_sum / (count * t_renorm)
    return float(lam1)
    # check: classic Lorenz (sigma=10, rho=28, beta=8/3) has a well-known largest Lyapunov exponent
    #        lambda_1 ~ 0.905 (Wolf et al. 1985; Sprott) -> expect 0.85 < lambda_1 < 0.96.
    #        Sum of the three exponents must equal trace(J) = -(sigma+1+beta) = -13.667, so a single
    #        positive ~0.9 is consistent. For a non-chaotic choice rho=15 (below the chaos onset ~24.74)
    #        the orbit spirals to a fixed point and lambda_1 <= 0.
