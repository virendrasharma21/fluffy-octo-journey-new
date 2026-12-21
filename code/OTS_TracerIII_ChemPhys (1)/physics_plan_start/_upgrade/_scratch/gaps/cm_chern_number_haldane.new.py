def cm_chern_number_haldane(t1=1.0, t2=0.1, m_stagger=0.0, phi=1.5707963267948966, n_k=48):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Topological Insulators', 'Quantum Anomalous Hall']
    function: "First Chern number of the lower band of the Haldane honeycomb model, computed as the Berry-curvature flux integral C = (1/2 pi) int_BZ F(k) d^2k via the gauge-invariant Fukui-Hatsugai-Suzuki (FHS) discrete link-variable plaquette construction. The 2x2 Bloch Hamiltonian H(k)=d0(k) I + d_x sigma_x + d_y sigma_y + d_z sigma_z is built with nearest-neighbour vectors a_i and next-nearest-neighbour vectors b_i of the triangular Bravais lattice; the lower-band eigenvector is found at every grid point by numpy.linalg.eigh, U-link variables U_mu = <u(k)|u(k+e_mu)>/|...| are formed on each plaquette, and the lattice Berry flux F = arg(U_x(k) U_y(k+x) U_x(k+y)^* U_y(k)^*) is summed over the BZ. This is the actual integer-valued topological invariant from a real curvature integral, NOT the recited sgn(sin(phi)). With t2 sin(phi) > |m|/(3 sqrt(3)) the Haldane gap is topological and C = -sgn(sin(phi)); the trivial regime gives C = 0."
    y_as_x: ['cm_zak_phase_ssh', 'chern_number_hall_conductance']
    :param t1: "Nearest-neighbour (real) hopping amplitude t1"
    :param t2: "Next-nearest-neighbour hopping amplitude magnitude t2 (carries the complex phase)"
    :param m_stagger: "Sublattice (Semenoff) staggered on-site mass M breaking inversion symmetry"
    :param phi: "Haldane flux phase phi threading the NNN hops (default pi/2, maximal T-breaking)"
    :param n_k: "Linear k-grid resolution; the BZ is sampled on an n_k x n_k mesh (default 48)"
    :return: "Chern number C of the lower band (integer-valued float; 0 trivial, +/-1 topological)"
    '''
    import numpy as _np
    sx = _np.array([[0, 1], [1, 0]], dtype=complex)
    sy = _np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = _np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = _np.eye(2, dtype=complex)

    # Honeycomb: NN displacement vectors a_i and NNN vectors b_i (triangular Bravais).
    a = [_np.array([0.0, 1.0]),
         _np.array([_np.sqrt(3) / 2.0, -0.5]),
         _np.array([-_np.sqrt(3) / 2.0, -0.5])]
    b = [a[1] - a[2], a[2] - a[0], a[0] - a[1]]   # NNN connecting same sublattice

    def H(kx, ky):
        k = _np.array([kx, ky])
        d0 = 2.0 * t2 * _np.cos(phi) * sum(_np.cos(k @ bi) for bi in b)
        dx = t1 * sum(_np.cos(k @ ai) for ai in a)
        dy = t1 * sum(_np.sin(k @ ai) for ai in a)
        dz = m_stagger - 2.0 * t2 * _np.sin(phi) * sum(_np.sin(k @ bi) for bi in b)
        return d0 * I2 + dx * sx + dy * sy + dz * sz

    # Reciprocal lattice vectors for the triangular Bravais lattice (a_lattice = sqrt(3)).
    G1 = (2.0 * _np.pi / 3.0) * _np.array([_np.sqrt(3), 1.0])
    G2 = (2.0 * _np.pi / 3.0) * _np.array([_np.sqrt(3), -1.0])

    N = int(n_k)
    # Lower-band eigenvectors on a periodic (N+1)x(N+1) grid in reduced coords.
    u = _np.empty((N + 1, N + 1, 2), dtype=complex)
    for i in range(N + 1):
        for j in range(N + 1):
            f1, f2 = i / N, j / N
            kvec = f1 * G1 + f2 * G2
            w_eig, v_eig = _np.linalg.eigh(H(kvec[0], kvec[1]))
            u[i, j] = v_eig[:, 0]

    total_flux = 0.0
    for i in range(N):
        for j in range(N):
            u00 = u[i, j]; u10 = u[i + 1, j]; u11 = u[i + 1, j + 1]; u01 = u[i, j + 1]
            Ux = _np.vdot(u00, u10); Uy = _np.vdot(u10, u11)
            Uxp = _np.vdot(u01, u11); Uyp = _np.vdot(u00, u01)
            # F = arg( Ux * Uy * conj(Ux') * conj(Uy') ); lies in (-pi, pi]
            plaq = Ux * Uy * _np.conj(Uxp) * _np.conj(Uyp)
            total_flux += _np.angle(plaq)
    C = total_flux / (2.0 * _np.pi)
    return float(round(C))
    # check: t2=0.1, M=0, phi=pi/2 -> C=-1 (topological, -sgn(sin phi)); flux sum ~ -2 pi.
    #   M=1.0 (> 3*sqrt(3)*t2*sin(phi)=0.52) -> C=0 (trivial). phi=0 -> C=0.
