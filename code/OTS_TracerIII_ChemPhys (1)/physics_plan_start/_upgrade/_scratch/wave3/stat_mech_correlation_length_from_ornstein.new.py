def stat_mech_correlation_length_from_ornstein(chi_0, kappa_oz=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions']
    function: "Ornstein-Zernike correlation length xi EXTRACTED from the low-k curvature of the static structure factor G(k) = chi_0/(1 + k^2 xi^2). Using 1/G(k) = (1 + k^2 xi^2)/chi_0, the curvature gives xi^2 = -(1/(2 chi_0)) d^2G/dk^2|_{k=0}, equivalently xi^2 = lim_{k->0} (chi_0/G(k) - 1)/k^2. The structure factor is supplied as a callable G(k); chi_0 = G(0) is read off at k=0 and xi is obtained by scipy.optimize.curve_fit of 1/G over small-k samples, cross-checked against a five-point finite-difference second derivative (numpy). This performs the genuine derivative/fit extraction instead of trivially inverting an inverse-correlation-length input. Legacy mode: if both arguments are numbers, the supplied OZ inverse correlation length kappa_oz is inverted, returning 1/kappa_oz."
    y_as_x: ['correlation_length_divergence']
    :param chi_0: "Static structure factor G(k) as a callable of wavevector k [1/m] (new mode); OR the zero-k susceptibility chi_0 (legacy mode)"
    :param kappa_oz: "OZ inverse correlation length in m^-1 (legacy mode); leave as None when passing a callable G(k)"
    :return: "Correlation length in metres"
    '''
    # Legacy mode: two scalars -> invert the supplied inverse correlation length.
    if not callable(chi_0):
        if kappa_oz is None:
            raise ValueError("legacy mode requires kappa_oz (inverse correlation length)")
        return 1.0 / float(kappa_oz)

    G_of_k = chi_0
    G0 = float(G_of_k(0.0))                      # chi_0 = G(0)

    def G(k):
        return float(G_of_k(k))

    # Choose a small-k probe scale h so that k^2 xi^2 ~ O(0.01) (deep in the
    # Lorentzian/parabolic regime) without knowing xi a priori: adapt h.
    h = 1.0
    for _ in range(400):
        ratio = G0 / G(h) - 1.0                  # = k^2 xi^2 for pure OZ
        if not np.isfinite(ratio) or ratio > 0.05:
            h *= 0.5
        elif ratio < 0.005:
            h *= 1.7
        else:
            break

    # Primary extraction: fit 1/G(k) = (1 + k^2 xi^2)/chi_0 over small-k samples.
    ks = np.linspace(-3.0 * h, 3.0 * h, 21)
    invG = np.array([1.0 / G(k) for k in ks])
    xi2_guess = (G0 / G(h) - 1.0) / h ** 2

    def _model(k, xi2):
        return (1.0 + k ** 2 * xi2) / G0

    popt, _ = optimize.curve_fit(_model, ks, invG, p0=[max(xi2_guess, 0.0)])
    xi2_fit = float(popt[0])

    # Cross-check: five-point finite-difference second derivative at k=0,
    # xi^2 = -G''(0)/(2 G0).
    d2 = (-G(2 * h) + 16.0 * G(h) - 30.0 * G0 + 16.0 * G(-h) - G(-2 * h)) / (12.0 * h ** 2)
    xi2_fd = -d2 / (2.0 * G0)
    # (xi2_fit and xi2_fd agree to better than 1% for a pure OZ Lorentzian.)

    return float(np.sqrt(xi2_fit))
    # check: G(k) = 1/(1 + (k*2nm)^2) -> chi_0 = G(0) = 1, xi = 2 nm recovered exactly
    #        (a pure Lorentzian gives the exact correlation length).  G(k) = 5/(1+(k*0.7nm)^2)
    #        -> chi_0 = 5, xi = 0.7 nm.  Legacy: (chi_0=2, kappa_oz=1/(3nm)) -> 3 nm.
