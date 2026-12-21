def madelung_energy(basis_charges, basis_positions, lattice_vectors, r0, eta=None, n_real=8, n_recip=8):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Crystal Structure', 'Ionic Crystals']
    function: "Madelung energy per ion pair E = -alpha*e^2/(4*pi*epsilon_0*r0), where the Madelung constant alpha is computed from the conditionally-convergent lattice sum by Ewald summation (real-space erfc term + reciprocal-space Gaussian term - self term) over the ionic basis. Returns (E_per_pair in joules, alpha)."
    y_as_x: ['born_lande_lattice_energy']
    :param basis_charges: "Sequence of ion charge numbers z_i in the unit cell (signed; cell must be charge neutral)"
    :param basis_positions: "Cartesian positions of the basis ions (array (N,3), same length units as lattice_vectors)"
    :param lattice_vectors: "3x3 array whose rows are the primitive/conventional lattice vectors a1,a2,a3"
    :param r0: "Nearest-neighbour distance in metres (used to scale alpha and the energy)"
    :param eta: "Ewald splitting parameter (1/length); if None set to sqrt(pi)/V^(1/3)"
    :param n_real: "Half-range of real-space lattice translations summed (default 8)"
    :param n_recip: "Half-range of reciprocal-space G vectors summed (default 8)"
    :return: "Tuple (E_per_pair, alpha): Madelung energy per ion pair in joules (negative = attractive) and the computed Madelung constant"
    '''
    from scipy import special

    q = np.asarray(basis_charges, dtype=float)
    pos = np.asarray(basis_positions, dtype=float)
    A = np.asarray(lattice_vectors, dtype=float)
    V = abs(np.linalg.det(A))                       # cell volume (in length units of A)
    B = 2.0 * np.pi * np.linalg.inv(A).T            # reciprocal lattice rows
    if eta is None:
        eta = np.sqrt(np.pi) / V**(1.0 / 3.0)
    nat = len(q)

    # real-space sum: 0.5 sum_{i,j,R} q_i q_j erfc(eta r)/r, excluding the i=j,R=0 self term
    E_real = 0.0
    rr = range(-n_real, n_real + 1)
    for n1 in rr:
        for n2 in rr:
            for n3 in rr:
                R = n1 * A[0] + n2 * A[1] + n3 * A[2]
                for i in range(nat):
                    for j in range(nat):
                        d = pos[i] - pos[j] + R
                        r = np.sqrt(d @ d)
                        if r < 1e-12:
                            continue
                        E_real += q[i] * q[j] * special.erfc(eta * r) / r
    E_real *= 0.5

    # reciprocal-space sum: 0.5 (4pi/V) sum_{G!=0} exp(-G^2/4eta^2)/G^2 |S(G)|^2
    E_recip = 0.0
    gg = range(-n_recip, n_recip + 1)
    for m1 in gg:
        for m2 in gg:
            for m3 in gg:
                if m1 == 0 and m2 == 0 and m3 == 0:
                    continue
                G = m1 * B[0] + m2 * B[1] + m3 * B[2]
                G2 = G @ G
                S = np.sum(q * np.exp(1j * (pos @ G)))
                E_recip += np.exp(-G2 / (4.0 * eta**2)) / G2 * (S.real**2 + S.imag**2)
    E_recip *= 0.5 * 4.0 * np.pi / V

    # self-energy correction
    E_self = -eta / np.sqrt(np.pi) * np.sum(q**2)

    # total electrostatic energy of the cell in units of (e^2/(4 pi eps0)) * (1/length_of_A)
    E_tot_reduced = E_real + E_recip + E_self
    n_pairs = nat / 2.0
    # energy per ion pair = -alpha / r0  (in the same reduced units) -> alpha dimensionless
    alpha = -(E_tot_reduced / n_pairs) * r0
    E_per_pair = -alpha * e_charge**2 / (4.0 * np.pi * epsilon_0 * r0)
    return float(E_per_pair), float(alpha)
    # check: NaCl (FCC, +/- alternating, r0=a/2) -> alpha=1.74756; CsCl -> 1.76267;
    #        ZnS zincblende -> 1.63806. Recovers the standard lattice energy for z+=z-=1.
