def nonlinear_lyapunov_duffing_variational(system="duffing", params=None, y0=None,
                                           T=4000.0, dt_renorm=0.1, transient=300.0,
                                           rtol=1e-9):
    """
    domain: ['Nonlinear Dynamics']
    subdomain: ['Chaos', 'Lyapunov Exponents']
    function: "Largest Lyapunov exponent of a driven nonlinear oscillator (Duffing or van der Pol) computed by the variational / tangent-space method (Benettin-Wolf algorithm). The state ODE x'' = a(t,x,x') and the LINEARIZED variational ODE delta x'' = (da/dx) delta x + (da/dx') delta x' are co-integrated with scipy.integrate.solve_ivp; the tangent vector is re-normalized (1-D Gram-Schmidt / QR) every dt_renorm and the logarithm of its stretching factor is accumulated, giving lambda_max = (1/T) * sum ln|delta(t_k)|/|delta(t_{k-1})|. For the Duffing equation x'' + delta*x' + alpha*x + beta*x^3 = gamma*cos(omega*t) the Jacobian entries are da/dx = -alpha - 3*beta*x^2 and da/dx' = -delta; for the unforced van der Pol oscillator x'' - mu*(1-x^2)*x' + x = 0 they are da/dx = -2*mu*x*x' - 1 and da/dx' = mu*(1-x^2). A positive return value certifies sensitive dependence (chaos); a value ~0 is a limit cycle, and a negative value a damped/periodic attractor."
    y_as_x: ['duffing_oscillator_derivatives', 'van_der_pol_oscillator_derivatives', 'lyapunov_exponent_logistic']
    :param system: "'duffing' or 'vanderpol' -- selects the nonlinear oscillator and its analytic Jacobian"
    :param params: "dict of parameters; Duffing keys delta,alpha,beta,gamma,omega (default 0.3,-1,1,0.5,1.2 = classic chaotic set), van der Pol key mu (default 1.0)"
    :param y0: "initial [x, x'] (default [0.5, 0.0]); the tangent vector is auto-initialized to [1,0] and normalized"
    :param T: "total averaging time after the transient is discarded (dimensionless time units)"
    :param dt_renorm: "time between successive tangent-vector renormalizations"
    :param transient: "initial time integrated and discarded so the trajectory settles onto the attractor"
    :param rtol: "relative tolerance for scipy.integrate.solve_ivp"
    :return: "largest Lyapunov exponent lambda_max (float, units of 1/time)"
    """
    import numpy as np
    from scipy.integrate import solve_ivp

    if system == "duffing":
        p = {"delta": 0.3, "alpha": -1.0, "beta": 1.0, "gamma": 0.5, "omega": 1.2}
        if params:
            p.update(params)
        d, al, be, ga, om = p["delta"], p["alpha"], p["beta"], p["gamma"], p["omega"]

        def accel(t, x, v):
            return -d * v - al * x - be * x ** 3 + ga * np.cos(om * t)

        def jac(t, x, v):
            # (da/dx, da/dv)
            return (-al - 3.0 * be * x ** 2, -d)

    elif system == "vanderpol":
        p = {"mu": 1.0}
        if params:
            p.update(params)
        mu = p["mu"]

        def accel(t, x, v):
            return mu * (1.0 - x ** 2) * v - x

        def jac(t, x, v):
            return (-2.0 * mu * x * v - 1.0, mu * (1.0 - x ** 2))

    else:
        raise ValueError("system must be 'duffing' or 'vanderpol'")

    if y0 is None:
        y0 = [0.5, 0.0]

    def rhs(t, Y):
        x, v, dx, dv = Y
        da_dx, da_dv = jac(t, x, v)
        return [v, accel(t, x, v), dv, da_dv * dv + da_dx * dx]

    # state + tangent; tangent starts along x-axis
    Y = [float(y0[0]), float(y0[1]), 1.0, 0.0]

    # Discard transient so we land on the attractor, then renormalize the tangent.
    sol = solve_ivp(rhs, [0.0, transient], Y, rtol=rtol, atol=1e-12)
    Y = sol.y[:, -1].tolist()
    nrm = np.hypot(Y[2], Y[3])
    Y[2] /= nrm
    Y[3] /= nrm

    t = transient
    nsteps = int(round(T / dt_renorm))
    S = 0.0
    for _ in range(nsteps):
        sol = solve_ivp(rhs, [t, t + dt_renorm], Y, rtol=rtol, atol=1e-12)
        Y = sol.y[:, -1].tolist()
        d_stretch = np.hypot(Y[2], Y[3])          # growth of the tangent over this window
        S += np.log(d_stretch)
        Y[2] /= d_stretch                          # 1-D Gram-Schmidt renormalization
        Y[3] /= d_stretch
        t += dt_renorm

    return S / (nsteps * dt_renorm)
    # check: system='duffing' (delta=0.3, alpha=-1, beta=1, gamma=0.5, omega=1.2) -> lambda_max
    #   ~= +0.10 (positive => chaotic strange attractor, well-documented value ~0.1 for this set);
    #   system='vanderpol' (mu=1) -> lambda_max ~= 0 (limit cycle, largest exponent vanishes).
