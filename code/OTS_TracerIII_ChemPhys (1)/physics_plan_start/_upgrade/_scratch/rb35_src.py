def reynolds_film_drainage_rate(h0, R_film, mu_visc, F_press, t_eval, R_of_h=None):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Surfactants', 'Thin Films']
    function: "Reynolds drainage: integrate dh/dt = -2*h^3*F/(3*mu*pi*R^4) to get film thickness h(t)"
    y_as_x: []
    :param h0: "Initial film thickness in metres"
    :param R_film: "Film radius in metres (used when R_of_h is None)"
    :param mu_visc: "Viscosity in Pa s"
    :param F_press: "Pressing force in newtons"
    :param t_eval: "Time at which to report the film thickness in seconds"
    :param R_of_h: "Optional callable R(h) for a flattening film (no closed form); defaults to constant R_film"
    :return: "Film thickness h(t_eval) in metres obtained by integrating the nonlinear Reynolds ODE"
    '''
    # Integrate the nonlinear Reynolds drainage ODE dh/dt = -2 h^3 F/(3 mu pi R(h)^4)
    # rather than returning the instantaneous RHS.  For a flattening film R depends on h,
    # so there is no elementary closed form and solve_ivp is the honest object.
    if R_of_h is None:
        R_fun = lambda h: R_film
    else:
        R_fun = R_of_h

    def rhs(t, y):
        h = max(y[0], 0.0)
        R = R_fun(h)
        return [-2.0 * h**3 * F_press / (3.0 * mu_visc * np.pi * R**4)]

    if t_eval <= 0.0:
        return float(h0)

    sol = integrate.solve_ivp(
        rhs, (0.0, t_eval), [h0], method="LSODA",
        rtol=1e-10, atol=1e-14, dense_output=True,
    )
    return float(sol.y[0, -1])
    # check: h0=1e-6, R=1e-3, mu=1e-3, F=1e-6, t=10 -> solve_ivp h(t) matches closed form
    #        h0/sqrt(1+4 F h0^2 t/(3 mu pi R^4)) to < 1e-8 relative; t=0 -> h0; t->inf ~ t^{-1/2}.


def soft_matter_maier_saupe_nematic_ordering(T, U_ms, S_guess=0.5):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Liquid Crystals']
    function: "MS self-consistency: solve S = <P2(cos theta)>_Boltzmann with weight exp(m P2), m=U*S/(k_B T)"
    y_as_x: ['maier_saupe_order_parameter']
    :param T: "Temperature in kelvin"
    :param U_ms: "MS interaction strength in joules"
    :param S_guess: "Initial guess for the ordered-branch root"
    :return: "Self-consistent nematic order parameter S (stable branch)"
    '''
    # Real orientational thermal average via quadrature, then solve the fixed point S = F(S).
    # F(S) = <P2(x)>_w with w(x) = exp(m P2(x)), m = U S/(k_B T), x = cos(theta) in [0,1].
    def P2(x):
        return 0.5 * (3.0 * x**2 - 1.0)

    def F_of_S(S):
        m = U_ms * S / (k_B * T)
        # numerator <P2 exp(m P2)> and denominator <exp(m P2)> over x in [0,1]
        num = integrate.quad(lambda x: P2(x) * np.exp(m * P2(x)), 0.0, 1.0)[0]
        den = integrate.quad(lambda x: np.exp(m * P2(x)), 0.0, 1.0)[0]
        return num / den

    def free_energy(S):
        # Landau-type MS free energy per particle (units of k_B T): mean-field self-consistent F.
        # f = 0.5 U S^2 - k_B T ln Z(m),  m = U S/(k_B T),  Z = integral_0^1 exp(m P2) dx
        m = U_ms * S / (k_B * T)
        Z = integrate.quad(lambda x: np.exp(m * P2(x)), 0.0, 1.0)[0]
        return 0.5 * U_ms * S**2 - k_B * T * np.log(Z)

    g = lambda S: S - F_of_S(S)
    # Always have the trivial isotropic root S=0.  Below T_NI there are TWO positive roots:
    # a small UNSTABLE saddle and a large STABLE nematic branch.  Bracket every sign change
    # of g on (0,1) and keep the LARGEST root (the stable ordered branch).
    S_ordered = 0.0
    try:
        grid = np.linspace(1e-3, 0.9995, 400)
        vals = np.array([g(s) for s in grid])
        roots = []
        for i in range(len(grid) - 1):
            if vals[i] * vals[i + 1] < 0.0:
                roots.append(optimize.brentq(g, grid[i], grid[i + 1], xtol=1e-12, rtol=1e-12))
        if roots:
            S_ordered = max(roots)
        elif np.all(vals > 0):
            # no bracket found and g>0 everywhere -> only isotropic root
            S_ordered = 0.0
        else:
            sol = optimize.fsolve(g, S_guess, full_output=True)
            cand = float(sol[0][0])
            if 1e-4 < cand < 1.0 and abs(g(cand)) < 1e-6:
                S_ordered = cand
    except Exception:
        S_ordered = 0.0

    if S_ordered <= 1e-4:
        return 0.0
    # First-order transition: pick whichever branch (0 vs ordered) has lower free energy.
    if free_energy(S_ordered) <= free_energy(0.0):
        return float(S_ordered)
    return 0.0
    # check: U/(k_B T) ~ 4.55 -> ordered root jumps to S ~ 0.43 (first order, Maier-Saupe);
    #        large U/(k_B T) (deep nematic) -> S -> 1; U/(k_B T) below ~4.54 -> only S=0.


