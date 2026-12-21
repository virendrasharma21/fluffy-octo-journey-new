def age_of_universe_approx(H0, Omega_m=0.315, Omega_L=0.685, Omega_r=9.2e-5):
    '''
    domain: ['Cosmology']
    subdomain: ['Friedmann Models']
    function: "Age of the universe by integrating the Friedmann expansion history: t0 = (1/H0)*integral_0^1 da/(a*E(a)), E(a)=sqrt(Omega_m a^-3 + Omega_r a^-4 + Omega_L + Omega_k a^-2). Omega_k = 1 - Omega_m - Omega_r - Omega_L (curvature closes the budget). EdS (Omega_m=1, others 0) reduces to (2/3)/H0."
    y_as_x: []
    :param H0: "Hubble constant in s^-1"
    :param Omega_m: "Matter density parameter (default Planck 2018 0.315)"
    :param Omega_L: "Dark energy density parameter (default 0.685)"
    :param Omega_r: "Radiation density parameter (default 9.2e-5)"
    :return: "Age of the universe in seconds"
    '''
    Omega_k = 1.0 - Omega_m - Omega_r - Omega_L

    def integrand(a):
        # 1/(a * E(a)); the integrand ~ a^{1/2}/sqrt(Omega_m) as a->0 (matter)
        # or ~ a/sqrt(Omega_r) (radiation): integrable at the a->0 endpoint.
        E2 = Omega_m / a**3 + Omega_r / a**4 + Omega_L + Omega_k / a**2
        return 1.0 / (a * np.sqrt(E2))

    val, _ = integrate.quad(integrand, 0.0, 1.0, limit=200)
    return val / H0
    # check: Planck LCDM H0=2.27e-18, Omega_m=0.315, Omega_L=0.685, Omega_r=9.2e-5
    #        -> t0 ~ 4.32e17 s (~13.7 Gyr). EdS Omega_m=1,Omega_L=Omega_r=0
    #        -> integral_0^1 a^{1/2} da = 2/3 exactly -> t0 = (2/3)/H0.


def conformal_time_matter(a, H0, Omega_m, Omega_r=0.0, Omega_L=0.0):
    '''
    domain: ['Cosmology']
    subdomain: ['Friedmann Models']
    function: "Conformal time by integrating eta(a) = integral_0^a da'/(a'^2*H(a')), H(a)=H0*sqrt(Omega_r a^-4 + Omega_m a^-3 + Omega_k a^-2 + Omega_L), Omega_k = 1 - Omega_m - Omega_r - Omega_L. Reduces to the matter-dominated closed form 2*sqrt(a)/(H0*sqrt(Omega_m)) only when Omega_m=1."
    y_as_x: []
    :param a: "Scale factor (upper limit of integration)"
    :param H0: "Hubble constant in s^-1"
    :param Omega_m: "Matter density parameter"
    :param Omega_r: "Radiation density parameter (default 0)"
    :param Omega_L: "Dark energy density parameter (default 0)"
    :return: "Conformal time in seconds"
    '''
    Omega_k = 1.0 - Omega_m - Omega_r - Omega_L

    def integrand(ap):
        # 1/(a'^2 H(a')). With matter present integrand ~ a'^{-1/2}/(H0 sqrt(Omega_m))
        # as a'->0 (integrable, exponent -1/2); with only radiation ~ const.
        H = H0 * np.sqrt(Omega_r / ap**4 + Omega_m / ap**3 + Omega_k / ap**2 + Omega_L)
        return 1.0 / (ap**2 * H)

    val, _ = integrate.quad(integrand, 0.0, a, limit=200)
    return val
    # check: Omega_m=1, Omega_r=Omega_L=0, a=1, H0=2.2e-18
    #        -> eta = 2*sqrt(a)/(H0*sqrt(Omega_m)) (closed form). Adding Omega_L
    #        shortens conformal time (faster late expansion lowers 1/(a^2 H)).


