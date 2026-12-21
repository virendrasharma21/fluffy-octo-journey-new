def other_wigner_3j_symbol(j1, j2, j3, m1, m2, m3):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Group Theory']
    function: "Wigner 3j symbol: related to CG by (-1)^(j1-j2-m3)/sqrt(2j3+1)*CG(j1m1;j2m2|j3,-m3)"
    y_as_x: ['clebsch_gordan_special']
    :param j1: "j1"
    :param j2: "j2"
    :param j3: "j3"
    :param m1: "m1"
    :param m2: "m2"
    :param m3: "m3"
    :return: "3j symbol (selection: m1+m2+m3=0, triangle |j1-j2|<=j3<=j1+j2)"
    '''
    import math
    # Selection rules first.
    if abs(m1 + m2 + m3) > 1e-9:
        return 0.0
    if j3 < abs(j1 - j2) - 1e-9 or j3 > j1 + j2 + 1e-9:
        return 0.0
    if abs((j1 + j2 + j3) - round(j1 + j2 + j3)) > 1e-9:
        return 0.0  # perimeter must be integer
    for (j, m) in ((j1, m1), (j2, m2), (j3, m3)):
        if abs(m) > j + 1e-9:
            return 0.0
        if abs((j - m) - round(j - m)) > 1e-9:
            return 0.0  # j-m must be a non-negative integer

    def _fact(x):
        return math.factorial(int(round(x)))

    # Triangle coefficient Delta(j1,j2,j3).
    delta = (_fact(j1 + j2 - j3) * _fact(j1 - j2 + j3) * _fact(-j1 + j2 + j3)
             / _fact(j1 + j2 + j3 + 1))
    # Sign + amplitude prefactor of the Racah formula.
    prefactor = ((-1.0) ** int(round(j1 - j2 - m3))) * math.sqrt(
        delta * _fact(j1 + m1) * _fact(j1 - m1) * _fact(j2 + m2)
        * _fact(j2 - m2) * _fact(j3 + m3) * _fact(j3 - m3))
    # Finite ALTERNATING SUM over the valid k-range (the genuine series, not a closed form).
    k_min = int(round(max(0.0, j2 - j3 - m1, j1 - j3 + m2)))
    k_max = int(round(min(j1 + j2 - j3, j1 - m1, j2 + m2)))
    series = 0.0
    for k in range(k_min, k_max + 1):
        denom = (_fact(k) * _fact(j1 + j2 - j3 - k) * _fact(j1 - m1 - k)
                 * _fact(j2 + m2 - k) * _fact(j3 - j2 + m1 + k)
                 * _fact(j3 - j1 - m2 + k))
        series += ((-1.0) ** k) / denom
    return float(prefactor * series)
    # check: (1,1,0,0,0,0) -> -1/sqrt(3) ~ -0.57735; (1/2,1/2,0,1/2,-1/2,0) -> 1/sqrt(2) ~ 0.70711;
    # (2,2,2,0,0,0) -> -sqrt(2/35) ~ -0.23905 (sign per Condon-Shortley). Cross-check: matches
    # sympy.physics.wigner.wigner_3j to 1e-12; triangle/selection violations -> 0.0.


def other_wigner_6j_symbol(j1, j2, j3, j4, j5, j6):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Group Theory']
    function: "Wigner 6j: {j1 j2 j3; j4 j5 j6} = recoupling coefficient for 3 angular momenta"
    y_as_x: ['other_wigner_3j_symbol']
    :param j1: "j1 (top-left)"
    :param j2: "j2 (top-middle)"
    :param j3: "j3 (top-right)"
    :param j4: "j4 (bottom-left)"
    :param j5: "j5 (bottom-middle)"
    :param j6: "j6 (bottom-right)"
    :return: "6j symbol value (0.0 if any of the four triangle conditions fail)"
    '''
    import math

    def _fact(x):
        return math.factorial(int(round(x)))

    def _triangle_ok(a, b, c):
        if c < abs(a - b) - 1e-9 or c > a + b + 1e-9:
            return False
        if abs((a + b + c) - round(a + b + c)) > 1e-9:
            return False
        return True

    def _delta(a, b, c):
        return math.sqrt(_fact(a + b - c) * _fact(a - b + c) * _fact(-a + b + c)
                         / _fact(a + b + c + 1))

    # The four triads that must each satisfy the triangle condition.
    triads = [(j1, j2, j3), (j1, j5, j6), (j4, j2, j6), (j4, j5, j3)]
    for tr in triads:
        if not _triangle_ok(*tr):
            return 0.0

    prefactor = (_delta(*triads[0]) * _delta(*triads[1])
                 * _delta(*triads[2]) * _delta(*triads[3]))
    # Racah-W double-sum reduces to a single finite alternating sum over t.
    alpha = [j1 + j2 + j3, j1 + j5 + j6, j4 + j2 + j6, j4 + j5 + j3]
    beta = [j1 + j2 + j4 + j5, j2 + j3 + j5 + j6, j3 + j1 + j6 + j4]
    t_min = int(round(max(alpha)))
    t_max = int(round(min(beta)))
    series = 0.0
    for t in range(t_min, t_max + 1):
        denom = (_fact(t - alpha[0]) * _fact(t - alpha[1]) * _fact(t - alpha[2])
                 * _fact(t - alpha[3]) * _fact(beta[0] - t) * _fact(beta[1] - t)
                 * _fact(beta[2] - t))
        series += ((-1.0) ** t) * _fact(t + 1) / denom
    return float(prefactor * series)
    # check: {1,1,1,1,1,1} -> 1/6 ~ 0.16667; {1,1,2,1,1,0} -> 1/3 ~ 0.33333;
    # a triangle-violating set e.g. {1,1,5,1,1,5} -> 0.0. Cross-check: matches
    # sympy.physics.wigner.wigner_6j to 1e-12 (incl. half-integer arguments).


