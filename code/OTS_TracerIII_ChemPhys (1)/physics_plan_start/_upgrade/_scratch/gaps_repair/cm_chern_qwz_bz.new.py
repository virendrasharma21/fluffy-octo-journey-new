def cm_chern_qwz_bz(u_mass, n_k=32, return_curvature=False):
    '''
    domain: ['Condensed Matter Physics', 'Topological Matter']
    subdomain: ['Topological Insulators', 'Berry Curvature', 'Chern Number', 'Quantum Anomalous Hall']
    function: "First Chern number C of the occupied (lower) band of the two-band Qi-Wu-Zhang Chern-insulator Bloch Hamiltonian H(k) = sin(k_x) sigma_x + sin(k_y) sigma_y + (u + cos k_x + cos k_y) sigma_z, obtained as the Brillouin-zone integral of the Berry curvature C = (1/2 pi) \\int_BZ F_{xy}(k) d^2k with the convention (Asboth-Oroszlany-Palyi, A Short Course on Topological Insulators) in which the lower-band Chern number equals the skyrmion winding number of the d-vector. The Berry connection A = i <u(k)|grad_k|u(k)> and its curl are NOT taken symbolically; instead the lower-band eigenvector |u(k)> is found by numerical diagonalization (numpy.linalg.eigh) at every node of an n_k x n_k grid on the torus, gauge-invariant U(1) link variables U_mu(k) = <u(k)|u(k+e_mu)>/|<...>| are formed, and the lattice field strength F_{xy}(k) = -Im ln[ U_x(k) U_y(k+e_x) U_x(k+e_y)^* U_y(k)^* ] (principal branch in (-pi,pi], the Fukui-Hatsugai-Suzuki construction; the overall minus sign fixes the sign convention so C = +W_skyrmion) is summed over every plaquette of the closed BZ. The result is an exactly quantized integer immune to the random U(1) gauge of eigh, exact even on a coarse mesh. Phase diagram: C = -1 for 0<u<2, C = +1 for -2<u<0, C = 0 for |u|>2. Cross-checked against the continuum skyrmion winding number (1/4 pi) \\int dhat . (d_kx dhat x d_ky dhat) d^2k of the unit d-vector d(k)=(sin k_x, sin k_y, u+cos k_x+cos k_y), which equals C in this convention."
    y_as_x: ['chern_number_hall_conductance', 'anomalous_hall_conductivity_berry', 'berry_phase_two_level']
    :param u_mass: "Qi-Wu-Zhang mass / staggered-sublattice parameter u (dimensionless); topologically nontrivial for |u|<2"
    :param n_k: "number of k-points per reciprocal direction; the BZ is discretized on an n_k x n_k mesh of the torus (default 32)"
    :param return_curvature: "if True, also return the (n_k x n_k) array of per-plaquette Berry fluxes F_{xy} alongside the integer C"
    :return: "integer Chern number C of the lower band (C=-1 for 0<u<2, +1 for -2<u<0, 0 for |u|>2); if return_curvature: a tuple (C, F_array) with the float plaquette-flux grid whose sum is 2*pi*C"
    '''
    import numpy as _np
    nk = int(n_k)
    sx = _np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
    sy = _np.array([[0.0, -1j], [1j, 0.0]], dtype=complex)
    sz = _np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)

    def lower_eigvec(kx, ky):
        # H(k) = d.sigma with d = (sin kx, sin ky, u + cos kx + cos ky)
        H = (_np.sin(kx) * sx + _np.sin(ky) * sy
             + (float(u_mass) + _np.cos(kx) + _np.cos(ky)) * sz)
        w, v = _np.linalg.eigh(H)          # ascending eigenvalues; col 0 = lower band
        return v[:, 0]

    # k-grid on [0, 2pi) per direction; index wraps mod nk -> closed torus (no boundary terms).
    ks = _np.linspace(0.0, 2.0 * _np.pi, nk, endpoint=False)
    psi = _np.empty((nk, nk, 2), dtype=complex)
    for i, kx in enumerate(ks):
        for j, ky in enumerate(ks):
            psi[i, j] = lower_eigvec(kx, ky)

    def link(a, b):
        # normalized U(1) link variable <a|b>/|<a|b>| (gauge-covariant, unit modulus)
        z = _np.vdot(a, b)
        return z / abs(z)

    F = _np.empty((nk, nk))
    for i in range(nk):
        for j in range(nk):
            ip = (i + 1) % nk
            jp = (j + 1) % nk
            U_x = link(psi[i, j],  psi[ip, j])    # +k_x
            U_y2 = link(psi[ip, j], psi[ip, jp])  # +k_y at k+e_x
            U_x2 = link(psi[i, jp], psi[ip, jp])  # +k_x at k+e_y
            U_y = link(psi[i, j],  psi[i, jp])    # +k_y
            # plaquette product U_x(k) U_y(k+e_x) U_x(k+e_y)^* U_y(k)^*
            plaq = U_x * U_y2 * _np.conj(U_x2) * _np.conj(U_y)
            # F_{xy} = -arg(plaq): the leading minus fixes the QWZ sign convention so that the
            # lower-band Chern number equals the d-vector skyrmion winding (C=-1 for 0<u<2).
            F[i, j] = -_np.angle(plaq)            # principal branch (-pi, pi]
    C = int(round(F.sum() / (2.0 * _np.pi)))
    if return_curvature:
        return C, F
    return C
    # check: u=1.0 (0<u<2)  -> C = -1   (QWZ topological / quantum anomalous Hall)
    #        u=-1.0 (-2<u<0) -> C = +1
    #        u=3.0 (|u|>2)   -> C =  0   (trivial)
    #        equals the continuum skyrmion winding number of the d-vector in this convention
    #        (Asboth-Oroszlany-Palyi, A Short Course on Topological Insulators, Ch. 6).
