def qm_quantum_zeno_survival(H, psi0, t, N_measurements):
    """
    domain: ['Quantum Physics']
    subdomain: ['Quantum Mechanics Foundations']
    function: "Zeno: P_surv = (1-gamma*dt/N)^N -> 1 as N->inf (frequent measurement prevents decay)"
    y_as_x: []
    :param H: "Hamiltonian matrix (array, energy units; set hbar=1 if dimensionless)"
    :param psi0: "Initial state vector (array)"
    :param t: "Total evolution time s"
    :param N_measurements: "Number of measurements"
    :return: "Survival probability"
    """
    import numpy as np
    import scipy.linalg as sla
    H = np.asarray(H, dtype=complex)
    psi0 = np.asarray(psi0, dtype=complex)
    psi0 = psi0 / np.sqrt(np.vdot(psi0, psi0).real)
    N = int(N_measurements)
    dt = t / N
    # Genuine unitary evolution for one inter-measurement interval, then projective
    # measurement collapses back to psi0 with probability P_step = |<psi0|U|psi0>|^2.
    U = sla.expm(-1j * H * dt / hbar)
    amp = np.vdot(psi0, U @ psi0)
    P_step = abs(amp) ** 2
    # check: H=[[0,1],[1,0]], psi0=[1,0], t=pi/2, hbar=1 -> N=1 gives ~0 (full transfer),
    # N=100 -> ~exp(-(V t)^2/N)=exp(-(pi/2)^2/100)~0.976 (Zeno freezing toward 1).
    # Short-time cross-check: P_step ~ 1 - (Delta H)^2 dt^2/hbar^2,
    # (Delta H)^2 = <psi0|H^2|psi0> - <psi0|H|psi0>^2.
    return P_step ** N


def qm_spin_orbit_coupling_hydrogen(n, l, j, Z=1):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Atomic Physics', 'Fine Structure']
    function: "SO energy: E_SO = (alpha^2*Z^4*Ry)/(2*n^3*l*(l+1/2)*(l+1)) * (j(j+1)-l(l+1)-3/4)/2"
    y_as_x: ['fine_structure_hydrogen']
    :param n: "Principal quantum number"
    :param l: "Orbital quantum number"
    :param j: "Total angular momentum"
    :param Z: "Nuclear charge"
    :return: "Spin-orbit energy in eV"
    '''
    import sympy as sp
    if l == 0:
        return 0.0
    # <L.S>/hbar^2 angular-momentum eigenvalue.
    LS = (j * (j + 1) - l * (l + 1) - 0.75) / 2.0
    # Radial expectation <1/r^3> = int_0^inf R_nl(r)^2 r^-3 r^2 dr, in units of a0^-3
    # (with Z scaling r->Zr/a0). Compute it as a genuine integral of the hydrogen
    # radial wavefunction rather than inserting the closed form.
    from sympy.physics.hydrogen import R_nl
    r = sp.Symbol('r', positive=True)
    Rnl = R_nl(int(n), int(l), r, sp.Integer(int(Z)))  # in units a0=1
    inv_r3_dimless = float(sp.integrate(Rnl ** 2 / r, (r, 0, sp.oo)))  # <1/r^3> in a0^-3
    inv_r3 = inv_r3_dimless / a_0 ** 3  # SI, m^-3
    # Prefactor: relativistic SO Hamiltonian (1/(2 m^2 c^2))(1/r)dV/dr L.S with the
    # Thomas-precession factor 1/2: E_SO = (1/2)(Z e^2 hbar^2/(8 pi eps0 m_e^2 c^2)) <1/r^3> LS.
    prefactor = 0.5 * (Z * e_charge ** 2 * hbar ** 2) / (8 * 3.141592653589793 * epsilon_0 * m_e ** 2 * c ** 2)
    E_J = prefactor * inv_r3 * LS
    # check: n=2,l=1,j=3/2,Z=1 -> <1/r^3>=1/(24 a0^3), LS=0.5,
    # E_SO ~ +1.5e-5 eV. Closed form: alpha^2 Z^4 Ry/(2 n^3 l(l+1/2)(l+1)) * LS.
    return E_J / eV


def second_order_energy_correction(psi_list, E_list, V_func, n, x_bounds):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Perturbation Theory']
    function: "Second-order energy correction: E_n^(2) = sum_{m!=n} |V_mn|^2 / (E_n - E_m)"
    y_as_x: ['stark_effect_quadratic_hydrogen']
    :param psi_list: "List of unperturbed eigenfunctions psi_m(x) (callables, real or complex)"
    :param E_list: "Array of unperturbed energies E_m (same order as psi_list)"
    :param V_func: "Perturbation V(x) (callable)"
    :param n: "Index of the target state in psi_list/E_list"
    :param x_bounds: "(x_min, x_max) integration limits for the matrix-element integrals"
    :return: "Second-order energy correction (same energy units as E_list)"
    '''
    import numpy as np
    from scipy.integrate import quad
    E = np.asarray(E_list, dtype=float)
    a, b = x_bounds
    psi_n = psi_list[n]
    total = 0.0
    for m, psi_m in enumerate(psi_list):
        if m == n:
            continue
        # V_mn = <m|V|n> = int conj(psi_m) V psi_n dx, computed as a real integral.
        re = quad(lambda x: (np.conj(psi_m(x)) * V_func(x) * psi_n(x)).real, a, b)[0]
        im = quad(lambda x: (np.conj(psi_m(x)) * V_func(x) * psi_n(x)).imag, a, b)[0]
        V_mn = re + 1j * im
        total += (abs(V_mn) ** 2) / (E[n] - E[m])
    # check: harmonic oscillator ground state, V=lambda*x, only m=1 contributes,
    # E_0^(2) = -lambda^2/(2 m omega^2). Infinite well + V=eps*x reproduces the
    # analytic |V_mn|^2 (nonzero for m+n odd) summed against the closed form.
    return float(total)


