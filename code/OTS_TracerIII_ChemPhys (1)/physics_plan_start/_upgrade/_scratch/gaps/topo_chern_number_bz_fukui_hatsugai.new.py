def topo_chern_number_bz_fukui_hatsugai(u_mass, n_k=24):
    '''
    domain: ['Condensed Matter Physics', 'Topological Matter']
    subdomain: ['Berry Curvature', 'Chern Number', 'Quantum Anomalous Hall']
    function: "First Chern number of the lower band of the two-band Qi-Wu-Zhang (QWZ) lattice model H(k) = sin(kx) sigma_x + sin(ky) sigma_y + (u + cos kx + cos ky) sigma_z, obtained by integrating the Berry curvature over the Brillouin zone with the gauge-invariant Fukui-Hatsugai-Suzuki plaquette method. For each elementary plaquette of an n_k x n_k k-grid the U(1) link variables U_mu(k) = <u(k)|u(k+e_mu)> / |...| are formed from numerically diagonalized Bloch eigenvectors (numpy.linalg.eigh), the lattice field strength F_12 = arg(U1(k) U2(k+e1) U1(k+e2)^* U2(k)^*) in (-pi,pi] is summed over the closed torus, and C = (1/2 pi) sum F_12 is rounded to the nearest integer. Yields C = -1 for 0<u<2, C = +1 for -2<u<0, and C = 0 for |u|>2 as an exact quantized integer."
    y_as_x: ['chern_number_hall_conductance', 'anomalous_hall_conductivity_berry']
    :param u_mass: "QWZ mass / staggered on-site parameter u (dimensionless); topological for |u|<2"
    :param n_k: "number of k-points per reciprocal-lattice direction on the discretized Brillouin zone (default 24)"
    :return: "integer Chern number C of the occupied (lower) band"
    '''
    import numpy as _np
    nk = int(n_k)
    sx = _np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
    sy = _np.array([[0.0, -1j], [1j, 0.0]], dtype=complex)
    sz = _np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)

    def lower_eigvec(kx, ky):
        H = (_np.sin(kx) * sx + _np.sin(ky) * sy
             + (u_mass + _np.cos(kx) + _np.cos(ky)) * sz)
        w, v = _np.linalg.eigh(H)            # ascending eigenvalues; column 0 = lower band
        return v[:, 0]

    ks = _np.linspace(0.0, 2.0 * _np.pi, nk, endpoint=False)
    # cache eigenvectors on the periodic grid (index wraps mod nk -> closed torus)
    psi = _np.empty((nk, nk, 2), dtype=complex)
    for i, kx in enumerate(ks):
        for j, ky in enumerate(ks):
            psi[i, j] = lower_eigvec(kx, ky)

    def link(a, b):
        # normalized U(1) link variable between two Bloch states (gauge-covariant)
        z = _np.vdot(a, b)
        return z / abs(z)

    F_sum = 0.0
    for i in range(nk):
        for j in range(nk):
            ip = (i + 1) % nk
            jp = (j + 1) % nk
            # clockwise plaquette k -> k+e2 -> k+e1+e2 -> k+e1 -> k (standard QWZ orientation)
            U1 = link(psi[i, j],  psi[i, jp])    # along +k2
            U2 = link(psi[i, jp], psi[ip, jp])   # along +k1 from k+e2
            U3 = link(psi[ip, jp], psi[ip, j])   # along -k2
            U4 = link(psi[ip, j], psi[i, j])     # along -k1 back to k
            F12 = _np.angle(U1 * U2 * U3 * U4)   # principal-branch lattice field strength in (-pi,pi]
            F_sum += F12
    C = F_sum / (2.0 * _np.pi)
    return int(round(C))
    # check: u=1 (QWZ topological phase) -> C = -1; u=3 (trivial) -> C = 0; u=-1 -> C = +1
