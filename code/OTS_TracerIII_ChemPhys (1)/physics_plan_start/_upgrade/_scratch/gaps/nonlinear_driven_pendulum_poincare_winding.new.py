def nonlinear_driven_pendulum_poincare_winding(omega0=1.0, gamma_damp=0.5, F_drive=1.5,
                                               omega_drive=2.0 / 3.0, theta0=0.0, omega_ic=0.0,
                                               n_drive_periods=400, n_transient=100,
                                               n_per_period=400):
    '''
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Chaos', 'Driven Damped Pendulum']
    function: "Stroboscopic Poincare section of the driven-damped nonlinear pendulum theta'' + gamma*theta' + omega0^2*sin(theta) = F*cos(omega_drive*t). The full nonlinear ODE is integrated with scipy.integrate.solve_ivp (Dormand-Prince RK45, dense output) over n_drive_periods forcing cycles; after discarding n_transient transient cycles the angle is sampled once per forcing period T = 2*pi/omega_drive (stroboscopically) and wrapped to (-pi, pi]. The function returns the Poincare points (theta, theta_dot) sampled at phase 0 of the drive plus the rotation (winding) number nu = mean per-period net advance of theta in units of 2*pi (0 for librating motion, non-zero for running/rotating solutions). No closed form exists; period-1 motion gives a single repeated Poincare point, period-doubled motion gives a small finite set, and chaos fills a strange-attractor cloud."
    y_as_x: []
    :param omega0: "Natural (small-amplitude) angular frequency sqrt(g/L) in rad/s (default 1.0)"
    :param gamma_damp: "Linear damping coefficient (1/s) on theta_dot (default 0.5)"
    :param F_drive: "Driving torque amplitude (rad/s^2) (default 1.5)"
    :param omega_drive: "Driving angular frequency in rad/s (default 2/3)"
    :param theta0: "Initial angle in rad (default 0.0)"
    :param omega_ic: "Initial angular velocity in rad/s (default 0.0)"
    :param n_drive_periods: "Total number of forcing periods to integrate (default 400)"
    :param n_transient: "Number of leading forcing periods discarded as transient (default 100)"
    :param n_per_period: "Internal integration samples per forcing period for dense sampling accuracy (default 400)"
    :return: "dict with 'poincare_theta' (list), 'poincare_omega' (list), 'winding_number' (float), 'n_points' (int)"
    '''
    T_drive = 2.0 * np.pi / omega_drive
    t_end = n_drive_periods * T_drive

    def rhs(t, y):
        th, om = y
        return [om, F_drive * np.cos(omega_drive * t) - gamma_damp * om - omega0 ** 2 * np.sin(th)]

    # Sample exactly at the start of every forcing period (phase 0) => stroboscopic Poincare map.
    t_eval = np.array([k * T_drive for k in range(n_drive_periods + 1)])
    sol = integrate.solve_ivp(rhs, (0.0, t_end), [theta0, omega_ic], method="RK45",
                              t_eval=t_eval, rtol=1e-10, atol=1e-12, max_step=T_drive / n_per_period)
    th_strobe = sol.y[0, n_transient:]
    om_strobe = sol.y[1, n_transient:]
    # Wrap angle to (-pi, pi] for the section coordinate.
    th_wrapped = (th_strobe + np.pi) % (2.0 * np.pi) - np.pi
    # Rotation (winding) number: mean NET angle advance per drive period, in units of 2*pi.
    # = 0 for librating (oscillatory) motion, +-integer-ish for running/rotating solutions.
    if th_strobe.size >= 2:
        winding = float(np.mean(np.diff(th_strobe)) / (2.0 * np.pi))
    else:
        winding = 0.0
    return {
        "poincare_theta": [float(v) for v in th_wrapped],
        "poincare_omega": [float(v) for v in om_strobe],
        "winding_number": winding,
        "n_points": int(th_wrapped.size),
    }
    # check: in the periodic (non-chaotic) regime F=0.5 (omega0=1,gamma=0.5,omega_drive=2/3) the
    #        strobed map collapses to a SINGLE fixed point -> std(poincare_theta) ~ 0 (< 1e-3) and the
    #        pendulum librates so winding_number ~ 0 (no net rotation per drive period). With the chaotic
    #        F=1.5 default the section is a strange-attractor cloud -> std(poincare_theta) is O(1)
    #        (> 0.3). Cross-check: the linearised steady amplitude
    #        A = F/sqrt((omega0^2-omega_drive^2)^2+(gamma*omega_drive)^2) ~ 0.83 rad for F=0.5 keeps
    #        motion in the small-libration basin (no rotations).
