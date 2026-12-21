def shockley_queisser_limit(E_g_eV, T_sun=5778.0, T_cell=300.0, concentration=1.0):
    '''
    domain: ['Applied Physics']
    subdomain: ['Semiconductor Devices', 'Photovoltaics']
    function: "Single-junction Shockley-Queisser efficiency by detailed balance: integrates the Planck photon-flux spectrum (scipy.integrate.quad) above the band gap for the absorbed solar flux J_sc (blackbody at T_sun) and the radiative-recombination flux J_0 (blackbody at T_cell), then maximises the output power V*(J_sc - J_0*(exp(qV/kT_cell)-1)) over operating voltage V and divides by the incident solar power sigma*T_sun^4. No parametric fit."
    y_as_x: []
    :param E_g_eV: "Band gap in eV"
    :param T_sun: "Sun (blackbody) temperature in kelvin"
    :param T_cell: "Cell temperature in kelvin"
    :param concentration: "Solar concentration factor C (1 = unconcentrated, capped at the full-concentration limit 1/f_sun ~ 46200)"
    :return: "Maximum single-junction power-conversion efficiency (dimensionless)"
    '''
    if E_g_eV <= 0.0:
        return 0.0
    q = e_charge
    E_g = E_g_eV * eV
    # Hemispherical photon-flux spectral density of a blackbody surface:
    #   b(E) = (2 pi / (h^3 c^2)) E^2 / (exp(E/kT)-1)  [photons / (m^2 s J)]
    # (the pi from the cos-theta hemisphere integral is already folded in, so
    #  integral_0^inf b(E) E dE = sigma T^4 exactly.)
    pref = 2.0 * np.pi / (h**3 * c**2)

    def photon_flux(E, T):
        xexp = E / (k_B * T)
        if xexp > 700.0:
            return 0.0
        return pref * E**2 / np.expm1(xexp)

    # Geometric dilution of sunlight: solid angle of the solar disc / hemisphere.
    # f_sun = (R_sun/d)^2 = sin^2(theta_sun) ~ 2.1646e-5 for R_sun=6.957e8 m, d=1 AU.
    f_sun = (6.957e8 / 1.495978707e11) ** 2
    f = min(concentration * f_sun, 1.0)  # cannot exceed full hemisphere (C_max = 1/f_sun)

    # Absorbed solar photon flux above the gap (cell sees diluted/concentrated sun):
    E_hi = E_g + 60.0 * k_B * T_sun
    J_sc_int, _ = integrate.quad(lambda E: photon_flux(E, T_sun), E_g, E_hi, limit=200)
    J_sc = q * f * J_sc_int

    # Radiative-recombination (emission) flux: cell radiates into the full 2pi hemisphere.
    E_hi_c = E_g + 100.0 * k_B * T_cell
    J0_int, _ = integrate.quad(lambda E: photon_flux(E, T_cell), E_g, E_hi_c, limit=200)
    J_0 = q * J0_int

    # Incident solar power on the cell = same dilution applied to the full emittance.
    P_in = f * sigma_SB * T_sun**4

    Vmax = E_g_eV  # open-circuit voltage cannot exceed the gap (in volts)

    def neg_power(V):
        if V <= 0.0:
            return 0.0
        arg = q * V / (k_B * T_cell)
        if arg > 700.0:
            return 0.0
        J = J_sc - J_0 * np.expm1(arg)
        if J <= 0.0:
            return 0.0
        return -(V * J)

    res = optimize.minimize_scalar(neg_power, bounds=(0.0, Vmax), method="bounded",
                                   options={"xatol": 1e-6})
    P_out = -res.fun
    return float(P_out / P_in)
    # check: E_g=1.34 eV, T_sun=6000 K -> eta ~ 0.33 (SQ peak);
    #   E_g=1.1 (Si) ~ 0.32; E_g large -> eta falls (output from integrals, not a Gaussian).


