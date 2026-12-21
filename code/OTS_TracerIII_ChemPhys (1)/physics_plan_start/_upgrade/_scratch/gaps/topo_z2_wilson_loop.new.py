def topo_z2_wilson_loop(M, B=1.0, A=1.0, Nky=81, Nloop=40):
    """
    domain: ['Condensed Matter Physics']
    subdomain: ['Topological Matter', 'Quantum Spin Hall / Z2']
    function: "Z2 topological invariant of the time-reversal-invariant Bernevig-Hughes-Zhang (BHZ) quantum-spin-Hall model, computed from the WINDING of the hybrid Wannier charge centers (Wilson-loop eigenphases) across half the Brillouin zone (Soluyanov-Vanderbilt largest-gap method), NOT from parity eigenvalues. The 4x4 BHZ Bloch Hamiltonian is block diagonal: spin-up block h(k) = A*sin(kx)*sx + A*sin(ky)*sy + (M - 2B(2 - cos kx - cos ky))*sz and spin-down block = h*(-k). For each ky in [0, pi] the non-abelian Wilson loop W(ky) = prod_kx <u_occ(k)|u_occ(k+dkx)> of the two occupied bands is built from numpy.linalg.eigh Bloch states; its eigenphases theta/2pi are the Wannier charge centers. The Z2 index nu = (number of times a WCC branch crosses the largest-gap path as ky: 0 -> pi) mod 2 equals the spin-Chern parity for this block-diagonal model: nu = 1 (topological QSH insulator, gapless helical edge) for the single-band-inversion window 0 < M/B < 4, and nu = 0 (trivial) for M/B < 0, with the invariant jumping at the gap-closing M = 0."
    y_as_x: ['z2_topological_invariant', 'spin_hall_conductance_quantized', 'berry_phase_two_level']
    :param M: "Band-inversion (mass) parameter of the BHZ model"
    :param B: "Quadratic band-curvature parameter (sets the topological window 0 < M/B < 4)"
    :param A: "Inter-orbital hybridization amplitude (Dirac velocity); must be nonzero"
    :param Nky: "Number of ky points sampled in the half Brillouin zone [0, pi] for the WCC flow"
    :param Nloop: "Number of kx points in each Wilson loop over [0, 2pi)"
    :return: "Z2 invariant nu in {0, 1} as an int (1 = topological / quantum spin Hall)"
    """
    import numpy as np

    sx = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
    sy = np.array([[0.0, -1.0j], [1.0j, 0.0]], dtype=complex)
    sz = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)

    def H_bhz(kx, ky):
        d3 = M - 2.0 * B * (2.0 - np.cos(kx) - np.cos(ky))
        h_up = A * np.sin(kx) * sx + A * np.sin(ky) * sy + d3 * sz
        # spin-down block is the time-reversal partner h*(-k)
        h_dn = np.conjugate(A * np.sin(-kx) * sx + A * np.sin(-ky) * sy + d3 * sz)
        H = np.zeros((4, 4), dtype=complex)
        H[:2, :2] = h_up
        H[2:, 2:] = h_dn
        return H

    kys = np.linspace(0.0, np.pi, Nky)
    kxs = np.linspace(0.0, 2.0 * np.pi, Nloop, endpoint=False)

    # Wannier charge centers (sorted) for each ky from the non-abelian Wilson loop.
    wcc = np.empty((Nky, 2))
    for a, ky in enumerate(kys):
        # occupied (two lowest) Bloch vectors along the kx loop
        Us = []
        for kx in kxs:
            w, v = np.linalg.eigh(H_bhz(kx, ky))
            Us.append(v[:, :2])           # 4 x 2 occupied subspace
        Wl = np.eye(2, dtype=complex)
        for i in range(Nloop):
            j = (i + 1) % Nloop
            Wl = Wl @ (Us[i].conj().T @ Us[j])   # 2x2 overlap (parallel transport)
        phases = np.angle(np.linalg.eigvals(Wl))  # Wilson-loop eigenphases
        wcc[a] = np.sort((phases / (2.0 * np.pi)) % 1.0)

    # Soluyanov-Vanderbilt largest-gap tracking: position of the widest WCC gap at each ky.
    g = np.empty(Nky)
    for i in range(Nky):
        w = np.sort(wcc[i])
        ext = np.concatenate([w, [w[0] + 1.0]])
        gaps = ext[1:] - ext[:-1]
        gi = int(np.argmax(gaps))
        g[i] = ((ext[gi] + ext[gi + 1]) / 2.0) % 1.0

    # Count WCC branches crossing the gap path between successive ky slices; Z2 = count mod 2.
    ncross = 0
    for i in range(Nky - 1):
        z0, z1 = g[i], g[i + 1]
        wn = wcc[i + 1]
        if z0 <= z1:
            c = int(np.sum((wn > z0) & (wn < z1)))
        else:
            c = int(np.sum((wn > z0) | (wn < z1)))
        ncross = (ncross + c) % 2

    return int(ncross)
    # check: topo_z2_wilson_loop(1.0) -> 1 and topo_z2_wilson_loop(2.0) -> 1 (topological,
    #   0<M/B<4); topo_z2_wilson_loop(-1.0) -> 0 (trivial). Cross-checked against the spin-up
    #   block Chern parity (|C_up| mod 2): C_up=-1 in the topological window, C_up=0 trivially.
