def qcd_alpha_s_two_loop_ode(Q_GeV, mu_ref_GeV=91.1876, alpha_s_ref=0.1179,
                             thresholds=None, rtol=1e-10):
    """
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Renormalization Group']
    function: "Strong coupling alpha_s(Q) obtained by NUMERICALLY INTEGRATING the two-loop renormalization-group ODE d(alpha_s)/d ln(mu^2) = -(b0*alpha_s^2 + b1*alpha_s^3) with scipy solve_ivp, NOT the truncated analytic Lambda_QCD formula. The MS-bar beta coefficients are b0 = (33 - 2*nf)/(12*pi) (= beta0/(4*pi), beta0 = 11 - 2*nf/3) and b1 = (153 - 19*nf)/(24*pi^2) (= beta1/(4*pi)^2, beta1 = 102 - 38*nf/3). The flow starts from the reference value alpha_s(mu_ref) and is integrated piecewise in ln(mu^2), changing the active flavour number nf by +-1 at each quark-mass threshold (continuous LO matching: alpha_s^(nf+-1) = alpha_s^(nf) at the threshold). Integrating up and down the energy axis correctly captures asymptotic freedom (alpha_s -> 0 as Q -> infinity) and the Landau-pole growth at low Q."
    y_as_x: ['qcd_running_coupling_one_loop', 'qcd_running_coupling_two_loop', 'qcd_lambda_from_alpha']
    :param Q_GeV: "Renormalization scale Q at which alpha_s is evaluated, in GeV"
    :param mu_ref_GeV: "Reference scale where alpha_s is known (default M_Z = 91.1876 GeV)"
    :param alpha_s_ref: "Value of alpha_s at mu_ref (default PDG world average alpha_s(M_Z) = 0.1179)"
    :param thresholds: "list of (mass_GeV, nf_below, nf_above) flavour thresholds; default uses (m_c=1.27, 3<->4) and (m_b=4.18, 4<->5) with nf=5 at M_Z"
    :param rtol: "relative tolerance passed to scipy.integrate.solve_ivp"
    :return: "alpha_s(Q) as a float (dimensionless)"
    """
    import numpy as np
    from scipy.integrate import solve_ivp

    if thresholds is None:
        # (threshold mass, nf just BELOW, nf just ABOVE)
        thresholds = [(1.27, 3, 4), (4.18, 4, 5)]
    thr = sorted(thresholds, key=lambda x: x[0])

    def nf_at(mu):
        # number of active flavours at scale mu given the ordered thresholds
        nf = thr[0][1]  # below the lowest threshold
        for mass, nf_below, nf_above in thr:
            if mu >= mass:
                nf = nf_above
        return nf

    def b0(nf):
        return (33.0 - 2.0 * nf) / (12.0 * np.pi)

    def b1(nf):
        return (153.0 - 19.0 * nf) / (24.0 * np.pi ** 2)

    def rhs(L, a, nf):
        # L = ln(mu^2); two-loop RG flow
        ai = a[0]
        return [-(b0(nf) * ai * ai + b1(nf) * ai * ai * ai)]

    # Build the ordered list of scales between mu_ref and Q, inserting any
    # threshold masses that lie strictly between them so nf is constant on
    # each sub-interval.
    mu0 = float(mu_ref_GeV)
    muQ = float(Q_GeV)
    lo, hi = (muQ, mu0) if muQ < mu0 else (mu0, muQ)
    crossings = sorted(mass for (mass, _, _) in thr if lo < mass < hi)
    # March from mu_ref toward Q so the integration direction follows the flow.
    if muQ <= mu0:
        nodes = [mu0] + crossings[::-1] + [muQ]
    else:
        nodes = [mu0] + crossings + [muQ]

    a_cur = float(alpha_s_ref)
    for i in range(len(nodes) - 1):
        mu_a = nodes[i]
        mu_b = nodes[i + 1]
        if mu_a == mu_b:
            continue
        # active flavours on the OPEN interval between the two nodes
        mu_mid = np.sqrt(mu_a * mu_b)
        nf = nf_at(mu_mid)
        sol = solve_ivp(rhs, [np.log(mu_a ** 2), np.log(mu_b ** 2)], [a_cur],
                        args=(nf,), rtol=rtol, atol=1e-13, dense_output=False)
        a_cur = float(sol.y[0, -1])
        # LO continuous matching across the threshold node (no discontinuity at 2 loops to this order)

    return a_cur
    # check: qcd_alpha_s_two_loop_ode(2.0) -> alpha_s(2 GeV) ~= 0.296 (run from M_Z=0.1179
    #        through the m_b=4.18 threshold with nf=5->4); matches PDG 2-loop world value
    #        ~0.30. qcd_alpha_s_two_loop_ode(91.1876) returns 0.1179 exactly (round-trip).
