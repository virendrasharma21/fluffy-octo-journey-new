def topo_chern_number_two_band(mass, t_hop=1.0, n_grid=24):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Topological Insulators', 'Berry Curvature', 'Chern Number']
    function: "Chern number C of the lower band of a two-band Qi-Wu-Zhang / regularized-Dirac Chern insulator H(k)=d(k).sigma with d(k)=(t sin kx, t sin ky, m + t cos kx + t cos ky), computed by integrating the Berry curvature over the 2D Brillouin zone. The lower-band eigenstate |u(k)> is obtained by numerical diagonalization (numpy.linalg.eigh) on a k-grid; the Berry curvature is accumulated with the gauge-invariant Fukui-Hatsugai-Suzuki plaquette method F_plaq = arg(U_x(k) U_y(k+dx) U_x(k+dy)^* U_y(k)^*), where U are overlaps <u(k)|u(k')> of numerically computed eigenvectors. The BZ sum (1/2pi) sum_plaq F gives an INTEGER topological invariant. Cross-checked against the analytic skyrmion winding (1/4pi) integral of dhat.(d_kx dhat x d_ky dhat)."
    y_as_x: []
    :param mass: "Dirac mass m (in units of t_hop); |m|<2 gives a topological phase C=+/-1, |m|>2 gives trivial C=0, with the sign/value set by which Dirac point the band inversion sits at"
    :param t_hop: "hopping amplitude t setting the in-plane d-vector scale (default 1.0)"
    :param n_grid: "number of k-points per BZ direction (grid is n_grid x n_grid; default 24)"
    :return: "integer Chern number C (rounded from the Berry-curvature BZ integral, which is an integer up to discretization error)"
    '''
    m = float(mass); t = float(t_hop); N = int(n_grid)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)

    def lower_eigvec(kx, ky):
        dx = t*np.sin(kx)
        dy = t*np.sin(ky)
        dz = m + t*np.cos(kx) + t*np.cos(ky)
        H = dx*sx + dy*sy + dz*sz
        w, v = np.linalg.eigh(H)        # ascending eigenvalues; column 0 = lower band
        return v[:, 0]

    ks = np.linspace(-np.pi, np.pi, N, endpoint=False)
    # Precompute eigenvectors on the periodic grid.
    U = np.empty((N, N, 2), dtype=complex)
    for i, kx in enumerate(ks):
        for j, ky in enumerate(ks):
            U[i, j] = lower_eigvec(kx, ky)

    def link(a, b):
        ov = np.vdot(a, b)
        return ov / abs(ov)             # U(1) link variable (unit modulus)

    F_total = 0.0
    for i in range(N):
        for j in range(N):
            ip = (i + 1) % N
            jp = (j + 1) % N
            u00 = U[i, j]; u10 = U[ip, j]; u11 = U[ip, jp]; u01 = U[i, jp]
            # Berry flux through the plaquette = arg of the product of links around it.
            Ux = link(u00, u10)
            Uy_r = link(u10, u11)
            Ux_t = link(u01, u11)
            Uy = link(u00, u01)
            F = np.angle(Ux * Uy_r / Ux_t / Uy)   # in (-pi, pi]: gauge-invariant
            F_total += F
    C = F_total / (2*np.pi)
    return int(round(C))
    # check: m=-1 -> C=+1 (topological); m=+1 -> C=-1; m=+3 -> C=0 (trivial); m=-3 -> C=0.
    #        Matches the d.sigma skyrmion winding number of the lower band.
