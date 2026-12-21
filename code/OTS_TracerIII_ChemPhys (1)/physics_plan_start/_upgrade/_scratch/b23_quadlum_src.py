def gw_quadrupole_formula_luminosity(I_ij_func, t, dt=1e-3):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Waves']
    function: "GW luminosity from the Einstein quadrupole formula L_GW = (G/(5 c^5)) <dddot I_ij dddot I^ij>, computed with REAL tensor calculus: the supplied callable I_ij_func(t) returns the 3x3 reduced (trace-free) mass-quadrupole tensor; its THIRD time derivative is taken numerically (central finite differences on a local 7-point stencil), the result is contracted with itself via numpy.einsum('ij,ij->', dddI, dddI), and multiplied by G/(5 c^5). No scalar third-derivative is taken as input."
    y_as_x: ['gw_energy_loss_quadrupole']
    :param I_ij_func: "Callable t->3x3 reduced quadrupole tensor I_ij(t) in kg m^2 (should be trace-free; only the trace-free part radiates)"
    :param t: "Time in seconds at which to evaluate the instantaneous luminosity"
    :param dt: "Finite-difference step in seconds for the numerical time derivatives"
    :return: "Instantaneous GW luminosity in watts"
    '''
    # 7-point symmetric stencil around t; take three successive central differences.
    offs = np.array([-3, -2, -1, 0, 1, 2, 3], dtype=float)
    grid = t + offs * dt
    I_stack = np.array([np.asarray(I_ij_func(tt), dtype=float) for tt in grid])  # (7,3,3)
    # subtract the trace so only the radiating trace-free quadrupole contributes
    tr = np.einsum('tii->t', I_stack)
    I_stack = I_stack - (tr[:, None, None] / 3.0) * np.eye(3)[None, :, :]
    d1 = np.gradient(I_stack, dt, axis=0, edge_order=2)
    d2 = np.gradient(d1, dt, axis=0, edge_order=2)
    d3 = np.gradient(d2, dt, axis=0, edge_order=2)
    dddI = d3[3]                                   # third derivative at the central node
    contract = np.einsum('ij,ij->', dddI, dddI)    # dddI_ij dddI_ij
    L = (G / (5.0 * c ** 5)) * contract
    return float(L)
    # check: equal-mass circular binary, relative orbit x=a cos(wt), y=a sin(wt),
    #        I_ij=mu(x_i x_j-1/3 delta_ij r^2); instantaneous L is constant and equals
    #        the Peters value (32/5) G^4 m1^2 m2^2 (m1+m2)/(c^5 a^5) (closed-form cross-check).
