def string_tension_qcd(V_of_r=None, r_large=None, sigma_GeV_fm=0.44):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['QCD', 'Confinement']
    function: "QCD string tension sigma as the large-r slope of the static quark-antiquark potential V(r). If a callable V_of_r (e.g. Cornell V(r)=V0 - alpha_s/r + sigma*r) is supplied, sigma = dV/dr evaluated at r_large via a central finite difference (the Coulomb term ~ alpha_s/r^2 vanishes at large r, leaving the linear coefficient). Otherwise sigma[GeV^2] is obtained from the literal sigma_GeV_fm using the natural-unit conversion sigma[GeV^2] = sigma[GeV/fm] / 0.197327 GeV*fm."
    y_as_x: ['cornell_potential']
    :param V_of_r: "Optional callable V(r) (GeV) of separation r; sigma is extracted as its large-r derivative"
    :param r_large: "Separation (same units as V_of_r expects) at which to evaluate the asymptotic slope; default 5 in those units"
    :param sigma_GeV_fm: "Fallback literal string tension in GeV/fm when V_of_r is None"
    :return: "String tension (slope dV/dr in the units of V_of_r, or GeV^2 for the literal path)"
    '''
    import numpy as _np
    if V_of_r is not None:
        r0 = 5.0 if r_large is None else float(r_large)
        # central finite difference for dV/dr at the large-r asymptote
        hstep = 1e-4 * max(abs(r0), 1.0)
        slope = (V_of_r(r0 + hstep) - V_of_r(r0 - hstep)) / (2.0 * hstep)
        return float(slope)
    # natural-unit conversion: 1 fm = 1/(0.197327 GeV) -> GeV/fm = GeV * 0.197327 GeV,
    # so sigma[GeV^2] = sigma[GeV/fm] / 0.197327 (hbar*c = 0.197327 GeV*fm)
    return float(sigma_GeV_fm) / 0.197327
    # check: V=lambda r:-0.5/r+0.18*r -> dV/dr at r=5 = 0.18 + 0.5/25 = 0.20 GeV^2;
    #        literal path 0.44/0.197327 = 2.2298 GeV^2 (closed-form cross-check)


def thomson_scattering_cross_section(diff_xsec_func=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['QED']
    function: "Thomson cross-section obtained by integrating a differential cross-section over solid angle: sigma = int_0^2pi int_0^pi (dsigma/dOmega)(theta) sin(theta) dtheta dphi. The default polarization-averaged Thomson form dsigma/dOmega = (r_e^2/2)(1+cos^2 theta) integrates to (8*pi/3) r_e^2; supplying a Klein-Nishina differential form recovers the finite-photon-energy total cross-section."
    y_as_x: ['klein_nishina_cross_section', 'eddington_luminosity']
    :param diff_xsec_func: "Optional callable dsigma/dOmega(theta) in m^2/sr; defaults to the Thomson form (r_e^2/2)(1+cos^2 theta)"
    :return: "Total cross-section in m^2 from the solid-angle integral"
    '''
    import numpy as _np
    from scipy import integrate as _integ
    r_e = e_charge**2 / (4 * _np.pi * epsilon_0 * m_e * c**2)
    if diff_xsec_func is None:
        diff_xsec_func = lambda th: 0.5 * r_e**2 * (1.0 + _np.cos(th)**2)
    # azimuthal integral gives 2*pi; integrate dsigma/dOmega * sin(theta) over polar angle
    integrand = lambda th: 2.0 * _np.pi * diff_xsec_func(th) * _np.sin(th)
    sigma, _err = _integ.quad(integrand, 0.0, _np.pi, limit=200)
    return float(sigma)
    # check: default Thomson integrand -> (8*pi/3) r_e^2 = 6.6524587e-29 m^2 (closed form);
    #        Klein-Nishina at E->0 reduces to the same Thomson limit


def transition_radiation_threshold(gamma_val, omega_p=None, n_interfaces=1):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Detector Physics']
    function: "Total transition-radiation energy from the Ginzburg-Frank spectrum at a single vacuum-medium boundary, integrated over frequency. With u = omega/(gamma*omega_p) the angular-integrated spectrum is dW/d(hbar*omega) = (alpha/pi)[(1+2u^2) ln(1+1/u^2) - 2], so W = (alpha*hbar/pi) gamma omega_p int_0^inf [(1+2u^2) ln(1+1/u^2) - 2] du = (alpha/3) gamma hbar omega_p per interface (the integral equals pi/3). Scaled by n_interfaces."
    y_as_x: ['transition_radiation_photons']
    :param gamma_val: "Lorentz factor of the charged particle"
    :param omega_p: "Plasma (angular) frequency of the radiator in rad/s; if None, a typical radiator hbar*omega_p = 30 eV is used"
    :param n_interfaces: "Number of vacuum-medium interfaces (energy adds incoherently for a stack)"
    :return: "Total transition-radiation energy in joules"
    '''
    import numpy as _np
    from scipy import integrate as _integ
    if omega_p is None:
        omega_p = 30.0 * eV / hbar  # typical radiator hbar*omega_p ~ 30 eV
    # Ginzburg-Frank angular-integrated frequency spectrum (dimensionless integrand in u)
    integrand = lambda u: (1.0 + 2.0 * u**2) * _np.log1p(1.0 / u**2) - 2.0
    # split the [0, inf) domain at 1 for accurate quadrature (slowly convergent tail)
    I1, _e1 = _integ.quad(integrand, 0.0, 1.0, limit=200)
    I2, _e2 = _integ.quad(integrand, 1.0, _np.inf, limit=200)
    spectral_integral = I1 + I2  # == pi/3
    W = (alpha_fs * hbar / _np.pi) * gamma_val * omega_p * spectral_integral
    return float(W * n_interfaces)
    # check: gamma=1000, hbar*omega_p=30 eV -> W = (alpha/3)*1000*30 eV = 73.0 eV per interface
    #        (spectral_integral = pi/3 closed-form cross-check); W scales linearly in gamma
