def s_matrix_unitarity(K_matrix):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Scattering Theory', 'S-Matrix']
    function: "Multichannel S-matrix unitarity from the real symmetric reactance (K) matrix via the Cayley transform S = (I + iK)(I - iK)^{-1}. For a Hermitian K this S is exactly unitary, S^dagger S = I; the routine forms S, computes the unitarity residual U = S^dagger S - I, and returns max|U_{ab}| (the deviation from unitarity, ~machine epsilon for symmetric K and >0 for a non-symmetric K that violates flux conservation). The single-channel case K = tan(delta) recovers S = exp(2*i*delta) with |S|^2 = 1."
    y_as_x: []
    :param K_matrix: "Real reactance / K matrix: an (n,n) array (or a scalar tan(delta) for a single channel). Symmetric K => unitary S."
    :return: "Unitarity residual max|(S^dagger S - I)_{ab}| (dimensionless; ~0 when S is unitary)"
    '''
    K = np.atleast_2d(np.asarray(K_matrix, dtype=float))
    if K.shape[0] != K.shape[1]:
        raise ValueError("K_matrix must be square")
    n = K.shape[0]
    Ident = np.eye(n)
    # Cayley transform: maps real symmetric K -> unitary S (exact up to round-off).
    S = (Ident + 1j * K) @ np.linalg.inv(Ident - 1j * K)
    U = S.conj().T @ S - Ident
    return float(np.max(np.abs(U)))
    # check: K=[[0.5,0.2],[0.2,0.3]] -> residual ~1e-15 (unitary).
    #        single channel K=tan(0.73): S=(1+i tan)/(1-i tan)=exp(2i*0.73), |S|^2=1, residual ~0.
    #        a NON-symmetric K (e.g. [[0,1],[0,0]]) gives residual >> 0 (flux not conserved).


def tunnel_probability_rectangular(V0, E, L=None, m=None, V_func=None, x1=None, x2=None,
                                   n_points=400):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Mechanics Foundations', 'Tunneling']
    function: "WKB transmission through a 1-D barrier: T = exp(-2*integral_{x1}^{x2} kappa(x) dx) with kappa(x)=sqrt(2*m*(V(x)-E))/hbar over the classically forbidden region V(x)>E. The integral is evaluated numerically (scipy.integrate.quad); turning points where V(x)=E are located with scipy.optimize.brentq when an arbitrary potential V_func is supplied. For the default flat barrier V0 on [0,L] the integral collapses to the textbook closed form T = exp(-2*kappa*L)."
    y_as_x: ['alpha_decay_lifetime_gamow']
    :param V0: "Barrier height in joules (flat-barrier height when V_func is not given)"
    :param E: "Particle energy in joules (E < barrier height)"
    :param L: "Barrier width in metres (flat-barrier case; ignored if x1,x2 or V_func turning points are used)"
    :param m: "Particle mass in kg (defaults to m_e)"
    :param V_func: "Optional callable V(x)->potential in joules for a general (non-rectangular) barrier"
    :param x1: "Optional left turning point in metres (overrides root finding)"
    :param x2: "Optional right turning point in metres (overrides root finding)"
    :param n_points: "Bracketing resolution used to locate turning points of V_func"
    :return: "Transmission probability (dimensionless, 0 to 1)"
    '''
    if m is None:
        m = m_e

    if V_func is None:
        # Flat barrier of height V0 on [0, L]: kappa is constant; do the integral anyway.
        if L is None:
            raise ValueError("rectangular case requires L")
        kappa = lambda x: np.sqrt(2 * m * max(V0 - E, 0.0)) / hbar
        a, b = 0.0, L
    else:
        # General potential: locate the classically forbidden window [x1, x2] where V>E.
        kappa = lambda x: np.sqrt(2 * m * max(float(V_func(x)) - E, 0.0)) / hbar
        if x1 is None or x2 is None:
            # Scan for sign changes of g(x)=V(x)-E to bracket the two turning points.
            span = L if L is not None else 1.0
            xs = np.linspace(0.0, span, n_points)
            g = np.array([float(V_func(x)) - E for x in xs])
            roots = []
            for i in range(len(xs) - 1):
                if g[i] == 0.0:
                    roots.append(xs[i])
                elif g[i] * g[i + 1] < 0.0:
                    roots.append(integrate_root_local(V_func, E, xs[i], xs[i + 1]))
            if len(roots) >= 2:
                x1, x2 = roots[0], roots[-1]
            else:
                # No interior turning points -> integrate over the whole forbidden span.
                x1, x2 = 0.0, span
        a, b = x1, x2

    integral, _ = integrate.quad(kappa, a, b, limit=200)
    return float(np.exp(-2.0 * integral))
    # check: V0=2 eV, E=1 eV, L=1e-9 m, m=m_e -> exp(-2*kappa*L) with
    #        kappa=sqrt(2 m (V0-E))/hbar ~ 5.123e9 1/m => T ~ exp(-10.25) ~ 3.5e-5.
    #        triangular V(x)=V0*(1-x/d): WKB exponent matches (4/3)sqrt(2m)(V0-E)^{3/2} d /(hbar V0).


