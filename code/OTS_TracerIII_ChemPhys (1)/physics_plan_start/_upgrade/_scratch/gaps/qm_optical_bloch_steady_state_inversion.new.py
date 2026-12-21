def qm_optical_bloch_steady_state_inversion(rabi_freq, detuning, gamma_decay,
                                            t_max_factor=60.0, n_eval=4000):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Open Quantum Systems', 'Optical Bloch Equations', 'Resonance Fluorescence']
    function: "Integrates the optical-Bloch / Lindblad master equation for a driven two-level atom in the rotating frame to its steady state. Using the real Bloch-vector components u = 2 Re(rho_ge), v = 2 Im(rho_ge), w = rho_ee - rho_gg, the Lindblad equation d(rho)/dt = -i/hbar [H, rho] + L_decay[rho] reduces to du/dt = delta*v - (gamma/2)*u ; dv/dt = -delta*u - (gamma/2)*v - Omega*w ; dw/dt = Omega*v - gamma*(w + 1), where Omega is the Rabi frequency, delta the detuning and gamma the spontaneous-emission rate. The coupled ODE system is integrated with scipy.integrate.solve_ivp (RK45) from the ground state until steady state, and the steady-state inversion w_ss and excited-state population rho_ee = (1 + w)/2 are returned together with the steady coherences. No algebra is used for the trajectory; only the converged numbers are read off."
    y_as_x: []
    :param rabi_freq: "On-resonance Rabi frequency Omega (rad/s)"
    :param detuning: "Laser detuning delta = omega_L - omega_0 (rad/s)"
    :param gamma_decay: "Spontaneous-emission / decay rate gamma (1/s)"
    :param t_max_factor: "Integration horizon in units of 1/gamma (default 60)"
    :param n_eval: "Number of evaluation points (default 4000)"
    :return: "dict with 'w_steady' (inversion), 'rho_ee' (excited population), 'u_steady', 'v_steady'"
    '''
    Omega = float(rabi_freq)
    delta = float(detuning)
    gamma = float(gamma_decay)

    def rhs(t, y):
        u, v, w = y
        du = delta * v - 0.5 * gamma * u
        dv = -delta * u - 0.5 * gamma * v - Omega * w
        dw = Omega * v - gamma * (w + 1.0)
        return [du, dv, dw]

    t_end = t_max_factor / gamma
    t_eval = np.linspace(0.0, t_end, n_eval)
    sol = integrate.solve_ivp(rhs, (0.0, t_end), [0.0, 0.0, -1.0], method="RK45",
                              t_eval=t_eval, rtol=1e-11, atol=1e-13)
    u_ss, v_ss, w_ss = sol.y[0, -1], sol.y[1, -1], sol.y[2, -1]
    rho_ee = 0.5 * (1.0 + w_ss)
    return {
        "w_steady": float(w_ss),
        "rho_ee": float(rho_ee),
        "u_steady": float(u_ss),
        "v_steady": float(v_ss),
    }
    # check: analytic steady state w_ss = -(1 + (2 delta/gamma)^2) / (1 + (2 delta/gamma)^2 + 2 (Omega/gamma)^2),
    #        equivalently rho_ee = (Omega^2/4) / (delta^2 + gamma^2/4 + Omega^2/2).
    #        On resonance (delta=0) with Omega=gamma: w_ss = -1/(1+2*1) = -1/3 -> rho_ee = 1/3.
    #        Strong saturation Omega>>gamma,delta -> rho_ee -> 1/2 (w_ss -> 0).
