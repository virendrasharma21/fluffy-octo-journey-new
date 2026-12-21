def renormalization_group_flow(beta_callable, g0, l_max, n=500):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Renormalization Group']
    function: "RG flow: dg/d(ln b) = beta(g). Fixed point at beta(g*) = 0."
    y_as_x: ['rg_beta_function_phi4']
    :param beta_callable: "Beta function as a callable beta(g) -> dg/d(ln b)"
    :param g0: "Initial coupling g(l=0) (l = ln b)"
    :param l_max: "Maximum RG 'time' l = ln(b) to integrate to"
    :param n: "Number of output samples along the trajectory (default 500)"
    :return: "Dict with l (array), g (trajectory array), fixed_points (array), eigenvalues (d beta/dg at each fixed point), g_final"
    '''
    # Integrate the RG flow ODE dg/dl = beta(g) with l = ln(b) instead of
    # returning the beta value unchanged. From the trajectory we extract the
    # fixed points beta(g*)=0 and the linearized eigenvalue (critical exponent)
    # y = d beta/dg|_{g*} that sets whether a direction is relevant (y>0) or
    # irrelevant (y<0). For phi^4 beta(g) = -eps g + 3 g^2/(16 pi^2) this
    # recovers the Wilson-Fisher fixed point g* = 16 pi^2 eps/3 with y = +eps.
    l_grid = np.linspace(0.0, l_max, n)
    sol = integrate.solve_ivp(
        lambda l, g: beta_callable(g[0]),
        (0.0, l_max), [float(g0)], t_eval=l_grid,
        rtol=1e-9, atol=1e-12, dense_output=True,
    )
    g_traj = sol.y[0]

    # Locate fixed points beta(g*)=0 by scanning for sign changes of beta(g)
    # over a span generously bracketing the explored coupling range (so that
    # both IR-stable and UV-unstable fixed points are found even when the flow
    # only approaches one of them).
    g_lo = min(0.0, float(np.min(g_traj)), float(g0))
    g_hi = max(0.0, float(np.max(g_traj)), float(g0))
    margin = max(10.0, 3.0 * (g_hi - g_lo), 3.0 * abs(float(g0)))
    span_lo = g_lo - margin
    span_hi = g_hi + margin
    scan = np.linspace(span_lo, span_hi, 4001)
    bvals = np.array([beta_callable(gi) for gi in scan])
    fixed_points = []
    for i in range(len(scan) - 1):
        b0, b1 = bvals[i], bvals[i + 1]
        if b0 == 0.0:
            fixed_points.append(float(scan[i]))
        elif b0 * b1 < 0.0:
            root = optimize.brentq(lambda g: beta_callable(g), scan[i], scan[i + 1])
            fixed_points.append(float(root))
    # de-duplicate nearby roots
    fp = []
    for r in sorted(fixed_points):
        if not fp or abs(r - fp[-1]) > 1e-6:
            fp.append(r)
    fixed_points = np.array(fp)

    # Critical exponent / stability eigenvalue y = d beta/dg at each fixed point
    # via central finite difference.
    eig = []
    for gs in fixed_points:
        dg = 1e-6 * max(1.0, abs(gs))
        eig.append((beta_callable(gs + dg) - beta_callable(gs - dg)) / (2.0 * dg))
    eigenvalues = np.array(eig)

    return {
        "l": l_grid,
        "g": g_traj,
        "fixed_points": fixed_points,
        "eigenvalues": eigenvalues,
        "g_final": float(g_traj[-1]),
    }
    # check: beta(g)=-0.1*g+3*g^2/(16 pi^2), g0=1, l_max=200 ->
    #   fixed points {0, g*=16 pi^2*0.1/3 = 5.2638}; eigenvalue d beta/dg = +0.1
    #   (=+eps, relevant) at g* and -0.1 at the Gaussian point g=0. With this
    #   l=ln(b) (IR) convention g* is UV-repulsive, so forward flow from g0=1
    #   (below g*) runs to g=0; flow started just above g* runs to +inf.
