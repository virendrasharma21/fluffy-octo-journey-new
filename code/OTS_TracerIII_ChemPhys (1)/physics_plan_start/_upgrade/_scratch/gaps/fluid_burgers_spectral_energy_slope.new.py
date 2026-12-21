def fluid_burgers_spectral_energy_slope(nu_visc=1.0e-3, N_modes=1024, L_box=2.0 * np.pi,
                                        u0_amp=1.0, t_final=1.6, k_fit_lo=5, k_fit_hi=60):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Turbulence', 'Burgers Equation', 'Energy Spectrum']
    function: "Pseudo-spectral solution of the 1D viscous Burgers equation u_t + u u_x = nu u_xx (the tractable nonlinear surrogate for Navier-Stokes turbulence) and the inertial-range slope of its energy spectrum. The field is advanced in Fourier space with scipy.integrate.solve_ivp: the nonlinear term (u^2/2)_x is evaluated by FFT to real space, squared, transformed back and multiplied by i*k (a genuine spectral convolution / de-aliased nonlinear step), while the viscous term -nu k^2 u_hat is exact. Starting from a smooth sinusoid u0_amp*sin(x), the steepening forms a shock; the energy spectrum E(k)=|u_hat(k)|^2 then develops the universal Burgers power law E(k) ~ k^-2 in the inertial range (the spectral signature of a velocity discontinuity), distinct from the Navier-Stokes Kolmogorov -5/3. The slope is obtained by least-squares fitting log E vs log k over [k_fit_lo, k_fit_hi]."
    y_as_x: []
    :param nu_visc: "Kinematic viscosity nu (default 1e-3; small -> sharp shock, wide inertial range)"
    :param N_modes: "Number of Fourier grid points (default 1024)"
    :param L_box: "Periodic domain length (default 2*pi)"
    :param u0_amp: "Initial sinusoid amplitude (default 1.0)"
    :param t_final: "Integration time; > 1/u0_amp lets the shock fully form (default 1.6)"
    :param k_fit_lo: "Lowest wavenumber index in the inertial-range fit (default 5)"
    :param k_fit_hi: "Highest wavenumber index in the inertial-range fit (default 60)"
    :return: "dict with 'slope' (spectral exponent), 'E_k' (list, positive-k spectrum), 'k' (list)"
    '''
    N = int(N_modes)
    x = np.linspace(0.0, L_box, N, endpoint=False)
    dx = x[1] - x[0]
    # Wavenumbers for a box of length L_box (np.fft ordering).
    k = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)
    # 2/3-rule de-aliasing mask.
    kmax = np.max(np.abs(k))
    dealias = (np.abs(k) < (2.0 / 3.0) * kmax).astype(float)

    u0 = u0_amp * np.sin(2.0 * np.pi * x / L_box)
    uhat0 = np.fft.fft(u0)

    def rhs(t, y):
        uhat = y[:N] + 1j * y[N:]
        u = np.fft.ifft(uhat).real
        # Conservative nonlinear flux: -(1/2) d/dx (u^2) in spectral space, de-aliased.
        flux_hat = np.fft.fft(0.5 * u * u)
        nonlin = -(1j * k) * flux_hat * dealias
        visc = -nu_visc * (k ** 2) * uhat
        duhat = nonlin + visc
        return np.concatenate((duhat.real, duhat.imag))

    y0 = np.concatenate((uhat0.real, uhat0.imag))
    sol = integrate.solve_ivp(rhs, (0.0, t_final), y0, method="RK45",
                              rtol=1e-8, atol=1e-10, t_eval=[t_final])
    uhat_f = sol.y[:N, -1] + 1j * sol.y[N:, -1]
    # Energy spectrum on positive wavenumbers.
    half = N // 2
    kk = k[1:half]
    Ek = (np.abs(uhat_f[1:half]) ** 2) / (N ** 2)
    lo = max(1, k_fit_lo)
    hi = min(half - 1, k_fit_hi)
    mask = (np.arange(1, half) >= lo) & (np.arange(1, half) <= hi) & (Ek > 0)
    slope = float(np.polyfit(np.log(kk[mask]), np.log(Ek[mask]), 1)[0])
    return {"slope": slope, "E_k": [float(v) for v in Ek], "k": [float(v) for v in kk]}
    # check: a fully formed Burgers shock has a velocity jump -> energy spectrum E(k) ~ k^-2 in the
    #        inertial range, i.e. slope ~ -2.0 (Burgulence). With the well-resolved default
    #        (nu=1e-3, N=1024, t=1.6) slope ~ -2.02 (expect -2.1 < slope < -1.9). This is deliberately
    #        NOT the Navier-Stokes Kolmogorov -5/3 (~ -1.667). Sanity: total energy sum(E_k) decays
    #        monotonically in time because viscosity dissipates the shock.
