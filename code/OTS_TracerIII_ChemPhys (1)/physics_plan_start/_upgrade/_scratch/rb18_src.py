def other_christoffel_from_metric(g, coords, point):
    """
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Tensors']
    function: "Gamma^i_jk = (1/2)*g^il*(dg_lj/dx^k+dg_lk/dx^j-dg_jk/dx^l)"
    y_as_x: []
    :param g: "n x n sympy Matrix metric g_{ij} in the coordinate symbols"
    :param coords: "list of n sympy coordinate symbols"
    :param point: "dict mapping each coord symbol to its numeric value"
    :return: "n x n x n numpy array Gamma[i][j][k] = Gamma^i_{jk}"
    """
    import numpy as np
    import sympy as sp
    n = len(coords)
    # Real tensor calculus: matrix-invert the metric and symbolically
    # differentiate every component, then contract the index l.
    ginv = g.inv()
    subs = {coords[a]: point[coords[a]] for a in range(n)}
    Gamma = np.zeros((n, n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            for kk in range(n):
                s = sp.S(0)
                for l in range(n):
                    if ginv[i, l] == 0:
                        continue
                    s += ginv[i, l] * (sp.diff(g[l, j], coords[kk])
                                       + sp.diff(g[l, kk], coords[j])
                                       - sp.diff(g[j, kk], coords[l]))
                Gamma[i, j, kk] = float((s / 2).subs(subs).evalf())
    return Gamma
    # check: 2-sphere diag(1, sin(th)^2), coords (th,ph) at th=pi/4 ->
    #   Gamma[0,1,1] = -sin*cos = -0.5 ; Gamma[1,0,1] = cot(th) = 1.0 ; flat -> all 0
    # cross-check: christoffel_symbols(g,coords) (full GR engine) gives same components.


def love_wave_velocity(v_s_layer, v_s_substrate, rho_layer=1.0, rho_substrate=1.0,
                       f=0.1, h_layer=10000.0, mode=0):
    """
    domain: ['Other Physics']
    subdomain: ['Continuum Mechanics', 'Seismic Waves']
    function: "Love wave exists when v_s_layer < v_Love < v_s_substrate. Dispersion relation is transcendental."
    y_as_x: []
    :param v_s_layer: "Shear velocity in layer in m/s"
    :param v_s_substrate: "Shear velocity in substrate in m/s"
    :param rho_layer: "Layer density in kg/m^3"
    :param rho_substrate: "Substrate density in kg/m^3"
    :param f: "Frequency in Hz"
    :param h_layer: "Layer thickness in metres"
    :param mode: "Overtone index (0 = fundamental Love mode)"
    :return: "Love wave phase velocity in m/s (transcendental root)"
    """
    import numpy as np
    from scipy import optimize
    # Shear moduli mu_i = rho_i * v_si^2 (impedance contrast drives dispersion).
    mu1 = rho_layer * v_s_layer ** 2
    mu2 = rho_substrate * v_s_substrate ** 2
    omega = 2.0 * np.pi * f

    # Layer vertical slowness (oscillatory):  p = sqrt(1/vs1^2 - 1/vL^2), real for vL>vs1.
    # Substrate evanescence:                  eta = sqrt(1/vL^2 - 1/vs2^2), real for vL<vs2.
    # As vL goes vs1 -> vs2, p goes 0 -> p_max.  Trapping requires vs1 < vL < vs2.
    # Standard Love dispersion: mu1*p*tan(omega*h*p) = mu2*eta.
    # The m-th mode lives on the tan branch omega*h*p in (m*pi, m*pi + pi/2),
    # where mu1*p*tan rises 0 -> +inf and crosses the falling mu2*eta exactly once.
    p_max = np.sqrt(1.0 / v_s_layer ** 2 - 1.0 / v_s_substrate ** 2)

    def p_to_vL(p):
        return 1.0 / np.sqrt(1.0 / v_s_layer ** 2 - p ** 2)

    def disp_p(p):
        v_L = p_to_vL(p)
        eta = np.sqrt(max(1.0 / v_L ** 2 - 1.0 / v_s_substrate ** 2, 0.0))
        return mu1 * p * np.tan(omega * h_layer * p) - mu2 * eta

    oh = omega * h_layer
    # Branch m occupies p in (m*pi/oh, (m+1/2)*pi/oh), clipped to (0, p_max).
    lo_p = mode * np.pi / oh
    hi_p = (mode + 0.5) * np.pi / oh
    if lo_p >= p_max:
        # Requested overtone not trapped in this band -> degenerate to layer/substrate edge.
        return float(v_s_layer if mode > 0 else v_s_substrate)
    eps_p = 1e-9 * p_max
    lo_p = max(lo_p, eps_p)
    hi_p = min(hi_p - eps_p, p_max - eps_p)
    if hi_p <= lo_p:
        return float(v_s_substrate)
    f_lo, f_hi = disp_p(lo_p), disp_p(hi_p)
    # near lo_p, mu1*p*tan ~ 0 < mu2*eta (negative); near a tan pole it -> +inf.
    if not (np.isfinite(f_lo) and np.isfinite(f_hi)) or f_lo * f_hi > 0:
        # No crossing on this branch (e.g. mode-0 with tiny oh) -> substrate velocity limit.
        return float(v_s_substrate)
    p_root = optimize.brentq(disp_p, lo_p, hi_p, xtol=1e-14)
    return float(p_to_vL(p_root))
    # check: vs1=3000, vs2=4500, rho equal, h=1e4, f=0.1, mode=0 -> v_L in (3000,4500);
    #   fh->0 limit -> v_s_substrate (4500); fh->inf -> v_s_layer (3000).


def other_laplacian_spherical(f, r0, theta0, phi0):
    """
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics']
    function: "Spherical Laplacian radial part: (1/r^2)*d(r^2*df/dr)/dr"
    y_as_x: ['greens_function_laplace_3d']
    :param f: "callable f(r,theta,phi) -> scalar sympy/number expression"
    :param r0: "Radius at which to evaluate"
    :param theta0: "Polar angle at which to evaluate"
    :param phi0: "Azimuthal angle at which to evaluate"
    :return: "Full spherical Laplacian nabla^2 f evaluated at (r0,theta0,phi0)"
    """
    import sympy as sp
    r, th, ph = sp.symbols('r theta phi', positive=True)
    F = f(r, th, ph)
    # Full Laplace-Beltrami operator in spherical coordinates (real differentiation).
    radial = sp.diff(r ** 2 * sp.diff(F, r), r) / r ** 2
    polar = sp.diff(sp.sin(th) * sp.diff(F, th), th) / (r ** 2 * sp.sin(th))
    azim = sp.diff(F, ph, 2) / (r ** 2 * sp.sin(th) ** 2)
    lap = sp.simplify(radial + polar + azim)
    return float(lap.subs({r: r0, th: theta0, ph: phi0}).evalf())
    # check: f=1/r (harmonic) -> 0 at (2,1,0.5); f=r^2*cos(theta) -> 4*cos(theta),
    #   at theta=pi/3 expect 2.0.


def other_lorenz_fn(state, sigma=10, rho_l=28, beta_l=8.0/3, T=40.0, n=20000, lyapunov=True):
    """
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics']
    function: "dx=sigma(y-x); dy=x(rho-z)-y; dz=xy-beta*z"
    y_as_x: ['lorenz_system_derivatives']
    :param state: "[x,y,z] initial condition"
    :param sigma: "sigma"
    :param rho_l: "rho"
    :param beta_l: "beta"
    :param T: "Integration time horizon"
    :param n: "Number of output samples"
    :param lyapunov: "If True return largest Lyapunov exponent; else final state"
    :return: "Largest finite-time Lyapunov exponent (lyapunov=True) or final [x,y,z]"
    """
    import numpy as np
    from scipy.integrate import solve_ivp
    state0 = np.asarray(state, dtype=float)

    def rhs(t, s):
        x, y, z = s
        return [sigma * (y - x), x * (rho_l - z) - y, x * y - beta_l * z]

    if not lyapunov:
        sol = solve_ivp(rhs, (0.0, T), state0, method='DOP853',
                        rtol=1e-10, atol=1e-12, dense_output=False)
        return sol.y[:, -1].tolist()

    # Benettin algorithm: integrate reference + tangent (Jacobian) flow, renormalize.
    def jac(s):
        x, y, z = s
        return np.array([[-sigma, sigma, 0.0],
                         [rho_l - z, -1.0, -x],
                         [y, x, -beta_l]])

    def combined(t, u):
        s = u[:3]
        delta = u[3:6]
        ds = rhs(t, s)
        dd = jac(s) @ delta
        return np.concatenate([ds, dd])

    delta0 = np.array([1e-8, 0.0, 0.0])
    u = np.concatenate([state0, delta0])
    n_steps = max(int(n), 2000)
    dt = T / n_steps
    t_trans = T * 0.1  # discard transient before accumulating
    log_sum = 0.0
    count = 0
    t = 0.0
    for _ in range(n_steps):
        sol = solve_ivp(combined, (t, t + dt), u, method='DOP853',
                        rtol=1e-9, atol=1e-12)
        u = sol.y[:, -1]
        t += dt
        d = u[3:6]
        norm = np.linalg.norm(d)
        if t > t_trans and norm > 0:
            log_sum += np.log(norm / np.linalg.norm(delta0))
            count += 1
        # renormalize tangent vector to base length
        if norm > 0:
            u[3:6] = d / norm * np.linalg.norm(delta0)
    return float(log_sum / (count * dt)) if count else 0.0
    # check: sigma=10,rho=28,beta=8/3, state0=[1,1,1] -> largest Lyapunov ~0.905 (+-10%);
    #   lyapunov=False trajectory stays bounded (|x|,|y|<~30, z in ~[0,50]).


def other_lotka_volterra_fn(x, y, a, b, d, g, T=20.0, n=4000, conserved=False):
    """
    domain: ['Other Physics']
    subdomain: ['Biophysics']
    function: "dx=a*x-b*xy; dy=d*xy-g*y"
    y_as_x: ['lotka_volterra_derivatives']
    :param x: "Prey (initial)"
    :param y: "Predator (initial)"
    :param a: "Prey growth"
    :param b: "Predation"
    :param d: "Pred efficiency"
    :param g: "Pred death"
    :param T: "Integration time horizon"
    :param n: "Number of output samples"
    :param conserved: "If True return max relative drift of the conserved quantity V"
    :return: "Array [t, x(t), y(t)] of the integrated trajectory, or conserved-V drift"
    """
    import numpy as np
    from scipy.integrate import solve_ivp

    def rhs(t, s):
        xx, yy = s
        return [a * xx - b * xx * yy, d * xx * yy - g * yy]

    t_eval = np.linspace(0.0, T, int(n))
    sol = solve_ivp(rhs, (0.0, T), [float(x), float(y)], method='Radau',
                    t_eval=t_eval, rtol=1e-10, atol=1e-12, dense_output=True)
    xs, ys = sol.y[0], sol.y[1]
    if conserved:
        # V = d*x - g*ln x + b*y - a*ln y is constant along the orbit.
        V = d * xs - g * np.log(xs) + b * ys - a * np.log(ys)
        return float(np.max(np.abs(V - V[0])) / abs(V[0]))
    return np.vstack([sol.t, xs, ys])
    # check: a=1,b=0.1,d=0.075,g=1.5, x0=10,y0=5 -> closed orbit, conserved V drift <1e-4;
    #   linearized period 2*pi/sqrt(a*g)=2*pi/sqrt(1.5) for small oscillations.
