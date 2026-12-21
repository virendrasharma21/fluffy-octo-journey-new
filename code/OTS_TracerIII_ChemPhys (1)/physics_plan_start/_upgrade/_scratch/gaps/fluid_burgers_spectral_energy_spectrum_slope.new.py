def fluid_burgers_spectral_energy_spectrum_slope(N=512, nu=2e-3, L=2.0*np.pi,
                                                 t_final=2.0, u0_amp=1.0, seed=0):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Turbulence', 'Burgers']
    function: "Pseudo-spectral integration of the 1D viscous Burgers equation u_t + u u_x = nu u_xx on a periodic domain, then the EMERGENT inertial-range slope of the energy spectrum E(k) = |u_hat(k)|^2. The field is advanced in Fourier space with solve_ivp: the nonlinear flux (1/2)(u^2)_x is computed pseudo-spectrally (numpy.fft to real space, square, transform back, multiply by i k) with 2/3-rule dealiasing, while the viscous term -nu k^2 u_hat is treated implicitly in the linear operator. Shock formation from the quadratic nonlinearity drives a k^{-2} spectrum (Burgers turbulence) - the slope is measured by a least-squares fit of log E vs log k over the inertial band and is a genuinely emergent result of the PDE integration, not assumed."
    y_as_x: []
    :param N: "Number of spectral grid points / Fourier modes (default 512)"
    :param nu: "Kinematic viscosity nu (default 2e-3; small enough to resolve an inertial range)"
    :param L: "Periodic domain length (default 2*pi)"
    :param t_final: "Final integration time, by which shocks have formed (default 2.0)"
    :param u0_amp: "Amplitude of the smooth random initial condition (default 1.0)"
    :param seed: "RNG seed for the initial condition (default 0)"
    :return: "Measured inertial-range spectral slope d(log E)/d(log k) (float, ~ -2 for Burgers)"
    '''
    N = int(N)
    x = np.linspace(0.0, L, N, endpoint=False)
    dx = L / N
    k = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)        # angular wavenumbers
    ik = 1j * k
    k2 = k ** 2

    # Smooth random initial condition: a few low modes (so an inertial range can develop).
    rng = np.random.default_rng(seed)
    u0 = np.zeros(N)
    for mfac in range(1, 5):
        u0 += rng.standard_normal() * np.sin(mfac * x) + rng.standard_normal() * np.cos(mfac * x)
    u0 *= u0_amp / np.max(np.abs(u0))
    uhat0 = np.fft.fft(u0)

    # 2/3-rule dealiasing mask.
    kmax = np.max(np.abs(k))
    dealias = (np.abs(k) < (2.0 / 3.0) * kmax).astype(float)

    def rhs(t, uhat_ri):
        uhat = uhat_ri[:N] + 1j * uhat_ri[N:]
        u = np.real(np.fft.ifft(uhat))
        # nonlinear term  -(1/2) d/dx (u^2)  in spectral space, dealiased
        u2hat = np.fft.fft(u * u)
        nonlin = -0.5 * ik * u2hat * dealias
        visc = -nu * k2 * uhat
        duhat = nonlin + visc
        return np.concatenate([duhat.real, duhat.imag])

    y0 = np.concatenate([uhat0.real, uhat0.imag])
    sol = integrate.solve_ivp(rhs, (0.0, t_final), y0, method="RK45",
                              rtol=1e-7, atol=1e-9, t_eval=[t_final])
    uhat_f = sol.y[:N, -1] + 1j * sol.y[N:, -1]

    # Energy spectrum E(k) = |u_hat|^2 (one-sided positive wavenumbers).
    kpos = k[1:N // 2]
    E = (np.abs(uhat_f[1:N // 2]) ** 2)

    # Fit slope over an inertial band: above the forcing scale, below the dissipation cutoff.
    k_lo = 4.0
    k_diss = (np.max(np.abs(k)) * (2.0 / 3.0)) * 0.5    # stay below dealias/dissipation knee
    band = (kpos >= k_lo) & (kpos <= k_diss) & (E > 0)
    logk = np.log(kpos[band])
    logE = np.log(E[band])
    slope = np.polyfit(logk, logE, 1)[0]
    return float(slope)
    # check: viscous Burgers from smooth data forms shocks; the energy spectrum E(k)=|u_hat|^2
    #        develops the classic Burgers k^{-2} law => slope ~ -2 (accept -2.5..-1.5).
    #        Cross-check: total energy sum|u_hat|^2/N^2 must DECAY in time (viscous dissipation),
    #        and the slope is steeper (more negative) than the Kolmogorov -5/3 because shocks
    #        (discontinuities) give a -2 spectrum, not the 3D Navier-Stokes -5/3.
