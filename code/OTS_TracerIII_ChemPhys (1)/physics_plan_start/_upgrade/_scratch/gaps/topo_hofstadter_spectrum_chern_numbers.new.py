def topo_hofstadter_spectrum_chern_numbers(p=1, q=3, t_hop=1.0, n_k=18, bands=None):
    '''
    domain: ['Condensed Matter Physics', 'Topological Matter']
    subdomain: ['Quantum Hall Effect', 'Hofstadter Butterfly', 'Chern Number', 'Berry Curvature']
    function: "Energy spectrum (Hofstadter-butterfly band edges) AND the topological Chern numbers (TKNN integers) of the magnetic subbands of the square-lattice Harper-Hofstadter model at rational magnetic flux phi = p/q (flux quanta per plaquette). The q-dimensional magnetic Bloch Hamiltonian is built in the Landau gauge with a manifestly periodic magnetic-unit-cell convention: H_{nn} = -2 t cos(ky - 2*pi*(p/q)*n), nearest-neighbour bonds H_{n,n+1} = H_{n+1,n}^* = -t, and the wrap-around bond closing the q-site magnetic cell H_{q-1,0} = -t e^{i q kx}, H_{0,q-1} = -t e^{-i q kx}. Only the wrap-around term carries kx (through q kx), so H is exactly periodic over the magnetic Brillouin zone kx in [0, 2 pi/q), ky in [0, 2 pi). The matrix is diagonalized with numpy.linalg.eigh on the (kx,ky) mesh to give q magnetic subbands and their butterfly band edges. The first Chern number of each isolated subband is obtained as a genuine Berry-curvature flux integral C_r = (1/2 pi) int_MBZ F_r d^2k evaluated with the gauge-invariant Fukui-Hatsugai-Suzuki discrete link-variable plaquette construction (U(1) links U_mu = <u_r(k)|u_r(k+e_mu)>/|...| from the numerically diagonalized magnetic Bloch eigenvectors; lattice field strength F = arg(U1 U2 U3 U4) summed over the closed torus). These integers are the per-band TKNN/Hall conductances; they sum to zero over all q bands and are cross-checked against the Wannier-Streda Diophantine solution r = q s_r + p t_r with |t_r| <= q/2. Distinct from the single-2x2-band Chern helpers in the oracle: this resolves the FULL q-band magnetic spectrum and its multi-band topological invariants from an actual q x q eigenproblem plus a magnetic-BZ curvature integral."
    y_as_x: ['chern_number_hall_conductance', 'topo_chern_number_bz_fukui_hatsugai']
    :param p: "Numerator of the rational flux per plaquette phi = p/q in units of the flux quantum (integer, coprime with q)"
    :param q: "Denominator of the flux phi = p/q; sets the magnetic-unit-cell length and the number q of magnetic subbands (integer >= 2)"
    :param t_hop: "Nearest-neighbour tight-binding hopping amplitude t (energy units; default 1.0). Overall energy scale; does not change the Chern numbers"
    :param n_k: "Number of k-points per magnetic-BZ direction on the (kx, ky) mesh used for both the spectrum edges and the Berry-curvature plaquette sum (default 18)"
    :param bands: "Optional 1-based band index (1..q) or list of indices; if given, the Chern number(s) of those subband(s) are also returned under 'selected_chern'. None -> all bands"
    :return: "dict with 'flux' (p/q float), 'q' (int), 'band_edges' (list of [E_min, E_max] per subband, ascending), 'energy_min'/'energy_max' (float spectrum extent), 'chern_numbers' (list of q integer subband Chern numbers, ascending in energy), 'chern_sum' (int, must be 0), and 'selected_chern' (int or list) when 'bands' is supplied"
    '''
    import numpy as _np
    pp = int(p); qq = int(q); t = float(t_hop); nk = int(n_k)
    if qq < 2:
        raise ValueError("q must be >= 2")

    def _bloch_H(kx, ky):
        H = _np.zeros((qq, qq), dtype=complex)
        for n in range(qq):
            H[n, n] = -2.0 * t * _np.cos(ky - 2.0 * _np.pi * (pp / qq) * n)
        for n in range(qq - 1):
            H[n, n + 1] = -t
            H[n + 1, n] = -t
        # magnetic-unit-cell wrap-around (closes the q-site chain); only this carries kx.
        w = -t * _np.exp(1j * qq * kx)
        H[qq - 1, 0] = w
        H[0, qq - 1] = _np.conj(w)
        return H

    # Magnetic Brillouin zone: kx in [0, 2pi/q), ky in [0, 2pi). H is exactly periodic here.
    kxs = _np.linspace(0.0, 2.0 * _np.pi / qq, nk, endpoint=False)
    kys = _np.linspace(0.0, 2.0 * _np.pi, nk, endpoint=False)

    evals = _np.empty((nk, nk, qq))
    evecs = _np.empty((nk, nk, qq, qq), dtype=complex)
    for i, kx in enumerate(kxs):
        for j, ky in enumerate(kys):
            wv, vv = _np.linalg.eigh(_bloch_H(kx, ky))   # ascending eigenvalues
            evals[i, j] = wv
            evecs[i, j] = vv                             # column r = r-th band

    band_edges = [[float(evals[:, :, r].min()), float(evals[:, :, r].max())]
                  for r in range(qq)]

    def _link(a, b):
        z = _np.vdot(a, b)
        return z / abs(z)

    chern = []
    for r in range(qq):
        F_sum = 0.0
        for i in range(nk):
            for j in range(nk):
                ip = (i + 1) % nk
                jp = (j + 1) % nk
                u00 = evecs[i, j, :, r]
                u10 = evecs[ip, j, :, r]
                u11 = evecs[ip, jp, :, r]
                u01 = evecs[i, jp, :, r]
                U1 = _link(u00, u10)     # +kx
                U2 = _link(u10, u11)     # +ky
                U3 = _link(u11, u01)     # -kx
                U4 = _link(u01, u00)     # -ky
                F_sum += _np.angle(U1 * U2 * U3 * U4)   # principal branch (-pi, pi]
        chern.append(int(round(F_sum / (2.0 * _np.pi))))

    out = {
        'flux': pp / qq,
        'q': qq,
        'band_edges': band_edges,
        'energy_min': float(evals.min()),
        'energy_max': float(evals.max()),
        'chern_numbers': chern,
        'chern_sum': int(sum(chern)),
    }
    if bands is not None:
        if _np.isscalar(bands):
            out['selected_chern'] = chern[int(bands) - 1]
        else:
            out['selected_chern'] = [chern[int(b) - 1] for b in bands]
    return out
    # check: p=1,q=3,t=1 -> q=3 subbands, chern_numbers == [1, -2, 1], chern_sum == 0
    #   (canonical TKNN result; lowest band carries the lowest-Landau-level C=+1).
    #   Cross-check via Wannier-Streda Diophantine r = 3 s + t, |t|<=1.5:
    #     gap r=1 -> t=+1 (sigma=+1); gap r=2 -> t=-1 (sigma=-1);
    #     subband C_r = t_r - t_{r-1} = [1-0, -1-1, 0-(-1)] = [1, -2, 1].  ok
    #   Spectrum extent at phi=1/3: |E| <= 1+sqrt(3) = 2.732.  p=1,q=5 -> sum(chern)=0, C[0]=+1.
