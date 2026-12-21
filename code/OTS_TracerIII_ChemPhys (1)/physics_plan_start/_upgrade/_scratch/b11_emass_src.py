def effective_mass_from_curvature(E_of_k, k0=0.0, dk=None):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Electronic Band Theory']
    function: "Effective mass from band curvature m* = hbar^2 / (d^2E/dk^2), computing the curvature of the dispersion E(k) by central finite differences. Scalar k0 -> scalar m* (kg); tuple/array k0 -> the 3x3 effective-mass tensor m* = hbar^2 * inverse(Hessian of E)."
    y_as_x: ['intrinsic_carrier_concentration', 'density_of_states_3d']
    :param E_of_k: "Callable dispersion relation: E_of_k(k) (scalar k) or E_of_k(kx,ky,kz) (vector k0) returning energy in joules"
    :param k0: "Wavevector at which to evaluate (1/m); scalar for a 1D band or a 3-tuple/array for the tensor"
    :param dk: "Finite-difference step in 1/m; defaults to 1e-3 of the local |k| scale (min 1e6 1/m)"
    :return: "Effective mass in kg (scalar k0) or the 3x3 inverse-Hessian effective-mass tensor in kg (vector k0)"
    '''
    k0arr = np.atleast_1d(np.asarray(k0, dtype=float))

    # scalar (1D) case -> single curvature
    if k0arr.size == 1:
        k = float(k0arr[0])
        if dk is None:
            dk = max(abs(k), 1.0) * 1e-3
            if dk == 1e-3:  # k==0 fallback
                dk = 1e7
        d2E = (E_of_k(k + dk) - 2.0 * E_of_k(k) + E_of_k(k - dk)) / dk**2
        return float(hbar**2 / d2E)

    # vector case -> Hessian of E(k); m* = hbar^2 * inv(Hessian)
    k = k0arr.astype(float)
    n = k.size
    if dk is None:
        scale = np.linalg.norm(k)
        dk = (scale if scale > 0 else 1.0) * 1e-3
        if dk == 1e-3:
            dk = 1e7
    Hess = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i == j:
                kp, km = k.copy(), k.copy()
                kp[i] += dk
                km[i] -= dk
                Hess[i, i] = (E_of_k(*kp) - 2.0 * E_of_k(*k) + E_of_k(*km)) / dk**2
            else:
                kpp, kpm, kmp, kmm = k.copy(), k.copy(), k.copy(), k.copy()
                kpp[i] += dk; kpp[j] += dk
                kpm[i] += dk; kpm[j] -= dk
                kmp[i] -= dk; kmp[j] += dk
                kmm[i] -= dk; kmm[j] -= dk
                Hess[i, j] = (E_of_k(*kpp) - E_of_k(*kpm) - E_of_k(*kmp) + E_of_k(*kmm)) / (4.0 * dk**2)
    # (1/m*)_{ij} = (1/hbar^2) d2E/dki dkj  ->  m* = hbar^2 * inv(Hessian)
    return hbar**2 * np.linalg.inv(Hess)
    # check: tight-binding E=eps0-2t cos(ka): d2E/dk2 = 2 t a^2 cos(ka); at k=0 m*=hbar^2/(2 t a^2),
    #        at k=pi/a m*=-hbar^2/(2 t a^2) (hole). Free electron E=hbar^2 k^2/2m recovers m for all k.
