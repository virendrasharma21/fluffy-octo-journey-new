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


def kronig_penney_condition(P_param, ka, a=1.0, m=m_e, band=0):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Electronic Band Theory', 'Kronig-Penney Model']
    function: "Kronig-Penney band energy: solve the transcendental relation P*sin(alpha*a)/(alpha*a)+cos(alpha*a)=cos(ka), alpha=sqrt(2*m*E)/hbar, for E of the requested allowed band at Bloch phase ka. Free-electron limit P->0 gives E=hbar^2 k^2/(2m); P->infinity gives the square-well levels alpha*a=n*pi."
    y_as_x: ['nearly_free_electron_gap']
    :param P_param: "Kronig-Penney parameter P = m*V0*b*a/hbar^2 (dimensionless)"
    :param ka: "Bloch phase ka (dimensionless, typically 0 to pi)"
    :param a: "Lattice period a in metres (default 1.0)"
    :param m: "Carrier mass in kg (default electron mass)"
    :param band: "Band index (0 = lowest allowed band)"
    :return: "Band energy E_band(ka) in joules"
    '''
    from scipy import optimize

    rhs = np.cos(ka)

    def f(x):  # x = alpha*a ; LHS of the K-P relation
        return P_param * np.sin(x) / x + np.cos(x)

    def g(x):
        return f(x) - rhs

    # The allowed band energies are the successive roots in x = alpha*a > 0 of
    # f(x) = cos(ka). Collect every sign change of g on a fine grid, refine each
    # with brentq, and return the (band)-th smallest positive root. This is robust
    # in the gapless P->0 limit (roots of cos x = cos(ka) -> band 0 is x = ka).
    x_max = (band + 3) * np.pi
    xs = np.linspace(1e-7, x_max, 400000)
    gv = g(xs)
    roots = []
    sign = np.sign(gv)
    for idx in range(len(xs) - 1):
        if sign[idx] == 0:
            roots.append(xs[idx])
        elif sign[idx] * sign[idx + 1] < 0:
            roots.append(optimize.brentq(g, xs[idx], xs[idx + 1], xtol=1e-13, rtol=1e-14))
    # de-duplicate near-coincident roots (tangent touchings counted once)
    roots = sorted(roots)
    uniq = []
    for r in roots:
        if not uniq or r - uniq[-1] > 1e-6:
            uniq.append(r)
    if band >= len(uniq):
        raise ValueError(f"band {band} not found; only {len(uniq)} band solutions located up to alpha*a={x_max:.2f}")
    x_root = uniq[band]
    alpha = x_root / a
    E = (hbar * alpha)**2 / (2.0 * m)
    return float(E)
    # check: P->0, band=0 -> x=ka -> E=hbar^2 k^2/(2m) exactly. P=2pi, a=5e-10, ka=0 -> E_0 ~ few eV
    #        with alpha*a near first allowed root (~1.9 rad). P->inf -> alpha*a -> n*pi (square well).
