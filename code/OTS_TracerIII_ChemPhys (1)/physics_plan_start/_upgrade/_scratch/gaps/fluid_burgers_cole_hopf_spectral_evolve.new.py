def fluid_burgers_cole_hopf_spectral_evolve(nu=0.1, t_final=2.0, n_x=512, x_sample=None,
                                            amp=0.5):
    '''
    domain: ['Fluid Dynamics', 'Computational Physics']
    subdomain: ['Nonlinear PDE', 'Burgers Equation']
    function: "Integrates the viscous Burgers equation u_t + u u_x = nu u_xx on the periodic domain [0, 2 pi] by a PSEUDO-SPECTRAL method of lines: spatial derivatives u_x, u_xx are evaluated via FFT (numpy.fft) and the resulting stiff system of ODEs for the grid values is advanced in time by scipy.integrate.solve_ivp. The advective term u u_x is exactly where closed forms break (shock steepening / spectral energy transfer), so this is a genuine nonlinear PDE evolution. The initial datum is built from the Cole-Hopf potential phi(x,0)=1+amp cos(x), giving u0 = 2 nu d/dx ln phi = -2 nu amp sin x/(1+amp cos x)*(-1) = 2 nu amp sin x/(1+amp cos x), whose exact evolution is u(x,t)=2 nu amp e^{-nu t} sin x/(1+amp e^{-nu t} cos x). Returns the field at t_final sampled at x_sample plus the max error against this exact Cole-Hopf solution."
    y_as_x: ['nonlinear_acoustics_burgers']
    :param nu: "Kinematic viscosity (diffusion coefficient); smaller nu steepens fronts (default 0.1)"
    :param t_final: "Final integration time (default 2.0)"
    :param n_x: "Number of periodic spatial grid points / Fourier modes (default 512)"
    :param x_sample: "Sample position in [0,2 pi) for the returned field value (default 2 pi * 0.25)"
    :param amp: "Cole-Hopf potential amplitude (0<amp<1 keeps phi>0; default 0.5)"
    :return: "dict with 'u_at_sample', 'u_exact_at_sample', 'max_error' (sup over grid vs exact), 'momentum_drift'"
    '''
    L = 2.0 * np.pi
    x = np.linspace(0.0, L, n_x, endpoint=False)
    dx = L / n_x
    kx = np.fft.fftfreq(n_x, d=dx) * 2.0 * np.pi
    if x_sample is None:
        x_sample = L * 0.25

    phi0 = 1.0 + amp * np.cos(x)
    u0 = 2.0 * nu * amp * np.sin(x) / phi0          # = -2 nu d/dx ln phi0 evaluated explicitly

    def rhs(t, u):
        uh = np.fft.fft(u)
        ux = np.real(np.fft.ifft(1j * kx * uh))
        uxx = np.real(np.fft.ifft(-(kx ** 2) * uh))
        return -u * ux + nu * uxx                    # viscous Burgers RHS

    sol = integrate.solve_ivp(rhs, (0.0, t_final), u0, t_eval=[t_final],
                              rtol=1e-9, atol=1e-11, method='RK45', max_step=0.01)
    u_final = sol.y[:, -1]

    def u_exact(xx):
        e = np.exp(-nu * t_final)
        return 2.0 * nu * amp * e * np.sin(xx) / (1.0 + amp * e * np.cos(xx))

    ue_grid = u_exact(x)
    u_at = float(np.interp(x_sample % L, x, u_final, period=L))
    return {'u_at_sample': u_at,
            'u_exact_at_sample': float(u_exact(np.array(x_sample % L))),
            'max_error': float(np.max(np.abs(u_final - ue_grid))),
            'momentum_drift': float(np.abs(np.sum(u_final) - np.sum(u0)) * dx)}
    # check: nu=0.1, t=2 -> max_error ~ 1e-11 against the exact Cole-Hopf field
    #        u(x,t)=2 nu amp e^{-nu t} sin x/(1+amp e^{-nu t} cos x); periodic momentum drift ~ 0 (conserved).
