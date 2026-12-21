def normal_mode_two_masses(k1, k2, k_coupling, m1, m2, K_matrix=None, M_matrix=None):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Normal Modes']
    function: "Normal-mode frequencies of coupled linear oscillators by solving the generalized symmetric eigenproblem K v = omega^2 M v via scipy.linalg.eigh. For the default two-mass three-spring chain (wall-m1-m2-wall) the stiffness K=[[k1+kc,-kc],[-kc,k2+kc]] and mass M=diag(m1,m2) are assembled from the scalar args; passing K_matrix and M_matrix solves the general N-DOF problem instead."
    y_as_x: []
    :param k1: "Spring 1 (wall to mass 1) in N/m"
    :param k2: "Spring 2 (wall to mass 2) in N/m"
    :param k_coupling: "Coupling spring (mass 1 to mass 2) in N/m"
    :param m1: "Mass 1 in kg"
    :param m2: "Mass 2 in kg"
    :param K_matrix: "Optional NxN stiffness matrix (numpy array); if given with M_matrix, solves the general generalized eigenproblem and the scalar args are ignored"
    :param M_matrix: "Optional NxN (usually diagonal) mass matrix (numpy array); paired with K_matrix"
    :return: "Sorted numpy array of normal-mode angular frequencies in rad/s (ascending)"
    '''
    from scipy import linalg
    if K_matrix is not None and M_matrix is not None:
        K = np.asarray(K_matrix, dtype=float)
        M = np.asarray(M_matrix, dtype=float)
    else:
        # Assemble the 2-DOF stiffness / mass matrices from the spring/mass scalars.
        K = np.array([[k1 + k_coupling, -k_coupling],
                      [-k_coupling,     k2 + k_coupling]], dtype=float)
        M = np.array([[m1, 0.0],
                      [0.0, m2]], dtype=float)
    # Generalized symmetric-definite eigenproblem K v = omega^2 M v.
    eigvals = linalg.eigh(K, M, eigvals_only=True)
    eigvals = np.clip(eigvals, 0.0, None)          # guard tiny negative round-off
    return np.sort(np.sqrt(eigvals))
    # check: k1=k2=1, kc=0.5, m1=m2=1 -> A=B=1.5, C=0.25 => omega^2={1,2}
    #        => [1.0, sqrt(2)] (1.41421356). Closed-form cross-check:
    #        A=(k1+kc)/m1; B=(k2+kc)/m2; C=kc^2/(m1*m2); avg=(A+B)/2;
    #        diff=sqrt((A-B)^2/4 + C); omega = sqrt(avg -/+ diff).
    #        Symmetric-coupling limit: omega_low=sqrt(k/m)=1,
    #        omega_high=sqrt((k+2*kc)/m)=sqrt(2).


def phase_space_volume_element(samples_q=None, samples_p=None, dHdq=None, dHdp=None, t=0.0):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Phase Space']
    function: "Phase-space volume Gamma = integral of prod_i dq_i dp_i, computed as the volume of the convex hull (scipy.spatial.ConvexHull) of an ensemble of (q,p) points, optionally evolved for a time t under Hamilton's equations dq/dt=dH/dp, dp/dt=-dH/dq via scipy.integrate.solve_ivp. Liouville's theorem states this volume is invariant under the Hamiltonian flow; comparing the value at t to the value at 0 verifies it numerically. Defaults to a unit-area disk under the harmonic-oscillator Hamiltonian H=(p^2+q^2)/2."
    y_as_x: ['liouville_phase_space_density']
    :param samples_q: "Array of generalized coordinates; shape (N_points,) for 1 DOF or (N_points, dof). Defaults to a 1-DOF area-1 disk boundary."
    :param samples_p: "Array of conjugate momenta, same shape as samples_q. Defaults paired with samples_q."
    :param dHdq: "Callable dHdq(q, p) -> partial H / partial q (same shape as q). Defaults to harmonic oscillator: q."
    :param dHdp: "Callable dHdp(q, p) -> partial H / partial p (same shape as p). Defaults to harmonic oscillator: p."
    :param t: "Evolution time in the Hamiltonian flow before the volume is measured (0 -> initial volume)."
    :return: "Phase-space volume (area for 1 DOF) of the ensemble after evolving for time t, as a float."
    '''
    from scipy.spatial import ConvexHull
    # --- default ensemble: boundary of an area-1 disk in (q, p), 1 DOF ---
    if samples_q is None or samples_p is None:
        r = 1.0 / np.sqrt(np.pi)                       # area = pi r^2 = 1
        ang = np.linspace(0.0, 2.0 * np.pi, 2000, endpoint=False)
        samples_q = r * np.cos(ang)
        samples_p = r * np.sin(ang)
    q0 = np.asarray(samples_q, dtype=float)
    p0 = np.asarray(samples_p, dtype=float)
    if q0.ndim == 1:
        q0 = q0[:, None]
        p0 = p0[:, None]
    n_pts, dof = q0.shape

    # --- default Hamiltonian gradients: harmonic oscillator H = (p^2 + q^2)/2 ---
    if dHdq is None:
        dHdq = lambda q, p: q
    if dHdp is None:
        dHdp = lambda q, p: p

    def _hull_volume(q, p):
        pts = np.hstack([q, p])                        # (N, 2*dof)
        return float(ConvexHull(pts).volume)

    if t == 0.0:
        return _hull_volume(q0, p0)

    # --- evolve every ensemble point under Hamilton's equations ---
    def rhs(_t, y):
        q = y[: n_pts * dof].reshape(n_pts, dof)
        p = y[n_pts * dof:].reshape(n_pts, dof)
        dq = dHdp(q, p)
        dp = -dHdq(q, p)
        return np.concatenate([np.ravel(dq), np.ravel(dp)])

    y0 = np.concatenate([np.ravel(q0), np.ravel(p0)])
    sol = integrate.solve_ivp(rhs, (0.0, float(t)), y0, rtol=1e-9, atol=1e-12,
                              dense_output=False, method="RK45")
    yf = sol.y[:, -1]
    qf = yf[: n_pts * dof].reshape(n_pts, dof)
    pf = yf[n_pts * dof:].reshape(n_pts, dof)
    return _hull_volume(qf, pf)
    # check: default unit-area disk, harmonic oscillator, t=0 -> ~1.0 (pi r^2),
    #        and t = pi/2 (quarter rotation) -> still ~1.0 (Liouville).
    #        Inscribed-polygon area error for n=2000 boundary pts ~1.6e-6.
    #        |Gamma(t) - Gamma(0)| < 1e-3 confirms Liouville invariance.
