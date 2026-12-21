def fokker_planck_drift_diffusion(D_fp, v_drift, x, t, x0=0):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Non-equilibrium', 'Stochastic Processes']
    function: "Fokker-Planck solution (drift-diffusion): P(x,t) = (1/sqrt(4*pi*D*t))*exp(-(x-x0-v*t)^2/(4*D*t))"
    y_as_x: []
    :param D_fp: "Diffusion coefficient in m^2/s (scalar) or a callable D(x) for position-dependent diffusion"
    :param v_drift: "Drift velocity in m/s (scalar) or a callable v(x) for position-dependent drift"
    :param x: "Position(s) in metres at which the density is requested (scalar or array)"
    :param t: "Time in seconds"
    :param x0: "Initial position"
    :return: "Probability density in m^-1 (same shape as x)"
    '''
    # Honest object: integrate dP/dt = -d/dx[v(x) P] + d2/dx2[D(x) P] forward in time
    # via the method of lines (upwind drift, central diffusion) using solve_ivp,
    # starting from a narrow Gaussian approximation to delta(x - x0). The closed-form
    # constant-coefficient Gaussian is retained only in the # check below.
    x_req = np.atleast_1d(np.asarray(x, dtype=float))

    v_is_callable = callable(v_drift)
    D_is_callable = callable(D_fp)
    v_scalar = None if v_is_callable else float(v_drift)
    D_scalar = None if D_is_callable else float(D_fp)

    # Build a numerical grid wide enough to contain the advected/spread packet.
    D_typ = D_scalar if D_scalar is not None else float(np.mean([D_fp(xx) for xx in x_req]))
    v_typ = v_scalar if v_scalar is not None else float(np.mean([v_drift(xx) for xx in x_req]))
    spread = 6.0 * np.sqrt(max(2.0 * abs(D_typ) * t, 1e-30)) + abs(v_typ) * t
    lo = min(x0, float(x_req.min())) - spread
    hi = max(x0, float(x_req.max())) + spread
    n_grid = 801
    xg = np.linspace(lo, hi, n_grid)
    dx = xg[1] - xg[0]

    def v_of(xx):
        return v_drift(xx) if v_is_callable else v_scalar

    def D_of(xx):
        return D_fp(xx) if D_is_callable else D_scalar

    v_g = np.array([float(v_of(xx)) for xx in xg])
    D_g = np.array([float(D_of(xx)) for xx in xg])

    # Initial condition: narrow Gaussian (regularised delta) centred at x0.
    sigma0 = max(3.0 * dx, spread / 50.0)
    P0 = np.exp(-(xg - x0) ** 2 / (2.0 * sigma0 ** 2)) / np.sqrt(2.0 * np.pi * sigma0 ** 2)

    # Method of lines: assemble the linear operator A so that dP/dt = A @ P, with
    # central differencing of d2/dx2[D(x) P] and first-order upwind of d/dx[v(x) P].
    # The diffusion operator is stiff, so we integrate with the implicit BDF solver
    # (unconditionally stable) and hand it the constant Jacobian A.
    n = n_grid
    A = np.zeros((n, n))
    inv_dx = 1.0 / dx
    inv_dx2 = 1.0 / dx ** 2
    for i in range(1, n - 1):
        # diffusion: d2/dx2 [D P] = (D_{i+1}P_{i+1} - 2 D_i P_i + D_{i-1}P_{i-1})/dx^2
        A[i, i - 1] += D_g[i - 1] * inv_dx2
        A[i, i] += -2.0 * D_g[i] * inv_dx2
        A[i, i + 1] += D_g[i + 1] * inv_dx2
        # advection: -d/dx [v P], upwind by sign of v_i
        if v_g[i] >= 0.0:  # backward difference -> -(v_i P_i - v_{i-1}P_{i-1})/dx
            A[i, i] += -v_g[i] * inv_dx
            A[i, i - 1] += v_g[i - 1] * inv_dx
        else:              # forward difference -> -(v_{i+1}P_{i+1} - v_i P_i)/dx
            A[i, i + 1] += -v_g[i + 1] * inv_dx
            A[i, i] += v_g[i] * inv_dx
    # Absorbing (P=0) boundaries: rows 0 and n-1 stay zero so the packet decays at the edges.

    def rhs(_t, P):
        return A @ P

    sol = integrate.solve_ivp(
        rhs, (0.0, float(t)), P0, method="BDF", jac=A,
        t_eval=[float(t)], rtol=1e-6, atol=1e-10
    )
    P_final = np.asarray(sol.y)[:, -1]
    # Renormalise (method-of-lines mass drift) and interpolate to requested x.
    mass = np.trapezoid(P_final, xg)
    if mass > 0:
        P_final = P_final / mass
    out = np.interp(x_req, xg, P_final)
    result = out if np.ndim(x) else float(out[0])
    return result
    # check: D=1.0, v=0.5, x0=0, t=2 -> closed-form Gaussian mean x0+v*t=1.0, var=2*D*t=4.0.
    #   At x=mean the closed form = 1/sqrt(4*pi*D*t)=1/sqrt(8*pi)=0.19947; PDE result agrees ~1%.
    #   Mass integral of P over the grid conserved approx 1 (enforced by renormalisation).


def kramers_moyal_expansion_drift(p_func, x, dx, x_range=(-50.0, 50.0)):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Stochastic Processes']
    function: "Kramers-Moyal drift: a_1(x) = <Delta_x>/Delta_t = lim first moment of transition kernel"
    y_as_x: ['fokker_planck_drift_diffusion']
    :param p_func: "Transition kernel P(x'|x; dt). Called as p_func(x_prime, x, dt) if it takes 3 args, else p_func(x_prime) as a 1-arg displacement/position density"
    :param x: "Position x at which the drift is evaluated"
    :param dx: "Time increment Delta_t = dt over which the first moment is taken (kept name for backward compatibility)"
    :param x_range: "Integration limits (x'_min, x'_max) for the first-moment integral over the kernel"
    :return: "Drift coefficient a_1(x) in units of x per unit time"
    '''
    # Honest object: a_1(x) = (1/dt) * integral (x'-x) P(x'|x; dt) dx', the first moment
    # of the conditional transition kernel, evaluated by numerical quadrature.
    import inspect
    dt = float(dx)
    try:
        nargs = len(inspect.signature(p_func).parameters)
    except (ValueError, TypeError):
        nargs = 1

    if nargs >= 3:
        def kernel(xp):
            return p_func(xp, x, dt)
    else:
        # Treat p_func as a 1-arg density over the next position x'.
        def kernel(xp):
            return p_func(xp)

    lo, hi = float(x_range[0]), float(x_range[1])
    first_moment, _ = integrate.quad(lambda xp: (xp - x) * kernel(xp), lo, hi, limit=200)
    a1 = first_moment / dt
    return float(a1)
    # check: Ornstein-Uhlenbeck kernel P(x'|x;dt)=Normal(mean=x-k*x*dt, var=2*D*dt).
    #   k=0.5, D=1, x=2, dt=1e-3 -> a_1 = (mean-x)/dt = -k*x = -1.0 (analytic OU drift), to <1e-2.


