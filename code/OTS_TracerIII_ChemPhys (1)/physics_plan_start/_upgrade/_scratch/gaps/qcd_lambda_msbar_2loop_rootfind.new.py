def qcd_lambda_msbar_2loop_rootfind(alpha_s_ref, mu_ref_GeV, nf=5):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Renormalization Group']
    function: "MS-bar QCD scale Lambda extracted from a known alpha_s(mu_ref) by INTEGRATING the two-loop renormalization-group equation and locating its Landau pole, NOT by quoting the one-loop closed form Lambda=mu*exp(-1/(2 b0 alpha)). The 2-loop RGE is t = ln(mu^2); d(alpha)/dt = beta(alpha) = -alpha^2 (b0 + b1 alpha) with b0=(33-2 nf)/(12 pi), b1=(153-19 nf)/(24 pi^2). To reach the infrared Landau pole (u = 1/alpha_s -> 0) without stiffness, the inverse flow t(u) with dt/du = u/(b0 u + b1) is integrated with scipy.integrate.solve_ivp from u_ref = 1/alpha_s_ref down to u -> 0+; the limit gives the pole scale t* = ln(Lambda^2), i.e. Lambda^2 = exp(t*) where 1/alpha_s(t*) = 0. Cross-checked against the exact analytic integral of the 2-loop beta function ln(mu^2/Lambda^2) = 1/(b0 alpha) + (b1/b0^2) ln[ b1 alpha/(b0 + b1 alpha) ]."
    y_as_x: ['qcd_lambda_from_alpha']
    :param alpha_s_ref: "Known strong coupling alpha_s at the reference scale (e.g. 0.1179 at M_Z)"
    :param mu_ref_GeV: "Reference scale mu_ref in GeV at which alpha_s is given (e.g. 91.1876)"
    :param nf: "Number of active quark flavours nf (e.g. 5 between the b and t thresholds)"
    :return: "Lambda_QCD^(MS-bar, nf) in GeV (Landau-pole scale of the integrated 2-loop coupling)"
    '''
    from scipy import integrate as _integ
    b0 = (33.0 - 2.0 * nf) / (12.0 * np.pi)
    b1 = (153.0 - 19.0 * nf) / (24.0 * np.pi**2)

    # The IR Landau pole (alpha_s -> +inf) is where u = 1/alpha_s -> 0. From the 2-loop RGE
    # d alpha/dt = -alpha^2 (b0 + b1 alpha), t = ln(mu^2), one has du/dt = b0 + b1/u. To reach
    # u = 0 without stiffness/overflow, integrate the INVERSE relation t(u): dt/du = u/(b0 u + b1),
    # which is smooth (dt/du -> 0 as u -> 0). Propagating t from u_ref = 1/alpha_s_ref down to
    # u ~ 0 with scipy.integrate.solve_ivp gives the pole scale t* = ln(Lambda^2) = t(u->0).
    def dt_du(u, y):
        return [u / (b0 * u + b1)]

    t_ref = np.log(mu_ref_GeV**2)
    u_ref = 1.0 / alpha_s_ref
    u_min = 1.0e-9                                # numerical proxy for the pole u -> 0+
    sol = _integ.solve_ivp(dt_du, (u_ref, u_min), [t_ref],
                           rtol=1e-12, atol=1e-14, dense_output=True, max_step=0.01)
    t_star = float(sol.y[0, -1])
    Lambda = np.exp(0.5 * t_star)
    return float(Lambda)
    # check: alpha_s(M_Z=91.1876)=0.1179, nf=5 -> Lambda ~ 0.242 GeV (MS-bar 2-loop, nf=5;
    #   well above the 1-loop value 0.087 GeV), matching the exact analytic 2-loop integral
    #   Lambda = mu*exp(-0.5*[1/(b0 a) + (b1/b0^2) ln(b1 a/(b0+b1 a))]) to <0.2%.
