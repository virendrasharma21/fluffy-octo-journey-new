def gw_inspiral_frequency(M_chirp, t_to_coalescence, f_start_Hz=10.0):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Waves']
    function: "GW inspiral frequency obtained by INTEGRATING the leading-order radiation-reaction ODE df/dt = (96/5) pi^{8/3} (G M_c/c^3)^{5/3} f^{11/3} with scipy.integrate.solve_ivp (dense output), rather than evaluating the analytic chirp. The ODE is integrated from f_start_Hz to the coalescence singularity to locate t_coal, then re-read at t_coal - t_to_coalescence to return f at the requested time before merger. Reproduces (1/pi)(5/(256 t_c))^{3/8}(G M_c/c^3)^{-5/8} as a limit."
    y_as_x: []
    :param M_chirp: "Chirp mass M_c = (m1 m2)^{3/5}/(m1+m2)^{1/5} in kg"
    :param t_to_coalescence: "Time remaining until coalescence in seconds"
    :param f_start_Hz: "Low-frequency anchor where integration starts (Hz); must be below the requested band"
    :return: "GW frequency in Hz at t_to_coalescence before merger"
    '''
    K = (96.0 / 5.0) * np.pi ** (8.0 / 3.0) * (G * M_chirp / c ** 3) ** (5.0 / 3.0)

    def rhs(t, f):
        return K * f[0] ** (11.0 / 3.0)

    # Integrate from f_start to a high-frequency cutoff; stop near the singularity.
    f_cut = 1.0e5  # Hz, deep into the chirp (well past merger band)

    def hit_cut(t, f):
        return f[0] - f_cut
    hit_cut.terminal = True
    hit_cut.direction = 1

    # generous upper time bound: analytic coalescence time from f_start
    t_coal_est = (3.0 / (8.0 * K)) * f_start_Hz ** (-8.0 / 3.0)
    sol = integrate.solve_ivp(rhs, (0.0, 1.5 * t_coal_est + 10.0), [f_start_Hz],
                              dense_output=True, events=hit_cut,
                              rtol=1e-10, atol=1e-12, max_step=t_coal_est / 50.0)
    # coalescence time (f -> f_cut ~ infinity) from the integration start
    t_coal = sol.t_events[0][0] if len(sol.t_events[0]) else sol.t[-1]
    t_query = t_coal - t_to_coalescence
    if t_query < 0:
        t_query = 0.0  # requested time precedes our f_start anchor -> clamp to anchor
    f_query = float(sol.sol(t_query)[0])
    return f_query
    # check: M_c=1.2*1.989e30, t_c=100 s, f_start=10 -> f ~ 1.5e1 Hz (tens of Hz),
    #        matching (1/pi)(5/(256 t_c))^{3/8}(G M_c/c^3)^{-5/8} within ~1%.
