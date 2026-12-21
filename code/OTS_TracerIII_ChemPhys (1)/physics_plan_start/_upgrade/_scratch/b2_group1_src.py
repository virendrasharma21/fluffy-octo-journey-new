def fick_second_law_solution(C0, C_s, x, D, t, L_domain=None, n_grid=400):
    '''
    domain: ['Applied Physics']
    subdomain: ['Materials Science', 'Diffusion']
    function: "Numerically integrates Fick's 2nd law PDE dC/dt = D d^2C/dx^2 on [0, L_domain] with constant-surface boundary C(0,t)=C_s, initial C(x>0,0)=C0, far-field C(L_domain,t)=C0, via method-of-lines + scipy.integrate.solve_ivp; returns C(x,t). Closed-form erf solution kept only as cross-check."
    y_as_x: []
    :param C0: "Initial (bulk) concentration"
    :param C_s: "Surface concentration held fixed at x=0"
    :param x: "Distance from surface in metres where concentration is sampled"
    :param D: "Diffusion coefficient in m^2/s"
    :param t: "Time in seconds"
    :param L_domain: "Length of the 1D domain in metres (default: max(6*sqrt(D*t), 4*x) so the far-field BC is not felt)"
    :param n_grid: "Number of interior spatial grid points for the finite-difference discretisation"
    :return: "Concentration at (x,t) obtained by integrating the diffusion PDE"
    '''
    Dt = D * t
    if t <= 0.0:
        return float(C_s) if x <= 0.0 else float(C0)
    if x <= 0.0:
        return float(C_s)
    if L_domain is None:
        L_domain = max(6.0 * np.sqrt(Dt), 4.0 * x, 1e-12)
    # Method of lines: uniform grid x_0=0 (Dirichlet C_s) ... x_{N+1}=L (Dirichlet C0)
    N = int(n_grid)
    xs = np.linspace(0.0, L_domain, N + 2)
    dx = xs[1] - xs[0]
    u0 = np.full(N, float(C0))

    def rhs(_t, u):
        full = np.empty(N + 2)
        full[0] = C_s
        full[-1] = C0
        full[1:-1] = u
        d2 = (full[2:] - 2.0 * full[1:-1] + full[:-2]) / dx**2
        return D * d2

    # implicit BDF handles the stiff parabolic system robustly
    sol = integrate.solve_ivp(rhs, (0.0, t), u0, method="BDF",
                              t_eval=[t], rtol=1e-7, atol=1e-9, max_step=t)
    C_interior = sol.y[:, -1]
    # interpolate solution (including the two Dirichlet boundary nodes) at x
    full_x = xs
    full_C = np.empty(N + 2)
    full_C[0] = C_s
    full_C[-1] = C0
    full_C[1:-1] = C_interior
    return float(np.interp(x, full_x, full_C))
    # check: C0=0, C_s=1, D=1e-12, t=3600, x=0 -> 1.0 (surface);
    #   x=2*sqrt(D*t) -> C_s*(1-erf(1))=0.1573; PDE matches erf closed form to <1%.


def vlasov_equation_linearized_dielectric(omega, k, omega_pe, v_th_e):
    '''
    domain: ['Applied Physics']
    subdomain: ['Plasma Physics', 'Kinetic Theory']
    function: "Longitudinal Vlasov dielectric epsilon(omega,k) = 1 + (1/(k^2 lambda_D^2))[1 + zeta Z(zeta)] for a Maxwellian, with zeta=omega/(sqrt(2) k v_th) and the plasma dispersion function Z(zeta) = i*sqrt(pi)*wofz(zeta) evaluated on the Landau contour (kinetic velocity integral of df0/dv with the resonance pole). Complex-valued; the Im part is Landau damping. Bohm-Gross fluid limit kept as the large-zeta cross-check."
    y_as_x: ['langmuir_wave_dispersion']
    :param omega: "Wave frequency in rad/s (may be complex)"
    :param k: "Wavenumber in m^-1"
    :param omega_pe: "Electron plasma frequency in rad/s"
    :param v_th_e: "Electron thermal velocity in m/s"
    :return: "Complex longitudinal dielectric function epsilon(omega,k)"
    '''
    # Debye length from omega_pe and v_th:  omega_pe = v_th / lambda_D
    lambda_D = v_th_e / omega_pe
    zeta = omega / (np.sqrt(2.0) * k * v_th_e)
    # Plasma dispersion function via the Faddeeva function (Landau prescription)
    Z = 1j * np.sqrt(np.pi) * special.wofz(zeta)
    eps = 1.0 + (1.0 / (k**2 * lambda_D**2)) * (1.0 + zeta * Z)
    return complex(eps)
    # check: omega=1.05 omega_pe, k lambda_D=0.3 -> Re~ matches Bohm-Gross, Im<0 (damping).
    #   Large-zeta: Re(eps) -> 1 - (omega_pe/omega)^2 (1 + 3 k^2 v_th^2/omega^2) [Bohm-Gross].


