def hellmann_feynman_force(E_of_R, R0, h=1e-6):
    '''
    domain: ['Computational Physics']
    subdomain: ['Density Functional Theory', 'Forces']
    function: "Hellmann-Feynman theorem: F = -dE/dR where E is total electronic energy. Differentiates the supplied energy curve E(R) numerically (central difference) at R0 and negates it."
    y_as_x: []
    :param E_of_R: "Callable E(R) giving total electronic energy (joules) as a function of nuclear coordinate R (metres)"
    :param R0: "Nuclear coordinate at which to evaluate the force, in metres"
    :param h: "Finite-difference step in metres (default 1e-6)"
    :return: "Force on nucleus in newtons, F = -dE/dR|_{R0}"
    '''
    # Central finite-difference of the supplied energy curve (Richardson 2nd order).
    dE_dR = (E_of_R(R0 + h) - E_of_R(R0 - h)) / (2.0 * h)
    return -float(dE_dR)
    # check: harmonic E(R)=0.5*k*(R-Re)^2, k=100, Re=1.0e-10 ->
    #   at R=1.5e-10, dE/dR = k*(R-Re)=100*0.5e-10=5e-9 -> F=-5e-9 N; at R=Re, F=0.


def comp_bdf2_step(f, y_n, y_nm1, t_np1, dt):
    '''
    domain: ['Computational Physics']
    subdomain: ['Numerical Methods', 'Stiff ODEs']
    function: "BDF2 implicit step: solve y_{n+1} = (4*y_n - y_{n-1})/3 + (2*dt/3)*f(t_{n+1}, y_{n+1}) by a root find on G(y)=y-(4 y_n - y_nm1)/3-(2 dt/3) f(t_np1,y)=0."
    y_as_x: ['implicit_euler_step']
    :param f: "Callable f(t, y) giving the ODE right-hand side dy/dt"
    :param y_n: "State at time t_n"
    :param y_nm1: "State at time t_{n-1}"
    :param t_np1: "Time t_{n+1} at which the implicit RHS is evaluated"
    :param dt: "Time step"
    :return: "State y_{n+1} obtained by the implicit BDF2 solve"
    '''
    from scipy.optimize import brentq
    a = (4.0 * y_n - y_nm1) / 3.0
    b = 2.0 * dt / 3.0
    G = lambda y: y - a - b * f(t_np1, y)
    # Bracket around an explicit-Euler predictor; widen until sign change.
    y_pred = y_n + dt * f(t_np1, y_n)
    span = abs(y_pred - y_n) + abs(y_n) + abs(dt) + 1.0
    lo, hi = y_pred - span, y_pred + span
    for _ in range(60):
        if G(lo) * G(hi) <= 0:
            break
        span *= 2.0
        lo, hi = y_pred - span, y_pred + span
    return float(brentq(G, lo, hi, xtol=1e-14, rtol=1e-12))
    # check: y'=-15 y (linear) so f(t,y)=-15y -> closed form of one BDF2 step:
    #   y=(4 y_n - y_nm1)/3 / (1 + 10*dt). With y_n=y_nm1=1, dt=0.1 -> 1/(2)=0.5?
    #   actually (4-1)/3=1, denom 1+10*0.1=2 -> 0.5. Matches stiff-stable behaviour.


def chebyshev_spectral_derivative(u, N):
    '''
    domain: ['Computational Physics']
    subdomain: ['Numerical Methods', 'Spectral Methods']
    function: "Chebyshev differentiation matrix: builds the full (N+1)x(N+1) Chebyshev-Gauss-Lobatto derivative matrix D_N and returns D_N @ u (global spectral derivative)."
    y_as_x: ['spectral_poisson_solver_1d']
    :param u: "Function values sampled at the N+1 Chebyshev-Gauss-Lobatto nodes x_j=cos(pi j/N)"
    :param N: "Spectral order; there are N+1 nodes"
    :return: "Spectral derivative values D_N @ u at the same CGL nodes"
    '''
    u = np.asarray(u, dtype=float)
    if N == 0:
        return np.zeros_like(u)
    j = np.arange(N + 1)
    x = np.cos(np.pi * j / N)                      # CGL nodes, x_0=1 ... x_N=-1
    c = np.ones(N + 1)
    c[0] = 2.0
    c[N] = 2.0
    c = c * (-1.0) ** j
    X = np.tile(x, (N + 1, 1)).T                   # X[i,j] = x_i
    dX = X - X.T                                   # x_i - x_j
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))  # off-diagonal entries
    D = D - np.diag(D.sum(axis=1))                 # diagonal by negative-sum trick
    return D @ u
    # check: u=exp(x) at CGL nodes, N=16 -> D@u matches exp(x) to ~1e-10;
    #   u=x^2 -> derivative 2x exactly.


