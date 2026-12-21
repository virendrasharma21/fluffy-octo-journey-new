def nonlinear_lorenz_max_lyapunov(sigma=10.0, rho=28.0, beta=2.6666666666666665,
                                  t_total=200.0, dt=0.5, t_transient=20.0):
    '''
    domain: ['Computational Physics']
    subdomain: ['Nonlinear Dynamics', 'Chaos']
    function: "Largest Lyapunov exponent of the Lorenz system dx/dt=sigma(y-x), dy/dt=x(rho-z)-y, dz/dt=xy-beta z, computed by co-integrating the 3 state ODEs together with the linearised tangent-space (variational) ODEs dv/dt = J(x,y,z) v and applying the Benettin renormalisation algorithm: over successive intervals of length dt the tangent vector is evolved with scipy.integrate.solve_ivp, its growth factor ln|v|/dt is accumulated, and v is renormalised to unit length. The exponent has no closed form; lambda_max = (1/T) sum ln(|v_k|) is the time-averaged exponential separation rate. A positive value certifies deterministic chaos."
    y_as_x: ['lyapunov_exponent_logistic', 'lorenz_system_derivatives']
    :param sigma: "Prandtl number sigma (default 10)"
    :param rho: "Rayleigh number rho (default 28, chaotic regime)"
    :param beta: "Geometric factor beta (default 8/3)"
    :param t_total: "Total integration time after transient, in Lorenz time units (default 200)"
    :param dt: "Benettin renormalisation interval (default 0.5)"
    :param t_transient: "Initial settling time discarded before averaging (default 20)"
    :return: "Largest Lyapunov exponent lambda_max (1/time); ~0.9056 for the classic parameters"
    '''
    import numpy as _np
    from scipy import integrate as _integ

    def jac(state):
        x, y, z = state
        return _np.array([[-sigma, sigma, 0.0],
                          [rho - z, -1.0, -x],
                          [y, x, -beta]])

    def rhs(t, w):
        x, y, z = w[0], w[1], w[2]
        v = w[3:6]
        dstate = [sigma * (y - x), x * (rho - z) - y, x * y - beta * z]
        dv = jac((x, y, z)) @ v
        return _np.concatenate([dstate, dv])

    # Settle onto the attractor first.
    s0 = _integ.solve_ivp(lambda t, s: [sigma*(s[1]-s[0]), s[0]*(rho-s[2])-s[1], s[0]*s[1]-beta*s[2]],
                          (0.0, t_transient), [1.0, 1.0, 1.0], rtol=1e-10, atol=1e-12)
    state = s0.y[:, -1].copy()

    v = _np.array([1.0, 0.0, 0.0])
    v /= _np.linalg.norm(v)
    n_steps = int(round(t_total / dt))
    log_sum = 0.0
    for _ in range(n_steps):
        w0 = _np.concatenate([state, v])
        sol = _integ.solve_ivp(rhs, (0.0, dt), w0, rtol=1e-10, atol=1e-12)
        wf = sol.y[:, -1]
        state = wf[0:3]
        v = wf[3:6]
        norm = _np.linalg.norm(v)
        log_sum += _np.log(norm)
        v = v / norm                      # Benettin renormalisation
    return float(log_sum / (n_steps * dt))
    # check: sigma=10, rho=28, beta=8/3 -> lambda_max ~ 0.9056 (Wolf et al. 1985 benchmark);
    #   positive => chaos. Sum of all three exponents must equal trace(J) = -(sigma+1+beta) = -13.667.
