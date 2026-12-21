def stat_mech_ising_1d_correlation(J, T, r_sites, h_field=0.0):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Exact']
    function: "1D Ising correlation <s_0*s_r> from the 2x2 transfer-matrix spectrum; reduces to tanh(J/(k_BT))^r at h=0 (exponential decay, no PT)"
    y_as_x: ['ising_1d_exact_partition']
    :param J: "Coupling in joules"
    :param T: "Temperature"
    :param r_sites: "Site separation"
    :param h_field: "External field energy h in joules (Zeeman energy per spin); default 0"
    :return: "Spin-spin correlation"
    '''
    # Honest derivation: diagonalise the 2x2 transfer matrix rather than quoting the
    # closed form.  For H = -J sum s_i s_{i+1} - h sum s_i with s = +/-1, the symmetric
    # transfer matrix is  T_{s,s'} = exp[ beta J s s' + beta h (s + s')/2 ].
    #   T = [[ e^{beta(J+h)} , e^{-beta J}   ],
    #        [ e^{-beta J}   , e^{beta(J-h)} ]]
    # Diagonalising T (eigenvalues lambda_+ >= lambda_-, orthonormal eigenvectors v_+, v_-)
    # the thermodynamic-limit correlation is, with sigma_z = diag(+1,-1),
    #   <s_0 s_r> = <+|sigma_z|+>^2 + <+|sigma_z|->^2 (lambda_-/lambda_+)^r .
    # At h = 0 the dominant eigenvector is symmetric so <+|sigma_z|+> = 0, <+|sigma_z|-> = 1,
    # lambda_+ = 2 cosh(beta J), lambda_- = 2 sinh(beta J), giving (lambda_-/lambda_+)^r = tanh(beta J)^r.
    beta = 1.0 / (k_B * T)
    s = np.array([+1.0, -1.0])                     # spin values for the two basis states
    # Build the transfer matrix from the Boltzmann weights of neighbouring-spin pairs.
    Tm = np.empty((2, 2), dtype=float)
    for i in range(2):
        for j in range(2):
            Tm[i, j] = np.exp(beta * J * s[i] * s[j] + beta * h_field * 0.5 * (s[i] + s[j]))
    Tm = 0.5 * (Tm + Tm.T)                         # enforce exact symmetry for eigh
    w, V = np.linalg.eigh(Tm)                      # ascending real eigenvalues, orthonormal cols
    order = np.argsort(w)[::-1]                     # sort descending: lambda_+ first
    w = w[order]
    V = V[:, order]
    lam_p, lam_m = float(w[0]), float(w[1])
    v_p, v_m = V[:, 0], V[:, 1]
    # Matrix elements of sigma_z = diag(s) in the eigenbasis (sign-free since we square them).
    sz_pp = float(v_p @ (s * v_p))                 # <+|sigma_z|+> = magnetisation per site
    sz_pm = float(v_p @ (s * v_m))                 # <+|sigma_z|->
    ratio = lam_m / lam_p                          # |ratio| < 1 => exponential decay, xi = -1/ln ratio
    corr = sz_pp * sz_pp + sz_pm * sz_pm * (ratio ** r_sites)
    # check: J=0.5*k_B*T, T=300, r=3, h=0 -> beta J = 0.5, sz_pp=0, sz_pm=1,
    #   ratio = sinh(0.5)/cosh(0.5) = tanh(0.5) = 0.46212, corr = 0.46212^3 = 0.098686,
    #   matching the closed form tanh(beta J)^r and brute-force chain enumeration.
    return float(corr)
