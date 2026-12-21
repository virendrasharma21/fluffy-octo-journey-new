def nonlinear_duffing_largest_lyapunov_benettin(alpha_d=-1.0, beta_d=1.0, delta_d=0.3,
                                                omega_d=1.2, F0_d=0.5,
                                                t_renorm=0.3, n_renorm=6000, n_transient=400):
    '''
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Chaos', 'Forced Oscillations']
    function: "Largest Lyapunov exponent of the forced Duffing oscillator x'' + delta*x' + alpha*x + beta*x^3 = F0*cos(omega*t) via Benettin's tangent-space method. The non-autonomous state ODE (state [x, v], with explicit time entering through the forcing) and one variational vector delta obeying d(delta)/dt = J(x)*delta, where J = [[0, 1], [-alpha - 3*beta*x^2, -delta]] is the exact analytic Jacobian, are integrated jointly with scipy.integrate.solve_ivp over short windows of length t_renorm. After each window the tangent vector's stretch factor ||delta|| is accumulated as log(||delta||) and delta is renormalised to unit length. lambda_1 = (1/(N*t_renorm)) * sum_k log(||delta_k||). In the double-well chaotic regime (alpha<0) lambda_1 > 0 (sensitive dependence); in a strongly damped / weakly driven regime lambda_1 < 0 (orbit collapses to a periodic attractor). No closed form exists."
    y_as_x: []
    :param alpha_d: "Linear stiffness; alpha<0 gives the double-well (two-well) potential (default -1.0)"
    :param beta_d: "Nonlinear cubic stiffness (default 1.0)"
    :param delta_d: "Damping coefficient (default 0.3)"
    :param omega_d: "Driving angular frequency (default 1.2)"
    :param F0_d: "Driving amplitude (default 0.5)"
    :param t_renorm: "Time between Gram-Schmidt renormalisations (default 0.3)"
    :param n_renorm: "Number of renormalisation windows (default 6000)"
    :param n_transient: "Leading windows discarded as transient (default 400)"
    :return: "Largest Lyapunov exponent lambda_1 (1/time)"
    '''
    a, b, d, w, F = (float(alpha_d), float(beta_d), float(delta_d),
                     float(omega_d), float(F0_d))

    def rhs(t, y):
        x, v = y[0], y[1]
        dx = v
        dv = F * np.cos(w * t) - d * v - a * x - b * x ** 3
        # Tangent (variational) vector evolves under the exact Jacobian J(x).
        e0, e1 = y[2], y[3]
        de0 = e1
        de1 = -(a + 3.0 * b * x ** 2) * e0 - d * e1
        return [dx, dv, de0, de1]

    state = np.array([0.1, 0.0])
    tang = np.array([1.0, 0.0])
    log_sum = 0.0
    count = 0
    t0 = 0.0
    for k in range(n_renorm + n_transient):
        y0 = np.concatenate((state, tang))
        sol = integrate.solve_ivp(rhs, (t0, t0 + t_renorm), y0, method="RK45",
                                  rtol=1e-10, atol=1e-12)
        yf = sol.y[:, -1]
        state = yf[:2]
        e = yf[2:]
        norm = np.linalg.norm(e)
        tang = e / norm
        t0 += t_renorm                       # keep absolute time so the forcing phase is continuous
        if k >= n_transient:
            log_sum += np.log(norm)
            count += 1
    lam1 = log_sum / (count * t_renorm)
    return float(lam1)
    # check: double-well chaotic regime (alpha=-1, beta=1, delta=0.3, omega=1.2, F0=0.5) is a documented
    #        strange attractor -> lambda_1 > 0 (typically ~ 0.1-0.2). Strongly damped / weak drive
    #        (delta=0.8, F0=0.1) collapses to a periodic attractor -> lambda_1 < 0. Cross-check: the
    #        sum of both exponents must equal the average of trace(J) = -delta, so lambda_1 < delta in
    #        magnitude and a single positive ~0.1 with a more-negative partner (~-0.4) is consistent.
