def nonlinear_duffing_lyapunov_variational(delta_d=0.05, alpha_d=0.0, beta_d=1.0,
                                           gamma_d=7.5, omega_d=1.0, x0=0.5, v0=0.0,
                                           n_segments=3000, n_transient=200, d0=1e-8):
    '''
    domain: ['Computational Physics', 'Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Deterministic Chaos']
    function: "Largest Lyapunov exponent of the periodically DRIVEN Duffing oscillator x'' + delta*x' + alpha*x + beta*x^3 = gamma*cos(omega*t), computed HONESTLY by Benettin's variational method: scipy.integrate.solve_ivp integrates the nonlinear state (x, v) TOGETHER with the linearised tangent-space equation d/dt(dx, dv) = J(x,t).(dx, dv), where J is the instantaneous Jacobian [[0,1],[-(alpha+3 beta x^2), -delta]]. After every forcing period T=2*pi/omega the separation vector is renormalised to length d0 and ln(growth) accumulated; lambda1 = (1/(N*T)) sum ln(|delta|/d0). No closed form exists; positive lambda1 certifies the strange attractor."
    y_as_x: ['duffing_oscillator_derivatives']
    :param delta_d: "Linear damping coefficient delta (default 0.05, Ueda attractor)"
    :param alpha_d: "Linear stiffness alpha (default 0.0; use -1.0 for the two-well Holmes potential)"
    :param beta_d: "Cubic stiffness beta (default 1.0)"
    :param gamma_d: "Forcing amplitude gamma (default 7.5)"
    :param omega_d: "Forcing angular frequency omega (default 1.0)"
    :param x0: "Initial displacement x(0) (default 0.5)"
    :param v0: "Initial velocity v(0) (default 0.0)"
    :param n_segments: "Number of forcing periods over which the exponent is averaged (default 3000)"
    :param n_transient: "Number of forcing periods integrated before averaging, to settle on the attractor (default 200)"
    :param d0: "Renormalisation length of the tangent vector each period (default 1e-8)"
    :return: "Largest Lyapunov exponent lambda1 in inverse time units (float)"
    '''
    T = 2.0 * np.pi / omega_d

    def rhs(t, S):
        x, v, dx, dv = S
        f1 = v
        f2 = gamma_d * np.cos(omega_d * t) - delta_d * v - alpha_d * x - beta_d * x ** 3
        j21 = -alpha_d - 3.0 * beta_d * x ** 2          # d(f2)/dx
        return [f1, f2, dv, j21 * dx - delta_d * dv]    # tangent flow d/dt(dx,dv)=J.(dx,dv)

    S = [x0, v0, d0, 0.0]
    sol = integrate.solve_ivp(rhs, (0.0, n_transient * T), S, rtol=1e-9, atol=1e-11, method='RK45')
    S = list(sol.y[:, -1])
    nrm = np.hypot(S[2], S[3])
    S[2] *= d0 / nrm
    S[3] *= d0 / nrm

    lsum = 0.0
    t0 = 0.0
    for _ in range(n_segments):
        sol = integrate.solve_ivp(rhs, (t0, t0 + T), S, rtol=1e-9, atol=1e-11, method='RK45')
        Sf = list(sol.y[:, -1])
        t0 += T
        nrm = np.hypot(Sf[2], Sf[3])
        lsum += np.log(nrm / d0)
        Sf[2] *= d0 / nrm
        Sf[3] *= d0 / nrm
        S = Sf
    return float(lsum / (n_segments * T))
    # check: Ueda case (delta=0.05, alpha=0, beta=1, gamma=7.5, omega=1) -> lambda1 ~ 0.10 (>0, chaotic);
    #        Holmes two-well (delta=0.25, alpha=-1, beta=1, gamma=0.30, omega=1) -> lambda1 ~ 0.11.
    #        For a non-chaotic small-forcing case (e.g. gamma=0.1, alpha=1) lambda1 collapses toward <=0.
