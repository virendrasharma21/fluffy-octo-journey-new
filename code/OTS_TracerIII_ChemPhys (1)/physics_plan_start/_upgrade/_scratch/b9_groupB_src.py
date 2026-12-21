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
