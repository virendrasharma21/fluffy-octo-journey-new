def gr_stress_energy_em(F_munu, g_munu):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations']
    function: "EM stress-energy tensor in curved spacetime: T^{mu nu} = (1/mu_0)*( g^{ab} F^{mu}_{a} F^{nu}_{b} - (1/4) g^{mu nu} F_{ab} F^{ab} ), with F^{mu nu}=g^{mu a}g^{nu b}F_{ab}. Indices are raised with the inverse metric (numpy.linalg.inv) and contracted with numpy.einsum; the full 4x4 tensor is returned (it is traceless in 4D: g_{mu nu}T^{mu nu}=0)."
    y_as_x: ['stress_energy_perfect_fluid']
    :param F_munu: "4x4 antisymmetric EM field-strength tensor F_{mu nu} (covariant) in SI convention F_{0i}=E_i/c, F_{ij}=-eps_ijk B_k (tesla)"
    :param g_munu: "4x4 metric tensor g_{mu nu} (covariant), e.g. diag(-1,1,1,1) for Minkowski (signature -+++)"
    :return: "4x4 numpy array: the contravariant stress-energy tensor T^{mu nu} in J/m^3 (T^{00}=energy density, T^{0i}=Poynting/c)"
    '''
    F = np.asarray(F_munu, dtype=float)
    g = np.asarray(g_munu, dtype=float)
    g_inv = np.linalg.inv(g)                                   # g^{mu nu}
    # Raise both indices of F: F^{mu nu} = g^{mu a} g^{nu b} F_{ab}
    F_up = np.einsum('ma,nb,ab->mn', g_inv, g_inv, F)
    # First term: F^{mu alpha} F^{nu}_{alpha} = g_{alpha beta} F^{mu alpha} F^{nu beta}
    term1 = np.einsum('cd,mc,nd->mn', g, F_up, F_up)
    FF = np.einsum('ab,ab->', F, F_up)                         # F_{ab} F^{ab} (scalar invariant)
    T_up = (1.0 / mu_0) * (term1 - 0.25 * g_inv * FF)
    return T_up
    # check: Minkowski g=diag(-1,1,1,1), pure E_x with F_{01}=-Ex,F_{10}=Ex ->
    #        T^{00}=eps0*Ex^2/2 (energy density), T^{11}=-eps0*Ex^2/2, trace g_{mn}T^{mn}=0.
