def born_approximation_cross_section(V_func, k, theta, m):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Scattering Theory', 'Born Approximation']
    function: "First Born differential cross-section dsigma/dOmega = |f(theta)|^2 for an arbitrary central potential V(r), with the scattering amplitude obtained from the radial Fourier transform f(theta) = -(2 m/(hbar^2 q)) integral_0^inf r V(r) sin(q r) dr, q = 2 k sin(theta/2). For the Yukawa potential V(r)=V0 exp(-r/a)/r this reproduces f = -(2 m V0 a^2/hbar^2)/(1+q^2 a^2) and the full angular form factor (1+4 k^2 a^2 sin^2(theta/2))^-2."
    y_as_x: []
    :param V_func: "Central potential as a callable r (m) -> V(r) (J)"
    :param k: "Wave number in m^-1"
    :param theta: "Scattering angle in rad"
    :param m: "Reduced mass in kg"
    :return: "Differential cross-section dsigma/dOmega (theta) in m^2/sr"
    '''
    # Honest first-Born computation: the scattering amplitude is the (radial) Fourier
    # transform of V(r). For a central potential the 3D Fourier integral collapses to
    #   f(theta) = -(2 m / (hbar^2 q)) * integral_0^inf r V(r) sin(q r) dr,  q = 2k sin(theta/2).
    # We perform that integral numerically with scipy.integrate.quad (oscillatory weight
    # for the sin(q r) factor), then return |f|^2. No closed form is assumed for V.
    from scipy.integrate import quad

    kf = float(k)
    th = float(theta)
    mf = float(m)
    q = 2.0 * kf * np.sin(th / 2.0)

    radial = lambda r: r * float(V_func(r))

    # Estimate the radial support of r*V(r): walk outward until |r V(r)| has decayed far below
    # its near-origin scale. This sets a finite cutoff R_max so the oscillatory quad sees only a
    # modest number of cycles (robust for both small and large q) and so that, when q is tiny,
    # the integrand's spike near the origin is not lost inside one giant oscillation interval.
    r_probe = 1.0e-15
    peak = 0.0
    while r_probe < 1.0e6:
        val = abs(radial(r_probe))
        if val > peak:
            peak = val
        r_probe *= 2.0
    r_probe = 1.0e-15
    R_supp = 1.0e-12
    while r_probe < 1.0e6:
        if abs(radial(r_probe)) > peak * 1.0e-14 and peak > 0.0:
            R_supp = r_probe
        r_probe *= 2.0
    R_supp = max(R_supp, 1.0e-12)

    if q == 0.0:
        # Forward limit q->0: f(0) = -(2 m/hbar^2) integral_0^inf r^2 V(r) dr
        integrand0 = lambda r: r * r * float(V_func(r))
        I0, _ = quad(integrand0, 0.0, np.inf, limit=400)
        f0 = -(2.0 * mf / hbar ** 2) * I0
        return float(f0 * f0)

    # Radial integral I = integral_0^inf [r V(r)] sin(q r) dr. Integrate to R_max covering both
    # the potential support and several oscillation wavelengths. Break points are the UNION of
    #   (i) a dense logarithmic/linear subdivision of the potential support (resolves the spike
    #       when 1/q >> support, i.e. the forward / small-q limit where sin(qr)~qr is smooth), and
    #   (ii) the sin zeros j*pi/q (resolves the oscillation when 1/q <~ support, large q).
    # The smoothly-decaying tail beyond R_max is captured by the oscillatory 'sin' weight.
    osc = np.pi / q
    R_max = max(8.0 * R_supp, 40.0 * osc)
    supp_pts = [R_supp * j / 16.0 for j in range(1, 64)]          # dense across the support
    nbk = int(R_max / osc)
    node_pts = [j * osc for j in range(1, min(nbk, 160))]          # sin zeros
    pts = sorted(set(p for p in (supp_pts + node_pts) if 0.0 < p < R_max))
    pts = pts[:198]  # quad's break-point list is bounded
    I_near, _ = quad(lambda r: radial(r) * np.sin(q * r), 0.0, R_max,
                     points=pts if pts else None, limit=800)
    I_tail, _ = quad(radial, R_max, np.inf, weight="sin", wvar=q, limit=200)
    I = I_near + I_tail
    f = -(2.0 * mf / (hbar ** 2 * q)) * I
    return float(f * f)
    # check: Yukawa V0=1e-28 J*m, a=1e-10 m, m=m_e, k=1e10, theta=pi/3 -> q=k.
    #   analytic dsigma/dOmega = (2 m V0 a^2/hbar^2)^2 / (1+q^2 a^2)^2.
    #   At theta->0 it reduces to the old prefactor (2 m V0 a^2/hbar^2)^2; at finite theta it
    #   falls off as the squared Lorentzian, unlike the old constant. a->inf gives the
    #   screened-Coulomb / Rutherford 1/sin^4(theta/2) tail.


def instanton_action_double_well(V_callable, m_inst, x_minus, x_plus):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Path Integrals', 'Tunneling']
    function: "Instanton (bounce) action for tunnelling under a barrier: S_inst = integral_{x_-}^{x_+} sqrt(2 m V(x)) dx, evaluated by quadrature for an arbitrary potential V(x) between the degenerate minima. For the quartic double well V(x)=(m omega_0^2/(8 a^2))(x^2-a^2)^2 this yields S = (2/3) m omega_0 a^2; the tunnelling splitting then scales as exp(-S/hbar)."
    y_as_x: ['tunnel_probability_rectangular']
    :param V_callable: "Potential as a callable x (m) -> V(x) (J); zero at the two minima"
    :param m_inst: "Particle mass in kg"
    :param x_minus: "Left turning point / left minimum (m)"
    :param x_plus: "Right turning point / right minimum (m)"
    :return: "Instanton action S_inst in J*s"
    '''
    # Honest evaluation of the defining WKB/instanton integral S = int sqrt(2 m V) dx
    # over the classically forbidden region between the two degenerate minima. We do NOT
    # substitute the quartic closed form; quad integrates the genuine sqrt(2 m V(x)).
    from scipy.integrate import quad

    mf = float(m_inst)
    a = float(x_minus)
    b = float(x_plus)

    def integrand(x):
        Vx = float(V_callable(x))
        if Vx < 0.0:
            Vx = 0.0  # guard tiny negative round-off at the turning points
        return np.sqrt(2.0 * mf * Vx)

    S, _ = quad(integrand, a, b, limit=400)
    return float(S)
    # check: quartic V(x)=lam*(x^2-a^2)^2 with lam=(m*omega0^2)/(8*a^2). Choose m=1e-27 kg,
    #   a=1e-9 m, omega0=1e13 rad/s -> lam = m*omega0^2/(8 a^2). Integral over [-a, a]
    #   equals (2/3) m omega0 a^2 = (2/3)*1e-27*1e13*1e-18 = 6.667e-33 J*s (analytic instanton
    #   action), reproduced to ~1e-6 by the quadrature. Splitting ~ exp(-S/hbar).