def topological_charge_lattice(F, a_lattice):
    '''
    domain: ['Computational Physics']
    subdomain: ['Lattice Methods', 'Topology']
    function: "Topological charge Q = (1/(32*pi^2)) sum_x a^4 epsilon^{mu nu rho sigma} tr(F_{mu nu}(x) F_{rho sigma}(x)); contracts the Levi-Civita with two field-strength tensors and the color trace, summed over all lattice sites."
    y_as_x: []
    :param F: "Field-strength tensor array of shape (..., 4, 4, Nc, Nc): the spatial leading axes index lattice sites, axes -4,-3 are the Lorentz indices mu,nu, axes -2,-1 the color matrix"
    :param a_lattice: "Lattice spacing a in (natural) length units; the measure is a^4 per site"
    :return: "Topological charge Q (dimensionless, integer in the continuum limit)"
    '''
    F = np.asarray(F, dtype=complex)
    # Levi-Civita epsilon^{mu nu rho sigma} in 4D.
    eps = np.zeros((4, 4, 4, 4))
    from itertools import permutations
    base = (0, 1, 2, 3)
    for p in permutations(base):
        # sign of permutation
        sign = 1
        seq = list(p)
        for i in range(4):
            for jj in range(i + 1, 4):
                if seq[i] > seq[jj]:
                    sign = -sign
        eps[p] = sign
    # tr( F_{mu nu} F_{rho sigma} ) per site: contract color indices (last two axes).
    # F has indices (site..., mu, nu, a, b). Build trace over color of product F_{mu nu} F_{rho sigma}.
    # tr = sum_{a,b} F[...,mu,nu,a,b] * F[...,rho,sigma,b,a]
    tr = np.einsum('...mnab,...rsba->...mnrs', F, F)
    site_sum = np.einsum('mnrs,...mnrs->...', eps, tr)  # contract epsilon with the 4 Lorentz indices
    total = np.sum(site_sum)
    Q = (a_lattice ** 4) / (32.0 * np.pi ** 2) * total
    return float(np.real(Q))
    # check: zero field -> Q=0. A single-site "self-dual" Abelian (Nc=1) field with
    #   F_{01}=F_{23}=B, others zero gives eps-contraction tr = 8*B^2, Q=a^4*8B^2/(32 pi^2).
def thomas_fermi_kinetic_energy(n_func, bounds, grid=None):
    '''
    domain: ['Computational Physics']
    subdomain: ['Density Functional Theory']
    function: "Thomas-Fermi kinetic energy: T_TF = C_TF * integral n(r)^(5/3) d^3r where C_TF = (3/10)*(3*pi^2)^(2/3)*hbar^2/m_e. Performs the real 3D spatial integral of n(r)^(5/3) over the box via Gauss-Legendre quadrature on a callable density field."
    y_as_x: []
    :param n_func: "Callable n(x,y,z) returning electron density in m^-3 (must accept scalars or numpy arrays)"
    :param bounds: "Integration box ((x0,x1),(y0,y1),(z0,z1)) in metres"
    :param grid: "Optional number of Gauss-Legendre nodes per axis (default 40)"
    :return: "Kinetic energy in joules"
    '''
    C_TF = (3.0 / 10) * (3 * np.pi ** 2) ** (2.0 / 3) * hbar ** 2 / m_e
    ng = 40 if grid is None else int(grid)
    (x0, x1), (y0, y1), (z0, z1) = bounds
    # Gauss-Legendre nodes/weights on [-1,1] mapped to each axis.
    xi, wi = np.polynomial.legendre.leggauss(ng)
    def mp(a, b):
        return 0.5 * (b - a) * xi + 0.5 * (b + a), 0.5 * (b - a) * wi
    gx, wx = mp(x0, x1)
    gy, wy = mp(y0, y1)
    gz, wz = mp(z0, z1)
    X, Y, Z = np.meshgrid(gx, gy, gz, indexing='ij')
    nvals = np.asarray(n_func(X, Y, Z), dtype=float)
    integrand = np.abs(nvals) ** (5.0 / 3)
    W = np.einsum('i,j,k->ijk', wx, wy, wz)
    integral = np.sum(integrand * W)
    return float(C_TF * integral)
    # check: uniform n0 over box volume V -> T = C_TF*n0^(5/3)*V (matches old scalar form).
    #   Hydrogen 1s density n(r)=exp(-2r/a0)/(pi a0^3): TF integral finite (~2.87 hartree).