def integrate_root_local(V_func, E, lo, hi):
    # tiny helper: bisection turning point of V(x)=E on [lo,hi]
    return float(optimize.brentq(lambda x: float(V_func(x)) - E, lo, hi))


def lippmann_schwinger_equation(V_func, q, m=None, r_max=200.0, scale=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Scattering Theory', "Green's Functions"]
    function: "First Born approximation to the Lippmann-Schwinger equation |psi> = |phi> + G0(E^+) V |psi>. For a central potential V(r) the on-shell scattering amplitude is the radial Fourier integral f^(1)(q) = -(2*m/(hbar^2*q)) * integral_0^inf r*V(r)*sin(q*r) dr, the leading term of the Born series obtained by iterating the integral equation once. The integral is performed numerically with scipy.integrate.quad; a Yukawa potential reproduces the analytic f(q) = -2*m*g/(hbar^2*(q^2+mu^2))."
    y_as_x: []
    :param V_func: "Callable central potential V(r)->energy in joules (r in metres)"
    :param q: "Momentum transfer magnitude q = |k - k'| in inverse metres"
    :param m: "Reduced/particle mass in kg (defaults to m_e)"
    :param r_max: "Upper radial cutoff for the integral, in units of a_0 (Bohr radii)"
    :param scale: "Optional length scale (m) used to non-dimensionalise the integration variable; defaults to a_0"
    :return: "First Born scattering amplitude f^(1)(q) in metres (real for a real central potential)"
    '''
    if m is None:
        m = m_e
    if scale is None:
        scale = a_0
    # f^(1)(q) = -(2m/hbar^2 q) * integral_0^inf [r V(r)] sin(q r) dr.
    # Integrate panel-by-panel over half-periods of sin(q r) so the adaptive
    # quadrature never faces a long oscillatory range (robust for any decaying V).
    rV = lambda r: r * float(V_func(r))                  # smooth part; rV(0)=0 for 1/r cores
    r_hi = r_max * scale
    half_period = np.pi / q
    edges = np.arange(0.0, r_hi + half_period, half_period)
    if edges[-1] < r_hi:
        edges = np.append(edges, r_hi)
    integral = 0.0
    for a_lo, b_hi in zip(edges[:-1], edges[1:]):
        lo = a_lo if a_lo > 0.0 else 1e-30 * scale       # dodge the 1/r singularity at 0
        seg, _ = integrate.quad(lambda r: rV(r) * np.sin(q * r), lo, b_hi, limit=100)
        integral += seg
    f = -(2.0 * m / (hbar**2 * q)) * integral
    return float(f)
    # check: Yukawa V(r)=g*exp(-mu r)/r with g=1e-28 J*m, mu=1/a_0, q=2/a_0:
    #        analytic f=-2 m g/(hbar^2 (q^2+mu^2)); numeric integral matches to <1e-3 rel.
    #        mu->0 (long range) -> f ~ 1/q^2 Rutherford scaling.


def transition_dipole_moment_hydrogen(n1, l1, n2, l2, r_max=60.0, num_points=6000):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Atomic Physics', 'Transitions']
    function: "Squared transition dipole (z-component) |d_z|^2 = e^2 * |<n2 l2| r |n1 l1>_radial|^2 * S_ang between hydrogenic states. The radial matrix element R_int = integral_0^inf R_{n2 l2}(r) * r * R_{n1 l1}(r) * r^2 dr is computed from the exact bound radial functions R_{nl}(r) (built with scipy.special.genlaguerre and the analytic normalisation) by numerical integration. The Delta_l = +-1 selection rule is enforced through the m=0 angular factor S_ang = l_>^2/((2 l_> -1)(2 l_> +1)) (squared Clebsch-Gordan of <l_<,0|cos|l_>,0>); forbidden transitions return 0."
    y_as_x: ['einstein_a_coefficient', 'oscillator_strength']
    :param n1: "Initial principal quantum number n"
    :param l1: "Initial orbital quantum number l (0<=l1<n1)"
    :param n2: "Final principal quantum number n"
    :param l2: "Final orbital quantum number l (0<=l2<n2)"
    :param r_max: "Upper radial cutoff in units of a_0 (Bohr radii)"
    :param num_points: "(retained for API; quad is adaptive)"
    :return: "Squared transition dipole |d|^2 in (C m)^2 (0 if Delta_l != +-1)"
    '''
    if abs(l2 - l1) != 1:
        return 0.0

    def R_nl(n, l):
        # exact hydrogen radial function R_{nl}(r) (Z=1), r in metres.
        norm = np.sqrt((2.0 / (n * a_0))**3 * float(special.factorial(n - l - 1)) /
                       (2.0 * n * float(special.factorial(n + l))))
        Lag = special.genlaguerre(n - l - 1, 2 * l + 1)
        def R(r):
            rho = 2.0 * r / (n * a_0)
            return norm * np.exp(-rho / 2.0) * rho**l * Lag(rho)
        return R

    R_i = R_nl(n1, l1)
    R_f = R_nl(n2, l2)
    integrand = lambda r: R_f(r) * r * R_i(r) * r**2
    radial, _ = integrate.quad(integrand, 0.0, r_max * a_0, limit=400)

    # m=0 angular factor: |<l_<,0|cos(theta)|l_>,0>|^2 with l_> = max(l1,l2).
    l_max = max(l1, l2)
    S_ang = l_max**2 / ((2.0 * l_max - 1.0) * (2.0 * l_max + 1.0))
    d2 = (e_charge * radial)**2 * S_ang
    return float(d2)
    # check: 1s->2p (1,0,2,1): exact radial integral = 128*sqrt(6)/243 * a_0 ~ 1.29027 a_0;
    #        S_ang = 1/3 -> |d_z| = (1/sqrt(3))*1.29027 e a_0 = 128*sqrt(2)/243 e a_0
    #        ~ 0.74490 e a_0 (the tabulated Lyman-alpha z dipole).
    #        1s->2s (l2=l1=0) -> 0 (selection rule).


def thomas_fermi_energy_atom(Z, x_max=100.0):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Atomic Physics', 'Many-Electron']
    function: "Thomas-Fermi total electronic energy obtained by solving the universal TF equation d^2(chi)/dx^2 = chi^{3/2}/sqrt(x), chi(0)=1, chi(inf)=0, for the initial slope chi'(0) via shooting (scipy.integrate.solve_ivp + bisection). The binding energy is E_TF = -(3/7)*|chi'(0)|/b1 * Z^{7/3} * Ry with the universal screening coefficient b1=(1/4)(9*pi^2/2)^{1/3}; this reproduces the textbook E_TF = -0.7687*Z^{7/3} Ry only after the ODE is integrated."
    y_as_x: []
    :param Z: "Atomic number"
    :param x_max: "Outer cutoff of the dimensionless TF radial variable for the shooting integration"
    :return: "Total Thomas-Fermi energy in eV"
    '''
    # Universal TF equation as a first-order system; integrate from a tiny x0>0
    # (singular at 0) using the series start chi ~ 1 + chi'(0) x + (4/3) x^{3/2}.
    def rhs(x, y):
        chi, dchi = y
        chi_pos = max(chi, 0.0)
        return [dchi, chi_pos**1.5 / np.sqrt(x)]

    x0 = 1e-6

    def chi_end(s):
        # s = chi'(0); start the series so the x^{3/2} singular term is included.
        chi0 = 1.0 + s * x0 + (4.0 / 3.0) * x0**1.5
        d0 = s + 2.0 * x0**0.5
        sol = integrate.solve_ivp(rhs, (x0, x_max), [chi0, d0],
                                  rtol=1e-9, atol=1e-11, dense_output=False,
                                  max_step=0.05)
        return sol.y[0, -1]

    # Bracket the Sommerfeld slope chi'(0) ~ -1.588 (too steep -> chi crosses 0;
    # too shallow -> chi diverges up). Bisection on the endpoint value.
    s_lo, s_hi = -1.7, -1.4
    slope = optimize.brentq(chi_end, s_lo, s_hi, xtol=1e-8, rtol=1e-10)

    b1 = 0.25 * (9.0 * np.pi**2 / 2.0)**(1.0 / 3.0)  # ~0.885341
    coeff = (3.0 / 7.0) * abs(slope) / b1            # ~0.7687
    E = -coeff * Z**(7.0 / 3.0) * Ry_eV
    return float(E)
    # check: chi'(0) ~ -1.588071; coeff ~ 0.7687 Ry; Z=10 -> ~ -0.7687*10^(7/3)*13.6056
    #        ~ -2245 eV (TF underbinds vs true total ~ -3500 eV, as expected).
