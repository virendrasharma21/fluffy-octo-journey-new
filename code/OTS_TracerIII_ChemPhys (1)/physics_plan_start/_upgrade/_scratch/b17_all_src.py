def dark_energy_density_evolution(rho_de_0, w_of_a, z):
    '''
    domain: ['Cosmology']
    subdomain: ['Dark Energy']
    function: "DE density from the continuity equation for a GENERAL equation of state w(a): rho_DE(z) = rho_DE(0)*exp[3*integral_a^1 (1+w(a'))/a' da'] with a=1/(1+z). The integral is done numerically (scipy.integrate.quad); for CPL w=w0+wa(1-a) it reduces to the closed form (cross-check)."
    y_as_x: ['friedmann_equation_flat']
    :param rho_de_0: "Present DE density in kg/m^3"
    :param w_of_a: "Dark-energy equation of state as a callable of the scale factor a, w(a) (dimensionless). E.g. CPL: lambda a: w0 + wa*(1-a)"
    :param z: "Redshift"
    :return: "DE density at z in kg/m^3"
    '''
    a = 1.0 / (1.0 + z)
    integrand = lambda ap: (1.0 + w_of_a(ap)) / ap
    integral, _ = integrate.quad(integrand, a, 1.0, limit=200)
    return float(rho_de_0 * np.exp(3.0 * integral))
    # check: cosmological constant w(a)=-1 -> integrand 0 -> rho == rho0 at every z.
    # CPL w0=-0.9, wa=-0.1, z=1 (a=0.5): closed form rho/rho0 = (1+z)^{3(1+w0+wa)} exp(-3 wa z/(1+z))
    #   = 2^{0} * exp(-3*(-0.1)*1/2) = exp(0.15) ~ 1.16183.


def fisher_matrix_element(model_callable, theta0, C_inv, i, j, dtheta=1e-5):
    '''
    domain: ['Cosmology']
    subdomain: ['Observational Cosmology', 'Statistics']
    function: "Fisher matrix element F_ij = (dmu/dtheta_i)^T C^-1 (dmu/dtheta_j), where the model derivatives are computed by central finite differences of a model observable vector mu(theta) about theta0 (the hard part is the derivative, not the contraction)."
    y_as_x: []
    :param model_callable: "Callable mapping a parameter vector theta (array of length p) to a predicted data/observable vector mu (array of length n)"
    :param theta0: "Fiducial parameter vector (length p) at which the Fisher matrix is evaluated"
    :param C_inv: "Inverse data covariance matrix C^-1 (n x n array)"
    :param i: "Index of the first parameter (0-based)"
    :param j: "Index of the second parameter (0-based)"
    :param dtheta: "Relative/absolute step for the central finite difference (default 1e-5)"
    :return: "Fisher matrix element F_ij (float)"
    '''
    theta0 = np.asarray(theta0, dtype=float)
    C_inv = np.asarray(C_inv, dtype=float)

    def dmu(idx):
        step = dtheta * max(1.0, abs(theta0[idx]))
        tp = theta0.copy(); tp[idx] += step
        tm = theta0.copy(); tm[idx] -= step
        return (np.asarray(model_callable(tp), dtype=float)
                - np.asarray(model_callable(tm), dtype=float)) / (2.0 * step)

    dmu_i = dmu(i)
    dmu_j = dmu(j)
    return float(np.einsum('a,ab,b->', dmu_i, C_inv, dmu_j))
    # check: linear model mu = A theta, A = [[1,0],[0,2]], C_inv = I -> F = A^T A = diag(1,4),
    #   so F_00=1, F_11=4, F_01=0, independent of theta0; marginalized sigma_i = sqrt((F^-1)_ii).


