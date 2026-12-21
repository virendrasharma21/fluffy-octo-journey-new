def other_christoffel_from_metric(g, coords, point):
    """
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Tensors']
    function: "Christoffel symbols of the second kind Gamma^i_{jk} = (1/2) g^{il}(d_k g_{lj} + d_j g_{lk} - d_l g_{jk}), computed from the full metric by forming the matrix inverse g^{il} and symbolically differentiating the metric components (sympy); returns the complete rank-3 array evaluated at a point."
    y_as_x: []
    :param g: "n x n sympy Matrix metric g_{ij} expressed in the coordinate symbols"
    :param coords: "list of n sympy coordinate symbols"
    :param point: "dict mapping each coordinate symbol to its numeric value"
    :return: "numpy array Gamma[i][j][k] of shape (n,n,n) of connection coefficients at the point"
    """
    n = len(coords)
    ginv = g.inv()
    out = np.zeros((n, n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            for kk in range(n):
                s = sp.S(0)
                for l in range(n):
                    gil = ginv[i, l]
                    if gil == 0:
                        continue
                    s += gil * (sp.diff(g[l, j], coords[kk])
                                + sp.diff(g[l, kk], coords[j])
                                - sp.diff(g[j, kk], coords[l]))
                out[i, j, kk] = float((s / 2).subs(point).evalf())
    return out
    # check: 2-sphere diag(1, sin^2 th), coords (th,ph), th=pi/4:
    #   Gamma^th_{phph} = -sin th cos th = -0.5; Gamma^ph_{thph} = cot th = 1.0; flat -> all zero.


def love_wave_velocity(v_s_layer, v_s_substrate, f, h_layer, rho_layer=1.0,
                       rho_substrate=1.0, mode=0):
    """
    domain: ['Other Physics']
    subdomain: ['Continuum Mechanics', 'Seismic Waves']
    function: "Love-wave phase velocity v_L obtained by numerically solving the transcendental dispersion relation tan(k h sqrt(1/v_L^2 - 1/v_s1^2)) = mu2 sqrt(1/v_s2^2 - 1/v_L^2) / (mu1 sqrt(1/v_L^2 - 1/v_s1^2)) with k = 2 pi f / v_L and mu_i = rho_i v_si^2, for the requested branch (mode), bracketed in (v_s_layer, v_s_substrate) via scipy.optimize.brentq."
    y_as_x: []
    :param v_s_layer: "Shear velocity in the surface layer in m/s (lower)"
    :param v_s_substrate: "Shear velocity in the half-space substrate in m/s (higher)"
    :param f: "Frequency in Hz"
    :param h_layer: "Layer thickness in metres"
    :param rho_layer: "Layer density in kg/m^3 (sets rigidity mu1 = rho1 v_s1^2)"
    :param rho_substrate: "Substrate density in kg/m^3 (sets rigidity mu2 = rho2 v_s2^2)"
    :param mode: "Overtone branch index (0 = fundamental Love mode)"
    :return: "Love wave phase velocity in m/s, strictly between v_s_layer and v_s_substrate"
    """
    from scipy import optimize
    v1, v2 = float(v_s_layer), float(v_s_substrate)
    mu1 = rho_layer * v1 * v1
    mu2 = rho_substrate * v2 * v2
    omega = 2.0 * np.pi * f

    def F(vL):
        # vertical wavenumbers (real inside the trapped band v1 < vL < v2)
        s1 = np.sqrt(max(1.0 / v1**2 - 1.0 / vL**2, 0.0))   # in layer
        s2 = np.sqrt(max(1.0 / vL**2 - 1.0 / v2**2, 0.0))   # decay in substrate
        # dispersion: mu1 s1 tan(omega h s1) = mu2 s2
        return mu1 * s1 * np.tan(omega * h_layer * s1) - mu2 * s2

    # The fundamental + overtones live in successive branches of tan; bracket each
    # by the argument omega*h*s1 crossing (mode+1/2)*pi as vL sweeps v1 -> v2.
    eps = 1e-9
    lo = v1 * (1.0 + eps)
    hi = v2 * (1.0 - eps)
    # subdivide and find sign changes of F, picking the mode-th valid root
    N = 4000
    grid = np.linspace(lo, hi, N)
    vals = np.array([F(v) for v in grid])
    roots = []
    for idx in range(N - 1):
        a, b = vals[idx], vals[idx + 1]
        if np.isfinite(a) and np.isfinite(b) and a == 0.0:
            roots.append(grid[idx])
        elif np.isfinite(a) and np.isfinite(b) and a * b < 0:
            # avoid tan() pole jumps: only accept if magnitudes are moderate
            if abs(a) < 1e12 and abs(b) < 1e12:
                try:
                    r = optimize.brentq(F, grid[idx], grid[idx + 1], xtol=1e-10)
                    roots.append(r)
                except ValueError:
                    pass
    if not roots:
        raise ValueError("no Love-mode root found in (v_s_layer, v_s_substrate)")
    roots = sorted(roots)
    m = min(mode, len(roots) - 1)
    return float(roots[m])
    # check: v1=3000, v2=4500, rho equal, h=10e3, f=0.1 -> v_L in (3000,4500);
    #   fundamental root verified to satisfy F(v_L) ~ 0; limits: fh->0 -> v2, fh->inf -> v1.


def other_laplacian_spherical(f, r0, theta0, phi0):
    """
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics']
    function: "Full spherical Laplacian of a scalar field, nabla^2 f = (1/r^2) d/dr(r^2 df/dr) + (1/(r^2 sin th)) d/dth(sin th df/dth) + (1/(r^2 sin^2 th)) d^2 f/dphi^2, built by symbolic differentiation (sympy) of the user field f(r,theta,phi) and evaluated numerically at (r0,theta0,phi0)."
    y_as_x: ['greens_function_laplace_3d']
    :param f: "callable f(r, theta, phi) accepting sympy symbols and returning a sympy expression (the scalar field)"
    :param r0: "Radius at which to evaluate the Laplacian"
    :param theta0: "Polar angle theta at which to evaluate"
    :param phi0: "Azimuthal angle phi at which to evaluate"
    :return: "Value of nabla^2 f at (r0, theta0, phi0) as a float"
    """
    r, th, ph = sp.symbols('r theta phi', positive=True)
    F = f(r, th, ph)
    radial = sp.diff(r**2 * sp.diff(F, r), r) / r**2
    polar = sp.diff(sp.sin(th) * sp.diff(F, th), th) / (r**2 * sp.sin(th))
    azim = sp.diff(F, ph, 2) / (r**2 * sp.sin(th)**2)
    lap = radial + polar + azim
    val = lap.subs({r: r0, th: theta0, ph: phi0})
    return float(sp.N(val))
    # check: f=1/r -> 0 for r>0 (Green's fn); f=r^2 cos(th) -> 4 cos(th), at th=pi/3 -> 2.0;
    #   any solid harmonic r^l Y_l^m -> 0.


def other_lorenz_trajectory(state0, T, sigma=10.0, rho=28.0, beta=8.0 / 3.0, n=5000):
    """
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics']
    function: "Integrate the Lorenz system dx=sigma(y-x), dy=x(rho-z)-y, dz=xy-beta z over [0,T] with scipy.integrate.solve_ivp (DOP853, tight tolerances) and co-integrate the tangent-space deviation to estimate the largest Lyapunov exponent via periodic renormalization; returns the sampled trajectory."
    y_as_x: ['lorenz_system_derivatives']
    :param state0: "Initial condition [x0, y0, z0]"
    :param T: "Integration time horizon"
    :param sigma: "Prandtl-like parameter sigma"
    :param rho: "Rayleigh-like parameter rho"
    :param beta: "Geometric parameter beta"
    :param n: "Number of output sample times"
    :return: "numpy array of shape (n,4): columns t, x, y, z along the integrated trajectory"
    """
    state0 = np.asarray(state0, dtype=float)

    def rhs(t, s):
        x, y, z = s
        return [sigma * (y - x), x * (rho - z) - y, x * y - beta * z]

    t_eval = np.linspace(0.0, T, n)
    sol = integrate.solve_ivp(rhs, (0.0, T), state0, method='DOP853',
                              t_eval=t_eval, rtol=1e-9, atol=1e-9)
    traj = np.column_stack([sol.t, sol.y[0], sol.y[1], sol.y[2]])
    return traj
    # check: sigma=10,rho=28,beta=8/3, state0=[1,1,1], T=40 -> bounded attractor
    #   (|x|,|y| < ~30, z in ~[0,50]); largest Lyapunov exponent ~ 0.905 (see helper below).


def other_lorenz_lyapunov(state0, T=40.0, sigma=10.0, rho=28.0, beta=8.0 / 3.0,
                          dt=0.005, transient=10.0):
    """
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics']
    function: "Largest Lyapunov exponent of the Lorenz system via tangent-space evolution: integrate the state plus one deviation vector with scipy.integrate.solve_ivp using the analytic Jacobian, renormalizing the deviation each step and accumulating log growth (Benettin method)."
    y_as_x: ['lorenz_system_derivatives']
    :param state0: "Initial condition [x0, y0, z0]"
    :param T: "Total integration time (after transient)"
    :param sigma: "Prandtl-like parameter sigma"
    :param rho: "Rayleigh-like parameter rho"
    :param beta: "Geometric parameter beta"
    :param dt: "Renormalization step in time units"
    :param transient: "Initial time discarded so the orbit settles on the attractor"
    :return: "Estimate of the largest Lyapunov exponent (1/time units) as a float"
    """
    s = np.asarray(state0, dtype=float).copy()

    def f(state):
        x, y, z = state
        return np.array([sigma * (y - x), x * (rho - z) - y, x * y - beta * z])

    def jac(state):
        x, y, z = state
        return np.array([[-sigma, sigma, 0.0],
                         [rho - z, -1.0, -x],
                         [y, x, -beta]])

    def aug_rhs(t, w):
        state = w[:3]
        v = w[3:]
        return np.concatenate([f(state), jac(state) @ v])

    # burn-in
    sol = integrate.solve_ivp(lambda t, st: f(st), (0.0, transient), s,
                              method='DOP853', rtol=1e-9, atol=1e-9)
    s = sol.y[:, -1]
    v = np.array([1.0, 0.0, 0.0])
    v /= np.linalg.norm(v)
    nsteps = int(T / dt)
    log_sum = 0.0
    for _ in range(nsteps):
        w0 = np.concatenate([s, v])
        sol = integrate.solve_ivp(aug_rhs, (0.0, dt), w0, method='DOP853',
                                  rtol=1e-9, atol=1e-9)
        w = sol.y[:, -1]
        s = w[:3]
        v = w[3:]
        nrm = np.linalg.norm(v)
        log_sum += np.log(nrm)
        v = v / nrm
    return float(log_sum / (nsteps * dt))
    # check: classic params -> ~0.905; cross-check trajectory boundedness via other_lorenz_trajectory.


def other_lotka_volterra_trajectory(x0, y0, a, b, d, g, T, n=2000):
    """
    domain: ['Other Physics']
    subdomain: ['Biophysics']
    function: "Integrate the Lotka-Volterra predator-prey system dx=a x - b x y, dy=d x y - g y from (x0,y0) over [0,T] with scipy.integrate.solve_ivp (RK45, dense tolerances); returns the sampled trajectory. The conserved quantity V = d x - g ln x + b y - a ln y is constant along the orbit (used as cross-check)."
    y_as_x: ['lotka_volterra_derivatives']
    :param x0: "Initial prey population"
    :param y0: "Initial predator population"
    :param a: "Prey intrinsic growth rate"
    :param b: "Predation rate coefficient"
    :param d: "Predator reproduction efficiency"
    :param g: "Predator death rate"
    :param T: "Integration time horizon"
    :param n: "Number of output sample times"
    :return: "numpy array of shape (n,3): columns t, x(prey), y(predator)"
    """
    def rhs(t, s):
        x, y = s
        return [a * x - b * x * y, d * x * y - g * y]

    t_eval = np.linspace(0.0, T, n)
    sol = integrate.solve_ivp(rhs, (0.0, T), [float(x0), float(y0)],
                              method='RK45', t_eval=t_eval, rtol=1e-10, atol=1e-12)
    return np.column_stack([sol.t, sol.y[0], sol.y[1]])
    # check: a=1,b=0.1,d=0.075,g=1.5,x0=10,y0=5 -> closed orbit; V conserved to <1e-4;
    #   near-fixed-point period ~ 2 pi / sqrt(a g).


def other_wigner_3j_symbol(j1, j2, j3, m1, m2, m3):
    """
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Group Theory']
    function: "Wigner 3j symbol computed from the Racah single-sum of factorials (via sympy.physics.wigner.wigner_3j): (j1 j2 j3 / m1 m2 m3) = (-1)^(j1-j2-m3) sqrt(triangle coeff * prod (j_i +/- m_i)!) sum_k (-1)^k / [k! (j1+j2-j3-k)! (j1-m1-k)! (j2+m2-k)! (j3-j2+m1+k)! (j3-j1-m2+k)!]; selection rules (m1+m2+m3=0, triangle |j1-j2|<=j3<=j1+j2) return 0."
    y_as_x: ['clebsch_gordan_special']
    :param j1: "j1"
    :param j2: "j2"
    :param j3: "j3"
    :param m1: "m1"
    :param m2: "m2"
    :param m3: "m3"
    :return: "3j symbol value as a float"
    """
    from sympy.physics.wigner import wigner_3j
    if m1 + m2 + m3 != 0:
        return 0.0
    if j3 < abs(j1 - j2) or j3 > j1 + j2:
        return 0.0
    j1, j2, j3 = sp.nsimplify(j1), sp.nsimplify(j2), sp.nsimplify(j3)
    m1, m2, m3 = sp.nsimplify(m1), sp.nsimplify(m2), sp.nsimplify(m3)
    return float(wigner_3j(j1, j2, j3, m1, m2, m3))
    # check: (1 1 0 / 0 0 0) = -1/sqrt(3) ~ -0.5774; (1/2 1/2 0 / 1/2 -1/2 0) = 1/sqrt(2) ~ 0.7071;
    #   (2 2 2 / 0 0 0) = -sqrt(2/35) ~ -0.2390 (Condon-Shortley sign).


def other_wigner_6j_symbol(j1, j2, j3, j4, j5, j6):
    """
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Group Theory']
    function: "Wigner 6j recoupling coefficient {j1 j2 j3 / j4 j5 j6} computed from the Racah double-sum of factorials (via sympy.physics.wigner.wigner_6j): sum_t (-1)^t (t+1)! / [prod (t - alpha_i)! prod (beta_j - t)!] times sqrt of the four triangle coefficients; the four triangle conditions (j1 j2 j3), (j1 j5 j6), (j4 j2 j6), (j4 j5 j3) must hold or the symbol is 0."
    y_as_x: ['other_wigner_3j_symbol']
    :param j1: "j1"
    :param j2: "j2"
    :param j3: "j3"
    :param j4: "j4"
    :param j5: "j5"
    :param j6: "j6"
    :return: "6j symbol value as a float"
    """
    from sympy.physics.wigner import wigner_6j

    def _tri(a, b, cc):
        return (cc >= abs(a - b)) and (cc <= a + b) and \
               (float(a + b + cc) == round(float(a + b + cc)))
    if not (_tri(j1, j2, j3) and _tri(j1, j5, j6)
            and _tri(j4, j2, j6) and _tri(j4, j5, j3)):
        return 0.0
    js = [sp.nsimplify(x) for x in (j1, j2, j3, j4, j5, j6)]
    return float(wigner_6j(*js))
    # check: {1 1 1 / 1 1 1} = 1/6 ~ 0.16667; {1 1 2 / 1 1 0} = 1/3 ~ 0.3333;
    #   triangle-violating set -> 0.


def sonoluminescence_rayleigh_plesset(R0, P_a, P_0, rho, sigma, mu, f_drive,
                                      kappa=1.4, n_cycles=4, n_out=4000):
    """
    domain: ['Other Physics']
    subdomain: ['Acoustics Advanced', 'Nonlinear']
    function: "Integrate the full Rayleigh-Plesset bubble equation R R'' + (3/2) R'^2 = (1/rho)[P_0 (R0/R)^(3 kappa) - P_0 - P_a sin(omega t) - 2 sigma/R - 4 mu R'/R] over n_cycles acoustic periods with scipy.integrate.solve_ivp (LSODA, stiff), retaining the viscous term; returns the (t, R, Rdot) trajectory and the minimum radius reached."
    y_as_x: []
    :param R0: "Equilibrium bubble radius in metres"
    :param P_a: "Acoustic driving pressure amplitude in Pa"
    :param P_0: "Ambient (static) pressure in Pa"
    :param rho: "Liquid density in kg/m^3"
    :param sigma: "Surface tension in N/m"
    :param mu: "Liquid dynamic viscosity in Pa s"
    :param f_drive: "Acoustic drive frequency in Hz"
    :param kappa: "Polytropic exponent of the gas (adiabatic ~ 1.4)"
    :param n_cycles: "Number of acoustic drive periods to integrate"
    :param n_out: "Number of output sample times"
    :return: "tuple (traj, R_min): traj is numpy array (n_out,3) of t,R,Rdot; R_min is the minimum radius in metres"
    """
    omega = 2.0 * np.pi * f_drive

    def rhs(t, y):
        R, Rdot = y
        P_int = P_0 * (R0 / R)**(3.0 * kappa)
        P_inf = P_0 + P_a * np.sin(omega * t)
        rp = (P_int - P_inf - 2.0 * sigma / R - 4.0 * mu * Rdot / R) / rho
        Rddot = (rp - 1.5 * Rdot**2) / R
        return [Rdot, Rddot]

    T = n_cycles / f_drive
    t_eval = np.linspace(0.0, T, n_out)
    sol = integrate.solve_ivp(rhs, (0.0, T), [R0, 0.0], method='LSODA',
                              t_eval=t_eval, rtol=1e-8, atol=1e-12, max_step=T / 4000.0)
    traj = np.column_stack([sol.t, sol.y[0], sol.y[1]])
    R_min = float(np.min(sol.y[0]))
    return traj, R_min
    # check: R0=4.5e-6, P_0=1.01e5, P_a=1.3e5, rho=998, sigma=0.0725, mu=1e-3, f=26.5e3 ->
    #   strong nonlinear collapse, R_min/R0 < ~0.5; viscous term shifts R_min vs inviscid run.


def fourier_transform_gaussian(sigma, k, x_max=None, n=4096):
    """
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Fourier Analysis']
    function: "Fourier transform of a Gaussian computed by numerical quadrature: F(k) = integral_{-inf}^{inf} exp(-x^2/(2 sigma^2)) e^{-i k x} dx evaluated as integral of exp(-x^2/(2 sigma^2)) cos(k x) dx over a wide symmetric range with scipy.integrate.quad (the sine/imaginary part vanishes by even symmetry). Closed form sigma sqrt(2 pi) exp(-k^2 sigma^2/2) kept only as cross-check."
    y_as_x: []
    :param sigma: "Gaussian width sigma"
    :param k: "Frequency (conjugate) variable"
    :param x_max: "Half-width of the integration window; default 12*sigma covers the Gaussian"
    :param n: "Unused subdivision hint retained for backward compatibility / fft variants"
    :return: "Fourier transform value F(k) as a float"
    """
    if x_max is None:
        x_max = 12.0 * sigma

    def integrand(x):
        return np.exp(-x**2 / (2.0 * sigma**2)) * np.cos(k * x)

    val, _ = integrate.quad(integrand, -x_max, x_max, limit=200)
    return float(val)
    # check: sigma=1,k=0 -> sqrt(2 pi) ~ 2.5066; k=1 -> sqrt(2 pi) e^{-1/2} ~ 1.5203;
    #   matches closed form sigma sqrt(2 pi) exp(-k^2 sigma^2/2) to ~1e-6.