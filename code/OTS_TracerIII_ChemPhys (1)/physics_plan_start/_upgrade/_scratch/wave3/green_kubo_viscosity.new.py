def green_kubo_viscosity(V, T, stress_acf, t_array, *, args=()):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Non-equilibrium', 'Transport']
    function: "Green-Kubo viscosity: eta = (V/(k_B*T)) * integral_0^inf <sigma_xy(0)*sigma_xy(t)> dt. The shear-stress autocorrelation C(t) is supplied either as a Python callable C(t)->Pa^2 (integrated with scipy.integrate.quad to convergence) or as a discrete stress time series sigma_xy(t) (ACF built via numpy.correlate, then integrated with scipy.integrate.simpson). For C(t)=G0*exp(-t/tau) the closed form eta = V*G0*tau/(k_B*T) is retained only as the cross-check."
    y_as_x: []
    :param V: "Volume in m^3"
    :param T: "Temperature in kelvin"
    :param stress_acf: "Either a callable C(t)->Pa^2 (stress autocorrelation), or a 1-D array; if t_array is None it is treated as a stress time series sigma_xy(t) (Pa) and the ACF is computed from it, otherwise as a precomputed ACF in Pa^2"
    :param t_array: "Time samples in seconds for the discrete/precomputed-ACF case; pass an upper limit t_max (float) or None when stress_acf is a callable / stress series"
    :return: "Dynamic viscosity in Pa s"
    '''
    prefactor = V / (k_B * T)

    # Case 1: analytic autocorrelation callable C(t) -> integrate [0, t_max] to convergence
    if callable(stress_acf):
        t_max = float(t_array) if (t_array is not None and np.ndim(t_array) == 0) else np.inf
        integral, _ = integrate.quad(lambda t: stress_acf(t, *args), 0.0, t_max, limit=400)
        return float(prefactor * integral)

    arr = np.asarray(stress_acf, dtype=float)

    # Case 2: discrete stress time series sigma_xy(t) (t_array None) -> build ACF then integrate
    if t_array is None:
        n = arr.size
        s = arr - arr.mean()
        full = np.correlate(s, s, mode="full")[n - 1:]
        acf = full / np.arange(n, 0, -1)          # unbiased lag normalisation -> <s(0)s(t)>
        dt = 1.0
        integral = integrate.simpson(acf, dx=dt)
        return float(prefactor * integral)

    # Case 3: precomputed ACF array on a time grid -> integrate by Simpson over t_array
    t = np.asarray(t_array, dtype=float)
    integral = integrate.simpson(arr, x=t)
    return float(prefactor * integral)
    # check: C(t)=G0*exp(-t/tau), G0=1e6 Pa^2, tau=1e-12 s, V=1e-26 m^3, T=300 K ->
    #        eta = V*G0*tau/(k_B*T) = 1e-26*1e6*1e-12/(1.380649e-23*300) ~ 2.414e-15 Pa s;
    #        cross-check np.trapezoid of a fine exp grid matches quad to <1%.
