def qcd_lambda_msbar_two_loop(alpha_s, mu_GeV, n_f=5):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Renormalization Group']
    function: "QCD scale Lambda_MSbar^(nf) extracted from a measured strong coupling alpha_s(mu) by inverting the TWO-LOOP implicit transcendental relation alpha_s(mu) = (4 pi/(beta0 L)) [1 - (beta1/beta0^2) ln(L)/L], L = ln(mu^2/Lambda^2), with the MS-bar one- and two-loop coefficients beta0 = 11 - 2 n_f/3 and beta1 = 102 - 38 n_f/3. There is no closed form for Lambda; the equation is solved numerically for L (hence Lambda) with scipy.optimize.brentq, keeping BOTH loop terms consistently (unlike the leading-log Lambda = mu exp(-1/(2 b0 alpha)) one-loop shortcut). Returns Lambda in GeV."
    y_as_x: ['qcd_lambda_from_alpha', 'qcd_running_coupling_two_loop']
    :param alpha_s: "Measured strong coupling alpha_s at the scale mu (e.g. 0.1179 at M_Z)"
    :param mu_GeV: "Renormalization scale mu in GeV at which alpha_s is given (e.g. 91.1876)"
    :param n_f: "Number of active quark flavours nf (e.g. 5 between m_b and m_t)"
    :return: "Lambda_MSbar in GeV (two-loop), e.g. ~0.21 GeV for alpha_s(M_Z)=0.1179, nf=5"
    '''
    import numpy as _np
    from scipy import optimize as _opt
    beta0 = 11.0 - 2.0 * n_f / 3.0            # = 4 pi b0
    beta1 = 102.0 - 38.0 * n_f / 3.0          # = (4 pi)^2 b1

    def alpha_two_loop(L):
        # L = ln(mu^2/Lambda^2) > 0 in the perturbative (asymptotically free) regime.
        return (4.0 * _np.pi / (beta0 * L)) * (1.0 - (beta1 / beta0**2) * _np.log(L) / L)

    # Solve alpha_two_loop(L) = alpha_s for L. alpha decreases monotonically with L for L>>1.
    f = lambda L: alpha_two_loop(L) - alpha_s
    L_solution = _opt.brentq(f, 1.0001, 400.0, xtol=1e-12, rtol=1e-14, maxiter=200)
    Lambda = mu_GeV * _np.exp(-0.5 * L_solution)
    return float(Lambda)
    # check: alpha_s(M_Z=91.1876)=0.1179, nf=5 -> Lambda ~ 0.210 GeV (PDG 2-loop, nf=5 ~ 0.21).
    #   Round-trip: feeding this Lambda back into the same 2-loop alpha formula returns 0.1179.