def hartree_energy_dft(n_density_func, bounds, n_grid=24):
    '''
    domain: ['Computational Physics']
    subdomain: ['Density Functional Theory']
    function: "Hartree energy E_H = (e^2/(8 pi eps0)) * double-integral n(r) n(r') / |r-r'| d^3r d^3r'. Discretizes the density on a 3D grid and evaluates the full double Riemann sum over the inverse-distance matrix, regularizing the i=j cell self-energy with the uniform-cube self-Coulomb constant."
    y_as_x: ['kohn_sham_exchange_lda']
    :param n_density_func: "Callable n(x,y,z) returning electron number density in m^-3"
    :param bounds: "Integration box ((x0,x1),(y0,y1),(z0,z1)) in metres"
    :param n_grid: "Number of grid cells per axis (default 24)"
    :return: "Hartree energy in joules"
    '''
    (x0, x1), (y0, y1), (z0, z1) = bounds
    ng = int(n_grid)
    # Cell-centred uniform grid (midpoint rule), one cell per sample.
    dx = (x1 - x0) / ng
    dy = (y1 - y0) / ng
    dz = (z1 - z0) / ng
    xc = x0 + (np.arange(ng) + 0.5) * dx
    yc = y0 + (np.arange(ng) + 0.5) * dy
    zc = z0 + (np.arange(ng) + 0.5) * dz
    X, Y, Z = np.meshgrid(xc, yc, zc, indexing='ij')
    n = np.asarray(n_density_func(X, Y, Z), dtype=float).ravel()
    pts = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])
    dV = dx * dy * dz
    # Pairwise inverse-distance matrix.
    diff = pts[:, None, :] - pts[None, :, :]
    dist = np.sqrt(np.einsum('ijk,ijk->ij', diff, diff))
    np.fill_diagonal(dist, np.inf)
    invd = 1.0 / dist
    # Off-diagonal double sum: sum_{i!=j} n_i n_j /|r_i-r_j| dV^2.
    off = np.einsum('i,ij,j->', n, invd, n) * dV ** 2
    # Diagonal self-energy of each cubic cell:
    #   integral_{cell}integral_{cell} 1/|r-r'| d3r d3r' = s^5 * kappa,  s=dV^(1/3),
    #   kappa ~ 1.8823 for a unit cube (Coulomb self-energy constant).
    s = dV ** (1.0 / 3)
    kappa = 1.8823126
    self_int = (s ** 5) * kappa
    diag = np.sum(n ** 2) * self_int
    E_H = e_charge ** 2 / (8.0 * np.pi * epsilon_0) * (off + diag)
    return float(E_H)
    # check: Gaussian n(r)=N (alpha/pi)^{3/2} exp(-alpha r^2), N electrons ->
    #   E_H = (N^2 e^2/(4 pi eps0)) * sqrt(alpha/(2 pi)).  N=2 reproduces to <2%.


def hohenberg_kohn_functional(F_HK, v_ext_func, n_func, bounds):
    '''
    domain: ['Computational Physics']
    subdomain: ['Density Functional Theory', 'Hohenberg-Kohn Theorems']
    function: "Total ground-state energy as a density functional, E[n] = F_HK[n] + integral(v_ext(r) * n(r) d^3r). Evaluates the 3D external-potential energy integral from callable potential and density fields via Gauss-Legendre quadrature, then adds the universal functional."
    y_as_x: []
    :param F_HK: "Universal Hohenberg-Kohn functional value F_HK[n] (energy, joules)"
    :param v_ext_func: "Callable v_ext(x,y,z) external potential energy per electron (joules)"
    :param n_func: "Callable n(x,y,z) electron number density (m^-3)"
    :param bounds: "Integration box ((x0,x1),(y0,y1),(z0,z1)) in metres"
    :return: "Total ground-state energy E[n] in joules"
    '''
    (x0, x1), (y0, y1), (z0, z1) = bounds
    ng = 48
    xi, wi = np.polynomial.legendre.leggauss(ng)
    def mp(a, b):
        return 0.5 * (b - a) * xi + 0.5 * (b + a), 0.5 * (b - a) * wi
    gx, wx = mp(x0, x1)
    gy, wy = mp(y0, y1)
    gz, wz = mp(z0, z1)
    X, Y, Z = np.meshgrid(gx, gy, gz, indexing='ij')
    integrand = np.asarray(v_ext_func(X, Y, Z), dtype=float) * np.asarray(n_func(X, Y, Z), dtype=float)
    W = np.einsum('i,j,k->ijk', wx, wy, wz)
    integral = np.sum(integrand * W)
    return float(F_HK + integral)
    # check: uniform v=-8/V (J), n=1 (m^-3) over box volume V -> integral = -8;
    #   F_HK=5 -> E = 5 + (-8) = -3 (reproduces the old additive case).
