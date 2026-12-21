def qcd_alpha_s_three_loop_threshold_running(Q_GeV, Q0_GeV=91.1876, alpha0=0.1179,
                                             thresholds_GeV=(4.18, 1.27),
                                             nf_high=5):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Renormalization Group']
    function: "Three-loop running of the strong coupling alpha_s(Q) obtained by INTEGRATING the full RGE mu^2 d(alpha_s)/d(mu^2) = -alpha_s^2*(b0 + b1*alpha_s + b2*alpha_s^2) with scipy.integrate.solve_ivp in t=ln(mu^2), with leading-order flavour-threshold matching (alpha_s continuous, nf -> nf-1 when crossing a quark-mass threshold downward). Coefficients in the alpha_s-direct convention: b0=beta0/(4*pi), b1=beta1/(4*pi)^2, b2=beta2/(4*pi)^3 with beta0=11-2*nf/3, beta1=102-38*nf/3, beta2=2857/2 - 5033/18*nf + 325/54*nf^2 (Tarasov-Vladimirov-Zharkov, MS-bar). Starting from alpha_s(Q0)=alpha0 with nf_high active flavours, the routine integrates piecewise between thresholds, decrementing nf and restarting the ODE at each crossing. No truncated Lambda expansion is used; the nonlinear ODE is carried through directly."
    y_as_x: []
    :param Q_GeV: "Target scale Q in GeV"
    :param Q0_GeV: "Reference scale Q0 in GeV (default M_Z=91.1876)"
    :param alpha0: "alpha_s(Q0) at the reference scale (default 0.1179 at M_Z, PDG 2024)"
    :param thresholds_GeV: "Descending tuple of quark-mass thresholds in GeV crossed below Q0 (default b=4.18, c=1.27 GeV); flavours decrement by one at each"
    :param nf_high: "Number of active flavours at and above Q0 (default 5 at M_Z)"
    :return: "Strong coupling alpha_s(Q) (dimensionless)"
    '''
    def make_beta(nf):
        beta0 = 11.0 - 2.0 * nf / 3.0
        beta1 = 102.0 - 38.0 * nf / 3.0
        beta2 = 2857.0 / 2.0 - 5033.0 / 18.0 * nf + 325.0 / 54.0 * nf ** 2
        fp = 4.0 * np.pi
        b0, b1, b2 = beta0 / fp, beta1 / fp ** 2, beta2 / fp ** 3

        def rhs(t, a):
            x = a[0]
            return [-x * x * (b0 + b1 * x + b2 * x * x)]
        return rhs

    t_start = np.log(Q0_GeV ** 2)
    t_end = np.log(Q_GeV ** 2)
    # Build the ordered list of threshold t-values strictly between start and end (downward only).
    thr = sorted([np.log(q ** 2) for q in thresholds_GeV], reverse=True)
    a_cur = float(alpha0)
    nf = int(nf_high)
    t_cur = t_start
    going_down = t_end < t_start

    if going_down:
        segment_ends = [t for t in thr if t_end < t < t_start] + [t_end]
        for t_next in segment_ends:
            sol = integrate.solve_ivp(make_beta(nf), (t_cur, t_next), [a_cur],
                                      rtol=1e-11, atol=1e-13, dense_output=True)
            a_cur = float(sol.y[0, -1])
            t_cur = t_next
            if t_next != t_end:
                nf -= 1   # LO matching: alpha_s continuous, one fewer active flavour below threshold
    else:
        # running upward: nf stays nf_high (no higher thresholds passed by default)
        sol = integrate.solve_ivp(make_beta(nf), (t_cur, t_end), [a_cur],
                                  rtol=1e-11, atol=1e-13, dense_output=True)
        a_cur = float(sol.y[0, -1])
    return a_cur
    # check: alpha_s(M_Z=91.1876)=0.1179, nf=5 -> running UP to Q=200 GeV gives ~0.106-0.107.
    #   Running DOWN to Q=1.5 GeV (crossing b at 4.18 -> nf=4, then near c) gives ~0.34-0.36
    #   (alpha_s grows toward low scale; threshold matching keeps alpha_s continuous). At Q=Q0
    #   the routine returns exactly alpha0. Three-loop term shifts the two-loop result by <~1%.