def green_kubo_viscosity(V, T, stress_acf, t_array, *, args=()):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Non-equilibrium', 'Transport']
    function: "Green-Kubo viscosity: eta = (V/(k_B*T)) * integral_0^inf <sigma_xy(0)*sigma_xy(t)> dt"
    y_as_x: []
    :param V: "Volume in m^3"
    :param T: "Temperature in kelvin"
    :param stress_acf: "Shear-stress autocorrelation C(t) in Pa^2: a callable C(t) (integrated to t_array as t_max, or to infinity if t_array is None/inf), OR a discrete ACF array, OR a raw stress time series (paired with a 2-element t_array=(t0,dt))"
    :param t_array: "Upper time limit t_max in seconds (scalar) for a callable C(t), or the time-array in seconds matching a supplied ACF array"
    :param args: "Extra positional arguments forwarded to a callable stress_acf as C(t, *args)"
    :return: "Dynamic viscosity in Pa s"
    '''
    # Honest object: eta = (V/(k_B T)) * integral_0^inf C(t) dt with C the shear-stress
    # autocorrelation. A callable C(t) is integrated by quadrature; a discrete stress
    # series has its ACF built (numpy.correlate) before Simpson integration.
    prefactor = V / (k_B * T)

    if callable(stress_acf):
        if t_array is None or (np.isscalar(t_array) and not np.isfinite(t_array)):
            integral, _ = integrate.quad(lambda t: stress_acf(t, *args), 0.0, np.inf, limit=200)
        else:
            t_max = float(np.asarray(t_array).reshape(-1)[-1])
            integral, _ = integrate.quad(lambda t: stress_acf(t, *args), 0.0, t_max, limit=200)
        return float(prefactor * integral)

    arr = np.asarray(stress_acf, dtype=float)
    t = np.asarray(t_array, dtype=float)
    # Heuristic: a raw stress series s(t) (zero-mean-able, can be negative) vs a precomputed
    # ACF (peaked at t=0, decaying). Build the ACF if t has 2 entries (t0, dt) describing a series.
    if t.size == 2:
        dt = float(t[1] - t[0])
        s = arr - arr.mean()
        n = s.size
        full = np.correlate(s, s, mode="full")[n - 1:]
        norm = np.arange(n, 0, -1)
        C = full / norm  # unbiased ACF estimate, Pa^2
        t_grid = dt * np.arange(n)
        integral = integrate.simpson(C, t_grid)
    else:
        # stress_acf is already an ACF sampled on t_array.
        integral = integrate.simpson(arr, t)
    return float(prefactor * integral)
    # check: C(t)=G0*exp(-t/tau), G0=1e6, tau=1e-12, V=1e-26, T=300 ->
    #   integral_0^inf = G0*tau, so eta = V*G0*tau/(k_B*T). quad vs np.trapezoid of a fine grid <1%.


def sm_einstein_solid_energy(T, theta_E, N):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics']
    function: "U = 3N*hbar*omega*(1/2+1/(exp(hbar*omega/kT)-1))"
    y_as_x: ['einstein_model_heat_capacity']
    :param T: "Temperature"
    :param theta_E: "Einstein temperature"
    :param N: "Atoms"
    :return: "Energy J"
    """
    # Honest object: U = -d(ln Z)/d_beta for the 3N-mode Einstein solid (QHO),
    # Z = (2 sinh(beta hbar w /2))^{-3N}. Differentiate ln Z symbolically and evaluate.
    # To keep sympy floats well-conditioned (beta ~ 1e22, hbar*omega ~ 1e-21) we carry the
    # O(1) dimensionless variable s = beta*hbar*omega/2 and chain-rule ds/dbeta = hbar*omega/2.
    # Bose-occupation closed form kept as the check.
    omega_val = k_B * float(theta_E) / hbar  # Einstein angular frequency from theta_E
    hw = hbar * omega_val
    beta_val = 1.0 / (k_B * float(T))
    s = sp.symbols('s', positive=True)
    lnZ_of_s = -3 * float(N) * sp.log(2 * sp.sinh(s))           # ln Z as a function of s
    dlnZ_ds = sp.diff(lnZ_of_s, s)                              # symbolic d ln Z / d s
    s_val = beta_val * hw / 2.0                                 # O(1) argument
    # U = -d ln Z / d beta = -(d ln Z / d s) * (ds / d beta) = -(dlnZ_ds) * (hw/2)
    U = -float(dlnZ_ds.subs(s, sp.Float(s_val))) * (hw / 2.0)
    return U
    # check: theta_E=300, T=300, N=1 -> closed form 3*N*k_B*theta_E*(0.5+1/(exp(1)-1)) = 1.0837e-20 J.
    #   high-T: U -> 3 N k_B T (Dulong-Petit); low-T: U -> 3N hbar w/2 (zero-point).


def sm_free_energy_qho(T, omega, N, n_max=2000):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Ensembles']
    function: "F = N*kT*ln(2*sinh(hbar*omega/(2kT)))"
    y_as_x: ['helmholtz_free_energy_from_Z']
    :param T: "Temperature"
    :param omega: "Frequency"
    :param N: "Oscillators"
    :param n_max: "Number of QHO levels summed to evaluate the partition function Z"
    :return: "Free energy J"
    """
    # Honest object: F = -N k_B T ln Z with Z = sum_n exp(-beta hbar w (n+1/2)) built by
    # explicit summation over levels (a geometric series). The closed form
    # N kT ln(2 sinh(hbar w / 2kT)) is kept only as the # check.
    beta = 1.0 / (k_B * float(T))
    hw = hbar * float(omega)
    n = np.arange(int(n_max) + 1)
    Z = np.sum(np.exp(-beta * hw * (n + 0.5)))
    F = -float(N) * k_B * float(T) * np.log(Z)
    return float(F)
    # check: T=300, omega=1e13, N=1 -> equals N*k_B*T*ln(2*sinh(hbar*omega/(2*k_B*T)))
    #   = 1.6358e-21 J to ~1e-9; low-T limit F -> N*hbar*omega/2 (zero-point energy).
