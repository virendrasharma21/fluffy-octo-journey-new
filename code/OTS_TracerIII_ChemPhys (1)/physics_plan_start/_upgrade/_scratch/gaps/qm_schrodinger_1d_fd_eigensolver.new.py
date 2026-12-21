def qm_schrodinger_1d_fd_eigensolver(potential, x_min, x_max, n_levels=6,
                                     n_grid=2001, mass=None, return_states=False):
    """
    domain: ['Quantum Physics', 'Computational Physics']
    subdomain: ['Schrodinger Equation', 'Bound States', 'Numerical Diagonalization']
    function: "Bound-state spectrum E_n (and optionally eigenfunctions psi_n) of the 1D time-independent Schrodinger equation -(hbar^2/2m) psi'' + V(x) psi = E psi for an ARBITRARY potential V(x), obtained by discretizing the Hamiltonian on a uniform grid with the 3-point second-difference stencil and diagonalizing the resulting symmetric tridiagonal matrix with scipy.linalg.eigh_tridiagonal. Dirichlet (hard-wall) boundary conditions are imposed at x_min and x_max (psi=0), so the domain must enclose the classically forbidden tails. The kinetic operator is T_ii = hbar^2/(m*dx^2), T_{i,i+-1} = -hbar^2/(2 m dx^2); the potential adds V(x_i) to the diagonal. This is the workhorse for potentials with no closed-form spectrum (double well, Morse, anharmonic x^4, periodic/Kronig-Penney, asymmetric wells). Eigenvalues are returned in joules, sorted ascending; eigenvectors (if requested) are L2-normalized so that integral |psi|^2 dx = 1."
    y_as_x: []
    :param potential: "Callable V(x) returning the potential energy in joules for a position x in metres (any Python/numpy-evaluable function: double well, Morse, anharmonic, periodic, ...)"
    :param x_min: "Left boundary of the computational domain in metres (psi=0 enforced here)"
    :param x_max: "Right boundary of the computational domain in metres (psi=0 enforced here)"
    :param n_levels: "Number of lowest eigenstates to return (default 6)"
    :param n_grid: "Total number of grid points including the two boundary nodes (default 2001)"
    :param mass: "Particle (or effective) mass in kg; defaults to the electron mass m_e when None"
    :param return_states: "If True, return (energies, psi, x) with the normalized eigenfunctions; if False (default) return only the energies array"
    :return: "numpy array of the n_levels lowest energies in joules (ascending); or the tuple (energies[J], psi[n_grid,n_levels], x[m]) if return_states=True"
    """
    import numpy as np
    from scipy.linalg import eigh_tridiagonal

    m_eff = m_e if mass is None else float(mass)
    x = np.linspace(float(x_min), float(x_max), int(n_grid))
    dx = x[1] - x[0]

    # Interior nodes only (boundary nodes carry the Dirichlet psi = 0 condition).
    x_int = x[1:-1]
    V_int = np.array([float(potential(xi)) for xi in x_int], dtype=float)

    # Symmetric tridiagonal Hamiltonian from the 3-point Laplacian stencil:
    #   -(hbar^2/2m) (psi_{i-1} - 2 psi_i + psi_{i+1})/dx^2 + V_i psi_i = E psi_i
    kin = hbar ** 2 / (2.0 * m_eff * dx ** 2)
    main_diag = 2.0 * kin + V_int
    off_diag = -kin * np.ones(len(V_int) - 1)

    n_want = min(int(n_levels), len(V_int))
    evals, evecs = eigh_tridiagonal(
        main_diag, off_diag, select='i', select_range=(0, n_want - 1)
    )

    if not return_states:
        return np.asarray(evals, dtype=float)

    # Re-embed interior eigenvectors onto the full grid and L2-normalize.
    psi = np.zeros((int(n_grid), n_want), dtype=float)
    for k in range(n_want):
        col = np.zeros(int(n_grid))
        col[1:-1] = evecs[:, k]
        norm = np.sqrt(np.trapezoid(col ** 2, x))
        if norm > 0:
            col = col / norm
        # Fix global sign so the first significant lobe is positive (reproducibility).
        imax = int(np.argmax(np.abs(col)))
        if col[imax] < 0:
            col = -col
        psi[:, k] = col
    return np.asarray(evals, dtype=float), psi, x
    # check: harmonic V(x)=0.5*m_e*w^2*x^2 with w=1e15 on +-10*x0 (x0=sqrt(hbar/(m_e w)))
    #        reproduces E_n = hbar*w*(n+1/2) to ~1e-6 relative. Infinite square well V=0 on
    #        [0,L] (L=1nm) reproduces E_n = n^2 pi^2 hbar^2/(2 m_e L^2) to ~1e-6. A symmetric
    #        double well V=V0((x/a)^2-1)^2 yields near-degenerate tunneling doublets (E0~E1).