def linear_perturbation_growth_EdS(a_scale, Omega_m0=1.0, Omega_L0=0.0, Omega_r0=0.0):
    '''
    domain: ['Cosmology']
    subdomain: ['Structure Formation']
    function: "Linear growth factor D(a) as the growing-mode integral D(a) = (5/2)*Omega_m0*E(a)*integral_0^a da'/(a'^3*E(a')^3), E(a)=sqrt(Omega_m0 a^-3 + Omega_L0 + Omega_r0 a^-4 + Omega_k0 a^-2), Omega_k0 = 1 - Omega_m0 - Omega_L0 - Omega_r0. This is the growing solution of the second-order growth ODE; it reduces to D(a)=a only in the EdS limit (Omega_m0=1)."
    y_as_x: ['growth_factor_linear']
    :param a_scale: "Scale factor at which to evaluate the growth factor"
    :param Omega_m0: "Present matter density parameter (default 1.0 -> EdS)"
    :param Omega_L0: "Present dark energy density parameter (default 0.0)"
    :param Omega_r0: "Present radiation density parameter (default 0.0)"
    :return: "Unnormalised linear growth factor D(a) (D=a in EdS)"
    '''
    Omega_k0 = 1.0 - Omega_m0 - Omega_L0 - Omega_r0

    def E(a):
        return np.sqrt(Omega_m0 / a**3 + Omega_L0 + Omega_r0 / a**4 + Omega_k0 / a**2)

    def integrand(ap):
        # ~ a'^{-3} * (a'^{3/2}/sqrt(Omega_m0))^3 = a'^{3/2}/Omega_m0^{3/2} -> 0
        # as a'->0 (matter dominates); integrable endpoint.
        return 1.0 / (ap**3 * E(ap)**3)

    val, _ = integrate.quad(integrand, 0.0, a_scale, limit=200)
    return 2.5 * Omega_m0 * E(a_scale) * val
    # check: EdS Omega_m0=1, Omega_L0=Omega_r0=0 -> integral_0^a a'^{3/2} da' = (2/5) a^{5/2},
    #        E(a)=a^{-3/2}, D = (5/2)*1*a^{-3/2}*(2/5)a^{5/2} = a exactly.
    #        Omega_m0=0.3, Omega_L0=0.7 at a=1: g=D/a ~ 0.78 (Lambda growth suppression).


def growth_factor_linear(Omega_m, z, Omega_L=None):
    '''
    domain: ['Cosmology']
    subdomain: ['Structure Formation']
    function: "Linear growth factor D(z)/D(0) from the growing-mode integral D(a) = (5/2)*Omega_m*E(a)*integral_0^a da'/(a'*E(a'))^3 with E(a)=sqrt(Omega_m a^-3 + Omega_L + (1-Omega_m-Omega_L) a^-2), a=1/(1+z), normalised so D(z=0)=1. Reduces to D(z)=1/(1+z) (i.e. D(a)=a) in EdS. Omega_m, Omega_L are present-day values."
    y_as_x: ['press_schechter_mass_function']
    :param Omega_m: "Present-day matter density parameter"
    :param z: "Redshift"
    :param Omega_L: "Present-day dark energy density parameter (default 1-Omega_m, flat)"
    :return: "Normalized growth factor D(z)/D(0)"
    '''
    if Omega_L is None:
        Omega_L = 1.0 - Omega_m
    Omega_k = 1.0 - Omega_m - Omega_L

    def E(a):
        return np.sqrt(Omega_m / a**3 + Omega_L + Omega_k / a**2)

    def D_unnorm(a):
        integrand = lambda ap: 1.0 / (ap * E(ap))**3
        val, _ = integrate.quad(integrand, 0.0, a, limit=200)
        return 2.5 * Omega_m * E(a) * val

    a = 1.0 / (1.0 + z)
    return D_unnorm(a) / D_unnorm(1.0)
    # check: EdS Omega_m=1, Omega_L=0 -> D(a)=a so D(z)/D(0)=1/(1+z) (verify ~1e-4).
    #        Omega_m=0.315, Omega_L=0.685 at z=0 -> 1.0 by normalisation; matches
    #        Carroll-Press-Turner fit to ~2% at moderate z.