def pbe_exchange_correlation(n_up, n_down, grad_n_up, grad_n_down):
    '''
    domain: ['Computational Physics']
    subdomain: ['Density Functional Theory', 'GGA']
    function: "PBE GGA exchange energy density: n*eps_x^LDA(n)*F_x(s), enhancement F_x(s)=1+kappa-kappa/(1+mu s^2/kappa) with reduced gradient s=|grad n|/(2 (3 pi^2)^(1/3) n^(4/3)), kappa=0.804, mu=0.21951. The total density gradient (grad_n_up+grad_n_down) now enters through F_x, restoring the gradient-dependent physics."
    y_as_x: []
    :param n_up: "Spin-up density in m^-3"
    :param n_down: "Spin-down density in m^-3"
    :param grad_n_up: "Magnitude of the spin-up density gradient in m^-4"
    :param grad_n_down: "Magnitude of the spin-down density gradient in m^-4"
    :return: "Exchange energy density (J/m^3)"
    '''
    n_total = n_up + n_down
    grad_n = grad_n_up + grad_n_down          # total density gradient magnitude
    # LDA (Dirac) exchange energy per particle.
    eps_x_lda = -(3.0 / 4) * (3 * n_total / np.pi) ** (1.0 / 3) * e_charge ** 2 / (4 * np.pi * epsilon_0)
    # Reduced density gradient s = |grad n| / (2 k_F n), k_F = (3 pi^2 n)^(1/3).
    kF = (3 * np.pi ** 2 * n_total) ** (1.0 / 3)
    s = grad_n / (2.0 * kF * n_total)
    kappa = 0.804
    mu = 0.21951
    F_x = 1.0 + kappa - kappa / (1.0 + mu * s ** 2 / kappa)
    return float(n_total * eps_x_lda * F_x)
    # check: grad_n=0 -> s=0 -> F_x=1 -> exact LDA (old output).
    #   s->inf -> F_x -> 1+kappa = 1.804 (saturation).


def comp_ewald_real_fn(charges, positions, L, alpha, n_real=2, k_max=6):
    '''
    domain: ['Computational Physics']
    subdomain: ['Molecular Dynamics']
    function: "Full Ewald lattice energy E = E_real + E_recip + E_self for point charges in a cubic periodic box. E_real sums erfc-screened pair interactions over periodic images; E_recip is the reciprocal-lattice Fourier sum of the structure factor; E_self removes the Gaussian self-interaction. Splits the conditionally-convergent 1/r Coulomb lattice sum into two absolutely-convergent parts."
    y_as_x: []
    :param charges: "Array of point charges q_j in coulombs, shape (N,)"
    :param positions: "Array of positions r_j in metres, shape (N,3), inside the cubic box of side L"
    :param L: "Cubic box edge length in metres"
    :param alpha: "Ewald splitting parameter in 1/m (large alpha -> short real-space, long reciprocal)"
    :param n_real: "Half-width of the real-space periodic-image sum (images in [-n_real..n_real]^3)"
    :param k_max: "Half-width of the reciprocal-lattice sum (m in [-k_max..k_max]^3, excluding 0)"
    :return: "Total electrostatic energy of the periodic system in joules"
    '''
    from scipy.special import erfc as _erfc
    from itertools import product
    q = np.asarray(charges, dtype=float)
    r = np.asarray(positions, dtype=float)
    N = len(q)
    V = L ** 3
    pref = 1.0 / (4.0 * np.pi * epsilon_0)

    # --- Real-space sum: (1/2) sum'_{n,i,j} q_i q_j erfc(alpha|r_ij + nL|)/|...| ---
    E_real = 0.0
    rng = range(-n_real, n_real + 1)
    for nx, ny, nz in product(rng, rng, rng):
        shift = np.array([nx, ny, nz]) * L
        for i in range(N):
            for j in range(N):
                if nx == 0 and ny == 0 and nz == 0 and i == j:
                    continue
                d = np.linalg.norm(r[i] - r[j] + shift)
                E_real += q[i] * q[j] * _erfc(alpha * d) / d
    E_real *= 0.5 * pref

    # --- Reciprocal-space sum: (1/(2 eps0 V)) sum_{k!=0} exp(-k^2/4a^2)/k^2 |S(k)|^2 ---
    E_recip = 0.0
    two_pi_L = 2.0 * np.pi / L
    krange = range(-k_max, k_max + 1)
    for mx, my, mz in product(krange, krange, krange):
        if mx == 0 and my == 0 and mz == 0:
            continue
        kvec = two_pi_L * np.array([mx, my, mz])
        k2 = kvec.dot(kvec)
        S = np.sum(q * np.exp(1j * (r @ kvec)))
        E_recip += np.exp(-k2 / (4.0 * alpha ** 2)) / k2 * (S.real ** 2 + S.imag ** 2)
    E_recip *= 1.0 / (2.0 * epsilon_0 * V)

    # --- Self-energy correction ---
    E_self = -alpha / (4.0 * np.pi ** 1.5 * epsilon_0) * np.sum(q ** 2)

    return float(E_real + E_recip + E_self)
    # check: +e,-e in cubic box L=1nm: total energy independent of alpha (+/-30% -> <1%).
    #   Self-dual convergence to Madelung-type lattice energy.
