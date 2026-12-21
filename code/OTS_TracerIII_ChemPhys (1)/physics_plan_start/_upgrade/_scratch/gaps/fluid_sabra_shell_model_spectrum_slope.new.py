def fluid_sabra_shell_model_spectrum_slope(N_shells=22, lambda_shell=2.0, epsilon_sabra=0.5,
                                           nu_visc=1.0e-7, f_amp=1.0e-3, k0=1.0 / 16.0,
                                           t_final=300.0, t_avg_frac=0.5, fit_lo=4, fit_hi=14):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Turbulence', 'Shell Models', 'Energy Cascade']
    function: "Integrates the Sabra shell model of turbulence (L'vov et al., PRE 58, 1811, 1998), a system of N complex ODEs that mimics the Navier-Stokes energy cascade, and extracts the inertial-range energy-spectrum slope. With k_n = k0*lambda^n the model is du_n/dt = i(a*k_{n+1} u*_{n+1} u_{n+2} + b*k_n u*_{n-1} u_{n+1} + c*k_{n-1} u_{n-1} u_{n-2}) - nu*k_n^2 u_n + f_n, using the energy-conserving coefficients a=1, b=-epsilon, c=-(1-epsilon). Forcing f_n is applied to the largest scales and viscosity dissipates the smallest. The complex ODE system is advanced with scipy.integrate.solve_ivp (genuine nonlinear mode coupling, no closed form); the energy spectrum E(k_n) = <|u_n|^2>/k_n is time-averaged over the final t_avg_frac of the run and its inertial-range slope is least-squares fitted in log-log. K41 predicts u_n ~ k_n^(-1/3), i.e. E(k_n) ~ k_n^(-5/3). The mean spectral energy flux (forward cascade) is also returned."
    y_as_x: []
    :param N_shells: "Number of shells N (default 22)"
    :param lambda_shell: "Shell spacing lambda (default 2.0)"
    :param epsilon_sabra: "Sabra parameter epsilon (default 0.5; sets b=-eps, c=-(1-eps))"
    :param nu_visc: "Viscosity nu (default 1e-7; small -> wide inertial range)"
    :param f_amp: "Forcing amplitude on the large scales (default 1e-3)"
    :param k0: "Smallest wavenumber k0 (default 1/16)"
    :param t_final: "Total integration time (default 300)"
    :param t_avg_frac: "Trailing fraction of the run used for the time-average (default 0.5)"
    :param fit_lo: "Lowest shell index in the inertial-range fit (default 4)"
    :param fit_hi: "Highest shell index in the inertial-range fit (default 14)"
    :return: "dict with 'spectrum_slope' (E(k)~k^slope), 'velocity_slope' (|u_n|~k^slope), 'E_k' (list), 'k_n' (list), 'mean_flux' (float)"
    '''
    N = int(N_shells)
    a, b, cc = 1.0, -float(epsilon_sabra), -(1.0 - float(epsilon_sabra))
    k = k0 * lambda_shell ** np.arange(N)
    # Forcing on shells 1-2 (large scales), constant complex amplitude.
    f = np.zeros(N, dtype=complex)
    f[1] = f_amp * (1.0 + 1.0j)
    f[2] = f_amp * (1.0 - 1.0j)

    def deriv(u):
        du = np.zeros(N, dtype=complex)
        for n in range(N):
            t1 = a * k[n + 1] * np.conj(u[n + 1]) * u[n + 2] if n + 2 < N else 0.0
            t2 = b * k[n] * np.conj(u[n - 1]) * u[n + 1] if (n - 1 >= 0 and n + 1 < N) else 0.0
            t3 = cc * k[n - 1] * u[n - 1] * u[n - 2] if n - 2 >= 0 else 0.0
            du[n] = 1j * (t1 + t2 + t3) - nu_visc * k[n] ** 2 * u[n] + f[n]
        return du

    def rhs(t, y):
        u = y[:N] + 1j * y[N:]
        du = deriv(u)
        return np.concatenate((du.real, du.imag))

    # Small random complex seed (fixed for reproducibility).
    rng = np.random.default_rng(12345)
    u0 = (rng.standard_normal(N) + 1j * rng.standard_normal(N)) * 1e-3 / (1.0 + k)
    y0 = np.concatenate((u0.real, u0.imag))
    n_save = 400
    t_eval = np.linspace(0.0, t_final, n_save)
    sol = integrate.solve_ivp(rhs, (0.0, t_final), y0, method="RK45",
                              t_eval=t_eval, rtol=1e-8, atol=1e-10)
    U = sol.y[:N, :] + 1j * sol.y[N:, :]          # shape (N, n_save)
    i0 = int((1.0 - t_avg_frac) * n_save)
    E_shell = np.mean(np.abs(U[:, i0:]) ** 2, axis=1)     # <|u_n|^2>
    E_k = E_shell / k                                      # energy spectrum E(k_n)

    idx = np.arange(N)
    msk = (idx >= fit_lo) & (idx <= fit_hi) & (E_k > 0)
    spec_slope = float(np.polyfit(np.log(k[msk]), np.log(E_k[msk]), 1)[0])
    vel_slope = float(np.polyfit(np.log(k[msk]), 0.5 * np.log(E_shell[msk]), 1)[0])
    # Mean spectral energy flux through the inertial range: Pi_n = -d/dt E for the truncation;
    # use the cascade estimator Im<k_n u*_n u*_{n+1} u_{n+2}> averaged over time and inertial shells.
    flux = []
    for n in range(fit_lo, fit_hi):
        if n + 2 < N:
            term = np.imag(k[n] * np.conj(U[n, i0:]) * np.conj(U[n + 1, i0:]) * U[n + 2, i0:])
            flux.append(np.mean(term))
    mean_flux = float(np.mean(flux)) if flux else 0.0
    return {"spectrum_slope": spec_slope, "velocity_slope": vel_slope,
            "E_k": [float(v) for v in E_k], "k_n": [float(v) for v in k],
            "mean_flux": mean_flux}
    # check: Sabra inertial range obeys K41 -> velocity_slope ~ -1/3 (-0.333) and spectrum_slope ~ -5/3
    #        (-1.667), with intermittency/finite-range pushing the measured spectrum slope into roughly
    #        [-1.85, -1.40] (numerical fits report ~ -1.36..-1.7). Expect velocity_slope in [-0.45,-0.25]
    #        and spectrum_slope clearly steeper than -1 (forward cascade) -> mean_flux != 0. Energy-
    #        conserving coefficients require a+b+c = 1 - eps - (1-eps) = 0 (verified by construction).