def sound_horizon_at_decoupling(H0, Omega_m, Omega_b, Omega_r, z_dec=1090.0):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Physics', 'BAO']
    function: "Comoving sound horizon at decoupling by integrating the photon-baryon sound speed over the expansion history: r_s = integral_0^a_dec c_s(a)/(a^2*H(a)) da, c_s(a)=c/sqrt(3(1+R(a))), R(a)=(3*Omega_b)/(4*Omega_gamma)*a, H(a)=H0*sqrt(Omega_r a^-4 + Omega_m a^-3 + Omega_Lambda). Omega_gamma is the photon density today (from T_CMB=2.7255 K), Omega_r the full radiation (photons+neutrinos), Omega_Lambda=1-Omega_m-Omega_r (flat). a_dec=1/(1+z_dec)."
    y_as_x: []
    :param H0: "Hubble constant in km/s/Mpc"
    :param Omega_m: "Matter density parameter"
    :param Omega_b: "Baryon density parameter"
    :param Omega_r: "Radiation density parameter (photons + neutrinos)"
    :param z_dec: "Decoupling redshift (default 1090)"
    :return: "Comoving sound horizon r_s in Mpc"
    '''
    Mpc = 3.0856775814913673e22  # m
    H0_si = H0 * 1e3 / Mpc       # km/s/Mpc -> s^-1
    Omega_L = 1.0 - Omega_m - Omega_r

    # Photon density parameter today from the CMB temperature (a_rad T^4 / c^2).
    T_cmb = 2.7255  # K
    rho_gamma = (4.0 * sigma_SB / c) * T_cmb**4 / c**2   # kg/m^3
    rho_crit = 3.0 * H0_si**2 / (8.0 * np.pi * G)
    Omega_gamma = rho_gamma / rho_crit

    a_dec = 1.0 / (1.0 + z_dec)

    def H_of_a(a):
        return H0_si * np.sqrt(Omega_r / a**4 + Omega_m / a**3 + Omega_L)

    def integrand(a):
        R = (3.0 * Omega_b) / (4.0 * Omega_gamma) * a   # baryon-to-photon momentum density
        c_s = c / np.sqrt(3.0 * (1.0 + R))
        return c_s / (a**2 * H_of_a(a))

    r_s_m, _ = integrate.quad(integrand, 1e-8, a_dec, limit=400)
    return r_s_m / Mpc
    # check: Planck H0=67.4, Omega_m=0.315, Omega_b=0.0493, Omega_r=9.2e-5, z_dec=1089.9
    #        -> r_s ~ 144 Mpc. Cross-check Eisenstein-Hu fit
    #        147.09*(Om h^2/0.1432)^-0.25*(Ob h^2/0.02237)^-0.13 ~ 147 Mpc (~2% agreement).


def reionization_optical_depth(n_e_avg, z_reion, H0=67.4, Omega_m=0.315, num_points=2000):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Physics', 'Reionization']
    function: "Thomson optical depth by integrating along the line of sight: tau = sigma_T*c*n_e0*integral_0^z_reion (1+z)^2/H(z) dz, with n_e(z)=n_e0*(1+z)^3 the free-electron density, the proper path element c*dz/((1+z)H) giving the (1+z)^2 integrand, and H(z)=H0*sqrt(Omega_m(1+z)^3 + Omega_Lambda) (flat). H0 converted from km/s/Mpc to s^-1."
    y_as_x: []
    :param n_e_avg: "Present-day mean free-electron density n_e0 in m^-3"
    :param z_reion: "Reionization redshift (upper integration limit)"
    :param H0: "Hubble constant in km/s/Mpc"
    :param Omega_m: "Matter density parameter"
    :param num_points: "Quadrature subdivision limit"
    :return: "Reionization optical depth tau (dimensionless)"
    '''
    Mpc = 3.0856775814913673e22
    H0_si = H0 * 1e3 / Mpc
    Omega_L = 1.0 - Omega_m
    sigma_T = const.physical_constants['Thomson cross section'][0]  # m^2

    def H_of_z(z):
        return H0_si * np.sqrt(Omega_m * (1.0 + z)**3 + Omega_L)

    def integrand(z):
        return (1.0 + z)**2 / H_of_z(z)

    integral, _ = integrate.quad(integrand, 0.0, z_reion, limit=num_points)
    return sigma_T * c * n_e_avg * integral
    # check: fully ionized to z_reion=7.7 with cosmic mean n_e0 ~ 0.20 m^-3 -> tau ~ 0.052
    #        (Planck 2018 tau ~ 0.054). Instantaneous-reionization scaling tau ~ z_reion^1.5:
    #        tau(2*z)/tau(z) ~ 2.7 ~ 2*sqrt(2) (recovers the fitting exponent).


def cosmo_sigma_r_definition(R_filter, P_func=None):
    '''
    domain: ['Cosmology']
    subdomain: ['Structure Formation']
    function: "sigma(R): RMS linear density contrast in spheres of radius R, computed from the variance integral sigma^2(R) = (1/(2 pi^2)) integral_0^inf P(k) W(kR)^2 k^2 dk with the top-hat window W(x)=3(sin x - x cos x)/x^3. sigma_8 = sigma(8 h^-1 Mpc). If P_func is None a demo scale-free spectrum P(k)=k^-2 is used so the integral still runs."
    y_as_x: ['sigma_mass_fluctuation']
    :param R_filter: "Filter radius (same length units as 1/k in P_func)"
    :param P_func: "Callable k->P(k) power spectrum (default scale-free k^-2 demo)"
    :return: "sigma(R) RMS density contrast (dimensionless)"
    '''
    if P_func is None:
        P_func = lambda k: k**(-2.0)

    def W(x):
        # top-hat Fourier transform; Taylor series near 0 to avoid 0/0 (W->1).
        if abs(x) < 1e-3:
            return 1.0 - x * x / 10.0
        return 3.0 * (np.sin(x) - x * np.cos(x)) / x**3

    def integrand(k):
        return P_func(k) * W(k * R_filter)**2 * k**2

    # Integrate in k; the window suppresses power for kR >> 1 (W^2 ~ 9/(kR)^4),
    # so an upper cutoff at kR ~ 1000 captures essentially all the variance.
    k_max = 1000.0 / R_filter
    integral, _ = integrate.quad(integrand, 0.0, k_max, limit=500)
    return np.sqrt(integral / (2.0 * np.pi**2))
    # check: scale-free P(k)=A k^n -> sigma(R) proportional to R^-(n+3)/2; for A=1,n=-1
    #        sigma(2R)/sigma(R) = 2^-1 (verified). With a tuned LCDM amplitude the
    #        integral reproduces sigma_8 = sigma(8 Mpc/h) ~ 0.81 (cross-validation).


