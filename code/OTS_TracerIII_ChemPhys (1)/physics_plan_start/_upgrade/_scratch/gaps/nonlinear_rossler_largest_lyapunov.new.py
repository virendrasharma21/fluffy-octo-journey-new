def nonlinear_rossler_largest_lyapunov(state=(1.0, 1.0, 1.0), a_r=0.2, b_r=0.2, c_r=5.7,
                                       T=2000.0, t_trans=200.0, tau=1.0):
    '''
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Chaos', 'Deterministic Chaos']
    function: "Largest Lyapunov exponent lambda_1 of the Rossler attractor dx/dt=-y-z, dy/dt=x+a*y, dz/dt=b+z*(x-c) via the Benettin algorithm: co-integrate the reference orbit and ONE tangent vector under the linearized flow d(delta)/dt = J(s).delta using the exact Jacobian J(s), renormalizing the tangent vector to unit length every tau and averaging ln(growth)/tau over a long horizon after the transient. The Rossler flow is only weakly chaotic (lambda_1 << the Lorenz value), so a long horizon is required; there is no closed form."
    y_as_x: ['rossler_attractor']
    :param state: "Initial condition [x, y, z] (default [1,1,1])"
    :param a_r: "Parameter a (default 0.2)"
    :param b_r: "Parameter b (default 0.2)"
    :param c_r: "Parameter c (default 5.7, canonical chaotic regime)"
    :param T: "Total integration horizon in time units (default 2000)"
    :param t_trans: "Initial transient discarded before averaging (default 200)"
    :param tau: "Tangent-vector renormalization interval in time units (default 1.0)"
    :return: "Largest Lyapunov exponent lambda_1 (1/time) as a float"
    '''
    import numpy as np
    from scipy.integrate import solve_ivp

    s0 = np.asarray(state, dtype=float)

    def rhs(s):
        x, y, z = s
        return np.array([-y - z, x + a_r * y, b_r + z * (x - c_r)])

    def jac(s):
        # Exact Jacobian d(rhs)/ds of the Rossler vector field.
        x, y, z = s
        return np.array([[0.0, -1.0, -1.0],
                         [1.0, a_r, 0.0],
                         [z, 0.0, x - c_r]])

    def combined(t, u):
        s = u[:3]
        delta = u[3:6]
        return np.concatenate([rhs(s), jac(s) @ delta])

    u = np.concatenate([s0, np.array([1.0, 0.0, 0.0])])
    n_steps = int(np.ceil(T / tau))
    log_sum = 0.0
    count = 0
    t = 0.0
    for _ in range(n_steps):
        sol = solve_ivp(combined, (t, t + tau), u, method='DOP853',
                        rtol=1e-9, atol=1e-12)
        u = sol.y[:, -1]
        t += tau
        norm = np.linalg.norm(u[3:6])
        if t > t_trans and norm > 0.0:
            log_sum += np.log(norm)            # tangent started at unit length
            count += 1
        if norm > 0.0:
            u[3:6] = u[3:6] / norm             # renormalize tangent to unit length
    return float(log_sum / (count * tau)) if count else 0.0
    # check: defaults (a=b=0.2, c=5.7) -> lambda_1 ~ 0.07-0.08 (literature canonical ~0.0714);
    #   strictly POSITIVE => sensitive dependence / chaos, and MUCH smaller than the Lorenz
    #   lambda_1 ~ 0.906 (Rossler is weakly chaotic). c=2.0 (non-chaotic limit cycle) -> lambda_1 ~ 0.