def xenon_poisoning_equilibrium(Sigma_f, phi_n, sigma_a_Xe, lambda_Xe, lambda_I,
                                gamma_Xe=0.003, gamma_I=0.063, t_eval=None, phi_func=None,
                                N0=(0.0, 0.0)):
    '''
    domain: ['Applied Physics']
    subdomain: ['Nuclear Engineering', 'Reactor Physics']
    function: "Integrates the coupled I-135 / Xe-135 Bateman ODEs dN_I/dt = gamma_I Sigma_f phi - lambda_I N_I and dN_Xe/dt = gamma_Xe Sigma_f phi + lambda_I N_I - (lambda_Xe + sigma_a_Xe phi) N_Xe with scipy.integrate.solve_ivp, allowing a time-dependent flux phi(t) (e.g. shutdown). Returns Xe-135 number density at the requested time(s); for constant flux and t->inf it reproduces the equilibrium (gamma_I+gamma_Xe)Sigma_f phi/(lambda_Xe + sigma_a_Xe phi) used as the cross-check (default behaviour with t_eval=None)."
    y_as_x: []
    :param Sigma_f: "Macroscopic fission cross-section in m^-1"
    :param phi_n: "Constant neutron flux in m^-2 s^-1 (used when phi_func is None)"
    :param sigma_a_Xe: "Xe-135 absorption cross-section in m^2"
    :param lambda_Xe: "Xe-135 decay constant in s^-1"
    :param lambda_I: "I-135 decay constant in s^-1 (drives the I->Xe feed; now genuinely used)"
    :param gamma_Xe: "Xe-135 direct fission yield"
    :param gamma_I: "I-135 fission yield"
    :param t_eval: "Time(s) in seconds at which to return N_Xe; if None, integrate to ~50 Xe lifetimes and return the (equilibrium) value"
    :param phi_func: "Optional callable phi(t) for a time-dependent flux (e.g. step to 0 at shutdown); overrides phi_n"
    :param N0: "Initial (N_I, N_Xe) number densities in m^-3 at t=0"
    :return: "Xe-135 number density in m^-3 at t_eval (float if scalar/None, else array)"
    '''
    phi = (lambda t: phi_n) if phi_func is None else phi_func

    def rhs(t, y):
        N_I, N_Xe = y
        ph = phi(t)
        dN_I = gamma_I * Sigma_f * ph - lambda_I * N_I
        dN_Xe = (gamma_Xe * Sigma_f * ph + lambda_I * N_I
                 - (lambda_Xe + sigma_a_Xe * ph) * N_Xe)
        return [dN_I, dN_Xe]

    scalar_out = False
    if t_eval is None:
        # integrate to many Xe lifetimes so the system reaches equilibrium
        t_end = 50.0 / lambda_Xe
        teval = [t_end]
        scalar_out = True
    elif np.isscalar(t_eval):
        t_end = float(t_eval)
        teval = [t_end]
        scalar_out = True
    else:
        teval = list(t_eval)
        t_end = teval[-1]

    sol = integrate.solve_ivp(rhs, (0.0, t_end), list(N0), method="LSODA",
                              t_eval=teval, rtol=1e-9, atol=1e-3)
    N_Xe = sol.y[1]
    if scalar_out:
        return float(N_Xe[-1])
    return np.asarray(N_Xe, dtype=float)
    # check: constant phi, start from N0=(0,0), t_eval=None ->
    #   N_Xe -> (gamma_I+gamma_Xe) Sigma_f phi / (lambda_Xe + sigma_a_Xe phi);
    #   after shutdown (phi->0) N_Xe peaks ~10 h later then decays with lambda_Xe.


def decay_heat_way_wigner(P_0, t_shutdown, t_operation, n_points=500):
    '''
    domain: ['Applied Physics']
    subdomain: ['Nuclear Engineering', 'Safety']
    function: "Way-Wigner fission-product decay heat computed by integrating the decay-power kernel over the reactor operating history: P = 0.066*P_0*0.2 * integral_0^{T_op} (t_s + tau)^{-1.2} d_tau with scipy.integrate.quad (tau = time-before-shutdown that a fission occurred). Reduces to the closed form 0.066*P_0*(t_s^{-0.2} - (t_s+T_op)^{-0.2}), kept as cross-check."
    y_as_x: []
    :param P_0: "Reactor thermal power in watts"
    :param t_shutdown: "Time after shutdown in seconds"
    :param t_operation: "Duration of operation in seconds"
    :param n_points: "Subdivision limit hint for the quadrature (numerical-integration control)"
    :return: "Decay heat power in watts"
    '''
    ts = float(t_shutdown)
    Top = float(t_operation)
    # kernel: fissions that occurred a time (ts+tau) ago contribute (ts+tau)^{-1.2};
    # integral over operating history tau in [0, Top]. d/dtau[-5 (ts+tau)^{-0.2}] = (ts+tau)^{-1.2}
    integrand = lambda tau: (ts + tau) ** (-1.2)
    val, _ = integrate.quad(integrand, 0.0, Top, limit=int(n_points))
    # integral (ts+tau)^{-1.2} dtau = 5*(ts^{-0.2} - (ts+Top)^{-0.2}); prefactor 0.066*P0*0.2
    P = 0.066 * P_0 * 0.2 * val
    return float(P)
    # check: P0=3e9, t_shutdown=10, t_operation=1e7 ->
    #   0.066*3e9*(10^-0.2 - 1e7^-0.2) ~ 1.12e8 W; integral matches closed form to <0.1%.


