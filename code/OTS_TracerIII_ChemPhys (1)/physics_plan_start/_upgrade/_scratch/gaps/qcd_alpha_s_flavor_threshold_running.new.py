def qcd_alpha_s_flavor_threshold_running(Q_GeV, alpha_MZ=0.118, MZ_GeV=91.1876,
                                         m_b_GeV=4.18, m_c_GeV=1.27):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Renormalization Group']
    function: "Strong coupling alpha_s(Q) run from M_Z down to a low scale Q with FLAVOUR-THRESHOLD MATCHING. The two-loop RG ODE d(alpha_s)/dt = -alpha_s^2*(b0(nf) + b1(nf)*alpha_s), t = ln(mu^2), b0 = (33-2*nf)/(12*pi), b1 = (153-19*nf)/(24*pi^2), is integrated piecewise with scipy.integrate.solve_ivp: nf=5 above m_b, nf=4 between m_c and m_b, nf=3 below m_c. At each quark-mass threshold the coupling is continuous (leading-order matching alpha_s^{(nf-1)}(m) = alpha_s^{(nf)}(m)) and nf changes, so the running slope changes discretely. This piecewise ODE with matching is exactly where simple single-nf closed forms fail."
    y_as_x: ['qcd_running_coupling_two_loop']
    :param Q_GeV: "Target scale Q in GeV (0 < Q <= M_Z); thresholds at m_c, m_b handle nf changes"
    :param alpha_MZ: "alpha_s(M_Z) reference value (default 0.118)"
    :param MZ_GeV: "Z-boson mass / reference scale in GeV (default 91.1876)"
    :param m_b_GeV: "b-quark (MS-bar) mass threshold in GeV (default 4.18); nf 5<->4"
    :param m_c_GeV: "c-quark (MS-bar) mass threshold in GeV (default 1.27); nf 4<->3"
    :return: "Strong coupling alpha_s(Q) (dimensionless) with proper flavour matching"
    '''
    def run_segment(a_start, mu_start, mu_end, nf):
        b0 = (33.0 - 2.0 * nf) / (12.0 * np.pi)
        b1 = (153.0 - 19.0 * nf) / (24.0 * np.pi**2)

        def rhs(t, y):
            a = y[0]
            return [-a**2 * (b0 + b1 * a)]

        sol = integrate.solve_ivp(rhs, (np.log(mu_start**2), np.log(mu_end**2)),
                                  [a_start], rtol=1e-11, atol=1e-14, dense_output=True)
        return float(sol.y[0, -1])

    # Build the ordered list of scales from M_Z down to Q, stopping at any crossed threshold.
    a = alpha_MZ
    mu = MZ_GeV
    nf = 5
    # cross b threshold (nf 5 -> 4)
    if Q_GeV < m_b_GeV < mu:
        a = run_segment(a, mu, m_b_GeV, 5)
        mu, nf = m_b_GeV, 4
    # cross c threshold (nf 4 -> 3)
    if Q_GeV < m_c_GeV < mu:
        a = run_segment(a, mu, m_c_GeV, nf)
        mu, nf = m_c_GeV, 3
    # final segment to Q at the current active flavour number
    a = run_segment(a, mu, Q_GeV, nf)
    return a
    # check: alpha_s(M_Z)=0.118 input -> alpha_s(M_Z) returns 0.118; alpha_s(m_tau=1.777 GeV) ~ 0.32-0.33
    #   (PDG world value ~0.31-0.33); alpha_s(5 GeV) ~ 0.21. Coupling grows toward the IR. nf steps down at m_b, m_c.
