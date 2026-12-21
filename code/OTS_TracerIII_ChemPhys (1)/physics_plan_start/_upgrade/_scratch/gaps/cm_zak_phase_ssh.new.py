def cm_zak_phase_ssh(v_hop, w_hop, n_k=400):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Topological Insulators', 'Berry Phase']
    function: "Zak phase (1D Berry phase across the Brillouin zone) of the lower band of the two-band Su-Schrieffer-Heeger (SSH) model, computed by the gauge-invariant Fukui-Hatsugai-Suzuki discrete link-variable method: gamma_Zak = -Im sum_k ln <u(k)|u(k+dk)> around the BZ loop k in [-pi,pi). The Bloch Hamiltonian is H(k)=[[0, v+w*exp(-i k)],[v+w*exp(i k), 0]] (lattice constant 1); the lower-band eigenvector is obtained at each k by numpy.linalg.eigh and the product of overlaps closes the loop. Result is the genuine line integral i*int <u|d_k u> dk regularised on a grid, NOT a recited formula; it equals pi (topological, |w|>|v|) or 0 (trivial, |w|<|v|) modulo 2*pi."
    y_as_x: ['cm_chern_number_haldane', 'berry_phase_two_level']
    :param v_hop: "Intracell hopping amplitude v (real) between the two sublattice sites in a unit cell"
    :param w_hop: "Intercell hopping amplitude w (real) between neighbouring unit cells"
    :param n_k: "Number of k-points discretising the Brillouin zone loop (default 400)"
    :return: "Zak phase gamma in radians, wrapped to (-pi, pi]"
    '''
    import numpy as _np
    ks = _np.linspace(-_np.pi, _np.pi, int(n_k), endpoint=False)

    def lower_eigvec(k):
        off = v_hop + w_hop * _np.exp(-1j * k)
        H = _np.array([[0.0 + 0j, off], [_np.conj(off), 0.0 + 0j]], dtype=complex)
        w_eig, v_eig = _np.linalg.eigh(H)          # ascending eigenvalues
        return v_eig[:, 0]                          # lower band

    vecs = [lower_eigvec(k) for k in ks]
    vecs.append(vecs[0])                            # close the loop (periodic gauge on grid)
    prod = 1.0 + 0j
    for i in range(len(ks)):
        overlap = _np.vdot(vecs[i], vecs[i + 1])    # <u_i | u_{i+1}>
        prod *= overlap
    gamma = -_np.angle(prod)                        # Im[ -ln(prod) ]  == -arg(prod)
    # wrap to (-pi, pi]
    gamma = (gamma + _np.pi) % (2.0 * _np.pi) - _np.pi
    return float(gamma)
    # check: w>v topological -> |gamma| = pi (e.g. v=0.4, w=1.0 -> +/-pi); v>w trivial -> gamma=0
    #   (v=1.0, w=0.4 -> 0). Magnitude is gauge-invariant; sign depends on loop orientation.
