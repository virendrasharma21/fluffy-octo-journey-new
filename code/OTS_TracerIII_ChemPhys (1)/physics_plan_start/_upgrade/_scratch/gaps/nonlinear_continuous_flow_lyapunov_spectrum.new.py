def nonlinear_continuous_flow_lyapunov_spectrum(system='lorenz', n_segments=4000, seg_time=0.5,
                                                n_transient=80, x0=1.0, y0=1.0, z0=1.0,
                                                sigma_lorenz=10.0, rho_lorenz=28.0, beta_lorenz=8.0 / 3.0,
                                                a_rossler=0.2, b_rossler=0.2, c_rossler=5.7):
    '''
    domain: ['Computational Physics', 'Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Deterministic Chaos']
    function: "Full Lyapunov spectrum of a 3D continuous-time chaotic flow (Lorenz OR Rossler) by the Benettin/QR algorithm: scipy.integrate.solve_ivp integrates the 3 nonlinear state equations TOGETHER with the 9 variational equations dPhi/dt = J(state).Phi for the fundamental matrix Phi, using each system's analytic Jacobian. Every seg_time the deformation Phi is QR-decomposed (numpy.linalg.qr), the orthogonal factor reset as the frame, and ln|R_ii| accumulated; lambda_i=(1/(N*seg_time)) sum ln|R_ii|. Also returns the Kaplan-Yorke (Lyapunov) dimension D_KY = j + (sum_{i<=j} lambda_i)/|lambda_{j+1}|. Lorenz: f=(sigma(y-x), x(rho-z)-y, xy-beta z); Rossler: f=(-y-z, x+a y, b+z(x-c)). No closed form."
    y_as_x: ['lorenz_system_derivatives', 'rossler_attractor']
    :param system: "'lorenz' or 'rossler' selecting the flow (default 'lorenz')"
    :param n_segments: "Number of QR renormalisation segments averaged (default 4000)"
    :param seg_time: "Integration time per segment between renormalisations (default 0.5)"
    :param n_transient: "Segments run before averaging to settle on the attractor (default 80)"
    :param x0: "Initial x (default 1.0)"
    :param y0: "Initial y (default 1.0)"
    :param z0: "Initial z (default 1.0)"
    :param sigma_lorenz: "Lorenz Prandtl number (default 10.0)"
    :param rho_lorenz: "Lorenz Rayleigh parameter (default 28.0)"
    :param beta_lorenz: "Lorenz geometric factor (default 8/3)"
    :param a_rossler: "Rossler parameter a (default 0.2)"
    :param b_rossler: "Rossler parameter b (default 0.2)"
    :param c_rossler: "Rossler parameter c (default 5.7)"
    :return: "dict with 'spectrum' (np.array, descending), 'sum' (float), 'kaplan_yorke_dimension' (float)"
    '''
    if system == 'lorenz':
        def field_and_jac(S):
            x, y, z = S
            f = np.array([sigma_lorenz * (y - x), x * (rho_lorenz - z) - y, x * y - beta_lorenz * z])
            J = np.array([[-sigma_lorenz, sigma_lorenz, 0.0],
                          [rho_lorenz - z, -1.0, -x],
                          [y, x, -beta_lorenz]])
            return f, J
    elif system == 'rossler':
        def field_and_jac(S):
            x, y, z = S
            f = np.array([-y - z, x + a_rossler * y, b_rossler + z * (x - c_rossler)])
            J = np.array([[0.0, -1.0, -1.0],
                          [1.0, a_rossler, 0.0],
                          [z, 0.0, x - c_rossler]])
            return f, J
    else:
        raise ValueError("system must be 'lorenz' or 'rossler'")

    def rhs(t, S):
        st = S[:3]
        Phi = S[3:].reshape(3, 3)
        f, J = field_and_jac(st)
        return np.concatenate([f, (J @ Phi).flatten()])

    S = np.concatenate([[x0, y0, z0], np.eye(3).flatten()])
    sol = integrate.solve_ivp(rhs, (0.0, n_transient * seg_time), S, rtol=1e-9, atol=1e-9, method='RK45')
    S = sol.y[:, -1].copy()
    S[3:] = np.eye(3).flatten()

    lsum = np.zeros(3)
    for _ in range(n_segments):
        sol = integrate.solve_ivp(rhs, (0.0, seg_time), S, rtol=1e-9, atol=1e-9, method='RK45')
        Sf = sol.y[:, -1]
        Phi = Sf[3:].reshape(3, 3)
        Q, R = np.linalg.qr(Phi)
        sgn = np.sign(np.diag(R))
        Q = Q * sgn
        R = (R.T * sgn).T
        lsum += np.log(np.abs(np.diag(R)))
        S = np.concatenate([Sf[:3], Q.flatten()])
    le = np.sort(lsum / (n_segments * seg_time))[::-1]

    # Kaplan-Yorke dimension: largest j with cumulative sum >= 0, then linear interpolate.
    cum = np.cumsum(le)
    j = 0
    while j < len(le) and cum[j] >= 0.0:
        j += 1
    if j == 0:
        d_ky = 0.0
    elif j >= len(le):
        d_ky = float(len(le))
    else:
        d_ky = j + cum[j - 1] / abs(le[j])
    return {'spectrum': le, 'sum': float(le.sum()), 'kaplan_yorke_dimension': float(d_ky)}
    # check: Lorenz(10,28,8/3) -> spectrum ~[+0.906, 0, -14.57]; sum == -(sigma+1+beta) = -13.667 EXACTLY
    #        (constant divergence); D_KY ~ 2.06. Rossler(0.2,0.2,5.7) -> [+0.071, 0, -5.39], D_KY ~ 2.01.
