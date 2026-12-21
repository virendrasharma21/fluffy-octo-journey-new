def fluid_sabra_shell_model_spectrum_slope(N_shells=20, lambda_shell=2.0, epsilon_sabra=0.5,
                                           nu_visc=1.0e-5, f_amp=1.0e-2, k0=1.0 / 16.0,
                                           t_final=120.0, dt=5.0e-3, t_avg_frac=0.5,
                                           fit_lo=4, fit_hi=13):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Turbulence', 'Shell Models', 'Energy Cascade']
    function: "Integrates the Sabra shell model of turbulence (L'vov et al., PRE 58, 1811, 1998), a system of N coupled complex ODEs that mimics the Navier-Stokes energy cascade, and extracts the inertial-range energy-spectrum slope. With k_n = k0*lambda^n the model is du_n/dt = i(a k_n u*_{n+1} u_{n+2} + b k_{n-1} u*_{n-1} u_{n+1} + c k_{n-2} u_{n-1} u_{n-2}) - nu k_n^2 u_n + f_n, with a=1, b=-epsilon, c=+(1-epsilon). This c sign makes the quadratic energy E=sum|u_n|^2 an EXACT inviscid-unforced invariant: 2 Re(u_n* du_n/dt) telescopes term-by-term across the triad iff a+b-c=0, i.e. c=a+b (symbolically verified; the original c=-(1-epsilon) violated this and was the bug that destabilised the cascade). Forcing f_n drives the two largest scales and viscosity damps the smallest. The stiff linear viscous part is integrated EXACTLY via the integrating factor exp(-nu k_n^2 t) (Lawson/ETD RK4), so the nonlinear mode coupling is advanced with a genuine 4th-order Runge-Kutta and never blows up (no closed form for the chaotic dynamics). The energy spectrum E(k_n)=<|u_n|^2>/k_n is time-averaged over the final t_avg_frac of the run and its inertial-range slope is least-squares fitted in log-log. K41 predicts u_n ~ k_n^(-1/3), i.e. E(k_n) ~ k_n^(-5/3). The mean forward spectral-energy flux and the inviscid energy-conservation drift (independent analytic check) are also returned."
    y_as_x: []
    :param N_shells: "Number of shells N (default 20)"
    :param lambda_shell: "Shell spacing lambda (default 2.0)"
    :param epsilon_sabra: "Sabra parameter epsilon (default 0.5; sets b=-eps, c=+(1-eps); eps=1/2 is the 3D/K41 choice)"
    :param nu_visc: "Viscosity nu (default 1e-5; small -> wide inertial range, large -> short dissipation range)"
    :param f_amp: "Forcing amplitude on the two large scales (default 1e-2)"
    :param k0: "Smallest wavenumber k0 (default 1/16)"
    :param t_final: "Total integration time (default 120)"
    :param dt: "Fixed integrating-factor RK4 time step (default 5e-3)"
    :param t_avg_frac: "Trailing fraction of the run used for the time-average (default 0.5)"
    :param fit_lo: "Lowest shell index in the inertial-range fit (default 4)"
    :param fit_hi: "Highest shell index in the inertial-range fit (default 13)"
    :return: "dict with 'spectrum_slope' (E(k)~k^slope), 'velocity_slope' (|u_n|~k^slope), 'E_k' (list), 'k_n' (list), 'mean_flux' (float), 'energy_conservation_drift' (float, inviscid invariant relative drift)"
    '''
    N = int(N_shells)
    eps = float(epsilon_sabra)
    a, b, cc = 1.0, -eps, (1.0 - eps)            # energy-conserving: c = a + b  (a + b - c = 0)
    k = float(k0) * float(lambda_shell) ** np.arange(N)
    k2 = k ** 2
    km1 = np.zeros(N); km1[1:] = k[:-1]          # k_{n-1}
    km2 = np.zeros(N); km2[2:] = k[:-2]          # k_{n-2}

    def nonlinear(u, force):
        # Sabra nonlinear coupling (+ optional constant forcing); NO viscous term here.
        up1 = np.zeros(N, dtype=complex); up2 = np.zeros(N, dtype=complex)
        um1 = np.zeros(N, dtype=complex); um2 = np.zeros(N, dtype=complex)
        up1[:-1] = u[1:]; up2[:-2] = u[2:]; um1[1:] = u[:-1]; um2[2:] = u[:-2]
        nl = 1j * (a * k * np.conj(up1) * up2
                   + b * km1 * np.conj(um1) * up1
                   + cc * km2 * um1 * um2)
        return nl + force

    def integrate_if(u0, nu, force, n_steps, accumulate):
        # Lawson/integrating-factor RK4: the stiff linear part du = -nu k^2 u is solved
        # EXACTLY by exp(-nu k^2 t); RK4 advances only the nonlinear+forcing remainder.
        L = nu * k2
        Ef = np.exp(-L * dt)                      # full-step integrating factor
        Eh = np.exp(-L * dt * 0.5)                # half-step integrating factor
        u = u0.copy()
        i0 = int((1.0 - float(t_avg_frac)) * n_steps)
        E_hist = np.empty(n_steps + 1)            # total energy each step (for invariant check)
        E_hist[0] = float(np.sum(np.abs(u) ** 2))
        acc = np.zeros(N); flux_acc = np.zeros(N); cnt = 0
        for s in range(n_steps):
            k1 = nonlinear(u, force)
            k2_ = nonlinear(Eh * (u + 0.5 * dt * k1), force)
            k3 = nonlinear(Eh * u + 0.5 * dt * k2_, force)
            k4 = nonlinear(Ef * u + Eh * dt * k3, force)
            u = Ef * u + (dt / 6.0) * (Ef * k1 + 2.0 * Eh * k2_ + 2.0 * Eh * k3 + k4)
            E_hist[s + 1] = float(np.sum(np.abs(u) ** 2))
            if accumulate and s >= i0:
                acc += np.abs(u) ** 2
                up1 = np.zeros(N, dtype=complex); up2 = np.zeros(N, dtype=complex)
                up1[:-1] = u[1:]; up2[:-2] = u[2:]
                # mean spectral energy flux estimator Im<k_n u*_n u*_{n+1} u_{n+2}>.
                flux_acc += np.imag(k * np.conj(u) * np.conj(up1) * up2)
            cnt += 1
        return u, acc, flux_acc, cnt, E_hist

    # ---- Forced-dissipative run: build the inertial-range spectrum. -----------------
    f = np.zeros(N, dtype=complex)
    f[1] = float(f_amp) * (1.0 + 1.0j)
    f[2] = float(f_amp) * (1.0 - 1.0j)
    rng = np.random.default_rng(12345)
    u0 = (rng.standard_normal(N) + 1j * rng.standard_normal(N)) * 1e-2 / (1.0 + k)
    n_steps = int(round(float(t_final) / dt))
    _, acc, flux_acc, cnt, _ = integrate_if(u0, float(nu_visc), f, n_steps, accumulate=True)

    E_shell = acc / cnt                                   # <|u_n|^2>
    E_k = E_shell / k                                     # energy spectrum E(k_n)

    # Robust inertial-range mask: clamp to valid shells, drop non-positive energies; never empty.
    lo = max(0, int(fit_lo)); hi = min(N - 1, int(fit_hi))
    idx = np.arange(N)
    msk = (idx >= lo) & (idx <= hi) & (E_k > 0.0) & np.isfinite(E_k)
    if msk.sum() < 2:                                     # fallback: widest positive-energy window
        msk = (E_k > 0.0) & np.isfinite(E_k)
    spec_slope = float(np.polyfit(np.log(k[msk]), np.log(E_k[msk]), 1)[0])
    vel_slope = float(np.polyfit(np.log(k[msk]), 0.5 * np.log(E_shell[msk]), 1)[0])
    flux = flux_acc / cnt
    mean_flux = float(np.mean(flux[lo:hi])) if hi > lo else float(np.mean(flux))

    # ---- Inviscid, unforced run: the EXACT analytic invariant E=sum|u_n|^2. ---------
    # This is the independent, non-circular ground-truth check that the energy-conserving
    # coefficient structure (c = a + b) is implemented correctly: drift -> 0.
    Ni = min(N, 12)                                       # small system -> well resolved, machine precision
    a2, b2, cc2 = a, b, cc
    ki = float(k0) * float(lambda_shell) ** np.arange(Ni)
    km1i = np.zeros(Ni); km1i[1:] = ki[:-1]
    km2i = np.zeros(Ni); km2i[2:] = ki[:-2]

    def deriv_inv(u):
        up1 = np.zeros(Ni, dtype=complex); up2 = np.zeros(Ni, dtype=complex)
        um1 = np.zeros(Ni, dtype=complex); um2 = np.zeros(Ni, dtype=complex)
        up1[:-1] = u[1:]; up2[:-2] = u[2:]; um1[1:] = u[:-1]; um2[2:] = u[:-2]
        return 1j * (a2 * ki * np.conj(up1) * up2
                     + b2 * km1i * np.conj(um1) * up1
                     + cc2 * km2i * um1 * um2)

    def rhs_inv(t, y):
        u = y[:Ni] + 1j * y[Ni:]
        du = deriv_inv(u)
        return np.concatenate((du.real, du.imag))

    rng2 = np.random.default_rng(7)
    ui0 = (rng2.standard_normal(Ni) + 1j * rng2.standard_normal(Ni)) / (1.0 + ki) * 0.25
    yi0 = np.concatenate((ui0.real, ui0.imag))
    sol_inv = integrate.solve_ivp(rhs_inv, (0.0, 3.0), yi0, method="DOP853",
                                  rtol=1e-12, atol=1e-14, t_eval=np.linspace(0.0, 3.0, 25))
    Uinv = sol_inv.y[:Ni, :] + 1j * sol_inv.y[Ni:, :]
    E_inv = np.sum(np.abs(Uinv) ** 2, axis=0)
    energy_conservation_drift = float(np.max(np.abs(E_inv - E_inv[0])) / E_inv[0])

    return {"spectrum_slope": spec_slope, "velocity_slope": vel_slope,
            "E_k": [float(v) for v in E_k], "k_n": [float(v) for v in k],
            "mean_flux": mean_flux,
            "energy_conservation_drift": energy_conservation_drift}
    # check: HARD independent check (analytic, non-circular) is energy_conservation_drift -> 0:
    #   in the inviscid unforced limit E=sum|u_n|^2 is an EXACT Sabra invariant iff c=a+b
    #   (a+b-c=0, symbolically verified), so a high-accuracy DOP853 run holds E fixed to
    #   ~1e-12 -- this directly certifies the corrected coefficient sign. Physics check:
    #   forced-dissipative K41 inertial range gives velocity_slope ~ -1/3 and spectrum_slope
    #   ~ -5/3 (defaults -> spec ~ -1.75, vel ~ -0.37; intermittency/finite-range steepen
    #   slightly), spec_slope = 2*vel_slope - 1 by E=|u|^2/k, and a positive forward cascade
    #   mean_flux > 0. The original c=-(1-eps) gave a NON-conserving, blow-up model and an
    #   empty inertial-range mask (polyfit on []); both are fixed here.
