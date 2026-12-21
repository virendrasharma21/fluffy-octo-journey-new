"""Oracle-ready GR tensor-calculus helpers (verified backbone -> appended to the
oracle as callable functions). Standalone imports here are for extraction/test
only; inside the oracle they use the module globals np and sp (sympy)."""
import numpy as np
import sympy as sp


def christoffel_symbols(metric, coords):
    '''
    domain: ['General Relativity']
    subdomain: ['Differential Geometry', 'Connection']
    function: "Christoffel symbols of the second kind from a metric: Gamma^l_{ij} = (1/2) g^{lm}(d_i g_{mj} + d_j g_{mi} - d_m g_{ij}), computed by symbolic differentiation of the metric (sympy)."
    y_as_x: ['riemann_tensor', 'geodesic_equation']
    :param metric: "n x n sympy Matrix g_{ij} expressed in the coordinate symbols"
    :param coords: "list of n sympy coordinate symbols"
    :return: "nested list Gamma[l][i][j] of sympy expressions (connection coefficients)"
    '''
    n = len(coords)
    ginv = metric.inv()
    Gamma = [[[sp.S(0)] * n for _ in range(n)] for _ in range(n)]
    for l in range(n):
        for i in range(n):
            for j in range(n):
                s = sp.S(0)
                for mm in range(n):
                    if ginv[l, mm] == 0:
                        continue
                    s += ginv[l, mm] * (sp.diff(metric[mm, j], coords[i])
                                        + sp.diff(metric[mm, i], coords[j])
                                        - sp.diff(metric[i, j], coords[mm]))
                Gamma[l][i][j] = sp.simplify(s / 2)
    return Gamma
    # check: 2-sphere diag(a^2, a^2 sin^2 th) -> Gamma^th_{phph}=-sin th cos th, Gamma^ph_{thph}=cot th


