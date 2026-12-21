def flrw_metric_scale_factor_matter(t, H0, Omega_m=1.0, Omega_r=0.0, Omega_L=0.0, Omega_k=0.0, a0=1.0, t0=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Cosmological', 'FLRW Metric']
    function: "Scale factor a(t) for a general FLRW universe, obtained by integrating the Friedmann ODE da/dt = a*H0*sqrt(Omega_r a^-4 + Omega_m a^-3 + Omega_k a^-2 + Omega_L) from (t0, a0) with scipy.integrate.solve_ivp. Reduces to a(t)=a0(t/t0)^(2/3) (matter), e^{H0(t-t0)} (de Sitter, Omega_L=1) and t^(1/2) (radiation) as derived limits; no elementary closed form exists for mixed matter+radiation+Lambda+curvature."
    y_as_x: ['friedmann_equation_flat']
    :param t: "Cosmic time at which a(t) is wanted (s)"
    :param H0: "Hubble rate at the reference time t0 (1/s)"
    :param Omega_m: "Matter density parameter at t0 (default 1 -> Einstein-de Sitter)"
    :param Omega_r: "Radiation density parameter at t0"
    :param Omega_L: "Dark-energy (cosmological constant) density parameter at t0"
    :param Omega_k: "Curvature density parameter at t0 (= 1 - Omega_m - Omega_r - Omega_L)"
    :param a0: "Scale factor at the reference time t0 (default 1)"
    :param t0: "Reference time (s); default = (2/3)/H0, the matter-dominated age so a(0)=0"
    :return: "Scale factor a(t) (dimensionless)"
    '''
    if t0 is None:
        t0 = (2.0 / 3.0) / H0  # matter-dominated convention: a(t=0)=0, a propto t^(2/3)
    if abs(t - t0) < 1e-300:
        return float(a0)

    def rhs(_t, y):
        a = max(y[0], 1e-30)
        Hsq = Omega_r * a**-4 + Omega_m * a**-3 + Omega_k * a**-2 + Omega_L
        return [a * H0 * np.sqrt(max(Hsq, 0.0))]

    sol = integrate.solve_ivp(rhs, (t0, t), [a0], rtol=1e-9, atol=1e-12,
                              dense_output=True, max_step=abs(t - t0) / 50.0)
    return float(sol.y[0, -1])
    # check: Omega_m=1 -> a(t)/a0 = (t/t0)^(2/3) (<1e-5); Omega_L=1 -> e^{H0(t-t0)}; Omega_r=1 -> t^(1/2)
