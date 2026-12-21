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
