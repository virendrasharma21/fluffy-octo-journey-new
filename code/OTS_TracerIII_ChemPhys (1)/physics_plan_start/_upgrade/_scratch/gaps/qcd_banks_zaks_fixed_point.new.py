def qcd_banks_zaks_fixed_point(nf, N_colors=3, alpha_uv=0.05):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Renormalization Group']
    function: "Banks-Zaks infrared (Caswell-Banks-Zaks) fixed point of SU(N) gauge theory with nf fundamental Dirac flavours, from the two-loop beta function. With the RGE mu^2 d(alpha_s)/d(mu^2) = beta(alpha) = -(b0*alpha^2 + b1*alpha^3), b0 = (33 - 2 nf)/(12 pi) and b1 = (153 - 19 nf)/(24 pi^2) (SU(3) values), a nontrivial zero alpha_* > 0 exists when b0 > 0 (asymptotic freedom, nf < 16.5) and b1 < 0 (nf > 153/19 = 8.05), i.e. the perturbative conformal window nf in {9,...,16}. The fixed point is located by root-finding (scipy.optimize.brentq) on beta(alpha)/alpha^2 = -(b0 + b1*alpha); the two-loop RGE is then INTEGRATED in the infrared (scipy.integrate.solve_ivp, decreasing ln mu^2) from a perturbative UV value to confirm the flow converges onto alpha_*; the slope omega = d(beta)/d(alpha)|_* (the leading critical exponent / scaling dimension of the coupling, > 0 for an IR-attractive fixed point) is obtained by finite difference of beta. Returns alpha_*, the IR-flow endpoint, and omega. Closed-form check: alpha_* = -b0/b1 and omega = -b0^2/b1."
    y_as_x: ['qcd_running_coupling_two_loop', 'asymptotic_freedom_condition']
    :param nf: "Number of active quark flavours nf (perturbative IRFP for 9 <= nf <= 16 in SU(3))"
    :param N_colors: "Number of colours (default 3 for QCD; coefficients below use the SU(3) form)"
    :param alpha_uv: "Perturbative UV starting coupling alpha_s for the IR RG flow (default 0.05)"
    :return: "dict with alpha_star (fixed point), alpha_ir_flow (solve_ivp IR endpoint), omega_slope (d beta/d alpha at *)"
    '''
    b0 = (33.0 - 2.0 * nf) / (12.0 * np.pi)
    b1 = (153.0 - 19.0 * nf) / (24.0 * np.pi**2)
    if not (b0 > 0.0 and b1 < 0.0):
        raise ValueError(f"no perturbative Banks-Zaks IRFP for nf={nf} (need 9<=nf<=16): b0={b0}, b1={b1}")

    def beta(alpha):
        return -(b0 * alpha**2 + b1 * alpha**3)

    # 1) Locate the nontrivial zero of beta (besides alpha=0) by brentq on the reduced beta/alpha^2.
    reduced = lambda a: b0 + b1 * a   # zero at a = -b0/b1
    alpha_star = float(optimize.brentq(reduced, 1e-8, 50.0))

    # 3) Stability slope omega = d beta/d alpha at the fixed point (finite difference).
    h = 1e-6 * max(alpha_star, 1.0)
    omega = float((beta(alpha_star + h) - beta(alpha_star - h)) / (2.0 * h))

    # 2) Integrate the two-loop RGE toward the IR. Since dalpha/dt = beta(alpha) < 0 for 0 < alpha <
    #    alpha_* (asymptotic freedom: alpha decreases as t = ln mu^2 increases), the infrared limit is
    #    the direction of DECREASING t, along which alpha rises onto the attractive fixed point. Near
    #    the FP alpha - alpha_* ~ exp(-omega*|t|), so the convergence timescale is 1/omega; integrate to
    #    |t| ~ 25/omega (with a floor) so the flow always lands on the fixed point however flat beta is.
    alpha_start = min(alpha_uv, 0.5 * alpha_star)   # start below the FP so the IR flow rises onto it
    t_end = max(60.0, 25.0 / omega)

    def rhs(t, y):
        return [beta(y[0])]
    sol = integrate.solve_ivp(rhs, (0.0, -t_end), [alpha_start], rtol=1e-11, atol=1e-14,
                              dense_output=True)
    alpha_ir_flow = float(sol.y[0, -1])

    return {'alpha_star': alpha_star, 'alpha_ir_flow': alpha_ir_flow, 'omega_slope': omega}
    # check: nf=16 -> b0=0.02653, b1=-0.6375 -> alpha_* = -b0/b1 = 0.041613; omega = -b0^2/b1 = 0.0011039.
    #        IR flow (solve_ivp, span ~25/omega) converges to alpha_* (0.04161). nf=12 -> alpha_* = 0.75398.
