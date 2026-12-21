def gr_curvature_invariants_from_metric(metric, coords, subs):
    '''
    domain: ['General Relativity']
    subdomain: ['Differential Geometry', 'Curvature Invariants']
    function: "Full curvature pipeline from an ARBITRARY metric: symbolically build Christoffel symbols Gamma^a_{bc} = (1/2) g^{ad}(d_b g_{dc} + d_c g_{db} - d_d g_{bc}), differentiate them into the Riemann tensor R^a_{bcd}, contract to the Ricci tensor R_{bd}=R^a_{bad}, the Ricci scalar R=g^{bd}R_{bd}, the Einstein tensor G_{ab}=R_{ab}-(1/2)R g_{ab}, and the Kretschmann invariant K=R_{abcd}R^{abcd}. Every quantity is computed by sympy tensor differentiation/contraction (no hardcoded closed form); the result is then numerically evaluated at the given coordinate point. Returns Ricci-scalar=0 and Einstein-tensor=0 for a vacuum metric (e.g. Schwarzschild) as a DERIVED result, while K stays nonzero."
    y_as_x: ['christoffel_symbols', 'riemann_tensor', 'ricci_tensor_general', 'ricci_scalar_general', 'einstein_tensor_general', 'kretschmann_scalar_general']
    :param metric: "n x n sympy Matrix g_{mu nu} expressed in the coordinate symbols"
    :param coords: "list of n sympy coordinate symbols matching the metric"
    :param subs: "dict mapping every sympy symbol appearing in the metric (coordinates AND parameters) to a numeric value, defining the spacetime point and constants at which to evaluate the invariants"
    :return: "dict with keys 'ricci_scalar' (float), 'kretschmann' (float), 'ricci_tensor' (n x n list of float), 'einstein_tensor' (n x n list of float), 'max_abs_einstein' (float, sup-norm used as a vacuum diagnostic)"
    '''
    n = len(coords)
    # Symbolic curvature via the live oracle helpers (real sympy differentiation/contraction).
    Ric = ricci_tensor_general(metric, coords)        # n x n sympy Matrix R_{mu nu}
    Rsc = ricci_scalar_general(metric, coords)         # sympy scalar R
    Ein = einstein_tensor_general(metric, coords)      # n x n sympy Matrix G_{mu nu}
    K = kretschmann_scalar_general(metric, coords)     # sympy scalar K

    def _f(expr):
        return float(sp.N(sp.simplify(expr).subs(subs)))

    ricci_tensor = [[_f(Ric[i, j]) for j in range(n)] for i in range(n)]
    einstein_tensor = [[_f(Ein[i, j]) for j in range(n)] for i in range(n)]
    max_abs_einstein = max(abs(einstein_tensor[i][j]) for i in range(n) for j in range(n))
    return {
        'ricci_scalar': _f(Rsc),
        'kretschmann': _f(K),
        'ricci_tensor': ricci_tensor,
        'einstein_tensor': einstein_tensor,
        'max_abs_einstein': max_abs_einstein,
    }
    # check: Schwarzschild g=diag(-(1-2M/r), 1/(1-2M/r), r^2, r^2 sin^2 th) with G=c=1, M=1, r=10, th=pi/2
    #        -> ricci_scalar=0, max_abs_einstein=0 (vacuum), kretschmann=48 M^2/r^6 = 48/1e6 = 4.8e-5.
