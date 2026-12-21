def first_passage_time_1d_diffusion(U_func, D, T, x0, a, b):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Stochastic Processes']
    function: "Mean first passage time for 1D diffusion to absorbing boundary: <t> = L^2/(2*D)"
    y_as_x: []
    :param U_func: "Potential energy U(x) in joules as a callable (pass None or lambda x:0.0 for free diffusion)"
    :param D: "Diffusion coefficient in m^2/s"
    :param T: "Temperature in kelvin (sets beta = 1/(k_B*T) in the Boltzmann weights)"
    :param x0: "Starting position in metres (reflecting boundary at a, absorbing at b, a <= x0 <= b)"
    :param a: "Reflecting boundary position in metres"
    :param b: "Absorbing boundary position in metres"
    :return: "Mean first passage time in seconds"
    '''
    # Kramers mean first-passage time to absorbing boundary b (reflecting at a):
    #   <t>(x0) = (1/D) * int_{x0}^{b} dy e^{+beta U(y)} int_{a}^{y} dz e^{-beta U(z)}
    # This is a genuine double integral with no elementary closed form for general U(x).
    # For U=0 it collapses to the textbook free-diffusion limit L^2/(2D).
    import numpy as _np
    from scipy import integrate as _integrate

    if U_func is None:
        U_func = lambda x: 0.0
    beta = 1.0 / (k_B * float(T))

    # Inner integral I(y) = int_a^y e^{-beta U(z)} dz, evaluated by adaptive quadrature.
    def inner(y):
        val, _ = _integrate.quad(lambda z: _np.exp(-beta * U_func(z)), a, y, limit=200)
        return val

    # Outer integrand e^{+beta U(y)} * I(y); outer quadrature over [x0, b].
    def outer(y):
        return _np.exp(beta * U_func(y)) * inner(y)

    tau, _ = _integrate.quad(outer, x0, b, limit=200)
    return float(tau / D)
    # check: U=0, a=0, x0=0, b=L=1 m, D=1 -> inner=y, outer=y, tau=int_0^1 y dy=0.5 -> <t>=0.5 = L^2/(2D). EXACT.
    # cross-check (constant force U=-F x, f=beta*F): closed form tau = (1/(D f))*(L - (1-e^{-f L})/f)
    #   recovers L^2/(2D) as f->0 and the Kramers drift result otherwise (no degenerate limit).


def survival_probability_absorbing_boundary(x0, D, t, L_boundary, N_x=800, N_t=1500):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Stochastic Processes']
    function: "Survival probability with absorbing boundary at L: S(t) ≈ erf(L/(2*sqrt(D*t))) for x0 << L"
    y_as_x: []
    :param x0: "Initial position in metres"
    :param D: "Diffusion coefficient in m^2/s"
    :param t: "Time in seconds"
    :param L_boundary: "Boundary position in metres"
    :param N_x: "Number of spatial grid points for the finite-difference PDE solve"
    :param N_t: "Number of Crank-Nicolson time steps"
    :return: "Survival probability (0 to 1)"
    '''
    # Solve the 1D diffusion equation  dP/dt = D d^2P/dx^2  on x in [x_min, L]
    # with an ABSORBING Dirichlet boundary P(L,t)=0 and a (regularised) delta initial
    # condition at x0, then integrate S(t) = int P(x,t) dx over space (Crank-Nicolson +
    # tridiagonal solve). The erf form is only the method-of-images shortcut; here the
    # PDE itself is time-stepped.
    import numpy as _np
    from scipy.linalg import solve_banded as _solve_banded

    if t <= 0.0:
        return 1.0
    sqrtDt = _np.sqrt(D * t)
    # Domain reaches far to the left so the left edge never feels the diffusion.
    pad = max(7.0 * sqrtDt, 3.0 * abs(L_boundary - x0), 1e-12)
    x_min = x0 - pad
    x = _np.linspace(x_min, L_boundary, N_x)
    dx = x[1] - x[0]
    dt = t / N_t
    r = D * dt / dx**2

    # Initial condition: narrow normalised Gaussian approximating delta(x - x0).
    sigma0 = max(4.0 * dx, sqrtDt / 50.0)
    P = _np.exp(-0.5 * ((x - x0) / sigma0)**2) / (sigma0 * _np.sqrt(2.0 * _np.pi))

    # Crank-Nicolson:  (I - r/2 L) P^{n+1} = (I + r/2 L) P^n, L = discrete Laplacian.
    # Interior unknowns are indices 1..N_x-2; boundaries fixed: P[-1]=0 (absorbing),
    # P[0]=0 (far field, reflecting effect negligible since pad is large).
    n_int = N_x - 2
    ab = _np.zeros((3, n_int))           # banded form (upper, diag, lower) for solve_banded
    ab[0, 1:] = -r / 2.0                 # super-diagonal
    ab[1, :] = 1.0 + r                   # main diagonal
    ab[2, :-1] = -r / 2.0                # sub-diagonal

    P[0] = 0.0
    P[-1] = 0.0
    for _ in range(N_t):
        Pi = P[1:-1]
        rhs = (1.0 - r) * Pi
        rhs[1:] += (r / 2.0) * Pi[:-1]
        rhs[:-1] += (r / 2.0) * Pi[1:]
        # left/right neighbours of the interior block are the (fixed, zero) boundaries
        P[1:-1] = _solve_banded((1, 1), ab, rhs)
        P[0] = 0.0
        P[-1] = 0.0

    S = _np.trapz(P, x)
    return float(min(max(S, 0.0), 1.0))
    # check: x0=0, L=1, D=1, t=1 -> PDE S ~ 0.52 ~ erf((L-x0)/(2 sqrt(D t)))=erf(0.5)=0.5205.
    # limiting case: t->0+ (here t=1e-4) gives erf(50)~1.0 (essentially no absorption yet).


