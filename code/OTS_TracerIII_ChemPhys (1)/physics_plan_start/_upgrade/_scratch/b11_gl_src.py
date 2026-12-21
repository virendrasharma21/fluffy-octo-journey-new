def gl_free_energy_density(psi_callable, A_callable, r_grid, alpha_gl, beta_gl, B_applied, m_s=2*m_e, return_total=False):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Superconductivity', 'Ginzburg-Landau Theory']
    function: "Ginzburg-Landau free energy density f = alpha*|psi|^2 + (beta/2)*|psi|^4 + (1/(2*m_s))|(-i*hbar*grad - 2*e*A)psi|^2 + B^2/(2*mu_0), including the gradient (kinetic) term obtained by differentiating the order parameter psi(r) on r_grid (numpy.gradient). Returns the local density array (J/m^3); with return_total=True also the integral F = integral f over the grid (J/m^2 in 1D, J in 3D)."
    y_as_x: []
    :param psi_callable: "Callable r->complex order parameter psi(x) (1D grid) or psi(x,y,z); evaluated on r_grid"
    :param A_callable: "Callable r->vector potential A (tesla*metre); same arg signature as psi_callable; None means A=0"
    :param r_grid: "1D array of coordinates (m) for a 1D profile, or a tuple (x,y,z) of 1D arrays for 3D"
    :param alpha_gl: "GL alpha parameter (J/m^3 per |psi|^2 units; negative below Tc)"
    :param beta_gl: "GL beta parameter (positive)"
    :param B_applied: "Applied magnetic flux density B in tesla (uniform field energy term)"
    :param m_s: "Mass of the superconducting carriers (default 2*m_e, Cooper pair)"
    :param return_total: "If True also return the integrated free energy F over r_grid"
    :return: "Local free-energy density (J/m^3) as a numpy array; if return_total, tuple (f_density, F_integrated)"
    '''
    grid = r_grid
    if isinstance(grid, (tuple, list)) and len(grid) == 3 and np.ndim(grid[0]) == 1:
        # 3D: build meshgrid
        x, y, z = [np.asarray(g, float) for g in grid]
        X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
        psi = psi_callable(X, Y, Z).astype(complex)
        grads = np.gradient(psi, x, y, z, edge_order=2)  # d psi/dx, d psi/dy, d psi/dz
        if A_callable is None:
            Avec = [np.zeros_like(X) for _ in range(3)]
        else:
            Avec = A_callable(X, Y, Z)
        kinetic = np.zeros_like(X, dtype=float)
        for j in range(3):
            term = (-1j * hbar * grads[j]) - (2.0 * e_charge * Avec[j] * psi)
            kinetic += np.abs(term)**2
        kinetic /= (2.0 * m_s)
        coords = (x, y, z)
    else:
        # 1D
        x = np.asarray(grid, float)
        psi = np.asarray(psi_callable(x), complex)
        gpsi = np.gradient(psi, x, edge_order=2)
        if A_callable is None:
            Ax = np.zeros_like(x, dtype=float)
        else:
            Ax = np.asarray(A_callable(x), float)
        term = (-1j * hbar * gpsi) - (2.0 * e_charge * Ax * psi)
        kinetic = np.abs(term)**2 / (2.0 * m_s)
        coords = (x,)

    abspsi2 = np.abs(psi)**2
    f_condensation = alpha_gl * abspsi2 + 0.5 * beta_gl * abspsi2**2
    f_field = B_applied**2 / (2.0 * mu_0)
    f_density = f_condensation + kinetic + f_field

    if return_total:
        F = f_density
        for ax, cg in enumerate(coords):
            F = np.trapezoid(F, cg, axis=0) if F.ndim > 0 else F
        return f_density, float(F)
    return f_density
    # check: uniform psi=sqrt(-alpha/beta), A=0, B=0 -> grad=0 -> f = -alpha^2/(2 beta) (condensation
    #        energy density). Domain wall psi=psi0 tanh(x/(sqrt2 xi)), xi^2=hbar^2/2m_s|alpha| ->
    #        nonzero gradient; excess integrates to GL surface energy sigma=(4 sqrt2/3) xi (alpha^2/beta).