def linear_growth_rate(Omega_m, z, a_init=1e-3):
    '''
    domain: ['Cosmology']
    subdomain: ['Structure Formation']
    function: "Growth rate f = d ln D/d ln a obtained by integrating the linear growth ODE D'' + (3/a + E'/E) D' - (3/2) Omega_m(a)/a^2 D = 0 in a flat LCDM background (E(a)=sqrt(Omega_m a^-3 + Omega_L), Omega_L=1-Omega_m), then f = a D'/D. The Omega_m(z)^0.55 fit is kept only as cross-check."
    y_as_x: []
    :param Omega_m: "Matter density parameter (present)"
    :param z: "Redshift"
    :param a_init: "Initial scale factor for the ODE integration (matter-era start, default 1e-3)"
    :return: "Growth rate f (dimensionless)"
    '''
    Omega_L = 1.0 - Omega_m
    a_end = 1.0 / (1.0 + z)

    def E2(a):
        return Omega_m * a**-3 + Omega_L

    def dE_over_E(a):
        # E^2 = Om a^-3 + OL -> 2 E E' = -3 Om a^-4 -> E'/E = -3 Om a^-4 / (2 E^2)
        return -3.0 * Omega_m * a**-4 / (2.0 * E2(a))

    def Om_a(a):
        return Omega_m * a**-3 / E2(a)

    def rhs(a, y):
        D, Dp = y
        ddD = -(3.0 / a + dE_over_E(a)) * Dp + 1.5 * Om_a(a) / a**2 * D
        return [Dp, ddD]

    # matter-era growing-mode initial conditions: D ~ a, D' ~ 1
    sol = integrate.solve_ivp(rhs, (a_init, a_end), [a_init, 1.0],
                              rtol=1e-9, atol=1e-12, dense_output=True, method='RK45')
    D, Dp = sol.y[0, -1], sol.y[1, -1]
    return float(a_end * Dp / D)
    # check: EdS Omega_m=1 -> D ~ a exactly so f=1 at all z (integrand reduces to D''+ (3/a) D' -3/(2a^2) D=0,
    #   D=a is the growing solution). LCDM Omega_m=0.3, z=0 -> f ~ 0.51 ~ Omega_m(0)^0.55.