def soft_matter_optical_trapping_stiffness_gradient(n_bead, n_medium, R, wavelength, P_laser, w_beam, rho=None, z=0.0):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Colloids', 'Optical Trapping']
    function: "Gradient force F_grad = (2 pi n_m R^3/c)*((m^2-1)/(m^2+2))*grad I(rho,z) for a Gaussian beam"
    y_as_x: ['optical_tweezer_force']
    :param n_bead: "Bead refractive index"
    :param n_medium: "Medium refractive index"
    :param R: "Bead radius in metres"
    :param wavelength: "Vacuum wavelength in metres"
    :param P_laser: "Laser power in watts"
    :param w_beam: "Beam waist (1/e^2 radius) at focus in metres"
    :param rho: "Radial position in metres (defaults to w_beam/2 if None)"
    :param z: "Axial position in metres (default 0, the focus)"
    :return: "Radial gradient force in newtons (negative = restoring toward the beam axis)"
    '''
    # Honest gradient force: differentiate the Gaussian-beam intensity I(rho,z) symbolically
    # and multiply by the Clausius-Mossotti (Rayleigh dipole) polarizability prefactor.
    if rho is None:
        rho = 0.5 * w_beam
    m_rel = n_bead / n_medium

    # Gaussian beam intensity in the medium.  Rayleigh range uses wavelength in the medium.
    rho_s, z_s = sp.symbols('rho z', real=True)
    lam_med = wavelength / n_medium
    z_R = sp.pi * w_beam**2 / lam_med
    w_z = w_beam * sp.sqrt(1 + (z_s / z_R)**2)
    I_expr = (2 * P_laser / (sp.pi * w_z**2)) * sp.exp(-2 * rho_s**2 / w_z**2)

    dI_drho = sp.diff(I_expr, rho_s)
    grad_I = float(dI_drho.subs({rho_s: rho, z_s: z}))

    # Clausius-Mossotti polarizability prefactor: alpha = 4 pi eps0 n_m^2 R^3 (m^2-1)/(m^2+2).
    # Gradient force F = (alpha / (2 c n_m eps0)) grad I = (2 pi n_m R^3 / c)*((m^2-1)/(m^2+2)) grad I.
    prefactor = (2.0 * np.pi * n_medium * R**3 / c) * ((m_rel**2 - 1.0) / (m_rel**2 + 2.0))
    return float(prefactor * grad_I)
    # check: n_bead=1.57, n_medium=1.33, R=0.5e-6, lam=1064e-9, P=0.1, w0=1e-6, rho=w0/2
    #        -> finite negative (restoring) radial force ~ -1e-13..-1e-11 N; rho=0 -> 0 by symmetry.
    #        closed-form grad_rho I at z=0 = -4 rho I/w0^2 with I=2P/(pi w0^2) exp(-2 rho^2/w0^2).


def creep_compliance_sls(J_0, L_spectrum, t, tau_grid):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Rheology', 'Viscoelasticity']
    function: "Creep compliance from retardation spectrum: J(t) = J_0 + integral L(tau)(1-exp(-t/tau)) dtau"
    y_as_x: []
    :param J_0: "Instantaneous (glassy) compliance in Pa^-1"
    :param L_spectrum: "Callable L(tau): retardation spectrum density in Pa^-1 per unit tau"
    :param t: "Time in seconds"
    :param tau_grid: "Array of retardation times in seconds defining the integration support"
    :return: "Creep compliance J(t) in Pa^-1 from the retardation-spectrum integral"
    '''
    # General linear-viscoelastic creep: integrate the retardation spectrum rather than
    # returning a single-exponential closed form.  SLS is the delta-spectrum special case.
    tau_grid = np.asarray(tau_grid, dtype=float)
    kernel = np.array([L_spectrum(tau) * (1.0 - np.exp(-t / tau)) for tau in tau_grid])
    J_delayed = float(np.trapezoid(kernel, tau_grid))
    return float(J_0) + J_delayed
    # check: an approximate-delta spectrum (narrow Gaussian in ln tau, total weight J_1) at
    #        tau_ret reproduces J_0 + J_1*(1-exp(-t/tau_ret)); t->inf -> J_0 + integral L dtau.


