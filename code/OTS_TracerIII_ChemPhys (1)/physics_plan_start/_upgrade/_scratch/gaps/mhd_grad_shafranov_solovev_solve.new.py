def mhd_grad_shafranov_solovev_solve(A_coef=1.0, C_coef=0.5, n_R=81, n_Z=81,
                                     R_min=0.6, R_max=1.4, Z_min=-0.4, Z_max=0.4):
    '''
    domain: ['Magnetohydrodynamics', 'Computational Physics']
    subdomain: ['Plasma Equilibrium', 'Grad-Shafranov Equation']
    function: "Solves the Grad-Shafranov ELLIPTIC PDE for an axisymmetric tokamak equilibrium with Solov'ev profiles on a 2D (R,Z) grid -- a full boundary-value PDE solve, NOT an algebraic residual. The GS operator Delta* psi = R d/dR((1/R)dpsi/dR) + d2psi/dZ2 = psi_RR - (1/R)psi_R + psi_ZZ is discretised with a 5-point stencil; for the linear Solov'ev source mu0 R Jphi + mu0^2 R^2 p'(psi) -> -(A R^2 + C) the right-hand side is -(A_coef*R^2 + C_coef). Dirichlet boundary values are taken from the exact Solov'ev particular solution psi_p = -((A/8)R^4 + (C/2)Z^2). The sparse linear system L psi = b is assembled in scipy.sparse and solved with scipy.sparse.linalg.spsolve, returning the magnetic flux on axis and the discrete residual."
    y_as_x: ['grad_shafranov_flux', 'mhd_grad_shafranov_simplified']
    :param A_coef: "Solov'ev coefficient A multiplying R^2 in the source (sets toroidal current scale; default 1.0)"
    :param C_coef: "Solov'ev constant C in the source (sets the FF' contribution; default 0.5)"
    :param n_R: "Number of radial grid points (default 81)"
    :param n_Z: "Number of vertical grid points (default 81)"
    :param R_min: "Inner radial boundary in metres (default 0.6)"
    :param R_max: "Outer radial boundary in metres (default 1.4)"
    :param Z_min: "Lower vertical boundary in metres (default -0.4)"
    :param Z_max: "Upper vertical boundary in metres (default 0.4)"
    :return: "dict with 'psi_axis' (flux at grid centre), 'psi_axis_exact' (Solov'ev), 'max_error', 'psi_grid' (2D np.array)"
    '''
    import scipy.sparse as _sps
    from scipy.sparse.linalg import spsolve as _spsolve

    R = np.linspace(R_min, R_max, n_R)
    Z = np.linspace(Z_min, Z_max, n_Z)
    dR = R[1] - R[0]
    dZ = Z[1] - Z[0]

    def psi_solovev(Rg, Zg):
        return -((A_coef / 8.0) * Rg ** 4 + (C_coef / 2.0) * Zg ** 2)

    Ntot = n_R * n_Z

    def idx(i, j):
        return i * n_Z + j

    rows, cols, vals = [], [], []
    b = np.zeros(Ntot)
    for i in range(n_R):
        for j in range(n_Z):
            k = idx(i, j)
            if i == 0 or i == n_R - 1 or j == 0 or j == n_Z - 1:
                rows.append(k); cols.append(k); vals.append(1.0)
                b[k] = psi_solovev(R[i], Z[j])           # Dirichlet from exact Solov'ev field
                continue
            aRR = 1.0 / dR ** 2
            aR = 1.0 / (2.0 * dR * R[i])                  # the -(1/R) psi_R toroidal term
            rows += [k, k, k, k, k]
            cols += [idx(i - 1, j), idx(i + 1, j), idx(i, j - 1), idx(i, j + 1), k]
            vals += [aRR + aR, aRR - aR, 1.0 / dZ ** 2, 1.0 / dZ ** 2,
                     -2.0 / dR ** 2 - 2.0 / dZ ** 2]
            b[k] = -(A_coef * R[i] ** 2 + C_coef)         # Solov'ev source: Delta* psi = -(A R^2 + C)
    L = _sps.csr_matrix((vals, (rows, cols)), shape=(Ntot, Ntot))
    psi = _spsolve(L, b).reshape(n_R, n_Z)

    RR, ZZ = np.meshgrid(R, Z, indexing='ij')
    EX = psi_solovev(RR, ZZ)
    ic, jc = n_R // 2, n_Z // 2
    return {'psi_axis': float(psi[ic, jc]),
            'psi_axis_exact': float(EX[ic, jc]),
            'max_error': float(np.max(np.abs(psi - EX))),
            'psi_grid': psi}
    # check: A=1, C=0.5 on R in [0.6,1.4], Z in [-0.4,0.4] -> psi_axis -> -0.125 (the analytic Solov'ev value
    #        at R=1,Z=0), max_error ~ 1e-6 at 81x81 and falls ~ h^2 under refinement (genuine PDE convergence).
