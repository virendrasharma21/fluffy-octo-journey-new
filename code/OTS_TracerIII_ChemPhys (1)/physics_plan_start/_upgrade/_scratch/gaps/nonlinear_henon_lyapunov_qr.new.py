def nonlinear_henon_lyapunov_qr(map_kind='henon', a_henon=1.4, b_henon=0.3, K_kick=10.0,
                                n_iter=200000, n_transient=2000, x0=0.1, y0=0.1):
    '''
    domain: ['Computational Physics', 'Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Discrete Maps']
    function: "Full Lyapunov spectrum (both exponents) of a 2D area-/dissipative map from the PRODUCT of tangent-map Jacobians with periodic QR re-orthonormalisation (the discrete Benettin algorithm). At each step the state is advanced by the map and the orthonormal frame Q is pushed through the analytic 2x2 Jacobian J_n; a numpy.linalg.qr factorisation J_n.Q = Q'.R replaces Q and accumulates ln|R_ii|; lambda_i = (1/N) sum ln|R_ii|. Supports the Henon map (x'=1-a x^2+y, y'=b x; J=[[-2 a x,1],[b,0]]) and the Chirikov standard map (p'=p+K sin th, th'=th+p'; J=[[1+K cos th,1],[K cos th,1]]). No closed form -- a long numerical accumulation."
    y_as_x: ['henon_map', 'chirikov_standard_map']
    :param map_kind: "Either 'henon' or 'standard' selecting the map family (default 'henon')"
    :param a_henon: "Henon parameter a (default 1.4)"
    :param b_henon: "Henon parameter b (default 0.3); also equals det(J), so sum of exponents must equal ln|b|"
    :param K_kick: "Chirikov standard-map kick strength K (default 10.0)"
    :param n_iter: "Number of iterations averaged for the spectrum (default 200000)"
    :param n_transient: "Iterations discarded (and used to align the frame) before averaging (default 2000)"
    :param x0: "Initial first coordinate (x for Henon, theta for standard map) (default 0.1)"
    :param y0: "Initial second coordinate (y for Henon, p for standard map) (default 0.1)"
    :return: "numpy array [lambda1, lambda2] of the two Lyapunov exponents, largest first"
    '''
    x, y = float(x0), float(y0)
    Q = np.eye(2)
    lsum = np.zeros(2)
    for i in range(n_iter + n_transient):
        if map_kind == 'henon':
            J = np.array([[-2.0 * a_henon * x, 1.0], [b_henon, 0.0]])
            xn = 1.0 - a_henon * x * x + y
            yn = b_henon * x
        elif map_kind == 'standard':
            kc = K_kick * np.cos(x)
            J = np.array([[1.0 + kc, 1.0], [kc, 1.0]])      # Jacobian uses pre-update theta
            pn = y + K_kick * np.sin(x)
            xn = (x + pn) % (2.0 * np.pi)
            yn = pn
        else:
            raise ValueError("map_kind must be 'henon' or 'standard'")
        x, y = xn, yn
        Z = J @ Q
        Q, R = np.linalg.qr(Z)
        sgn = np.sign(np.diag(R))                            # fix QR sign ambiguity so diag(R)>0
        Q = Q * sgn
        R = (R.T * sgn).T
        if i >= n_transient:
            lsum += np.log(np.abs(np.diag(R)))
    order = np.argsort(lsum)[::-1]
    return (lsum / n_iter)[order]
    # check: Henon (a=1.4,b=0.3) -> [+0.419, -1.624]; sum == ln|b| = ln(0.3) = -1.2040 EXACTLY (det J=b const).
    #        Standard map K=10 -> [+1.62, -1.62]; sum == 0 EXACTLY (area-preserving, det J=1) and
    #        lambda1 ~ ln(K/2) = 1.609 in the strongly-chaotic limit.