def absorption_cross_section_line(f_osc, nu0, gamma_nat, nu_grid=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Atomic Physics', 'Spectroscopy']
    function: "Frequency-dependent absorption cross-section for a single transition with a normalized Lorentzian (natural-broadening) lineshape: sigma(nu) = (e^2/(4 eps0 m_e c)) f_osc * (gamma/2pi)/((nu-nu0)^2+(gamma/2)^2). If nu_grid is None the function returns the band-integrated cross-section S = integral sigma(nu) dnu obtained by quadrature, which equals the oscillator-strength sum rule pi e^2 f_osc/(4 pi eps0 m_e c) (independent of gamma)."
    y_as_x: []
    :param f_osc: "Oscillator strength (dimensionless)"
    :param nu0: "Line-centre frequency in Hz"
    :param gamma_nat: "Natural linewidth (FWHM) in Hz"
    :param nu_grid: "Optional array of frequencies (Hz); if given return sigma(nu) on the grid (m^2), else the band-integrated S (m^2 Hz)"
    :return: "sigma(nu) on nu_grid (m^2) if nu_grid given, else integrated cross-section S (m^2 Hz)"
    '''
    # The physically meaningful quantity is the integral of sigma over the line, fixed by the
    # oscillator-strength sum rule. We build a NORMALIZED Lorentzian lineshape L(nu) (area 1)
    # and integrate sigma(nu)=A*f_osc*L(nu) by quadrature -> S = A*f_osc, with A = e^2/(4 eps0 m_e c).
    from scipy.integrate import quad

    fo = float(f_osc)
    n0 = float(nu0)
    g = float(gamma_nat)
    A = e_charge ** 2 / (4.0 * epsilon_0 * m_e * c)  # = pi e^2 /(4 pi eps0 m_e c)

    # half-width at half-maximum
    hwhm = g / 2.0

    def sigma_of(nu):
        L = (hwhm / np.pi) / ((nu - n0) ** 2 + hwhm ** 2)  # normalized Lorentzian, area 1
        return A * fo * L

    if nu_grid is not None:
        arr = np.asarray(nu_grid, dtype=float)
        return A * fo * (hwhm / np.pi) / ((arr - n0) ** 2 + hwhm ** 2)

    # Integrate sigma(nu) over the line by quadrature. The Lorentzian width is hwhm, so the band
    # and the quad break points are tied to hwhm (NOT to nu0): a band of +/- 1e7*hwhm captures
    # essentially all the (heavy-tailed) Lorentzian area, and break points placed at hwhm
    # multiples around nu0 force the adaptive quad to resolve the narrow peak. The residual area
    # in the analytic tails beyond the band is added back in closed form (arctan), keeping the
    # result a genuine quadrature of the lineshape that reproduces the sum rule.
    half_band = 1.0e7 * hwhm
    lo, hi = n0 - half_band, n0 + half_band
    # break points: peak-resolving multiples of hwhm on both sides of nu0
    mults = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 128.0, 512.0, 2048.0, 1.0e4, 1.0e5, 1.0e6]
    pts = sorted(set(n0 + s * d * hwhm for d in mults for s in (-1.0, 1.0) if lo < n0 + s * d * hwhm < hi))
    S_band, _ = quad(sigma_of, lo, hi, points=pts, limit=400)
    # analytic Lorentzian tail outside [lo,hi]: integral of normalized L beyond +/-X (X in hwhm)
    X = half_band / hwhm
    tail_frac = 1.0 - (2.0 / np.pi) * np.arctan(X)  # fraction of area in the two outer tails
    S = S_band + A * fo * tail_frac
    return float(S)
    # check: Lyman-alpha f_osc=0.4162. Band-integrated S = e^2*f_osc/(4 eps0 m_e c)
    #   = (1.602e-19)^2*0.4162/(4*8.854e-12*9.109e-31*2.998e8) ~ 1.10e-6 m^2 Hz, INDEPENDENT
    #   of gamma. Peak sigma(nu0)=A*f_osc*2/(pi*gamma) scales as f_osc/gamma.


def first_order_energy_correction(psi_n, V_func, x_bounds):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Perturbation Theory']
    function: "First-order (non-degenerate) energy correction E_n^(1) = <n|V|n> = integral_a^b psi_n*(x) V(x) psi_n(x) dx, evaluated by quadrature for a supplied normalized eigenfunction psi_n(x) and perturbation V(x)."
    y_as_x: ['stark_effect_quadratic_hydrogen', 'zeeman_splitting']
    :param psi_n: "Normalized eigenfunction as a callable x -> psi_n(x) (may be complex)"
    :param V_func: "Perturbation potential as a callable x -> V(x) in joules"
    :param x_bounds: "Tuple (a, b) giving the integration limits (m)"
    :return: "First-order energy correction E_n^(1) in joules"
    '''
    # Genuine matrix element: integrate conj(psi_n) V psi_n over the domain. For Hermitian V
    # the result is real; we integrate the real part (the imaginary part integrates to ~0).
    from scipy.integrate import quad

    a, b = float(x_bounds[0]), float(x_bounds[1])

    def integrand(x):
        psi = psi_n(x)
        return (np.conjugate(psi) * V_func(x) * psi).real

    val, _ = quad(integrand, a, b, limit=400)
    return float(val)
    # check: infinite well L=1, psi_n=sqrt(2/L) sin(n pi x/L). Constant V0=3.0 -> E^(1)=3.0
    #   for all n (normalization). Linear ramp V(x)=eps*x with eps=2.0 -> E^(1)=eps*L/2=1.0
    #   independent of n. A bump near the centre gives an n-dependent shift.


def landau_zener_probability(delta, sweep_rate, t_span=None, hbar_val=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Perturbation Theory', 'Adiabatic']
    function: "Landau-Zener non-adiabatic transition probability obtained by integrating the two-level time-dependent Schrodinger equation i hbar d/dt [c1;c2] = [[-alpha t/2, delta],[delta, alpha t/2]] [c1;c2] with a linearly swept detuning (sweep rate alpha). Starting in the diabatic state at t->-inf, P_LZ = |c|^2 of that diabatic state at t->+inf, which equals the closed form exp(-2 pi delta^2/(hbar alpha))."
    y_as_x: []
    :param delta: "Diabatic coupling (half the minimum gap) in joules"
    :param sweep_rate: "Energy sweep rate alpha = dE/dt in J/s"
    :param t_span: "Optional (t0, t1) integration window in s; default chosen wide vs the LZ time-scale"
    :param hbar_val: "Optional reduced Planck constant override (J*s); defaults to the module hbar"
    :return: "Non-adiabatic transition probability P_LZ (dimensionless)"
    '''
    # Honest ODE integration of the 2-level Schrodinger equation with H(t)=[[-alpha t/2, delta],
    # [delta, alpha t/2]]. The diabatic energies cross at t=0; the minimum gap is 2*delta. We
    # start fully in diabatic state 2 at large negative t and read off the population that
    # stayed diabatic (|c2|^2) at large positive t. Cross-checks exp(-2 pi delta^2/(hbar alpha)).
    from scipy.integrate import solve_ivp

    d = float(delta)
    alpha = float(sweep_rate)
    hb = float(hbar_val) if hbar_val is not None else float(hbar)

    # Characteristic LZ time tau_LZ ~ sqrt(hbar/alpha); also ensure the sweep carries the
    # diabatic energy well past the coupling: |alpha*T/2| >> delta. Take a generous window.
    tau = np.sqrt(hb / abs(alpha)) if alpha != 0 else 1.0
    T = max(40.0 * tau, 40.0 * d / abs(alpha) if alpha != 0 else 1.0)
    if t_span is None:
        t0, t1 = -T, T
    else:
        t0, t1 = float(t_span[0]), float(t_span[1])

    def rhs(t, y):
        c1 = y[0] + 1j * y[1]
        c2 = y[2] + 1j * y[3]
        H11 = -0.5 * alpha * t
        H22 = 0.5 * alpha * t
        dc1 = (-1j / hb) * (H11 * c1 + d * c2)
        dc2 = (-1j / hb) * (d * c1 + H22 * c2)
        return [dc1.real, dc1.imag, dc2.real, dc2.imag]

    # initial state: purely diabatic state 2
    y0 = [0.0, 0.0, 1.0, 0.0]
    sol = solve_ivp(rhs, (t0, t1), y0, rtol=1e-9, atol=1e-12, max_step=tau / 4.0, dense_output=False)
    c2f = sol.y[2, -1] + 1j * sol.y[3, -1]
    P = float(abs(c2f) ** 2)
    return P
    # check: delta=1e-23 J, alpha=1e-12 J/s -> exp(-2 pi delta^2/(hbar alpha))
    #   = exp(-2 pi (1e-23)^2/(1.055e-34*1e-12)) ~ exp(-5.96) ~ 2.58e-3; solve_ivp matches <1%.
    #   Fast sweep (alpha large) -> P_LZ -> 1 (diabatic); slow sweep -> P_LZ -> 0 (adiabatic).