def cmb_angular_power_spectrum_cl(l_multipole, A_s, n_s, eta0_minus_etastar, k_pivot=0.05):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Physics']
    function: "CMB temperature C_l from the Sachs-Wolfe line-of-sight integral C_l = (4 pi/9) integral (dk/k) P_R(k) j_l(k*Delta_eta)^2 with primordial spectrum P_R(k)=A_s (k/k_pivot)^{n_s-1} and SW transfer Delta_l=(1/3) j_l(k*Delta_eta). The k-integral is done numerically (scipy.integrate.quad); the function returns l(l+1)C_l/(2 pi)."
    y_as_x: ['sachs_wolfe_effect']
    :param l_multipole: "Multipole l (integer)"
    :param A_s: "Primordial scalar amplitude A_s (dimensionless, ~2e-9)"
    :param n_s: "Scalar spectral index"
    :param eta0_minus_etastar: "Comoving distance to last scattering eta0 - eta_* (same length units as 1/k_pivot)"
    :param k_pivot: "Pivot wavenumber k0 (default 0.05, units inverse of eta0_minus_etastar)"
    :return: "l(l+1)C_l/(2 pi) (dimensionless)"
    '''
    from scipy import special
    l = int(l_multipole)
    deta = float(eta0_minus_etastar)
    # substitute x = k*Delta_eta (dk/k = dx/x); j_l(x)^2 has support x ~ l .. few*l.
    # P_R(k)/k dk = A_s (k/k0)^{n_s-1} dx/x with k = x/Delta_eta. Factor A_s OUT of the
    # quadrature so the integrand is O(1) (else A_s~1e-9 sits below quad's epsabs and the
    # adaptive rule terminates prematurely with garbage).
    kp_deta = k_pivot * deta  # so (k/k0) = x / kp_deta

    def shape(x):
        jl = special.spherical_jn(l, x)
        return (x / kp_deta)**(n_s - 1.0) * jl * jl / x

    x_lo = 1e-8
    x_hi = max(200.0, 30.0 * (l + 1))
    val, _ = integrate.quad(shape, x_lo, x_hi, limit=600)
    C_l = (4.0 * np.pi / 9.0) * A_s * val
    return float(l * (l + 1) * C_l / (2.0 * np.pi))
    # check: scale-invariant n_s=1 -> integral = (4 pi A_s/9) * int_0^inf j_l(x)^2/x dx
    #   = (4 pi A_s/9) * 1/(2 l(l+1)); thus l(l+1)C_l/(2pi) = A_s/9 = const plateau, independent of l.


def cosmo_bao_scale(z_drag=1060.0, Omega_m=0.315, Omega_b=0.0493, H0=67.4,
                    T_cmb=2.725, N_eff=3.046):
    '''
    domain: ['Cosmology']
    subdomain: ['Observational Cosmology']
    function: "Sound horizon at the drag epoch from its defining integral r_s = integral_{z_drag}^inf c_s(z)/H(z) dz, with c_s(z)=c/sqrt(3(1+R)), R=3 Omega_b/(4 Omega_gamma (1+z)) and H(z) including radiation (photons + neutrinos). Computed by scipy.integrate.quad; the Planck value ~147 Mpc is only a cross-check."
    y_as_x: ['sound_horizon_at_decoupling']
    :param z_drag: "Baryon drag redshift (default 1060, Planck 2018)"
    :param Omega_m: "Present matter density parameter"
    :param Omega_b: "Present baryon density parameter"
    :param H0: "Hubble constant in km/s/Mpc"
    :param T_cmb: "CMB temperature in K (sets Omega_gamma)"
    :param N_eff: "Effective number of neutrino species"
    :return: "Comoving sound horizon r_s at the drag epoch in Mpc"
    '''
    Mpc_m = 3.0856775814913673e22
    H0_si = H0 * 1e3 / Mpc_m
    rho_crit = 3 * H0_si**2 / (8 * np.pi * G)
    rho_gamma = (4 * sigma_SB / c) * T_cmb**4 / c**2
    Omega_gamma = rho_gamma / rho_crit
    Omega_nu = Omega_gamma * (7.0 / 8.0) * (4.0 / 11.0)**(4.0 / 3.0) * N_eff
    Omega_r = Omega_gamma + Omega_nu

    def integrand(z):
        R = 3.0 * Omega_b / (4.0 * Omega_gamma * (1.0 + z))
        c_s = c / np.sqrt(3.0 * (1.0 + R))                       # m/s
        H_z = H0_si * np.sqrt(Omega_m * (1 + z)**3 + Omega_r * (1 + z)**4)
        return c_s / H_z                                          # metres (comoving) per unit z

    val, _ = integrate.quad(integrand, z_drag, 1e6, limit=400)
    return float(val / Mpc_m)
    # check: Planck 2018 params, z_drag=1060 -> r_s ~ 146.6 Mpc (cross-validation vs measured 147.09).
    # Higher Omega_b -> larger R -> lower sound speed -> smaller r_s (sv: Omega_b=0.06 -> ~143.6 Mpc).


def cosmo_cmb_first_peak(z_star=1090.0, Omega_m=0.315, Omega_b=0.0493,
                         Omega_L=0.685, H0=67.4, T_cmb=2.725, N_eff=3.046):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Physics']
    function: "First acoustic-peak multipole l_1 = (1 - delta) * pi * D_M(z*)/r_s(z*), where the transverse comoving (angular-diameter) distance D_M and the sound horizon r_s are BOTH evaluated as integrals (scipy.integrate.quad), with curvature handled via the sinn correction; delta = 0.30 Omega_m^0.1 is the acoustic driving/phase shift. The hardcoded l_1~220 is only the flat-LCDM cross-check."
    y_as_x: ['cmb_acoustic_peak_spacing']
    :param z_star: "Recombination redshift z_* (default 1090)"
    :param Omega_m: "Present matter density parameter"
    :param Omega_b: "Present baryon density parameter"
    :param Omega_L: "Dark-energy density parameter (curvature = 1 - Omega_m - Omega_L - Omega_r)"
    :param H0: "Hubble constant in km/s/Mpc"
    :param T_cmb: "CMB temperature in K (sets the radiation density)"
    :param N_eff: "Effective number of neutrino species"
    :return: "First acoustic-peak multipole l_1 (dimensionless)"
    '''
    Mpc_m = 3.0856775814913673e22
    H0_si = H0 * 1e3 / Mpc_m
    rho_crit = 3 * H0_si**2 / (8 * np.pi * G)
    rho_gamma = (4 * sigma_SB / c) * T_cmb**4 / c**2
    Omega_gamma = rho_gamma / rho_crit
    Omega_nu = Omega_gamma * (7.0 / 8.0) * (4.0 / 11.0)**(4.0 / 3.0) * N_eff
    Omega_r = Omega_gamma + Omega_nu
    Omega_k = 1.0 - Omega_m - Omega_L - Omega_r
    D_H = c / H0_si                                              # Hubble distance, metres

    def E(z):
        return np.sqrt(Omega_m * (1 + z)**3 + Omega_r * (1 + z)**4
                       + Omega_k * (1 + z)**2 + Omega_L)

    # line-of-sight comoving distance to z_star
    D_c = D_H * integrate.quad(lambda z: 1.0 / E(z), 0.0, z_star, limit=400)[0]
    # transverse comoving (curvature-corrected) distance D_M
    if abs(Omega_k) < 1e-7:
        D_M = D_c
    elif Omega_k > 0:                                            # open
        sk = np.sqrt(Omega_k)
        D_M = D_H / sk * np.sinh(sk * D_c / D_H)
    else:                                                        # closed
        sk = np.sqrt(-Omega_k)
        D_M = D_H / sk * np.sin(sk * D_c / D_H)

    # sound horizon at z_star
    def cs_over_H(z):
        R = 3.0 * Omega_b / (4.0 * Omega_gamma * (1.0 + z))
        c_s = c / np.sqrt(3.0 * (1.0 + R))
        return c_s / (H0_si * E(z))

    r_s = integrate.quad(cs_over_H, z_star, 1e6, limit=400)[0]
    l_A = np.pi * D_M / r_s
    phase = 0.30 * Omega_m**0.1                                  # driving/phase shift of the 1st peak
    return float(l_A * (1.0 - phase))
    # check: flat LCDM Planck params, z*=1090 -> l_A ~ 302, l_1 ~ 222 (cross-check vs observed ~220).
    # Open universe (Omega_L=0.6 -> Omega_k>0) raises D_M and l_1 (~250); closed lowers it (~204).


