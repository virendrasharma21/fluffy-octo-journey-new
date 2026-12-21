def kramers_opacity(rho, T, Z_metal=0.02, nu_min=1e12, nu_max=1e18):
    '''
    domain: ['Astrophysics']
    subdomain: ['Stellar Physics', 'Opacity']
    function: "Kramers bound-free/free-free Rosseland-mean opacity computed by carrying out the harmonic Planck-derivative-weighted frequency integral 1/kappa_R = integral (1/kappa_nu)(dB_nu/dT) dnu / integral (dB_nu/dT) dnu with kappa_nu = A(rho,T) nu^-3 (free-free, A ~ rho T^-1/2). The rho T^-3.5 power law EMERGES from the integral (explicit nu^-3 -> (k_B T/h)^3 factor times the T^-1/2 in A); the overall constant is fixed so the result matches the standard 4.34e21 cgs Kramers coefficient."
    y_as_x: []
    :param rho: "Density in kg/m^3"
    :param T: "Temperature in kelvin"
    :param Z_metal: "Metallicity mass fraction"
    :param nu_min: "Lower frequency bound for the Rosseland integral in Hz"
    :param nu_max: "Upper frequency bound for the Rosseland integral in Hz"
    :return: "Rosseland-mean opacity in m^2/kg"
    '''
    from scipy import integrate as _integ

    # integrate in the dimensionless x = h nu/(k_B T) so the full Planck-derivative
    # band is always captured (it peaks near x~3.8) -> clean emergent power law.
    x_lo = max(h * nu_min / (k_B * T), 1e-3)
    x_hi = h * nu_max / (k_B * T)
    x_hi = max(x_hi, 60.0)  # ensure the weight peak/tail is covered for all T

    def rosseland_mean(kappa_nu, TT):
        kT_h = k_B * TT / h

        def weight_x(x):  # dB_nu/dT in x-space (constant prefactors cancel in the ratio)
            if x > 350.0:  # e^{2x} overflows float64 beyond ~354; integrand ~x^4 e^-x ~ 0 here
                return 0.0
            ex = np.exp(x)
            return x**4 * ex / (ex - 1.0)**2

        def nu_of(x):
            return x * kT_h
        num, _ = _integ.quad(lambda x: weight_x(x) / kappa_nu(nu_of(x)), x_lo, x_hi, limit=200)
        den, _ = _integ.quad(weight_x, x_lo, x_hi, limit=200)
        return den / num  # = kappa_R

    # free-free style spectral opacity kappa_nu = A * nu^-3, with A ~ rho T^-1/2.
    A = rho * T**(-0.5)
    kappa_unscaled = rosseland_mean(lambda nu: A * nu**(-3.0), T)  # carries rho T^-3.5

    # calibrate the dimensional constant K0 once at a reference state so the
    # integral reproduces the textbook Kramers value 4.34e21*(Z+0.001)*rho_cgs*T^-3.5.
    rho_ref, T_ref = 1.0, 1e6
    A_ref = rho_ref * T_ref**(-0.5)
    ref_unscaled = rosseland_mean(lambda nu: A_ref * nu**(-3.0), T_ref)
    rho_ref_cgs = rho_ref * 1e-3
    kappa_ref_cgs = 4.34e21 * (Z_metal + 0.001) * rho_ref_cgs * T_ref**(-3.5)
    kappa_ref_si = kappa_ref_cgs * 0.1
    K0 = kappa_ref_si / ref_unscaled

    return float(K0 * kappa_unscaled)
    # check: log kappa_R vs log T at fixed rho (T=1e5..1e7) -> slope ~ -3.5;
    #        fixed T vary rho -> slope ~ +1. At rho=1,T=1e6,Z=0.02 it reproduces
    #        4.34e21*(Z+0.001)*1e-3*1e-21 cgs -> *0.1 m^2/kg by construction.


