def gr_kretschmann_invariant_at_point(metric, coords, point):
    '''
    domain: ['General Relativity']
    subdomain: ['Curvature Invariants', 'Kretschmann Scalar']
    function: "Numeric Kretschmann tidal-curvature invariant K = R_{abcd} R^{abcd} of an ARBITRARY metric, evaluated at a specific spacetime event. The full rank-4 Riemann tensor is built from the metric by symbolic differentiation of the Christoffel symbols (christoffel_symbols -> riemann_tensor), the first index is lowered with g and all four raised on the second copy with g^{-1} (kretschmann_scalar_general), and the resulting scalar field is evaluated to a float at the given coordinates. K stays nonzero in vacuum (where the Ricci scalar vanishes), so it is the honest measure of true tidal curvature near a black hole."
    y_as_x: ['kretschmann_scalar_general', 'riemann_tensor', 'christoffel_symbols']
    :param metric: "n x n sympy Matrix g_{ij} expressed in the coordinate symbols (any metric)"
    :param coords: "list of n sympy coordinate symbols matching the metric"
    :param point: "dict OR length-n sequence giving the numeric value of each coordinate at the evaluation event"
    :return: "float value of the Kretschmann scalar K = R_{abcd}R^{abcd} (units 1/length^4) at that event"
    '''
    n = len(coords)
    # Symbolic curvature invariant field K(coords) from the metric (real tensor calculus).
    K_expr = kretschmann_scalar_general(metric, coords)
    # Build the substitution map for the evaluation event.
    if isinstance(point, dict):
        subs = {c: point[c] for c in coords}
    else:
        subs = {coords[i]: point[i] for i in range(n)}
    return float(sp.N(K_expr.subs(subs)))
    # check: Schwarzschild g=diag(-(1-rs/r),1/(1-rs/r),r^2,r^2 sin^2 th), rs=2GM/c^2.
    #        K(r)=48*(GM/c^2)^2/r^6 = 12*rs^2/r^6 (vacuum, Ricci=0 but tidal curvature nonzero).
    #        For M=M_sun, r=10*rs, theta=pi/2: K = 12*rs^2/(10*rs)^6 = 12/(1e6*rs^4).
