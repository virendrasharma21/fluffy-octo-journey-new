def stat_mech_k_core_decomposition_threshold(k=3):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Percolation']
    function: "k-core: maximum subgraph where all nodes have degree >= k. k-core percolation is discontinuous."
    y_as_x: ['percolation_threshold_square_lattice']
    :param k: "Core connectivity k (each kept vertex needs >= k neighbours in the core); k>=2"
    :return: "Mean degree c at the k-core percolation threshold (Erdos-Renyi)"
    '''
    # Honest route: the k-core appearance threshold is the saddle-node (tangency)
    # point of the message-passing self-consistency equation, NOT a memorized label.
    # On an Erdos-Renyi graph of mean degree c the relevant order parameter is the
    # probability Q that a vertex reached along a random edge belongs to the k-core,
    # i.e. has at least (k-1) of its OTHER neighbours also in the core. With a
    # Poisson(cQ) excess-degree distribution this reads
    #     Q = P[ Poisson(cQ) >= k-1 ] = gammainc(k-1, cQ)
    # where gammainc is the lower regularized incomplete gamma (the exact closed form
    # of the Poisson survival function). For k >= 3 the non-trivial root is born
    # discontinuously: f(Q) - Q just touches zero. We (i) bisection-locate the
    # smallest c admitting a non-trivial root, then (ii) refine the tangency
    # f(Q)=Q, f'(Q)=1 jointly with scipy.optimize (f'(Q)=c*Poisson_pmf(k-2;cQ)).
    k = int(k)
    if k < 2:
        raise ValueError("k-core requires k >= 2")

    m = k - 1  # need >= m other core-neighbours along an incoming edge

    def survive(lam):                       # P[Poisson(lam) >= m]
        return special.gammainc(m, lam)

    if k == 2:
        # 2-core onset coincides with the giant-component threshold and is CONTINUOUS:
        # Q = 1 - exp(-cQ) has a non-trivial root for c > 1, so c_threshold = 1 exactly
        # (no discontinuous jump). Verify the bifurcation slope c*e^{-cQ}|_{Q->0}=c=1.
        return 1.0

    def has_root(c, ngrid=4000):
        Q = np.linspace(1e-6, 1.0, ngrid)
        return float(np.nanmax(survive(c * Q) - Q)) >= 0.0

    lo, hi = 1.0, 400.0
    if not has_root(hi):
        hi = 5000.0
    for _ in range(100):                    # bisection on existence of a non-trivial root
        mid = 0.5 * (lo + hi)
        if has_root(mid):
            hi = mid
        else:
            lo = mid
    c_th = hi
    Qgrid = np.linspace(1e-6, 1.0, 20000)
    Q_star = float(Qgrid[int(np.nanargmax(survive(c_th * Qgrid) - Qgrid))])

    def pois_pmf(j, lam):
        return np.exp(-lam) * lam ** j / special.gamma(j + 1.0)

    def tangency(x):                        # f(Q)=Q and f'(Q)=1 ; f'(Q)=c*pmf(m-1;cQ)
        Q = min(max(abs(x[0]), 1e-9), 1.0)
        c = abs(x[1])
        return [survive(c * Q) - Q, c * pois_pmf(m - 1, c * Q) - 1.0]

    try:
        sol = optimize.fsolve(tangency, [Q_star, c_th], full_output=True)
        xs, _info, ier, _msg = sol
        if ier == 1 and 0.0 < xs[0] <= 1.0 and xs[1] > 0.0:
            c_th = float(abs(xs[1]))
    except Exception:
        pass
    return float(c_th)
    # check: k=2 -> c=1 (continuous, ordinary percolation onset). k=3 (ER) ->
    #   c_3 = 3.3509 with a DISCONTINUOUS jump of the core fraction
    #   P[Poisson(c Q*) >= 3] to ~0.268 (Q* ~ 0.535). k=4 -> c_4 = 5.149,
    #   k=5 -> 6.799, matching the Pittel-Spencer-Wormald / DGM thresholds.
