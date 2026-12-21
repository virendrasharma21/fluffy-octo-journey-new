def fluid_eady_baroclinic_growth_eig(n_z=60, n_k=80, k_min=0.2, k_max=3.0):
    '''
    domain: ['Fluid Dynamics', 'Other Physics']
    subdomain: ['Geophysical Fluid Dynamics', 'Baroclinic Instability']
    function: "Most-unstable growth rate and phase speed of the Eady baroclinic-instability problem solved as a genuine GENERALISED EIGENVALUE problem (NON-self-adjoint), NOT the hardcoded 0.31 prefactor. In non-dimensional form with U(z)=z, N=f=H=1 on z in [0,1] and zero interior PV gradient, the interior obeys phi_zz - k^2 phi = 0 and the rigid-lid surfaces carry the only eigenvalue dependence: (U-c)phi_z - U_z phi = 0 at z=0,1. The vertical operator d2/dz2 is discretised by second-order finite differences; the boundary rows assemble A phi = c B phi which scipy.linalg.eig (QZ algorithm) solves for complex c at each wavenumber; the code scans k for max(k*Im(c)). Returns the maximal non-dimensional growth sigma=k*c_i, its wavenumber, and steering-level phase speed c_r."
    y_as_x: ['baroclinic_instability_growth_rate']
    :param n_z: "Number of vertical grid points discretising z in [0,1] (default 60)"
    :param n_k: "Number of horizontal wavenumbers scanned in [k_min, k_max] (default 80)"
    :param k_min: "Smallest non-dimensional wavenumber scanned (default 0.2)"
    :param k_max: "Largest non-dimensional wavenumber scanned (default 3.0)"
    :return: "dict with 'growth_rate' (max sigma), 'wavenumber' (k*), 'phase_speed' (c_r), 'c_i' (Im c)"
    '''
    from scipy.linalg import eig as _dense_eig

    def solve_k(k):
        z = np.linspace(0.0, 1.0, n_z)
        dz = z[1] - z[0]
        N = n_z
        A = np.zeros((N, N))
        B = np.zeros((N, N))
        # interior: phi_zz - k^2 phi = 0  (no c -> B row zero -> filtered infinite eigenvalues)
        for i in range(1, N - 1):
            A[i, i - 1] = 1.0 / dz ** 2
            A[i, i] = -2.0 / dz ** 2 - k * k
            A[i, i + 1] = 1.0 / dz ** 2
        # surface z=0, U=0: (0-c)phi_z - 1*phi = 0  ->  -phi = c phi_z
        fz0, fz1, fz2 = -3.0 / (2 * dz), 2.0 / dz, -1.0 / (2 * dz)   # forward first derivative
        A[0, 0] = -1.0
        B[0, 0], B[0, 1], B[0, 2] = fz0, fz1, fz2
        # surface z=1, U=1: (1-c)phi_z - phi = 0  ->  (phi_z - phi) = c phi_z
        bz0, bz1, bz2 = 3.0 / (2 * dz), -2.0 / dz, 1.0 / (2 * dz)    # backward first derivative
        A[N - 1, N - 1] = bz0 - 1.0
        A[N - 1, N - 2] = bz1
        A[N - 1, N - 3] = bz2
        B[N - 1, N - 1] = bz0
        B[N - 1, N - 2] = bz1
        B[N - 1, N - 3] = bz2
        w = _dense_eig(A, B, right=False)
        w = w[np.isfinite(w)]
        if w.size == 0:
            return 0.0, 0.5, 0.0
        idx = int(np.argmax(np.imag(w)))
        return float(k * np.imag(w[idx])), float(np.real(w[idx])), float(np.imag(w[idx]))

    best = (-1.0, 0.0, 0.5, 0.0)   # (growth, k, c_r, c_i)
    for k in np.linspace(k_min, k_max, n_k):
        g, cr, ci = solve_k(k)
        if g > best[0]:
            best = (g, k, cr, ci)
    return {'growth_rate': best[0], 'wavenumber': best[1], 'phase_speed': best[2], 'c_i': best[3]}
    # check: classic Eady -> growth_rate ~ 0.31 (the famous prefactor, here DERIVED), wavenumber k* ~ 1.6,
    #        phase_speed c_r ~ 0.5 (mid-level steering). Matches exact dispersion
    #        c = 1/2 +/- (1/k) sqrt((k/2 - coth(k/2))(k/2 - tanh(k/2))), max k*Im(c)=0.3098 at k=1.606.