def kramers_kronig_optical(k_imag, omega_array, omega_target, eps_pole=None):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Colloids', 'Optical Properties']
    function: "Kramers-Kronig: n(omega)-1 = (2/pi)*P*integral_0^inf omega'*k(omega')/(omega'^2-omega^2) domega'"
    y_as_x: []
    :param k_imag: "k(omega') array: imaginary part of the refractive index sampled on omega_array"
    :param omega_array: "Frequency array (positive, increasing) in rad/s"
    :param omega_target: "Target frequency in rad/s at which to evaluate n-1"
    :param eps_pole: "Optional half-width for pole exclusion (default: min grid spacing)"
    :return: "Real-index minus one, n(omega_target)-1, via the Cauchy principal-value integral"
    '''
    # Honest Cauchy principal value: integrand omega' k(omega')/(omega'^2 - omega^2) diverges
    # at omega'=omega.  Use Maclaurin's method (skip the singular node and integrate the
    # remaining samples), which is the standard symmetric-exclusion PV estimator on a grid.
    omega_array = np.asarray(omega_array, dtype=float)
    k_imag = np.asarray(k_imag, dtype=float)

    # locate the node nearest the pole and excise the singular sample (Maclaurin PV).
    idx = int(np.argmin(np.abs(omega_array - omega_target)))
    if eps_pole is None:
        d = np.diff(omega_array)
        eps_pole = float(np.min(d)) * 0.5 if d.size else 0.0

    # mark nodes within eps_pole of the pole (symmetric exclusion of the singularity)
    near = np.abs(omega_array - omega_target) <= eps_pole
    if not np.any(near):
        near[idx] = True
    denom = omega_array**2 - omega_target**2
    safe_denom = np.where(near, 1.0, denom)  # avoid 0/0 warning at excised node(s)
    integrand = np.where(near, 0.0, omega_array * k_imag / safe_denom)
    pv = np.trapezoid(integrand, omega_array)
    return float((2.0 / np.pi) * pv)
    # check: Lorentzian k(w)=A gamma w/((w0^2-w^2)^2+gamma^2 w^2) -> KK reproduces
    #        n-1 = A (w0^2-w^2)/((w0^2-w^2)^2+gamma^2 w^2) at sampled frequencies (to a few %).
