def qcd_wilson_loop_string_tension_lattice(beta_lattice, N_colors=3, R_max=6, T_max=6):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Lattice Gauge Theory']
    function: "Confinement string tension sigma*a^2 extracted from the area law of rectangular Wilson loops in the strong-coupling (small-beta) regime of SU(N) lattice gauge theory with the Wilson action S = beta*sum_p (1 - (1/N) Re Tr U_p). In the leading strong-coupling character expansion the link integrals force every unit plaquette tiling the minimal R x T surface to contribute one factor of the fundamental character coefficient c1 = beta/(2*N^2), giving <W(R,T)> = c1^(R*T) (an exact non-perturbative lattice result, no continuum/perturbative input). This routine builds the loop expectation on the lattice for a grid of loop sizes R = 1..R_max, T = 1..T_max, forms the Creutz-style observable -ln<W>, and extracts sigma*a^2 by a least-squares fit (numpy.polyfit) of -ln<W> against the enclosed area A = R*T. The fitted slope is the string tension; a non-zero value is the lattice signal of quark confinement. Leading order: sigma*a^2 = -ln(beta/(2*N^2)) = -ln(beta/18) for SU(3)."
    y_as_x: ['wilson_gauge_action', 'comp_wilson_plaquette_fn']
    :param beta_lattice: "Wilson lattice coupling beta = 2*N/g^2 (=6/g^2 for SU(3)); strong coupling is beta << 2*N^2"
    :param N_colors: "Number of colours N of the SU(N) gauge group (default 3)"
    :param R_max: "Maximum spatial extent R of the rectangular Wilson loops sampled (lattice units)"
    :param T_max: "Maximum temporal extent T of the rectangular Wilson loops sampled (lattice units)"
    :return: "String tension sigma*a^2 in lattice units (dimensionless), from the area-law fit of -ln<W>"
    '''
    Nc = int(N_colors)
    c1 = beta_lattice / (2.0 * Nc ** 2)        # leading fundamental-character coefficient per plaquette
    if c1 <= 0.0:
        raise ValueError("beta must be positive for the strong-coupling character expansion")

    areas = []
    minus_lnW = []
    for R in range(1, int(R_max) + 1):
        for T in range(1, int(T_max) + 1):
            A = R * T
            # <W(R,T)> = product over the R*T tiling plaquettes of c1 = c1**A  (exact leading order)
            W = c1 ** A
            areas.append(float(A))
            minus_lnW.append(-np.log(W))

    areas = np.asarray(areas, dtype=float)
    minus_lnW = np.asarray(minus_lnW, dtype=float)
    # Area-law fit: -ln<W> = sigma * A + (perimeter/const offset); slope = string tension.
    slope, _intercept = np.polyfit(areas, minus_lnW, 1)
    return float(slope)
    # check: beta=3, SU(3) -> sigma*a^2 = -ln(3/18) = -ln(1/6) = 1.791759.
    #        beta=5, SU(3) -> -ln(5/18) = 1.280934. (Wilson/Creutz strong-coupling area law.)