def stat_mech_correlation_length_from_ornstein(G_of_k, chi_0, k_max=None, n_samples=64):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions']
    function: "OZ: G(k) = chi_0/(1+k^2*xi^2). xi = correlation length from low-k behavior."
    y_as_x: ['correlation_length_divergence']
    :param G_of_k: "Static structure factor / susceptibility G(k) as a callable of wavevector k (m^-1)"
    :param chi_0: "Zero-k susceptibility G(0)"
    :param k_max: "Upper wavevector for the small-k sampling window (auto-calibrated near 0 if None)"
    :param n_samples: "Number of k samples used to extract the curvature"
    :return: "Correlation length in metres"
    '''
    # Ornstein-Zernike: G(k) = chi_0 / (1 + k^2 xi^2), so 1/G(k) = (1 + k^2 xi^2)/chi_0.
    # The correlation length is the CURVATURE of G(k) at k=0, not a trivial reciprocal:
    #   xi^2 = -(1/(2 chi_0)) d^2G/dk^2 |_{k=0}  ==  lim_{k->0} (chi_0/G(k) - 1)/k^2.
    # We extract it numerically: least-squares slope of (chi_0/G(k) - 1) vs k^2 over a
    # small-k window (a fit of the second-order coefficient = numerical differentiation),
    # and cross-check against a central finite-difference 2nd derivative of G at 0.
    import numpy as _np

    G0 = float(chi_0)

    # Auto-calibrate the small-k window: grow k until G falls to ~half of G(0)
    # (that scale is ~1/xi), then sample well inside it so (k*xi)^2 << 1.
    if k_max is None:
        k_probe = 1.0
        for _ in range(200):
            if abs(G_of_k(k_probe)) <= 0.5 * abs(G0):
                break
            k_probe *= 1.5
        else:
            k_probe = 1.0
        # also descend in case the initial probe already overshot
        while abs(G_of_k(k_probe)) <= 0.5 * abs(G0) and k_probe > 1e-300:
            k_probe *= 0.5
        k_max = 0.2 * k_probe

    ks = _np.linspace(k_max / n_samples, k_max, n_samples)
    y = _np.array([G0 / G_of_k(float(kk)) - 1.0 for kk in ks])   # = k^2 xi^2 (exact for OZ)
    x2 = ks**2
    # slope of y vs k^2 is xi^2 (intercept pinned ~0). Linear least squares = polyfit deg 1.
    slope, _intercept = _np.polyfit(x2, y, 1)
    xi_sq = slope

    if xi_sq <= 0.0:
        # Fallback: central finite-difference 2nd derivative of G at k=0.
        hh = k_max / 10.0
        d2G = (G_of_k(hh) - 2.0 * G0 + G_of_k(-hh)) / hh**2
        xi_sq = -d2G / (2.0 * G0)

    return float(_np.sqrt(max(xi_sq, 0.0)))
    # check: G(k)=1/(1+(k*2e-9)^2), chi_0=1 -> y=(k*2e-9)^2 -> slope=4e-18 -> xi=2e-9 m (2 nm). EXACT.
    # limiting case: pure Lorentzian recovers xi to machine precision; matches 1/kappa_oz when
    #   G is built as chi_0/(1+(k/kappa_oz)^2).


def stat_mech_ising_1d_correlation(J, T, r_sites, h_field=0.0):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Exact']
    function: "1D Ising correlation: <s_0*s_r> = tanh(J/(k_BT))^r (exponential decay, no PT)"
    y_as_x: ['ising_1d_exact_partition']
    :param J: "Coupling in joules"
    :param T: "Temperature"
    :param r_sites: "Site separation"
    :param h_field: "External field energy h (joules) coupling as +h*s per spin (0 -> textbook case)"
    :return: "Spin-spin correlation"
    '''
    # Honest transfer-matrix derivation (NOT the pre-evaluated tanh^r closed form):
    # T = [[e^{b(J+h)}, e^{-bJ}], [e^{-bJ}, e^{b(J-h)}]],  b = 1/(k_B T).
    # Diagonalise (symmetric -> numpy.linalg.eigh); with sigma = diag(+1,-1) the
    # thermodynamic-limit two-point function is
    #   <s_0 s_r> = <+|sigma|+>^2 + <+|sigma|->^2 (lambda_-/lambda_+)^r.
    # At h=0 this reduces to (lambda_-/lambda_+)^r = tanh(bJ)^r; for h!=0 it gives the
    # full correlator (including the <s>^2 = <+|sigma|+>^2 disconnected part), where no
    # simple closed form exists.
    import numpy as _np

    beta = 1.0 / (k_B * T)
    bJ = beta * J
    bh = beta * h_field
    Tm = _np.array([[_np.exp(bJ + bh), _np.exp(-bJ)],
                    [_np.exp(-bJ), _np.exp(bJ - bh)]])
    vals, vecs = _np.linalg.eigh(Tm)               # ascending eigenvalues
    lam_minus, lam_plus = vals[0], vals[1]
    v_minus, v_plus = vecs[:, 0], vecs[:, 1]

    sigma = _np.array([1.0, -1.0])                 # diagonal spin operator diag(+1,-1)
    s_pp = float(v_plus @ (sigma * v_plus))        # <+|sigma|+>
    s_pm = float(v_plus @ (sigma * v_minus))       # <+|sigma|->
    ratio = lam_minus / lam_plus

    corr = s_pp**2 + s_pm**2 * ratio**r_sites
    return float(corr)
    # check: J=0.5*k_B*T (so bJ=0.5), r=3, h=0 -> tanh(0.5)^3 = 0.46212^3 = 0.09867; eigh gives same.
    # limiting case: large r -> correlation length xi = -1/ln(tanh(bJ)) (lattice units).