def cosmo_thermal_relic_xsec(target_Omega_h2=0.12, m_chi_GeV=100.0, g_star=90.0,
                             g_dof=2.0, x_i=1.0, x_f=500.0):
    '''
    domain: ['Cosmology']
    subdomain: ['Dark Matter']
    function: "Thermally-averaged annihilation cross-section <sigma v> that yields a target relic abundance, obtained by integrating the Boltzmann freeze-out ODE dY/dx = -(lambda/x^2)(Y^2 - Y_eq^2) (x=m/T, in log-Y form, scipy.integrate.solve_ivp) for the comoving abundance Y and root-finding <sigma v> with scipy.optimize.brentq so that Omega_chi h^2 = target. The canonical 3e-26 cm^3/s is only the cross-check."
    y_as_x: ['wimp_relic_abundance']
    :param target_Omega_h2: "Target dark-matter relic density Omega_DM h^2 (default 0.12)"
    :param m_chi_GeV: "Dark-matter particle mass in GeV"
    :param g_star: "Relativistic degrees of freedom at freeze-out (~90)"
    :param g_dof: "Internal degrees of freedom of the WIMP (default 2)"
    :param x_i: "Initial x=m/T for the integration (default 1)"
    :param x_f: "Final x=m/T (post freeze-out, default 500)"
    :return: "Thermal relic annihilation cross-section <sigma v> in cm^3/s"
    '''
    M_Pl = 1.220910e19                  # Planck mass, GeV
    GEV2_TO_CM3_S = 1.16733e-17         # 1 GeV^-2 (=0.389 mb) * c -> cm^3/s
    s0 = 2891.2                         # present entropy density, cm^-3
    rho_c_over_h2 = 1.0537e-5           # rho_crit/h^2, GeV/cm^3

    def lnYeq(x):
        pref = (45.0 / (2 * np.pi**4)) * np.sqrt(np.pi / 8.0) * (g_dof / g_star)
        return np.log(pref) + 1.5 * np.log(x) - x

    def omega_h2(sigma_v_cm3_s):
        sv_nat = sigma_v_cm3_s / GEV2_TO_CM3_S           # GeV^-2
        lam = sv_nat * (2 * np.pi**2 / 45.0) * g_star * m_chi_GeV * M_Pl / (1.66 * np.sqrt(g_star))

        def rhs(x, W):
            w = W[0]
            lye = lnYeq(x)
            return [-(lam / x**2) * (np.exp(w) - np.exp(2 * lye - w))]

        sol = integrate.solve_ivp(rhs, (x_i, x_f), [lnYeq(x_i)],
                                  rtol=1e-9, atol=1e-12, method='BDF')
        Y_inf = np.exp(sol.y[0, -1])
        return m_chi_GeV * Y_inf * s0 / rho_c_over_h2

    # root-find in log10(<sigma v>) space (well-conditioned across orders of magnitude)
    g = lambda u: omega_h2(10.0**u) - target_Omega_h2
    u_sol = optimize.brentq(g, -28.0, -23.0, xtol=1e-8, rtol=1e-8)
    return float(10.0**u_sol)
    # check: target Omega h^2=0.12, m=100 GeV, g_*=90 -> <sigma v> ~ 2.0e-26 cm^3/s (canonical
    # thermal WIMP value, freeze-out x_f ~ 23); Omega h^2 scales ~ 1/<sigma v> (wimp_relic_abundance).


