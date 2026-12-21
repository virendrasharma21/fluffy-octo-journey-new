def rayleigh_taylor_mhd_growth(rho_profile, B_profile, k_wave, g_eff, z_bounds,
                               n_grid=400, mu_0_val=None):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['MHD Instabilities']
    function: "Largest growth-rate-squared gamma^2 of the magnetized Rayleigh-Taylor instability for a continuously stratified slab, obtained by discretizing the linearized incompressible-MHD Sturm-Liouville ODE d/dz[(rho*gamma^2 + (k.B)^2/mu0) dxi/dz] - k^2 (rho*gamma^2 + (k.B)^2/mu0) xi + k^2 g (drho/dz) xi = 0 with xi=0 at both boundaries into a generalized eigenproblem B xi = gamma^2 A xi (finite differences) and returning the most-unstable eigenvalue. The two-fluid jump formula gamma^2 = g k (rho_h-rho_l)/(rho_h+rho_l) - (k.B)^2/(mu0(rho_h+rho_l)) is the sharp-interface limit."
    y_as_x: []
    :param rho_profile: "Callable rho(z) returning mass density in kg/m^3 at height z (m)"
    :param B_profile: "Callable B(z) returning the magnetic-field component along k (tesla) at height z (m)"
    :param k_wave: "Horizontal wavenumber magnitude k in m^-1"
    :param g_eff: "Effective gravity in m/s^2 (points toward decreasing z)"
    :param z_bounds: "Tuple (z_lo, z_hi) of the slab boundaries in metres where xi=0"
    :param n_grid: "Number of interior grid points for the finite-difference discretization"
    :param mu_0_val: "Permeability in H/m (defaults to mu_0)"
    :return: "Largest (most unstable) growth rate squared gamma^2 in s^-2 (positive = unstable)"
    '''
    from scipy import linalg as _sla
    if mu_0_val is None:
        mu_0_val = mu_0
    z_lo, z_hi = float(z_bounds[0]), float(z_bounds[1])
    n = int(n_grid)
    # interior nodes with Dirichlet xi=0 at the two ghost boundaries
    z = np.linspace(z_lo, z_hi, n + 2)
    dz = z[1] - z[0]
    zi = z[1:-1]
    rho = np.array([float(rho_profile(zz)) for zz in z])
    Bpar = np.array([float(B_profile(zz)) for zz in z])
    # M(z) = (k B)^2 / mu0  (magnetic tension term, units kg/m^3 * s^-2 ... -> Pa/m^2 dims handled by eq)
    M = (k_wave * Bpar) ** 2 / mu_0_val
    # drho/dz at interior nodes (central differences)
    drho = np.gradient(rho, z)

    # Operators on interior nodes (size n):
    #   A xi = d/dz(rho dxi/dz) - k^2 rho xi          (mass operator, multiplies gamma^2)
    #   B xi = -M xi'' + k^2 M xi - k^2 g (drho/dz) xi (force operator)
    # Eigenproblem:  B xi = gamma^2 A xi
    A = np.zeros((n, n))
    Bm = np.zeros((n, n))
    for i in range(n):
        gi = i + 1  # index into full z array
        rho_m = 0.5 * (rho[gi - 1] + rho[gi])   # rho at i-1/2
        rho_p = 0.5 * (rho[gi] + rho[gi + 1])   # rho at i+1/2
        M_m = 0.5 * (M[gi - 1] + M[gi])
        M_p = 0.5 * (M[gi] + M[gi + 1])
        # A: conservative (rho xi')' - k^2 rho xi
        A[i, i] = -(rho_m + rho_p) / dz**2 - k_wave**2 * rho[gi]
        if i > 0:
            A[i, i - 1] = rho_m / dz**2
        if i < n - 1:
            A[i, i + 1] = rho_p / dz**2
        # B: -M xi'' + k^2 M xi - k^2 g drho xi  (conservative -(M xi')' form)
        Bm[i, i] = (M_m + M_p) / dz**2 + k_wave**2 * M[gi] - k_wave**2 * g_eff * drho[gi]
        if i > 0:
            Bm[i, i - 1] = -M_m / dz**2
        if i < n - 1:
            Bm[i, i + 1] = -M_p / dz**2

    # Generalized eigenproblem B xi = gamma^2 A xi  -> eig(A^{-1} B)
    w = _sla.eig(Bm, A, right=False)
    w = w[np.isfinite(w)]
    # physical growth rates are real; take real parts, keep most unstable (largest)
    g2 = np.real(w[np.abs(np.imag(w)) < 1e-6 * (1.0 + np.abs(np.real(w)))])
    if g2.size == 0:
        g2 = np.real(w)
    return float(np.max(g2))
    # check: tanh step rho_h=2,rho_l=1,B=0,k=1,g=1,box[-20,20] -> gamma^2 ~ g k (1/3)=0.333
    #        (Atwood sharp-interface limit); adding (k.B)^2/mu0 strictly lowers gamma^2 (stabilization)
