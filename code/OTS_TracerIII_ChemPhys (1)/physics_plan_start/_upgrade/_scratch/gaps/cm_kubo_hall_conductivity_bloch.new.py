def cm_kubo_hall_conductivity_bloch(u_mass, n_k=40, eta=1e-9):
    '''
    domain: ['Condensed Matter Physics', 'Topological Matter']
    subdomain: ['Linear Response', 'Kubo Formula', 'Quantum Anomalous Hall']
    function: "Zero-frequency Hall conductivity of a filled two-band insulator from the HONEST Kubo (Kubo-Greenwood / TKNN) current-current correlation, NOT sigma = n e^2 tau / m. For the two-band Qi-Wu-Zhang lattice model H(k) = sin(kx) sigma_x + sin(ky) sigma_y + (u + cos kx + cos ky) sigma_z the velocity operators v_a(k) = dH/dk_a are built by symmetric finite difference of the Bloch Hamiltonian, the band states |n(k)> are obtained by numerical Hermitian diagonalization (numpy.linalg.eigh), and the interband Kubo summand sigma_xy(k) = i hbar sum_{occ n, unocc m} [ <n|v_x|m><m|v_y|n> - <n|v_y|m><m|v_x|n> ] / (E_n - E_m)^2 is summed over the Brillouin zone. Multiplying by e^2/(hbar) and integrating over the BZ measure d^2k/(2 pi)^2 (here a Riemann sum over the n_k x n_k mesh times the cell area (2 pi)^2/(n_k^2)) gives sigma_xy in units of e^2/h, which equals the (integer) first Chern number of the occupied band -- the Kubo->TKNN bridge. Returns the conductivity in SI (S, the 2D conductance) and the dimensionless e^2/h multiple."
    y_as_x: ['chern_number_hall_conductance', 'anomalous_hall_conductivity_intrinsic', 'quantum_hall_resistance']
    :param u_mass: "QWZ mass parameter u (dimensionless); the lower band carries Chern number -1 for 0<u<2, +1 for -2<u<0, 0 for |u|>2"
    :param n_k: "number of k-points per reciprocal direction on the Brillouin-zone mesh (default 40)"
    :param eta: "finite-difference step (in k) used to build the velocity operators v_a = dH/dk_a (default 1e-9)"
    :return: "dict: sigma_xy_e2h (Hall conductivity in units of e^2/h, ~ integer), sigma_xy_SI (2D Hall conductance in siemens), chern (rounded integer)"
    '''
    import numpy as _np

    nk = int(n_k)
    sx = _np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
    sy = _np.array([[0.0, -1j], [1j, 0.0]], dtype=complex)
    sz = _np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)

    def H(kx, ky):
        return (_np.sin(kx) * sx + _np.sin(ky) * sy
                + (u_mass + _np.cos(kx) + _np.cos(ky)) * sz)

    def vx(kx, ky):                     # v_x = dH/dkx by symmetric finite difference
        return (H(kx + eta, ky) - H(kx - eta, ky)) / (2.0 * eta)

    def vy(kx, ky):
        return (H(kx, ky + eta) - H(kx, ky - eta)) / (2.0 * eta)

    ks = _np.linspace(0.0, 2.0 * _np.pi, nk, endpoint=False)
    dk = (2.0 * _np.pi / nk)
    cell = dk * dk                       # BZ measure element d^2k

    omega_sum = 0.0                      # sum over k of hbar^2 * (Berry curvature-like) Kubo term
    for kx in ks:
        for ky in ks:
            w, V = _np.linalg.eigh(H(kx, ky))   # ascending energies; col 0 occupied (lower)
            Vx = V.conj().T @ vx(kx, ky) @ V    # velocity matrix elements in the band basis
            Vy = V.conj().T @ vy(kx, ky) @ V
            # occupied band n=0, unoccupied m=1 (single interband pair for two bands)
            n, mm = 0, 1
            denom = (w[n] - w[mm]) ** 2
            term = (Vx[n, mm] * Vy[mm, n] - Vy[n, mm] * Vx[mm, n]) / denom
            # i * term is the imaginary off-diagonal Kubo summand; it is purely real
            omega_sum += (1j * term).real

    # Berry curvature sum -> Chern number: Int Omega d^2k = 2 pi C. In units of e^2/h the Hall
    # conductivity equals sigma_xy/(e^2/h) = (1/(2 pi)) Int Omega d^2k = C (an integer).
    # Riemann sum: Int Omega d^2k -> cell * omega_sum.
    sigma_e2h = omega_sum * cell / (2.0 * _np.pi)
    e2h = (e_charge ** 2) / h
    return {"sigma_xy_e2h": float(sigma_e2h),
            "sigma_xy_SI": float(sigma_e2h * e2h),
            "chern": int(round(sigma_e2h))}
    # check: u=1 -> sigma_xy = -1 (e^2/h), chern=-1 (QWZ topological); u=3 -> 0; u=-1 -> +1.
    #        The integer equals the Fukui-Hatsugai Chern number (TKNN): cross-checks
    #        chern_number_hall_conductance and anomalous_hall_conductivity_intrinsic.
