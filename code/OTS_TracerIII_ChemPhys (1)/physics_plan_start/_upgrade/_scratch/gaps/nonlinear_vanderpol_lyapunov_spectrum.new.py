def nonlinear_vanderpol_lyapunov_spectrum(mu_vdp=1.0, t_transient=50.0,
                                          t_total=2000.0, n_renorm_steps=20000,
                                          seed=0):
    '''
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Limit Cycles']
    function: "Full Lyapunov spectrum (lambda_1 >= lambda_2) of the unforced van der Pol oscillator x'' - mu(1-x^2)x' + x = 0 by the Benettin algorithm with Gram-Schmidt (QR) reorthonormalisation. The 2D flow (x, v) is integrated by solve_ivp together with a 2x2 fundamental tangent matrix Phi' = J(x(t)) Phi, where J is the analytic Jacobian; over many short intervals Phi(dt) is QR-decomposed, the log of |R_ii| accumulated per direction, and Q carried forward as the new orthonormal frame. lambda_i = (1/T) sum ln|R_ii|. For a stable LIMIT CYCLE the spectrum is verifiably (0, negative): the neutral direction ALONG the cycle gives lambda_1 ~ 0 and the transverse contraction gives lambda_2 < 0, with lambda_1 + lambda_2 equal to the time-averaged divergence <tr J> = <mu(1-x^2)>. No chaos and no closed form; the structure emerges from genuine tangent-space integration."
    y_as_x: []
    :param mu_vdp: "Nonlinearity / damping parameter mu (default 1.0)"
    :param t_transient: "Time integrated before measuring to settle on the limit cycle (default 50.0)"
    :param t_total: "Total measurement time for the log-stretch averages (default 2000.0)"
    :param n_renorm_steps: "Number of QR-renormalisation intervals; dt = t_total/n (default 20000)"
    :param seed: "RNG seed for the initial tangent frame (default 0)"
    :return: "List [lambda_1, lambda_2] sorted descending, in 1/time units (floats)"
    '''
    mu = float(mu_vdp)

    def flow(t, s):
        x, v = s
        return [v, mu * (1.0 - x ** 2) * v - x]

    def jac(s):
        x, v = s
        # d/ds of (v ; mu(1-x^2)v - x)
        return np.array([[0.0,                       1.0],
                         [-2.0 * mu * x * v - 1.0,    mu * (1.0 - x ** 2)]])

    def state_tangent(t, ww):
        s = ww[:2]
        Phi = ww[2:].reshape(2, 2)
        ds = flow(t, s)
        dPhi = jac(s) @ Phi
        return np.concatenate([np.asarray(ds), dPhi.reshape(-1)])

    # Settle onto the limit cycle.
    s0 = np.array([2.0, 0.0])
    sol0 = integrate.solve_ivp(flow, (0.0, t_transient), s0,
                               method="RK45", rtol=1e-10, atol=1e-12)
    s = sol0.y[:, -1].copy()

    rng = np.random.default_rng(seed)
    Q, _ = np.linalg.qr(rng.standard_normal((2, 2)))  # orthonormal initial frame

    dt = t_total / n_renorm_steps
    log_sums = np.zeros(2)
    for _ in range(n_renorm_steps):
        ww0 = np.concatenate([s, Q.reshape(-1)])
        sol = integrate.solve_ivp(state_tangent, (0.0, dt), ww0,
                                  method="RK45", rtol=1e-10, atol=1e-12)
        wf = sol.y[:, -1]
        s = wf[:2]
        Phi = wf[2:].reshape(2, 2)
        Qn, Rn = np.linalg.qr(Phi)
        # fix sign so diagonal of R is positive (well-defined growth factors)
        signs = np.sign(np.diag(Rn))
        signs[signs == 0] = 1.0
        Qn = Qn * signs
        Rn = (Rn.T * signs).T
        log_sums += np.log(np.abs(np.diag(Rn)))
        Q = Qn
    lams = np.sort(log_sums / (n_renorm_steps * dt))[::-1]
    return [float(lams[0]), float(lams[1])]
    # check: mu=1 -> spectrum ~ (0, negative). lambda_1 ~ 0 (|lambda_1|<0.02, neutral along-cycle
    #        direction), lambda_2 < 0 (transverse contraction, ~ -0.05..-0.5). Their SUM equals
    #        the time-averaged divergence <mu(1-x^2)> which is negative on the van der Pol cycle.
