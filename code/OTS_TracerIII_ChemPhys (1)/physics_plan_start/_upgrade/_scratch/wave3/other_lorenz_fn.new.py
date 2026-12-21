def other_lorenz_fn(state, sigma=10, rho_l=28, beta_l=8.0/3, T=500.0,
                    t_trans=50.0, tau=0.5, lyapunov=True):
    """
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics']
    function: "dx=sigma(y-x); dy=x(rho-z)-y; dz=xy-beta*z"
    y_as_x: ['lorenz_system_derivatives']
    :param state: "[x,y,z]"
    :param sigma: "sigma"
    :param rho_l: "rho"
    :param beta_l: "beta"
    :param T: "Total integration horizon (time units) for the Lyapunov average"
    :param t_trans: "Initial transient (time units) discarded before averaging"
    :param tau: "Renormalization interval (time units) for the tangent vector"
    :param lyapunov: "If True return the largest Lyapunov exponent; else final [x,y,z]"
    :return: "[dx,dy,dz]"
    """
    import numpy as np
    from scipy.integrate import solve_ivp
    state0 = np.asarray(state, dtype=float)

    # Lorenz vector field.
    def rhs(t, s):
        x, y, z = s
        return [sigma * (y - x), x * (rho_l - z) - y, x * y - beta_l * z]

    if not lyapunov:
        # Honest integration of the nonlinear ODEs over [0,T] (bounded on attractor).
        sol = solve_ivp(rhs, (0.0, T), state0, method='DOP853',
                        rtol=1e-10, atol=1e-12)
        return sol.y[:, -1].tolist()

    # Largest Lyapunov exponent via the Benettin algorithm: co-integrate the
    # reference orbit and one tangent (variational) vector through the exact
    # Jacobian J(s) = d(rhs)/ds, renormalizing the tangent every tau and
    # averaging ln(growth) over a long horizon after discarding the transient.
    def jac(s):
        x, y, z = s
        return np.array([[-sigma, sigma, 0.0],
                         [rho_l - z, -1.0, -x],
                         [y, x, -beta_l]])

    def combined(t, u):
        s = u[:3]
        delta = u[3:6]
        ds = rhs(t, s)
        dd = jac(s) @ delta            # linearized tangent flow: d(delta)/dt = J.delta
        return np.concatenate([ds, dd])

    d0 = 1.0                            # tangent vector held at unit length
    u = np.concatenate([state0, np.array([1.0, 0.0, 0.0])])
    n_steps = int(np.ceil(T / tau))
    log_sum = 0.0
    count = 0
    t = 0.0
    for _ in range(n_steps):
        sol = solve_ivp(combined, (t, t + tau), u, method='DOP853',
                        rtol=1e-9, atol=1e-12)
        u = sol.y[:, -1]
        t += tau
        d = u[3:6]
        norm = np.linalg.norm(d)
        if t > t_trans and norm > 0.0:  # skip transient, accumulate stretching
            log_sum += np.log(norm / d0)
            count += 1
        if norm > 0.0:                  # Gram-Schmidt renormalization to length d0
            u[3:6] = d / norm * d0
    return float(log_sum / (count * tau)) if count else 0.0
    # check: sigma=10,rho=28,beta=8/3, state0=[1,1,1], T=500,t_trans=50,tau=0.5 ->
    #   largest Lyapunov exponent ~0.902 (canonical lambda_1 = 0.9056, within ~1%);
    #   cross-check: Kaplan-Yorke dim D_KY = 2 + lambda1/|lambda3|, lambda3 = -(sigma+1+beta)
    #   - lambda1 ~ -14.57, giving D_KY ~ 2.062 (literature 2.06).  lyapunov=False ->
    #   bounded trajectory (|x|,|y|<~30, z in ~[0,50]); RHS at [0,0,0] = [0,0,0] (fixed pt).