def riemann_tensor(metric, coords):
    '''
    domain: ['General Relativity']
    subdomain: ['Curvature', 'Riemann Tensor']
    function: "Riemann curvature tensor R^rho_{sigma mu nu} = d_mu Gamma^rho_{nu sigma} - d_nu Gamma^rho_{mu sigma} + Gamma^rho_{mu l} Gamma^l_{nu sigma} - Gamma^rho_{nu l} Gamma^l_{mu sigma}, built from the metric via Christoffel symbols (sympy)."
    y_as_x: ['christoffel_symbols', 'ricci_tensor_general', 'kretschmann_scalar_general']
    :param metric: "n x n sympy Matrix g_{ij} in the coordinate symbols"
    :param coords: "list of n sympy coordinate symbols"
    :return: "nested list R[rho][sigma][mu][nu] of sympy expressions"
    '''
    n = len(coords)
    G = christoffel_symbols(metric, coords)
    R = [[[[sp.S(0)] * n for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for rho in range(n):
        for sig in range(n):
            for mu in range(n):
                for nu in range(n):
                    term = sp.diff(G[rho][nu][sig], coords[mu]) - sp.diff(G[rho][mu][sig], coords[nu])
                    for lam in range(n):
                        term += G[rho][mu][lam] * G[lam][nu][sig] - G[rho][nu][lam] * G[lam][mu][sig]
                    R[rho][sig][mu][nu] = sp.simplify(term)
    return R
    # check: Minkowski diag(-1,1,1,1) -> all components 0; 2-sphere -> R^th_{ph th ph}=sin^2 th


def ricci_tensor_general(metric, coords):
    '''
    domain: ['General Relativity']
    subdomain: ['Curvature', 'Ricci Tensor']
    function: "Ricci tensor R_{sigma nu} = R^rho_{sigma rho nu} (contraction of the Riemann tensor), computed from the metric (sympy)."
    y_as_x: ['riemann_tensor', 'ricci_scalar_general', 'einstein_tensor_general']
    :param metric: "n x n sympy Matrix g_{ij} in the coordinate symbols"
    :param coords: "list of n sympy coordinate symbols"
    :return: "n x n sympy Matrix R_{mu nu}"
    '''
    n = len(coords)
    R = riemann_tensor(metric, coords)
    Ric = sp.zeros(n)
    for sig in range(n):
        for nu in range(n):
            s = sp.S(0)
            for rho in range(n):
                s += R[rho][sig][rho][nu]
            Ric[sig, nu] = sp.simplify(s)
    return Ric
    # check: Schwarzschild -> zero matrix (vacuum); flat FLRW R_00 = -3 a''/a


def ricci_scalar_general(metric, coords):
    '''
    domain: ['General Relativity']
    subdomain: ['Curvature', 'Ricci Scalar']
    function: "Ricci scalar R = g^{mu nu} R_{mu nu}, the full trace of the Ricci tensor, computed from the metric via Christoffels->Riemann->Ricci (sympy). Returns 0 for any vacuum (Ricci-flat) metric as a DERIVED result."
    y_as_x: ['ricci_tensor_general', 'einstein_tensor_general']
    :param metric: "n x n sympy Matrix g_{ij} in the coordinate symbols"
    :param coords: "list of n sympy coordinate symbols"
    :return: "sympy scalar expression R"
    '''
    n = len(coords)
    Ric = ricci_tensor_general(metric, coords)
    ginv = metric.inv()
    s = sp.S(0)
    for i in range(n):
        for j in range(n):
            if ginv[i, j] != 0:
                s += ginv[i, j] * Ric[i, j]
    return sp.simplify(s)
    # check: 2-sphere -> 2/a^2; Schwarzschild -> 0 (computed, not hardcoded)


def einstein_tensor_general(metric, coords):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations', 'Curvature']
    function: "Einstein tensor G_{mu nu} = R_{mu nu} - (1/2) R g_{mu nu}, computed from the metric (sympy). Vanishes identically for any vacuum solution."
    y_as_x: ['ricci_tensor_general', 'ricci_scalar_general']
    :param metric: "n x n sympy Matrix g_{ij} in the coordinate symbols"
    :param coords: "list of n sympy coordinate symbols"
    :return: "n x n sympy Matrix G_{mu nu}"
    '''
    n = len(coords)
    Ric = ricci_tensor_general(metric, coords)
    R = ricci_scalar_general(metric, coords)
    return sp.simplify(Ric - sp.Rational(1, 2) * R * metric)
    # check: Schwarzschild -> zero matrix; sphere G_{mu nu} = -(1/a^2) g (2D Einstein tensor)


def kretschmann_scalar_general(metric, coords):
    '''
    domain: ['General Relativity']
    subdomain: ['Curvature Invariants', 'Kretschmann Scalar']
    function: "Kretschmann curvature invariant K = R_{abcd} R^{abcd}, formed by lowering the first Riemann index with the metric and raising all four on the second copy (sympy). Nonzero even when the Ricci scalar vanishes (true tidal curvature)."
    y_as_x: ['riemann_tensor']
    :param metric: "n x n sympy Matrix g_{ij} in the coordinate symbols"
    :param coords: "list of n sympy coordinate symbols"
    :return: "sympy scalar expression K"
    '''
    n = len(coords)
    Rup = riemann_tensor(metric, coords)
    ginv = metric.inv()
    Rl = [[[[sp.S(0)] * n for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for a in range(n):
        for b in range(n):
            for cc in range(n):
                for d in range(n):
                    s = sp.S(0)
                    for e in range(n):
                        if metric[a, e] != 0:
                            s += metric[a, e] * Rup[e][b][cc][d]
                    Rl[a][b][cc][d] = sp.simplify(s)
    K = sp.S(0)
    for a in range(n):
        for b in range(n):
            for cc in range(n):
                for d in range(n):
                    if Rl[a][b][cc][d] == 0:
                        continue
                    s = sp.S(0)
                    for e in range(n):
                        for fdx in range(n):
                            for gg in range(n):
                                for hh in range(n):
                                    coef = ginv[a, e] * ginv[b, fdx] * ginv[cc, gg] * ginv[d, hh]
                                    if coef != 0:
                                        s += coef * Rl[e][fdx][gg][hh]
                    K += Rl[a][b][cc][d] * s
    return sp.simplify(K)
    # check: Schwarzschild -> 48 M^2/r^6 (G=c=1); flat -> 0


def geodesic_acceleration_from_metric(metric, coords, x_vals, u_vals):
    '''
    domain: ['General Relativity']
    subdomain: ['Geodesics', 'Equation of Motion']
    function: "Four-acceleration along a geodesic, d2x^mu/dtau2 = -Gamma^mu_{ab} u^a u^b, with the Christoffel symbols COMPUTED from the metric (not supplied). Evaluated numerically at the given event and four-velocity."
    y_as_x: ['christoffel_symbols']
    :param metric: "n x n sympy Matrix g_{ij} in the coordinate symbols"
    :param coords: "list of n sympy coordinate symbols"
    :param x_vals: "length-n sequence of numeric coordinate values at the event"
    :param u_vals: "length-n four-velocity u^a = dx^a/dtau at the event"
    :return: "length-n list of floats: the four-acceleration components"
    '''
    n = len(coords)
    Gamma = christoffel_symbols(metric, coords)
    subs = {coords[i]: x_vals[i] for i in range(n)}
    acc = []
    for mu in range(n):
        s = 0.0
        for a in range(n):
            for b in range(n):
                gv = Gamma[mu][a][b].subs(subs)
                if gv != 0:
                    s += -float(gv) * u_vals[a] * u_vals[b]
        acc.append(s)
    return acc
    # check: Minkowski -> [0,0,0,0]; Schwarzschild static particle -> a^r < 0 (inward)