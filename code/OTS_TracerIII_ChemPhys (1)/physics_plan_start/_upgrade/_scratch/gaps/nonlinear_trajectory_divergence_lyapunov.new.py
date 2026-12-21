def nonlinear_trajectory_divergence_lyapunov(system='lorenz', d0=1e-9, seg_time=0.9,
                                             n_segments=3000, n_transient=40,
                                             x0=1.0, y0=1.0, z0=1.0,
                                             sigma_lorenz=10.0, rho_lorenz=28.0, beta_lorenz=8.0 / 3.0,
                                             delta_d=0.05, alpha_d=0.0, beta_dcube=1.0,
                                             gamma_d=7.5, omega_d=1.0):
    '''
    domain: ['Computational Physics', 'Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Sensitive Dependence']
    function: "Largest Lyapunov exponent from DIRECT two-trajectory shadowing (no Jacobian): scipy.integrate.solve_ivp evolves a reference trajectory and a second trajectory launched a distance d0 away; after each segment the separation |delta| is measured, ln(|delta|/d0) accumulated, and the perturbed trajectory pulled back along the separation direction to length d0 (the Benettin two-orbit renormalisation). lambda1 = (1/(N*seg_time)) sum ln(|delta|/d0). This measures sensitive dependence operationally as the exponential divergence of nearby states, complementing variational methods. Supports the autonomous Lorenz flow and the non-autonomous driven Duffing oscillator x''+delta x'+alpha x+beta x^3 = gamma cos(omega t) (state augmented with time-phase). No closed form."
    y_as_x: ['lorenz_system_derivatives', 'duffing_oscillator_derivatives']
    :param system: "'lorenz' or 'duffing' selecting the dynamical system (default 'lorenz')"
    :param d0: "Initial/renormalised separation between the two trajectories (default 1e-9)"
    :param seg_time: "Integration time per segment before re-measuring separation (default 0.9)"
    :param n_segments: "Number of segments averaged (default 3000)"
    :param n_transient: "Segments evolved before averaging to land on the attractor (default 40)"
    :param x0: "Initial x / displacement (default 1.0)"
    :param y0: "Initial y / velocity for Lorenz (default 1.0; ignored for Duffing velocity which starts 0)"
    :param z0: "Initial z (Lorenz only, default 1.0)"
    :param sigma_lorenz: "Lorenz sigma (default 10.0)"
    :param rho_lorenz: "Lorenz rho (default 28.0)"
    :param beta_lorenz: "Lorenz beta (default 8/3)"
    :param delta_d: "Duffing damping delta (default 0.05)"
    :param alpha_d: "Duffing linear stiffness alpha (default 0.0)"
    :param beta_dcube: "Duffing cubic stiffness beta (default 1.0)"
    :param gamma_d: "Duffing forcing amplitude gamma (default 7.5)"
    :param omega_d: "Duffing forcing frequency omega (default 1.0)"
    :return: "Largest Lyapunov exponent lambda1 (float, inverse time units)"
    '''
    if system == 'lorenz':
        def rhs(t, S):
            x, y, z = S
            return [sigma_lorenz * (y - x), x * (rho_lorenz - z) - y, x * y - beta_lorenz * z]
        S = np.array([x0, y0, z0], dtype=float)
    elif system == 'duffing':
        def rhs(t, S):
            x, v = S
            return [v, gamma_d * np.cos(omega_d * t) - delta_d * v - alpha_d * x - beta_dcube * x ** 3]
        S = np.array([x0, 0.0], dtype=float)
    else:
        raise ValueError("system must be 'lorenz' or 'duffing'")

    t = 0.0
    # Burn-in the reference onto the attractor (driven system is non-autonomous -> keep wall-clock time).
    sol = integrate.solve_ivp(rhs, (t, t + n_transient * seg_time), S, rtol=1e-10, atol=1e-12, method='RK45')
    S = sol.y[:, -1]
    t += n_transient * seg_time

    pert = np.zeros_like(S)
    pert[0] = d0
    Sp = S + pert

    lsum = 0.0
    for _ in range(n_segments):
        s1 = integrate.solve_ivp(rhs, (t, t + seg_time), S, rtol=1e-10, atol=1e-12, method='RK45').y[:, -1]
        s2 = integrate.solve_ivp(rhs, (t, t + seg_time), Sp, rtol=1e-10, atol=1e-12, method='RK45').y[:, -1]
        t += seg_time
        d = np.linalg.norm(s2 - s1)
        lsum += np.log(d / d0)
        S = s1
        Sp = s1 + (s2 - s1) * (d0 / d)          # rescale separation back to d0, keep direction
    return float(lsum / (n_segments * seg_time))
    # check: Lorenz(10,28,8/3) -> lambda1 ~ 0.905 (matches the variational/QR spectrum top exponent);
    #        Ueda Duffing(delta=0.05,alpha=0,beta=1,gamma=7.5,omega=1) -> lambda1 ~ 0.10 (>0, chaotic).