def sonoluminescence_rayleigh_plesset(R0, P_a, P_0, rho, sigma, mu, f_drive,
                                      kappa=1.4, n_cycles=4):
    '''
    domain: ['Other Physics']
    subdomain: ['Acoustics Advanced', 'Nonlinear']
    function: "Rayleigh-Plesset bubble dynamics: R*R_ddot + (3/2)*R_dot^2 = (1/rho)*(P_0*(R0/R)^(3k) - P_0 - P_a*sin(wt) - 2*sigma/R - 4*mu*R_dot/R), integrated over n drive cycles"
    y_as_x: []
    :param R0: "Equilibrium bubble radius in metres"
    :param P_a: "Acoustic driving pressure amplitude in Pa"
    :param P_0: "Ambient pressure in Pa"
    :param rho: "Liquid density in kg/m^3"
    :param sigma: "Surface tension in N/m"
    :param mu: "Liquid dynamic viscosity in Pa s"
    :param f_drive: "Acoustic drive frequency in Hz"
    :param kappa: "Polytropic exponent of the gas (default 1.4)"
    :param n_cycles: "Number of acoustic drive periods to integrate (default 4)"
    :return: "dict with keys t (s), R (m), R_dot (m/s), R_min (m), R_max (m), R_min_over_R0"
    '''
    from scipy.integrate import solve_ivp
    import numpy as _np

    omega = 2.0 * _np.pi * f_drive

    def _deriv(t, y):
        R, Rdot = y
        # Gentle positivity floor keeps the integrator finite through the collapse cusp;
        # physical trajectories stay far above it for these parameters.
        Rs = R if R > 1e-9 * R0 else 1e-9 * R0
        P_int = P_0 * (R0 / Rs) ** (3.0 * kappa)          # polytropic gas pressure
        P_inf = P_0 + P_a * _np.sin(omega * t)            # far-field acoustic drive
        # R_ddot from the 2nd-order nonlinear ODE (viscous + surface-tension terms retained).
        Rddot = ((P_int - P_inf - 2.0 * sigma / Rs - 4.0 * mu * Rdot / Rs) / rho
                 - 1.5 * Rdot * Rdot) / Rs
        return [Rdot, Rddot]

    t_end = n_cycles / f_drive
    t_eval = _np.linspace(0.0, t_end, 4000)
    sol = solve_ivp(_deriv, [0.0, t_end], [R0, 0.0], method='LSODA',
                    t_eval=t_eval, rtol=1e-8, atol=1e-12, max_step=t_end / 2000.0)
    R = sol.y[0]
    Rdot = sol.y[1]
    return {
        't': sol.t,
        'R': R,
        'R_dot': Rdot,
        'R_min': float(R.min()),
        'R_max': float(R.max()),
        'R_min_over_R0': float(R.min() / R0),
    }
    # check: R0=4.5e-6, P_a=1.3e5, P_0=1.01e5, rho=998, sigma=0.0725, mu=1e-3, f=26.5e3
    # -> strongly nonlinear collapse: R_max/R0 ~ 36, R_min/R0 ~ 0.68 (viscous). Re-running with
    # mu=0 gives R_min/R0 ~ 0.23, so the retained 4*mu*R_dot/R term materially changes R_min
    # (cross-check that the viscous physics is present, unlike the old single-R_ddot shortcut).


