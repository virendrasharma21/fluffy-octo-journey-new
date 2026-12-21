def absorption_cross_section_line(f_osc, nu0, gamma_nat, nu_grid=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Atomic Physics', 'Spectroscopy']
    function: "Frequency-dependent absorption cross-section for a single line with a normalized Lorentzian profile: sigma(nu) = (e^2/(4*eps0*m_e*c)) * f_osc * L(nu), L(nu)=(gamma/2pi)/((nu-nu0)^2+(gamma/2)^2). With nu_grid given, returns sigma(nu) on the grid (m^2); with nu_grid None, returns the band-integrated cross-section S = integral sigma(nu) dnu = pi*e^2*f_osc/(4*pi*eps0*m_e*c) (the oscillator-strength sum rule) by quadrature over the Lorentzian."
    y_as_x: []
    :param f_osc: "Oscillator strength (dimensionless)"
    :param nu0: "Line-center frequency in Hz"
    :param gamma_nat: "Natural linewidth (FWHM) in Hz"
    :param nu_grid: "Optional frequency grid in Hz; if None the line-integrated cross-section is returned"
    :return: "Peak cross-section in m^2"
    '''
    # Classical line strength prefactor (SI): pi*r_e*c with r_e = e^2/(4 pi eps0 m_e c^2),
    # so e^2/(4 eps0 m_e c) carries the (m^2 * Hz) integrated cross-section per unit f.
    prefactor = e_charge**2 / (4.0 * epsilon_0 * m_e * c)
    half = gamma_nat / 2.0

    def lorentzian(nu):
        # Area-normalized Lorentzian: integral over all nu equals 1.
        return (gamma_nat / (2.0 * np.pi)) / ((nu - nu0) ** 2 + half ** 2)

    def sigma(nu):
        return prefactor * f_osc * lorentzian(nu)

    if nu_grid is not None:
        return prefactor * f_osc * lorentzian(np.asarray(nu_grid, dtype=float))

    # Band-integrated cross-section by quadrature over the (symmetric) Lorentzian.
    # Substitute u = half * t so the integrand is O(1) with unit half-width; the bare
    # Lorentzian is ~1e-9 wide and ~1e-15 tall, far below quad's default epsabs, so we
    # integrate the dimensionless kernel 1/(t^2+1) and restore the analytic prefactors.
    #   integral_{-inf}^{inf} (gamma/2pi)/(u^2+half^2) du = (gamma/2pi)*(1/half)*J,
    #   J = integral_{-inf}^{inf} dt/(t^2+1).
    def kernel(t):
        return 1.0 / (t * t + 1.0)

    J, _err = integrate.quad(kernel, -np.inf, np.inf, limit=400)
    line_integral = (gamma_nat / (2.0 * np.pi)) * (J / half)   # -> 1.0 analytically
    S = prefactor * f_osc * line_integral
    return float(S)
    # check: f_osc=0.4162 (Ly-alpha), nu0=2.466e15 Hz, gamma_nat=6.27e8 Hz.
    # Integrated S = e^2*f_osc/(4 eps0 m_e c) = pi*r_e*c*f_osc
    #   = pi*2.8179e-15*2.998e8*0.4162 = 1.105e-6 m^2*Hz (independent of gamma).
    # Peak sigma(nu0) = prefactor*f_osc*(2/(pi*gamma_nat)) scales as f_osc/gamma_nat.
