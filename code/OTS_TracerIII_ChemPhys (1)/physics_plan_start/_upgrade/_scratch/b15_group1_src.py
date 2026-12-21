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
