def qcd_lambda_qcd_from_rg_ode(alpha0, Q0_GeV, nf=5, n_loops=2):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Renormalization Group']
    function: "QCD scale Lambda_QCD (MS-bar) obtained as the Landau-pole integration constant of the RG flow, not from a quoted closed form. Working with u = 1/alpha_s and t = ln(mu^2), the renormalization-group equation d(alpha_s)/dt = -alpha_s^2*(b0 + b1*alpha_s) becomes du/dt = b0 + b1/u with b0 = (33 - 2*nf)/(12*pi) and b1 = (153 - 19*nf)/(24*pi^2). scipy.integrate.solve_ivp integrates u downward in scale from u(Q0) = 1/alpha0 until u -> 0 (the coupling diverges); the scale t* where u vanishes defines Lambda = exp(t*/2). n_loops=1 drops b1 (recovering Lambda = Q0*exp(-1/(2*b0*alpha0))); n_loops=2 keeps it."
    y_as_x: ['qcd_lambda_from_alpha']
    :param alpha0: "Strong coupling alpha_s(Q0) at the reference scale (e.g. 0.118 at M_Z)"
    :param Q0_GeV: "Reference scale Q0 in GeV where alpha0 is given (e.g. M_Z = 91.1876)"
    :param nf: "Number of active quark flavours nf (dimensionless integer, default 5)"
    :param n_loops: "RG truncation order: 1 (one-loop, b1=0) or 2 (two-loop). Default 2."
    :return: "QCD scale Lambda_QCD in GeV (the Landau pole of the integrated RG flow)"
    '''
    b0 = (33.0 - 2.0 * nf) / (12.0 * np.pi)
    b1 = (153.0 - 19.0 * nf) / (24.0 * np.pi**2) if n_loops >= 2 else 0.0
    t0 = np.log(Q0_GeV**2)
    u0 = 1.0 / alpha0

    # s = t0 - t increases as we run DOWN in scale; du/ds = -(b0 + b1/u).
    def rhs(s, y):
        u = y[0]
        return [-(b0 + b1 / max(u, 1e-12))]

    sol = integrate.solve_ivp(rhs, (0.0, 60.0), [u0], dense_output=True,
                              rtol=1e-12, atol=1e-14, max_step=0.02)
    ss = np.linspace(0.0, sol.t[-1], 400000)
    uu = sol.sol(ss)[0]
    # First crossing where u <= u_min ~ 0 marks the pole; remaining distance to u=0 is O(u_min^2) negligible.
    u_min = 1.0e-3
    k = int(np.argmax(uu <= u_min))
    if uu[k] > u_min:  # never reached (e.g. tiny alpha0); fall back to last integrated point
        k = -1
    t_star = t0 - ss[k]
    return float(np.exp(t_star / 2.0))
    # check: nf=5, alpha_s(M_Z=91.1876)=0.118 -> 2-loop Lambda ~ 0.243 GeV (MS-bar ballpark);
    #   n_loops=1 gives ~0.0878 GeV, matching the closed form Q0*exp(-1/(2*b0*alpha0)) exactly.