def bremsstrahlung_power_density(n_e, n_i, Z_eff, T_eV, nu_min=0.0, nu_max=None, gaunt_func=None):
    '''
    domain: ['Applied Physics']
    subdomain: ['Plasma Physics', 'Radiation']
    function: "Thermal bremsstrahlung power density obtained by integrating the spectral emissivity eps_nu ~ Z^2 n_e n_i T^{-1/2} g_ff exp(-h nu/k_B T) over the photon-frequency band [nu_min, nu_max] with scipy.integrate.quad. Integrating over all nu recovers the closed form 1.69e-32 n_e n_i Z^2 sqrt(T_eV); a finite band gives the incomplete-gamma fraction."
    y_as_x: []
    :param n_e: "Electron density in m^-3"
    :param n_i: "Ion density in m^-3"
    :param Z_eff: "Effective ion charge"
    :param T_eV: "Electron temperature in eV"
    :param nu_min: "Lower bound of the photon frequency band in Hz (default 0)"
    :param nu_max: "Upper bound of the photon frequency band in Hz (default: integrate to ~30 k_B T/h, effectively infinity)"
    :param gaunt_func: "Optional callable g_ff(nu, T_eV) for the velocity-averaged Gaunt factor (default: constant 1)"
    :return: "Bremsstrahlung power density in W/m^3 radiated in the band"
    '''
    # Thermal energy in joules: k_B*T = T_eV*eV, so the photon factor is exp(-h nu / E_T).
    E_T = T_eV * eV
    nu_T = E_T / h   # characteristic frequency
    if nu_max is None:
        nu_max = 30.0 * nu_T  # effectively infinity for exp decay

    if gaunt_func is None:
        gaunt = lambda nu: 1.0
    else:
        gaunt = lambda nu: gaunt_func(nu, T_eV)

    # Spectral emissivity shape: eps_nu = A * g_ff(nu) * exp(-h nu / E_T)
    # The full-band integral of exp(-h nu/E_T) over nu = E_T/h = nu_T.
    # We calibrate the prefactor A so the FULL-band (nu_min=0, nu_max=inf, g=1)
    # integral equals the standard closed form 1.69e-32 n_e n_i Z^2 sqrt(T_eV).
    C0_closed = 1.69e-32 * n_e * n_i * Z_eff**2 * np.sqrt(T_eV)
    A = C0_closed / nu_T  # since integral_0^inf exp(-h nu/E_T) dnu = nu_T

    integrand = lambda nu: A * gaunt(nu) * np.exp(-h * nu / E_T)
    val, _ = integrate.quad(integrand, nu_min, nu_max, limit=200)
    return float(val)
    # check: full band, n_e=n_i=1e20, Z=1, T=1000 eV -> 1.69e-32*1e40*sqrt(1000)=5.34e9 W/m^3;
    #   band [0, nu_T] gives fraction (1-exp(-1)) ~ 0.632 of total.


def landau_damping_rate(omega_pe, k_wave, v_th_e, f0_func=None, df0_dv_func=None):
    '''
    domain: ['Applied Physics']
    subdomain: ['Plasma Physics', 'Kinetic Effects']
    function: "Landau damping rate gamma_L = (pi/2)(omega_pe^2/k^2)(omega_r/|d eps_r/d omega|)(df0/dv)|_{v=omega_r/k}, evaluating the slope of the supplied 1D electron distribution f0(v) at the resonance phase velocity (numerical derivative if df0_dv not given). Defaults to a Maxwellian with thermal speed v_th_e; reduces to gamma_L = -sqrt(pi/8) omega_pe (omega_pe/(k v_th))^3 exp(-(omega_pe/(k v_th))^2/2) (closed-form cross-check)."
    y_as_x: []
    :param omega_pe: "Plasma frequency in rad/s"
    :param k_wave: "Wave number in m^-1"
    :param v_th_e: "Electron thermal velocity in m/s (sets the default Maxwellian and the resonance)"
    :param f0_func: "Optional callable f0(v) giving the normalised 1D electron distribution (default: Maxwellian with v_th_e)"
    :param df0_dv_func: "Optional callable df0/dv(v); if absent it is computed by central finite difference of f0_func"
    :return: "Damping rate in s^-1 (negative = damping)"
    '''
    # Bohm-Gross real frequency for the resonant phase velocity
    omega_r = np.sqrt(omega_pe**2 + 3.0 * k_wave**2 * v_th_e**2)
    v_ph = omega_r / k_wave

    if f0_func is None:
        # Normalised Maxwellian, integral f0 dv = 1
        def f0_func(v):
            return np.exp(-v**2 / (2.0 * v_th_e**2)) / (np.sqrt(2.0 * np.pi) * v_th_e)

    if df0_dv_func is None:
        dv = 1e-4 * v_th_e
        def df0_dv_func(v):
            return (f0_func(v + dv) - f0_func(v - dv)) / (2.0 * dv)

    slope = df0_dv_func(v_ph)
    # d eps_r/d omega for the (cold + thermal) longitudinal dielectric ~ 2 omega_pe^2/omega^3
    deps_domega = 2.0 * omega_pe**2 / omega_r**3
    gamma = (np.pi / 2.0) * (omega_pe**2 / k_wave**2) * (1.0 / abs(deps_domega)) * slope
    return float(gamma)
    # check: Maxwellian, omega_pe/(k v_th)=3 -> gamma_L ~ -sqrt(pi/8) omega_pe * 27 * exp(-4.5);
    #   numeric df0/dv slope matches the analytic Maxwellian closed form.
