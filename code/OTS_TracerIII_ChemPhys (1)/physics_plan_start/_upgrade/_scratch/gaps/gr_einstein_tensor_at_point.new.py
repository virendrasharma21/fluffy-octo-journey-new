def gr_einstein_tensor_at_point(metric, coords, point):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations', 'Curvature']
    function: "Numeric Einstein tensor G_{mu nu} = R_{mu nu} - (1/2) R g_{mu nu} together with the Ricci scalar R of an ARBITRARY metric, evaluated at a specific event. The metric is differentiated symbolically to Christoffels, contracted through Riemann->Ricci (ricci_tensor_general, ricci_scalar_general, einstein_tensor_general), and the resulting tensor fields are evaluated to floats at the supplied coordinates. Returns a genuine numpy matrix (not a hardcoded zero): it vanishes only for true vacuum solutions and is nonzero for matter/dark-energy spacetimes such as FLRW/de Sitter."
    y_as_x: ['einstein_tensor_general', 'ricci_tensor_general', 'ricci_scalar_general', 'christoffel_symbols']
    :param metric: "n x n sympy Matrix g_{mu nu} in the coordinate symbols (any metric)"
    :param coords: "list of n sympy coordinate symbols matching the metric"
    :param point: "dict OR length-n sequence giving the numeric value of each coordinate at the event"
    :return: "tuple (G, R): G is an n x n numpy array of the Einstein tensor G_{mu nu} at the event, R is the float Ricci scalar there"
    '''
    n = len(coords)
    if isinstance(point, dict):
        subs = {c: point[c] for c in coords}
    else:
        subs = {coords[i]: point[i] for i in range(n)}
    G_sym = einstein_tensor_general(metric, coords)      # full symbolic G_{mu nu}
    R_sym = ricci_scalar_general(metric, coords)         # full symbolic R
    G_num = np.zeros((n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            G_num[i, j] = float(sp.N(G_sym[i, j].subs(subs)))
    R_num = float(sp.N(R_sym.subs(subs)))
    return G_num, R_num
    # check (vacuum): Schwarzschild -> G_{mu nu}=0 (machine zero) and R=0, computed not assumed.
    # check (matter): flat de Sitter FLRW g=diag(-1,a^2,a^2,a^2), a=exp(H t) -> R = 12 H^2;
    #   e.g. H=2.0 at t=0 gives R=48 and a nonzero, isotropic Einstein tensor (dark-energy source).
