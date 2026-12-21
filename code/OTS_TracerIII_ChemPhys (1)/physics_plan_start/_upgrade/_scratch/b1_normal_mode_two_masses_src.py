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