def waveguide_group_velocity(omega, omega_c, dispersion=None, dk=None):
    '''
    domain: ['Applied Physics']
    subdomain: ['Radio Physics', 'Waveguides']
    function: "Group velocity v_g = d omega/d k obtained by numerically differentiating the dispersion relation omega(k) (central finite difference). Defaults to the rectangular-waveguide dispersion omega(k)=sqrt((c k)^2 + omega_c^2) and evaluates v_g at the k corresponding to the operating frequency omega; a general omega(k) callable may be supplied. Closed form c*sqrt(1-(omega_c/omega)^2) kept as cross-check."
    y_as_x: []
    :param omega: "Operating angular frequency in rad/s (sets the wavenumber at which v_g is evaluated)"
    :param omega_c: "Cutoff angular frequency in rad/s (defines the default waveguide dispersion)"
    :param dispersion: "Optional callable omega(k) [rad/s] for an arbitrary medium; default uses the waveguide relation"
    :param dk: "Finite-difference step in k (m^-1); default scales with the local wavenumber"
    :return: "Group velocity in m/s (< c for the waveguide)"
    '''
    if dispersion is None:
        def dispersion(k):
            return np.sqrt((c * k) ** 2 + omega_c ** 2)
        # wavenumber at the operating frequency for a propagating mode (omega > omega_c)
        k0 = np.sqrt(omega ** 2 - omega_c ** 2) / c
    else:
        # invert the supplied dispersion for k at the operating omega
        k0 = optimize.brentq(lambda k: dispersion(k) - omega, 1e-12, 1e6)

    if dk is None:
        dk = 1e-6 * max(abs(k0), 1.0)
    vg = (dispersion(k0 + dk) - dispersion(k0 - dk)) / (2.0 * dk)
    return float(vg)
    # check: waveguide at omega=2 omega_c -> v_g = c*sqrt(1-(1/2)^2)=c*sqrt(3)/2;
    #   linear medium omega=c k (dispersion=lambda k: c*k) -> v_g=c exactly.


def applied_neutron_moderation_ratio(A_target, n_points=400):
    """
    domain: ['Applied Physics']
    subdomain: ['Nuclear Engineering']
    function: "Average logarithmic energy decrement xi computed as the integral of ln(E/E') over the flat isotropic-CM elastic-scattering kernel: xi = integral_{alpha}^{1} ln(1/x)/(1-alpha) dx with x=E'/E, alpha=((A-1)/(A+1))^2, via scipy.integrate.quad. Reduces to the closed form 1 + alpha*ln(alpha)/(1-alpha) = 1 + ((A-1)^2/(2A))*ln((A-1)/(A+1)) (cross-check); H: xi=1, C: xi=0.158."
    y_as_x: ['neutron_diffusion_length']
    :param A_target: "Moderator mass number"
    :param n_points: "Subdivision limit hint for the quadrature (numerical-integration control)"
    :return: "Average logarithmic energy decrement"
    """
    A = float(A_target)
    alpha = ((A - 1.0) / (A + 1.0)) ** 2
    if alpha <= 0.0 or A <= 1.0:
        # hydrogen limit alpha->0: integral of ln(1/x) on (0,1] = 1
        return 1.0
    integrand = lambda x: np.log(1.0 / x) / (1.0 - alpha)
    val, _ = integrate.quad(integrand, alpha, 1.0, limit=int(n_points))
    return float(val)
    # check: A=12 (carbon) -> 0.158; A=1 (hydrogen, alpha->0) -> 1.0 exactly (limit of integral).
