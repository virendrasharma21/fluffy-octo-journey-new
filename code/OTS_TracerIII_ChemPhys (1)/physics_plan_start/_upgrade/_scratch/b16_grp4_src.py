def sunyaev_zeldovich_temperature_decrement(y_compton, x_freq, theta_e=0.0, n_order=4):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Physics', 'SZ Effect']
    function: "Thermal SZ distortion from the Kompaneets diffusion operator: Delta_T/T = y*g(x), g(x) = -[(1/x^2) d/dx(x^4 dn0/dx)]/(x dn0/dx) built by sympy differentiation of the Planck occupation n0=1/(e^x-1) (non-rel limit = x*coth(x/2)-4), plus first-order relativistic correction theta_e*Y1(x)"
    y_as_x: ['sunyaev_zeldovich_temperature_decrement']
    :param y_compton: "Compton y parameter (integral of n_e sigma_T k_B T_e/m_e c^2 dl)"
    :param x_freq: "Dimensionless frequency x = h*nu/(k_B*T_CMB)"
    :param theta_e: "Electron temperature in units of rest mass, theta_e = k_B T_e/(m_e c^2); 0 gives the non-relativistic tSZ"
    :param n_order: "Reserved order control for the relativistic expansion (>=1 includes the Y1 correction)"
    :return: "Fractional temperature change Delta_T/T_CMB"
    '''
    import sympy as sp

    xs = sp.Symbol('x', positive=True)
    n0 = 1 / (sp.exp(xs) - 1)                      # Planck occupation
    dn0 = sp.diff(n0, xs)                          # real differentiation
    g_op = sp.diff(xs**4 * dn0, xs) / xs**2        # Kompaneets diffusion operator on n0
    Y0_expr = -g_op / (xs * dn0)                   # -> x*coth(x/2) - 4 (non-rel spectral shape)
    bracket = float(Y0_expr.subs(xs, x_freq))

    if theta_e != 0.0 and n_order >= 1:
        # First relativistic (Itoh/Nozawa) correction Y1(x) in terms of X=x*coth(x/2), S^2=(x/sinh(x/2))^2
        Xc = xs * sp.cosh(xs / 2) / sp.sinh(xs / 2)
        S2 = (xs / sp.sinh(xs / 2))**2
        Y1 = (-10 + sp.Rational(47, 2) * Xc - sp.Rational(42, 5) * Xc**2
              + sp.Rational(7, 10) * Xc**3
              + S2 * (-sp.Rational(21, 5) + sp.Rational(7, 5) * Xc))
        bracket += theta_e * float(Y1.subs(xs, x_freq))

    return float(y_compton * bracket)
    # check: theta_e=0, x=2 -> y*(2*coth(1)-4) = y*(-1.3739) (closed-form cross-check);
    #   non-rel null at x0=3.830 (bracket=0); theta_e=0.02 pushes the crossover up to ~3.94 (Itoh).


def silk_damping_scale(Omega_b, Omega_m, h_hubble, z_star=1090.0):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Physics']
    function: "Silk damping multipole from the photon-diffusion integral: k_D^{-2}=integral_0^{a_*} [c/(a^2 H)] [R^2/(1+R)+16/15]/(6(1+R) n_e sigma_T a) da over the expansion history (X_e=1), then l_D=k_D*d_C(z_*) with comoving distance d_C=(c/H0) integral dz/E"
    y_as_x: []
    :param Omega_b: "Baryon density parameter Omega_b"
    :param Omega_m: "Matter density parameter Omega_m"
    :param h_hubble: "Reduced Hubble constant H0/(100 km/s/Mpc)"
    :param z_star: "Redshift of last scattering (default 1090)"
    :return: "Silk damping multipole l_D = k_D * d_C(z_*) (dimensionless)"
    '''
    import numpy as np
    from scipy import integrate
    from scipy import constants as const

    c = const.c
    G = const.G
    m_p = const.m_p
    sigma_T = const.physical_constants['Thomson cross section'][0]
    Mpc = const.parsec * 1.0e6

    H0 = h_hubble * 100.0 * 1.0e3 / Mpc                       # 1/s
    Omega_g = 2.47e-5 / h_hubble**2                           # photons today
    Omega_r = Omega_g * (1.0 + 0.2271 * 3.046)               # +neutrinos
    Omega_L = 1.0 - Omega_m - Omega_r                         # flat closure
    a_star = 1.0 / (1.0 + z_star)

    rho_crit0 = 3.0 * H0**2 / (8.0 * np.pi * G)
    rho_b0 = Omega_b * rho_crit0
    X_H = 0.76                                                # hydrogen mass fraction
    n_e0 = X_H * rho_b0 / m_p                                 # ionized H electrons today

    def H_of_a(a):
        return H0 * np.sqrt(Omega_m * a**-3 + Omega_r * a**-4 + Omega_L)

    def R_of_a(a):
        return 0.75 * Omega_b / Omega_g * a                  # 3 rho_b/(4 rho_gamma)

    def integrand(a):
        R = R_of_a(a)
        H = H_of_a(a)
        n_e = n_e0 / a**3
        deta_da = c / (a**2 * H)                              # comoving dchi/da
        bracket = R**2 / (1.0 + R) + 16.0 / 15.0
        return deta_da * (1.0 / (6.0 * (1.0 + R) * n_e * sigma_T * a)) * bracket

    kD2_inv, _ = integrate.quad(integrand, 1e-8, a_star, limit=600)
    k_D = 1.0 / np.sqrt(kD2_inv)                              # comoving 1/m

    def inv_E(z):
        return 1.0 / np.sqrt(Omega_m * (1 + z)**3 + Omega_r * (1 + z)**4 + Omega_L)

    dC_int, _ = integrate.quad(inv_E, 0.0, z_star, limit=400)
    d_C = c / H0 * dC_int                                     # comoving distance, m (flat)
    return float(k_D * d_C)
    # check: Planck (Omega_b h^2=0.0224, Omega_m h^2=0.143, h=0.674) -> k_D~0.206/Mpc,
    #   d_C~13.9 Gpc, l_D=k_D*d_C ~ 2861 (X_e=1 diffusion integral, l_D=k_D*d_A convention);
    #   l_D rises ~ (Omega_b h^2)^{1/2} (more electrons -> shorter mfp -> larger k_D).
