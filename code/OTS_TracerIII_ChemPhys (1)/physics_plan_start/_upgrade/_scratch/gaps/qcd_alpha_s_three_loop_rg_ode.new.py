def qcd_alpha_s_three_loop_rg_ode(Q_GeV, Q0_GeV, alpha0, nf=5):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Renormalization Group']
    function: "Three-loop running of the strong coupling alpha_s(Q) obtained by NUMERICALLY INTEGRATING the renormalization-group ODE (no Lambda-expansion closed form exists at three loops). In terms of a = alpha_s/(4*pi) and t = ln(mu^2), the MS-bar RG equation is da/dt = -(beta0*a^2 + beta1*a^3 + beta2*a^4) with beta0 = 11 - 2*nf/3, beta1 = 102 - 38*nf/3, beta2 = 2857/2 - 5033*nf/18 + 325*nf^2/54. scipy.integrate.solve_ivp transports a(Q0) = alpha0/(4*pi) from t0 = ln(Q0^2) to ln(Q^2); the coupling is the integrated solution, not a truncated series."
    y_as_x: ['qcd_running_coupling_two_loop', 'asymptotic_freedom_condition']
    :param Q_GeV: "Target renormalization / momentum-transfer scale Q in GeV"
    :param Q0_GeV: "Reference scale Q0 in GeV at which the coupling is known (e.g. M_Z = 91.1876)"
    :param alpha0: "Strong coupling alpha_s(Q0) at the reference scale (e.g. 0.118 at M_Z)"
    :param nf: "Number of active quark flavours nf (dimensionless integer, default 5)"
    :return: "Strong coupling constant alpha_s(Q) (dimensionless), from the integrated 3-loop RG flow"
    '''
    beta0 = 11.0 - 2.0 * nf / 3.0
    beta1 = 102.0 - 38.0 * nf / 3.0
    beta2 = 2857.0 / 2.0 - 5033.0 * nf / 18.0 + 325.0 * nf**2 / 54.0
    t0 = np.log(Q0_GeV**2)
    t1 = np.log(Q_GeV**2)

    def rhs(t, y):
        a = y[0]
        return [-(beta0 * a**2 + beta1 * a**3 + beta2 * a**4)]

    a0 = alpha0 / (4.0 * np.pi)
    sol = integrate.solve_ivp(rhs, (t0, t1), [a0], rtol=1e-11, atol=1e-14, dense_output=True)
    return float(sol.y[0, -1] * 4.0 * np.pi)
    # check: nf=5, alpha_s(M_Z=91.1876)=0.118 -> Q=10 GeV gives ~0.1781, Q=200 GeV gives ~0.1055.
    #   Q=Q0 returns alpha0 exactly (trivial flow). 3-loop beta2(nf=5)=180.907..., positive (asymptotic freedom).