def d_factor_decay(rho_profile, l_min, l_max):
    '''
    domain: ['Cosmology']
    subdomain: ['Dark Matter', 'Indirect Detection']
    function: "Dark-matter decay D-factor as the line-of-sight INTEGRAL D = integral_{l_min}^{l_max} rho_DM(l) dl (column density), evaluated for an arbitrary density profile along the LOS via scipy.integrate.quad. The uniform-slab D=rho*L is just the constant-profile special case (cross-check). (J-factor uses integral rho^2 dl.)"
    y_as_x: []
    :param rho_profile: "Callable rho(l) giving the DM mass/energy density at line-of-sight coordinate l (GeV/cm^3 with l in kpc, or kg/m^3 with l in m; units propagate to D)"
    :param l_min: "Lower line-of-sight limit (same length unit as used inside rho_profile)"
    :param l_max: "Upper line-of-sight limit"
    :return: "Decay D-factor (column density) = integral rho dl; e.g. GeV/cm^3 * kpc, or kg/m^2 in SI"
    '''
    val, _ = integrate.quad(rho_profile, l_min, l_max, limit=200)
    return float(val)
    # check: constant rho=0.4 over L=8.5 -> 0.4*8.5 = 3.4 (matches old uniform slab); rho=0 -> 0.
    # NFW rho_s/((r/rs)(1+r/rs)^2) along an offset LOS integrates to a finite column density.


def galaxy_two_point_correlation(P_of_k, r, k_min=1e-4, k_max=1e3, n_grid=4000):
    '''
    domain: ['Cosmology']
    subdomain: ['Structure Formation', 'Galaxy Clustering']
    function: "Two-point correlation function as the 3D isotropic Fourier/Hankel transform of the matter power spectrum: xi(r) = (1/(2 pi^2)) integral_0^inf P(k) [sin(kr)/(kr)] k^2 dk = (1/(2 pi^2 r)) integral k P(k) sin(kr) dk, evaluated with scipy.integrate.quad using the oscillatory 'sin' weight. The empirical power law xi=(r/r0)^-gamma is recovered only for a scale-free P(k)~k^{gamma-3} (cross-check)."
    y_as_x: ['press_schechter_mass_function']
    :param P_of_k: "Callable P(k) giving the (matter/galaxy) power spectrum at wavenumber k (units of [length]^3)"
    :param r: "Comoving separation r (same length unit as 1/k)"
    :param k_min: "Lower wavenumber limit of the transform integral"
    :param k_max: "Upper wavenumber limit of the transform integral"
    :param n_grid: "Subdivision limit for the oscillatory quadrature"
    :return: "Correlation function xi(r) (dimensionless)"
    '''
    # integrate f(k) = k * P(k) against sin(k r) :  xi = 1/(2 pi^2 r) * int f(k) sin(kr) dk
    f = lambda k: k * P_of_k(k)
    val, _ = integrate.quad(f, k_min, k_max, weight='sin', wvar=r, limit=n_grid)
    return float(val / (2.0 * np.pi**2 * r))
    # check: scale-free P(k)=A k^{n} with n=gamma-3 gives xi(r) = (A/(2 pi^2)) Gamma(gamma-1)
    # sin(pi(gamma-1)/2) r^{-gamma}, i.e. xi ~ r^{-gamma}; ratio xi(r1)/xi(r2)=(r1/r2)^{-gamma}.