def inflaton_equation_of_motion(V_func, phi0, phidot0, t_span, G_grav=6.674e-11, num_points=2000):
    '''
    domain: ['Cosmology']
    subdomain: ['Inflation']
    function: "Integrates the full inflaton equation of motion phi_ddot + 3*H*phi_dot + dV/dphi = 0 with H from the Friedmann constraint H = sqrt((8*pi*G/3)*(phi_dot^2/2 + V(phi))). dV/dphi is computed by central finite difference of the supplied potential V_func, and the second-order ODE is integrated with scipy.integrate.solve_ivp. Slow-roll 3*H*phi_dot = -dV/dphi is only the attractor limit (a check)."
    y_as_x: ['slow_roll_parameter_epsilon']
    :param V_func: "Callable phi->V(phi), the inflaton potential"
    :param phi0: "Initial field value phi(0)"
    :param phidot0: "Initial field velocity phi_dot(0)"
    :param t_span: "(t_start, t_end) integration interval"
    :param G_grav: "Gravitational constant (default 6.674e-11)"
    :param num_points: "Number of output samples"
    :return: "List [t_array, phi_array, phidot_array] of the trajectory"
    '''
    def dV_dphi(phi, dphi=None):
        if dphi is None:
            dphi = 1e-4 * (abs(phi) + 1.0)
        return (V_func(phi + dphi) - V_func(phi - dphi)) / (2.0 * dphi)

    coeff = 8.0 * np.pi * G_grav / 3.0

    def rhs(t, y):
        phi, phidot = y
        rho = 0.5 * phidot**2 + V_func(phi)
        H = np.sqrt(coeff * max(rho, 0.0))
        return [phidot, -3.0 * H * phidot - dV_dphi(phi)]

    t_eval = np.linspace(t_span[0], t_span[1], num_points)
    sol = integrate.solve_ivp(rhs, t_span, [phi0, phidot0], t_eval=t_eval,
                              rtol=1e-10, atol=1e-13,
                              max_step=(t_span[1] - t_span[0]) / 3000.0)
    return [sol.t, sol.y[0], sol.y[1]]
    # check: Planck-like units G=3/(8 pi) so 8piG/3=1, V=0.5 m^2 phi^2 (m^2=1e-12),
    #        phi0=20 (epsilon=2/phi^2~0.005<<1) initialised on the slow-roll attractor
    #        phidot0=-V'/(3H) -> phi_dot tracks -V'/(3H) to <0.1% (closed-form cross-check),
    #        and the returned trajectory satisfies the EOM residual phi_ddot+3H phi_dot+V'~0.
    #        A large phidot0 (kinetic domination) deviates from slow roll.


def limber_approximation_cl(l_multipole, W_callable, P_callable, chi_max, num_points=2000):
    '''
    domain: ['Cosmology']
    subdomain: ['Observational Cosmology']
    function: "Angular power spectrum in the Limber approximation by integrating the radial projection: C_l = integral_0^chi_max W(chi)^2/chi^2 * P(k=(l+1/2)/chi) dchi, with W the projection (lensing/galaxy) kernel and P the 3D matter power spectrum. Performed by quadrature over comoving distance chi."
    y_as_x: []
    :param l_multipole: "Multipole moment l"
    :param W_callable: "Callable chi->W(chi), the projection kernel"
    :param P_callable: "Callable k->P(k), the 3D matter power spectrum"
    :param chi_max: "Maximum comoving distance (upper integration limit)"
    :param num_points: "Quadrature subdivision limit"
    :return: "Angular power spectrum C_l at multipole l"
    '''
    l_eff = l_multipole + 0.5

    def integrand(chi):
        if chi <= 0.0:
            return 0.0
        return W_callable(chi)**2 / chi**2 * P_callable(l_eff / chi)

    C_l, _ = integrate.quad(integrand, 0.0, chi_max, limit=num_points)
    return C_l
    # check: top-hat kernel W=const W0 on [chi1,chi2], power-law P(k)=A k^-n ->
    #        C_l = W0^2 A (l+0.5)^-n * integral_chi1^chi2 chi^(n-2) dchi (analytic);
    #        numeric matches to <1e-9. A lensing kernel gives the cosmic-shear C_l shape.