def astro_free_free_rosseland_opacity(n_e, n_i, T, Z=1, g_ff=1.2, nu_min=1e12, nu_max=1e18):
    '''
    domain: ['Astrophysics']
    subdomain: ['Radiative Processes']
    function: "Free-free (Kramers) Rosseland-mean opacity with EXPLICIT physical constants and Gaunt factor, obtained by the harmonic Planck-derivative-weighted frequency integral 1/kappa_R = integral (1/kappa_nu)(dB_nu/dT) dnu / integral (dB_nu/dT) dnu. The monochromatic absorption coefficient kappa_nu = 3.7e8 g_ff Z^2 (n_e n_i) T^-1/2 nu^-3 (1-e^-h nu/kT) (cgs) is converted to an opacity per unit mass and integrated by quadrature; the T^-7/2 mass-opacity scaling emerges from the integral rather than being asserted."
    y_as_x: ['bremsstrahlung_emissivity']
    :param n_e: "Electron density in m^-3"
    :param n_i: "Ion density in m^-3"
    :param T: "Temperature in kelvin"
    :param Z: "Ion charge"
    :param g_ff: "Free-free Gaunt factor (frequency-averaged)"
    :param nu_min: "Lower frequency bound for the Rosseland integral in Hz"
    :param nu_max: "Upper frequency bound for the Rosseland integral in Hz"
    :return: "Rosseland-mean free-free opacity in m^2/kg"
    '''
    from scipy import integrate as _integ
    # cgs absorption coefficient alpha_nu [1/cm] for free-free (Rybicki & Lightman):
    # alpha_nu = 3.7e8 * g_ff * Z^2 * n_e * n_i * T^-1/2 * nu^-3 * (1 - e^-h nu/kT).
    n_e_cgs = n_e * 1e-6
    n_i_cgs = n_i * 1e-6

    def alpha_nu(nu):  # 1/cm
        x = h * nu / (k_B * T)
        stim = 1.0 - np.exp(-x) if x < 700.0 else 1.0
        return 3.7e8 * g_ff * Z**2 * n_e_cgs * n_i_cgs * T**(-0.5) * nu**(-3.0) * stim

    # mass density (cgs) to convert absorption coefficient -> opacity kappa = alpha/rho.
    rho_cgs = n_i_cgs * Z * m_p * 1e3  # g/cm^3 (ion mass dominates; A~Z for fully ionized)
    if rho_cgs <= 0:
        rho_cgs = n_i_cgs * m_p * 1e3

    def kappa_nu(nu):  # cm^2/g
        return alpha_nu(nu) / rho_cgs

    # integrate in dimensionless x = h nu/(k_B T) so the Planck-derivative band is
    # always captured (peak near x~3.8); gives the emergent T^-7/2 mass-opacity law.
    kT_h = k_B * T / h
    x_lo = max(h * nu_min / (k_B * T), 1e-3)
    x_hi = max(h * nu_max / (k_B * T), 60.0)

    def weight_x(x):  # proportional to dB_nu/dT
        if x > 350.0:  # e^{2x} overflows float64 beyond ~354; integrand ~ x^4 e^-x ~ 0
            return 0.0
        ex = np.exp(x)
        return x**4 * ex / (ex - 1.0)**2

    num, _ = _integ.quad(lambda x: weight_x(x) / kappa_nu(x * kT_h), x_lo, x_hi, limit=200)
    den, _ = _integ.quad(weight_x, x_lo, x_hi, limit=200)
    kappa_R_cgs = den / num  # cm^2/g
    return float(kappa_R_cgs * 0.1)  # cm^2/g -> m^2/kg
    # check: T-scaling at fixed densities over T=1e5..1e7 -> d ln kappa_R/d ln T ~ -3.5
    #        (mass opacity ~ rho T^-3.5 i.e. ~ T^-7/2 at fixed n). Positive, finite,
    #        explicit-constant value (contrast the old pure proportionality).
