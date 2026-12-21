def topo_berry_curvature_chern_dvector(d_of_k, nk=160, band='lower', bz=(2*np.pi, 2*np.pi)):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Topological Matter', 'Berry Phase']
    function: "Chern number of a two-band Bloch Hamiltonian H(k) = d(k).sigma computed as the CONTINUUM Berry-curvature integral over the Brillouin zone, C = (1/2pi) integral_BZ Omega(k) d^2k, with the band Berry curvature given by the geometric solid-angle (skyrmion) formula Omega_-(k) = -(1/2) dhat . (d_kx dhat x d_ky dhat) for the lower band (+ sign for the upper). The k-derivatives of the unit d-vector are taken by central finite difference and the curvature field is integrated on a uniform BZ mesh (a genuine derivative-plus-2D-integral pipeline, distinct from the gauge-fixed plaquette/link-variable method). The integral quantizes to the integer winding number of the map k -> dhat(k) onto the unit sphere."
    y_as_x: ['chern_number_hall_conductance', 'anomalous_hall_conductivity_berry']
    :param d_of_k: "Callable (kx,ky)->length-3 array (dx,dy,dz): the Pauli decomposition of H(k)=d.sigma (must be nonzero in the BZ, i.e. a gapped band)"
    :param nk: "Mesh points per dimension for the BZ integral (default 160)"
    :param band: "'lower' for the negative-energy band (Omega with - sign) or 'upper' for the positive band"
    :param bz: "(Lx, Ly) Brillouin-zone spans (default (2pi, 2pi))"
    :return: "dict with 'chern' (int rounded Chern number), 'chern_raw' (float un-rounded BZ integral) and 'max_abs_curvature' (float peak |Omega| on the mesh)"
    '''
    sign = -0.5 if band == 'lower' else 0.5
    kx = np.linspace(-bz[0] / 2.0, bz[0] / 2.0, nk, endpoint=False)
    ky = np.linspace(-bz[1] / 2.0, bz[1] / 2.0, nk, endpoint=False)
    dkx = bz[0] / nk
    dky = bz[1] / nk
    hx = 1e-5 * (abs(bz[0]) + 1.0) / (2.0 * np.pi)
    hy = 1e-5 * (abs(bz[1]) + 1.0) / (2.0 * np.pi)

    def curv(x, y):
        d0 = np.asarray(d_of_k(x, y), dtype=float)
        nd = np.linalg.norm(d0)
        dh = d0 / nd
        dx = (np.asarray(d_of_k(x + hx, y), float) - np.asarray(d_of_k(x - hx, y), float)) / (2.0 * hx)
        dy = (np.asarray(d_of_k(x, y + hy), float) - np.asarray(d_of_k(x, y - hy), float)) / (2.0 * hy)
        # derivative of the UNIT vector dhat = d/|d|
        dhx = dx / nd - d0 * np.dot(d0, dx) / nd**3
        dhy = dy / nd - d0 * np.dot(d0, dy) / nd**3
        return sign * np.dot(dh, np.cross(dhx, dhy))

    total = 0.0
    max_abs = 0.0
    for x in kx:
        for y in ky:
            om = curv(x, y)
            total += om * dkx * dky
            if abs(om) > max_abs:
                max_abs = abs(om)
    chern_raw = total / (2.0 * np.pi)
    return {'chern': int(round(chern_raw)), 'chern_raw': float(chern_raw),
            'max_abs_curvature': float(max_abs)}
    # check: QWZ d=(sin kx, sin ky, M-cos kx-cos ky). Lower band: M=1 -> C=+1, M=3 -> C=0,
    #        M=-1 -> C=-1 (winding of dhat over S^2). Integral quantizes to an integer.
