def baroclinic_instability_growth_rate(f_coriolis, N_buoyancy, dU_dz, H_scale, k=None):
    '''
    domain: ['Other Physics']
    subdomain: ['Geophysics', 'Atmospheric Dynamics']
    function: "Eady baroclinic instability growth rate from the rigid-lid QG eigenvalue problem. With nondimensional wavenumber alpha=k*N*H/f, the complex phase speed c solves the Eady quadratic c^2 - (Lambda H) c + (Lambda^2 H^2/4)(1 - 4 D/alpha^2)=0 with Lambda=dU/dz and D=(alpha/2 - tanh(alpha/2))(alpha/2 - coth(alpha/2)); the most-unstable mode gives sigma=k*Im(c). If k is None the wavenumber is optimized (recovering the 0.31 prefactor); if k is given, sigma(k) is returned."
    y_as_x: []
    :param f_coriolis: "Coriolis parameter in s^-1"
    :param N_buoyancy: "Brunt-Vaisala frequency in rad/s"
    :param dU_dz: "Vertical wind shear in s^-1"
    :param H_scale: "Layer depth between rigid lids in metres"
    :param k: "Horizontal wavenumber in rad/m; if None the most-unstable wavenumber is found by maximizing sigma(k)"
    :return: "Growth rate sigma in s^-1 (Im(c)*k of the most-unstable / specified Eady mode)"
    '''
    f = float(np.abs(f_coriolis))
    N = float(np.abs(N_buoyancy))
    Lam = float(np.abs(dU_dz))
    H = float(np.abs(H_scale))
    LH = Lam * H

    def sigma_of_alpha(alpha):
        # Eady quadratic for the complex phase speed c, solved as an eigenvalue
        # problem via numpy.roots; growth rate = k * Im(c), k = alpha*f/(N*H).
        a2 = 0.5 * alpha
        D = (a2 - np.tanh(a2)) * (a2 - 1.0 / np.tanh(a2))
        coeffs = [1.0, -LH, 0.25 * LH * LH - (LH * LH / (alpha * alpha)) * D]
        roots = np.roots(coeffs)
        ci = float(np.max(np.abs(np.imag(roots))))
        return (alpha * f / (N * H)) * ci

    if k is not None:
        alpha = float(np.abs(k)) * N * H / f
        if alpha < 1e-9:
            return 0.0
        return sigma_of_alpha(alpha)

    # No wavenumber supplied: locate the most-unstable mode by maximizing
    # sigma over alpha. Unstable band is 0 < alpha < alpha_c (~2.399); the
    # peak sits near alpha~1.606. Coarse scan seeds a bounded refinement.
    grid = np.linspace(0.05, 2.39, 400)
    vals = np.array([sigma_of_alpha(a) for a in grid])
    i0 = int(np.argmax(vals))
    lo = grid[max(i0 - 1, 0)]
    hi = grid[min(i0 + 1, grid.size - 1)]
    res = optimize.minimize_scalar(lambda a: -sigma_of_alpha(a),
                                   bounds=(lo, hi), method='bounded')
    return float(-res.fun)
    # check: f=1e-4, N=1e-2, dU_dz=2e-3, H_scale=1e4 -> sigma_max = 6.196e-6 s^-1,
    #   i.e. 0.3098*f*|dU/dz|/N (the Eady peak prefactor) -> recovers the classic
    #   ~0.31 within 0.06%. The optimal alpha=k*N*H/f ~= 1.606. Closed-form
    #   cross-check at fixed alpha: sigma = (f*|dU/dz|/N)*sqrt(-(a/2 - tanh(a/2))*
    #   (a/2 - coth(a/2))); at alpha=1.0 this is 5.021e-6 s^-1. Beyond the
    #   short-wave cutoff alpha_c~2.399 (where a/2=coth(a/2)) and as alpha->0,
    #   sigma->0 (modes are neutral / stable).
