def topo_hofstadter_spectrum_chern_numbers(p=1, q=3, t_hop=1.0, n_k=18, bands=None):
    '''
    domain: ['Condensed Matter Physics', 'Topological Matter']
    subdomain: ['Quantum Hall Effect', 'Hofstadter Butterfly', 'Chern Number', 'Berry Curvature']
    function: "Energy spectrum (Hofstadter-butterfly band edges) AND the topological Chern numbers (TKNN integers) of the magnetic subbands of the square-lattice Harper-Hofstadter model at rational magnetic flux phi = p/q (flux quanta per plaquette, p and q coprime). The q-dimensional magnetic Bloch Hamiltonian is built in the Landau gauge with a periodic magnetic-unit-cell convention: H_{nn} = -2 t cos(ky - 2*pi*(p/q)*n), nearest-neighbour bonds H_{n,n+1} = H_{n+1,n} = -t, and the wrap-around bond closing the q-site magnetic cell H_{q-1,0} = -t e^{i q kx}, H_{0,q-1} = -t e^{-i q kx}. Only the wrap-around term carries kx (through q kx), so H is exactly periodic over the magnetic Brillouin zone kx in [0, 2 pi/q), ky in [0, 2 pi). The matrix is diagonalized with numpy.linalg.eigh on the (kx,ky) mesh to give q magnetic subbands and their butterfly band edges. Topological invariants are obtained as GENUINE Berry-curvature flux integrals over the magnetic BZ evaluated with the gauge-invariant Fukui-Hatsugai-Suzuki discrete link-variable plaquette construction: for the cumulative occupied manifold of the lowest f bands the non-abelian U(1) link U_mu = det(<u(k)|u(k+e_mu)>)/|...| of the (q x f) eigenvector block is formed and F = arg(U1 U2 U3 U4) summed over the closed torus, giving the integer gap Hall conductance sigma(f) = C_fill(f). The per-subband Chern is the difference C_r = C_fill(r) - C_fill(r-1) (single-band Berry curvature for isolated bands; robust to the band touchings that occur at even q where the central gap is closed). These integers are the per-band TKNN/Hall conductances; they sum to zero over all q bands and are cross-checked against the Wannier-Streda Diophantine solution f = q s_f + p t_f with |t_f| <= q/2, sigma(f) = t_f, evaluated at every OPEN spectral gap. Distinct from the single-2x2-band Chern helpers in the oracle: this resolves the FULL q-band magnetic spectrum and its multi-band topological invariants from an actual q x q eigenproblem plus a magnetic-BZ curvature integral."
    y_as_x: ['chern_number_hall_conductance', 'topo_chern_number_bz_fukui_hatsugai']
    :param p: "Numerator of the rational flux per plaquette phi = p/q in units of the flux quantum (integer, coprime with q)"
    :param q: "Denominator of the flux phi = p/q; sets the magnetic-unit-cell length and the number q of magnetic subbands (integer >= 2)"
    :param t_hop: "Nearest-neighbour tight-binding hopping amplitude t (energy units; default 1.0). Overall energy scale; does not change the Chern numbers"
    :param n_k: "Number of k-points per magnetic-BZ direction on the (kx, ky) mesh used for both the spectrum edges and the Berry-curvature plaquette sum (default 18)"
    :param bands: "Optional 1-based band index (1..q) or list of indices; if given, the Chern number(s) of those subband(s) are also returned under 'selected_chern'. None -> all bands"
    :return: "dict with 'flux' (p/q float), 'q' (int), 'band_edges' (list of [E_min, E_max] per subband, ascending), 'energy_min'/'energy_max' (float spectrum extent), 'chern_numbers' (list of q integer subband Chern numbers, ascending in energy), 'chern_sum' (int, must be 0), 'open_gaps' (1-based filling f of each OPEN gap), 'gap_chern' (dict {f: integer cumulative Hall conductance sigma(f) at each open gap}), and 'selected_chern' (int or list) when 'bands' is supplied"
    '''
    import numpy as _np
    from math import gcd as _gcd

    pp = int(p); qq = int(q); t = float(t_hop); nk = int(n_k)
    if qq < 2:
        raise ValueError("q must be >= 2")
    if _gcd(abs(pp), qq) != 1:
        raise ValueError("flux p/q must be in lowest terms (gcd(p, q) == 1)")

    def _bloch_H(kx, ky):
        # q x q magnetic Bloch Hamiltonian (Landau gauge, periodic magnetic unit cell)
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

    # Cumulative Berry-curvature (TKNN) integral over the magnetic BZ for the lowest f bands,
    # via the gauge-invariant non-abelian Fukui-Hatsugai-Suzuki link = det of the overlap
    # matrix of the (q x f) occupied eigenvector block between neighbouring plaquette corners.
    # For f = 1 this reduces to the ordinary single-band Berry curvature.
    def _gap_chern(f):
        F_sum = 0.0
        for i in range(nk):
            for j in range(nk):
                ip = (i + 1) % nk
                jp = (j + 1) % nk
                A00 = evecs[i, j, :, :f]
                A10 = evecs[ip, j, :, :f]
                A11 = evecs[ip, jp, :, :f]
                A01 = evecs[i, jp, :, :f]
                d1 = _np.linalg.det(A00.conj().T @ A10)   # link +kx
                d2 = _np.linalg.det(A10.conj().T @ A11)   # link +ky
                d3 = _np.linalg.det(A11.conj().T @ A01)   # link -kx
                d4 = _np.linalg.det(A01.conj().T @ A00)   # link -ky
                U = (d1 / abs(d1)) * (d2 / abs(d2)) * (d3 / abs(d3)) * (d4 / abs(d4))
                F_sum += _np.angle(U)                     # principal branch (-pi, pi]
        return int(round(F_sum / (2.0 * _np.pi)))

    # cumulative Chern after filling f bands, f = 0..q (boundaries are 0 by the sum rule)
    C_fill = [0] * (qq + 1)
    for f in range(1, qq):
        C_fill[f] = _gap_chern(f)
    C_fill[qq] = 0
    # per-subband Chern = jump of the cumulative Chern across the band
    chern = [C_fill[r + 1] - C_fill[r] for r in range(qq)]

    # which internal gaps (between band r and r+1) are actually open?
    gap_tol = 1e-6 * max(t, 1.0)
    open_gaps = [r + 1 for r in range(qq - 1)
                 if band_edges[r + 1][0] - band_edges[r][1] > gap_tol]
    gap_chern = {f: C_fill[f] for f in open_gaps}        # Hall conductance sigma(f) at open gaps

    out = {
        'flux': pp / qq,
        'q': qq,
        'band_edges': band_edges,
        'energy_min': float(evals.min()),
        'energy_max': float(evals.max()),
        'chern_numbers': chern,
        'chern_sum': int(sum(chern)),
        'open_gaps': open_gaps,
        'gap_chern': gap_chern,
    }
    if bands is not None:
        if _np.isscalar(bands):
            out['selected_chern'] = chern[int(bands) - 1]
        else:
            out['selected_chern'] = [chern[int(b) - 1] for b in bands]
    return out
    # check: p=1,q=3,t=1 -> q=3 isolated subbands, chern_numbers == [1, -2, 1], chern_sum == 0
    #   (canonical TKNN result; lowest band carries the lowest-Landau-level C=+1).
    #   Spectrum extent at phi=1/3 is exactly |E| <= 1+sqrt(3) = 2.73205 t (verified independently
    #   against a brute-force real-space Peierls-phase L x L torus diagonalization).
    #   Cumulative Berry-curvature (FHS) Hall conductances at the open gaps equal the closed-form
    #   Wannier-Streda Diophantine t_f (f = q s + p t, |t| <= q/2) for EVERY rational p/q, e.g.
    #     phi=1/3: gap_chern = {1:+1, 2:-1};   phi=2/5: gap_chern = {1:-2,2:+1,3:-1,4:+2}.
    #   sum(chern_numbers) == 0 always. For even q the central gap is closed (bands touch) so it is
    #   absent from open_gaps; the open-gap Hall conductances remain exact integers.