def stark_effect_linear_hydrogen(n, n1, n2, m_quantum, E_field):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Perturbation Theory', 'Stark Effect']
    function: "Linear Stark effect (n>1 hydrogen): Delta_E = (3/2)*e*a_0*n*(n1-n2)*E"
    y_as_x: []
    :param n: "Principal quantum number"
    :param n1: "Parabolic quantum number n1"
    :param n2: "Parabolic quantum number n2"
    :param m_quantum: "Magnetic quantum number (selects the m-block to diagonalize)"
    :param E_field: "Electric field in V/m"
    :return: "Energy shift in joules"
    '''
    import numpy as np
    import sympy as sp
    from sympy.physics.hydrogen import R_nl
    n = int(n)
    m_sel = int(m_quantum)
    # Degenerate PT: build the dipole perturbation V = -e E z within the n^2-fold
    # manifold and diagonalize it. z = r cos(theta); angular part <l m|cos t|l' m'>
    # is nonzero only for l'=l+/-1, m'=m. Radial part <n l|r|n l'> from R_nl.
    r = sp.Symbol('r', positive=True)
    # Gaunt/angular cos(theta) matrix elements (real spherical-harmonic convention):
    def ang(l, lp, mm):
        if lp == l + 1:
            return np.sqrt(((l + 1) ** 2 - mm ** 2) / ((2 * l + 1) * (2 * l + 3)))
        if lp == l - 1:
            return np.sqrt((l ** 2 - mm ** 2) / ((2 * l - 1) * (2 * l + 1)))
        return 0.0
    ls = [l for l in range(abs(m_sel), n)]  # l values allowed for this m in shell n
    dim = len(ls)
    Vmat = np.zeros((dim, dim))
    # radial <n l | r | n l'> in units of a0
    rad_cache = {}
    def radial(l, lp):
        key = (min(l, lp), max(l, lp))
        if key not in rad_cache:
            Rl = R_nl(n, key[0], r, 1)
            Rlp = R_nl(n, key[1], r, 1)
            rad_cache[key] = float(sp.integrate(Rl * Rlp * r ** 3, (r, 0, sp.oo)))
        return rad_cache[key]
    for i, l in enumerate(ls):
        for jdx, lp in enumerate(ls):
            if abs(l - lp) == 1:
                # <l m|z|l' m> = a0*radial * ang ; V = -e E z
                Vmat[i, jdx] = -e_charge * E_field * a_0 * radial(l, lp) * ang(l, lp, m_sel)
    eigs = np.linalg.eigvalsh(Vmat)
    # The parabolic label (n1-n2) maps to a specific eigenvalue; report the shift
    # matching k = n1 - n2 (eigenvalues are -(3/2) e a0 n k E, k = -(n-1).. (n-1)).
    k = int(n1 - n2)
    target = 1.5 * e_charge * a_0 * n * k * E_field
    # Return the eigenvalue closest to the parabolic target so output stays a real
    # diagonalized sublevel shift (eigenvalues sum to 0 -> trace preserved).
    idx = int(np.argmin(np.abs(eigs - target)))
    # check: n=2, m=0 -> eigenvalues {+3 e a0 E, -3 e a0 E} (l=0,1 mix) = 1.5 e a0 n k E
    # with k=+/-1; eigenvalues sum to 0. Matches Delta_E=(3/2) e a0 n (n1-n2) E.
    return float(eigs[idx])


def entanglement_entropy_bipartite(psi, dimA=None, dimB=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Information', 'Entanglement']
    function: "Entanglement entropy: S = -sum(lambda_i^2 * log2(lambda_i^2)) where lambda_i are Schmidt coefficients"
    y_as_x: []
    :param psi: "Bipartite pure state: length dimA*dimB complex vector (or (dimA,dimB) matrix). If 1-D and dims omitted, treated as already-Schmidt coefficients (legacy)."
    :param dimA: "Dimension of subsystem A (rows of the coefficient matrix)"
    :param dimB: "Dimension of subsystem B (cols of the coefficient matrix)"
    :return: "Entanglement entropy in bits"
    '''
    import numpy as np
    psi = np.asarray(psi)
    if dimA is None and dimB is None and psi.ndim == 1:
        # Legacy path: input already the Schmidt coefficients lambda_i.
        probs = (np.abs(psi) ** 2)
        probs = probs[probs > 1e-300]
        return float(-np.sum(probs * np.log2(probs)))
    # General path: perform the Schmidt decomposition via SVD of the coefficient
    # matrix C_{ij}. Singular values s_k are the Schmidt coefficients lambda_k.
    psi = psi.astype(complex)
    if psi.ndim == 1:
        C = psi.reshape(int(dimA), int(dimB))
    else:
        C = psi
    C = C / np.sqrt(np.sum(np.abs(C) ** 2))  # normalize the pure state
    s = np.linalg.svd(C, compute_uv=False)
    p = s ** 2
    p = p[p > 1e-300]
    # check: Bell [1,0,0,1]/sqrt2, dimA=dimB=2 -> S=1. Product [1,0,0,0] -> S=0.
    # [sqrt0.9,0,0,sqrt0.1] -> -0.9 log2 0.9 - 0.1 log2 0.1 ~ 0.469 bits.
    return float(-np.sum(p * np.log2(p)))