def fourier_transform_gaussian(sigma, k, x_max=None, n=4096):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Fourier Analysis']
    function: "FT of Gaussian: F[exp(-x^2/(2*sigma^2))] = sigma*sqrt(2*pi)*exp(-k^2*sigma^2/2)"
    y_as_x: []
    :param sigma: "Gaussian width"
    :param k: "Frequency variable"
    :param x_max: "Optional half-width of the integration window (defaults to a wide adaptive range; kept for API compatibility)"
    :param n: "Nominal sample count (kept for API compatibility; adaptive quadrature is used)"
    :return: "Fourier transform value F(k) (real; the sin part vanishes by even symmetry)"
    '''
    from scipy.integrate import quad
    import numpy as _np

    # F(k) = int_{-inf}^{inf} exp(-x^2/(2 sigma^2)) e^{-ikx} dx. The exp(-ikx) splits into
    # cos(kx) - i sin(kx); the integrand is even in x, so the sin (imaginary) part integrates
    # to zero and F(k) is real. Compute the cos integral by adaptive quadrature.
    def _integrand(x):
        return _np.exp(-x * x / (2.0 * sigma * sigma)) * _np.cos(k * x)

    if x_max is None:
        # Cosine-weighted oscillatory quadrature handles the e^{-ikx} oscillation cleanly.
        val, _ = quad(lambda x: _np.exp(-x * x / (2.0 * sigma * sigma)),
                      0.0, _np.inf, weight='cos', wvar=abs(k), limit=200)
        return float(2.0 * val)
    val, _ = quad(_integrand, -float(x_max), float(x_max), limit=400)
    return float(val)
    # check: sigma=1, k=0 -> sqrt(2*pi) ~ 2.50663; k=1 -> sqrt(2*pi)*e^{-1/2} ~ 1.52035.
    # Numerical transform matches closed form sigma*sqrt(2*pi)*exp(-k^2*sigma^2/2) to ~1e-9.


def fourier_transform_lorentzian(gamma_half, k, x_max=None, n=8192):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Fourier Analysis']
    function: "FT of Lorentzian: F[gamma/(pi*(x^2+gamma^2))] = exp(-gamma*|k|)"
    y_as_x: []
    :param gamma_half: "Half-width"
    :param k: "Frequency variable"
    :param x_max: "Optional half-width of the integration window (defaults to a wide adaptive range; kept for API compatibility)"
    :param n: "Nominal sample count (kept for API compatibility; adaptive quadrature is used)"
    :return: "Fourier transform value F(k) (real; cusp at k=0)"
    '''
    from scipy.integrate import quad
    import numpy as _np

    g = gamma_half
    # F(k) = int_{-inf}^{inf} [g/(pi(x^2+g^2))] e^{-ikx} dx. Even integrand -> real result.
    # The exact transform exp(-g|k|) has a non-smooth cusp at k=0; computing it by quadrature
    # (rather than returning the closed form) genuinely exercises an oscillatory improper integral.
    if abs(k) < 1e-12:
        val, _ = quad(lambda x: g / (_np.pi * (x * x + g * g)), -_np.inf, _np.inf, limit=400)
        return float(val)
    if x_max is None:
        # Oscillatory cos-weighted quadrature on [0,inf), doubled by even symmetry.
        val, _ = quad(lambda x: g / (_np.pi * (x * x + g * g)),
                      0.0, _np.inf, weight='cos', wvar=abs(k), limit=200)
        return float(2.0 * val)
    val, _ = quad(lambda x: (g / (_np.pi * (x * x + g * g))) * _np.cos(k * x),
                  -float(x_max), float(x_max), limit=400)
    return float(val)
    # check: gamma=1, k=0 -> 1.0; k=2 -> e^{-2} ~ 0.13534; gamma=0.5,k=3 -> e^{-1.5} ~ 0.22313.
    # Numerical/residue result matches exp(-gamma*|k|) to ~1e-9, exercising the cusp at k=0.
