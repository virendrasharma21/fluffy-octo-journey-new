def mhd_anomalous_resistivity_estimate(omega_pe, nu_eff=None, spectrum_func=None,
                                       n_e=None, T_e=None, k_min=None, k_max=None):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Resistive MHD']
    function: "Anomalous resistivity eta_anom = m_e*nu_eff/(n_e*e^2) = nu_eff/(epsilon_0*omega_pe^2). For ion-acoustic turbulence the effective momentum-scattering rate is NOT fundamental: nu_eff = omega_pe * W/(n_e*k_B*T_e), where the dimensionless turbulence level W/(n_e k_B T_e) comes from the spectral field energy W = integral over k of epsilon_0*|E(k)|^2/2 dk (Sagdeev). When spectrum_func(k)=|E(k)|^2 is supplied this routine scipy.integrate.quad's it over [k_min,k_max] to build nu_eff before substitution; reduces to eta = nu_eff/(epsilon_0*omega_pe^2) (closed-form cross-check) when nu_eff is given directly."
    y_as_x: ['magnetic_diffusivity']
    :param omega_pe: "Electron plasma frequency in rad/s"
    :param nu_eff: "Effective collision frequency from turbulence in 1/s; if given, used directly (back-compatible). If None it is built from the spectrum integral."
    :param spectrum_func: "Callable |E(k)|^2 in (V/m)^2 per (1/m), the turbulent electric-field power spectral density vs wavenumber k. Required when nu_eff is None."
    :param n_e: "Electron number density in 1/m^3 (required when integrating the spectrum)"
    :param T_e: "Electron temperature in kelvin (required when integrating the spectrum)"
    :param k_min: "Lower wavenumber bound of the turbulent spectrum in 1/m (defaults to ~0)"
    :param k_max: "Upper wavenumber bound of the turbulent spectrum in 1/m (defaults to inverse Debye length k_De)"
    :return: "Anomalous resistivity in ohm m"
    '''
    from scipy import integrate as _integ
    if nu_eff is None:
        if spectrum_func is None or n_e is None or T_e is None:
            raise ValueError("Provide nu_eff directly, or spectrum_func with n_e and T_e to integrate the turbulent spectrum.")
        # Debye wavenumber sets the natural ion-acoustic upper cutoff: k_De = omega_pe/v_th_e.
        v_th_e = np.sqrt(k_B * T_e / m_e)
        k_De = omega_pe / v_th_e
        a = 0.0 if k_min is None else float(k_min)
        b = k_De if k_max is None else float(k_max)
        # Total turbulent field energy density W = integral epsilon_0*|E(k)|^2/2 dk  (real calculus).
        integrand = lambda kk: epsilon_0 * spectrum_func(kk) / 2.0
        W, _err = _integ.quad(integrand, a, b, limit=200)
        # Sagdeev ion-acoustic anomalous collision rate: nu_eff = omega_pe * W/(n_e k_B T_e).
        turb_level = W / (n_e * k_B * T_e)
        nu_eff = omega_pe * turb_level
    return nu_eff / (epsilon_0 * omega_pe**2)
    # check: n_e=1e19, omega_pe=sqrt(n_e e^2/(eps0 m_e))~1.784e11, nu_eff=1e6 -> eta=nu_eff/(eps0 omega_pe^2)
    #   = m_e*nu_eff/(n_e e^2) ~ 3.549e-6 ohm m (two closed forms agree to machine precision).
    #   Spectrum path: T_e=1e6 K, flat |E(k)|^2 = E0^2 over [0,k_De] chosen so W/(n_e k_B T_e)=1e-5
    #   reproduces nu_eff = 1e-5*omega_pe and hence eta = 1e-5/(eps0 omega_pe).
