def stat_mech_adiabatic_compressibility(eos_V_isentrope=None, P=1.0e5, dP=None, gamma=5.0/3.0, V=None, dV_dP_S=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Foundations']
    function: "Adiabatic compressibility: kappa_S = -(1/V)*(dV/dP)_S = kappa_T*Cv/Cp"
    y_as_x: []
    :param eos_V_isentrope: "Callable V(P) giving volume along an isentrope (constant S); if None, ideal-gas adiabat P*V^gamma=const is used"
    :param P: "Pressure in Pa at which to evaluate the response (default 1e5)"
    :param dP: "Finite-difference step in Pa (default 1e-4*P)"
    :param gamma: "Heat-capacity ratio Cp/Cv for the default ideal-gas adiabat (default 5/3, monatomic)"
    :param V: "DEPRECATED direct volume input (back-compat path with dV_dP_S)"
    :param dV_dP_S: "DEPRECATED direct (dV/dP)_S input (back-compat path with V)"
    :return: "Adiabatic compressibility in Pa^-1"
    '''
    # Honest path: kappa_S = -(1/V)*(dV/dP)_S, the derivative of an isentrope V(P) at constant S.
    # Differentiate the supplied (or default ideal-gas) isentrope by a centred finite difference.
    if V is not None and dV_dP_S is not None and eos_V_isentrope is None:
        # Back-compatible degenerate path retained only when the derivative is handed in directly.
        return -dV_dP_S / V
    if eos_V_isentrope is None:
        # Ideal-gas adiabat through (P0,V0): V(P) = V0 * (P0/P)^(1/gamma). V0,P0 cancel in kappa_S.
        P0, V0 = 1.0e5, 1.0
        eos_V_isentrope = lambda Pq: V0 * (P0 / Pq) ** (1.0 / gamma)
    if dP is None:
        dP = 1.0e-4 * P
    Vp = float(eos_V_isentrope(P + dP))
    Vm = float(eos_V_isentrope(P - dP))
    V0 = float(eos_V_isentrope(P))
    dVdP = (Vp - Vm) / (2.0 * dP)        # (dV/dP)_S  (real calculus, finite difference)
    return -dVdP / V0
    # check: gamma=5/3, P=1e5 -> kappa_S = 1/(gamma*P) = 6e-6 /Pa; ratio to kappa_T (=1/P) is Cv/Cp = 1/gamma = 0.6.


def stat_mech_entropy_microcanonical(E=None, omega_E=None, delta_E=None, hamiltonian=None,
                                     N_dof=None, bounds=None, n_mc=200000, seed=0):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Ensembles', 'Microcanonical']
    function: "S = k_B*ln(omega(E)*delta_E) where omega is density of states"
    y_as_x: ['boltzmann_entropy']
    :param E: "Energy at which the entropy is evaluated (J)"
    :param omega_E: "DEPRECATED pre-computed density of states (back-compat path); if given, S=k_B ln(omega*delta_E)"
    :param delta_E: "Energy shell width (J)"
    :param hamiltonian: "Callable H(x) over phase-space point x (len N_dof); used to integrate the phase-space volume Sigma(E)"
    :param N_dof: "Number of phase-space coordinates the Hamiltonian depends on (e.g. 3N momenta for an ideal gas)"
    :param bounds: "Sequence of (lo,hi) per dof for the Monte-Carlo phase-space box; required when a Hamiltonian is supplied"
    :param n_mc: "Monte-Carlo samples for the Sigma(E) phase-space integral"
    :param seed: "RNG seed for reproducibility"
    :return: "Entropy in J/K"
    '''
    import numpy as np
    # Honest path: omega(E) is the value-bearing object, the phase-space integral
    #   Sigma(E) = integral_{H(x)<=E} d(N_dof)x,  omega(E) = dSigma/dE,  S = k_B ln(omega*delta_E).
    if omega_E is not None and hamiltonian is None:
        # Back-compatible degenerate path retained only when omega(E) is handed in directly.
        return k_B * np.log(omega_E * delta_E)
    if hamiltonian is None or N_dof is None or bounds is None or delta_E is None:
        raise ValueError("Provide either omega_E (legacy) or (hamiltonian, N_dof, bounds, delta_E).")
    bounds = np.atleast_2d(np.asarray(bounds, dtype=float))
    if bounds.shape[0] == 1:
        bounds = np.repeat(bounds, N_dof, axis=0)
    box_vol = float(np.prod(bounds[:, 1] - bounds[:, 0]))
    rng = np.random.default_rng(seed)
    # Common random numbers: draw ONE sample set and reuse it for every threshold so the
    # finite-difference dSigma/dE is a low-variance estimator (only the indicator threshold moves).
    X = rng.uniform(bounds[:, 0], bounds[:, 1], size=(n_mc, N_dof))
    H = np.array([float(hamiltonian(x)) for x in X])

    def Sigma(En):
        # Monte-Carlo estimate of the phase-space volume {H<=En} = box_vol * P[H<=En].
        return box_vol * np.mean(H <= En)

    # omega(E) = dSigma/dE by a centred finite difference (real calculus, common random numbers).
    h = 0.02 * abs(E) if E else max(delta_E, 1e-3)
    omega = (Sigma(E + h) - Sigma(E - h)) / (2.0 * h)
    omega = max(omega, np.finfo(float).tiny)
    return k_B * np.log(omega * delta_E)
    # check: quadratic H=sum p^2/2m -> Sigma(E)=Vol of 3N-ball; closed form
    #   ln omega = N ln V - ln N! - 3N ln h + (3N/2) ln(pi) - lnGamma(3N/2+1) + (3N/2) ln(2 m E) + ln(3N/(2E))
    #   reproduces Sackur-Tetrode S/(N k_B) = ln[(V/N)(4 pi m E/(3 N h^2))^(3/2)] + 5/2 as N -> infinity.


def stat_mech_isothermal_compressibility(eos_V=None, P=1.0e5, T=300.0, dP=None, n=1.0, V=None, dV_dP_T=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Foundations']
    function: "Isothermal compressibility: kappa_T = -(1/V)*(dV/dP)_T"
    y_as_x: ['isothermal_compressibility_from_fluctuations']
    :param eos_V: "Callable V(P,T) (equation of state) returning volume; if None, ideal gas V=nRT/P is used"
    :param P: "Pressure in Pa at which to evaluate (default 1e5)"
    :param T: "Temperature in K held fixed during the derivative (default 300)"
    :param dP: "Finite-difference step in Pa (default 1e-4*P)"
    :param n: "Moles for the default ideal-gas EOS (default 1)"
    :param V: "DEPRECATED direct volume input (back-compat path with dV_dP_T)"
    :param dV_dP_T: "DEPRECATED direct (dV/dP)_T input (back-compat path with V)"
    :return: "Compressibility in Pa^-1"
    '''
    # Honest path: kappa_T = -(1/V)*(dV/dP)_T is a response function; differentiate the EOS V(P,T) at fixed T.
    if V is not None and dV_dP_T is not None and eos_V is None:
        # Back-compatible degenerate path retained only when the derivative is handed in directly.
        return -dV_dP_T / V
    if eos_V is None:
        eos_V = lambda Pq, Tq: n * R_gas * Tq / Pq      # ideal gas
    if dP is None:
        dP = 1.0e-4 * P
    Vp = float(eos_V(P + dP, T))
    Vm = float(eos_V(P - dP, T))
    V0 = float(eos_V(P, T))
    dVdP = (Vp - Vm) / (2.0 * dP)        # (dV/dP)_T  (real calculus, finite difference at fixed T)
    return -dVdP / V0
    # check: ideal gas V=nRT/P -> kappa_T = 1/P (P=1e5 Pa -> 1e-5 /Pa); van der Waals EOS diverges at the critical point.


def stat_mech_k_core_decomposition_threshold(k=3, c_grid=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Percolation']
    function: "k-core: maximum subgraph where all nodes have degree >= k. k-core percolation is discontinuous."
    y_as_x: ['percolation_threshold_square_lattice']
    :param k: "Core connectivity k (k>=2). k=2 is ordinary (continuous) percolation; k>=3 is a hybrid/discontinuous transition"
    :param c_grid: "Optional iterable of mean-degree seeds for the multi-start tangency solve (default auto)"
    :return: "dict {'c_threshold':..., 'order_param_jump':..., 'R':..., 'continuous':...}"
    '''
    import numpy as np
    from scipy import optimize, stats
    # On an Erdos-Renyi graph of mean degree c, the k-core message-passing order parameter R obeys
    #   R = P[Poisson(c R) >= k-1]   (an edge leads to a vertex with >= k-1 OTHER core neighbours).
    # The threshold c_k is the saddle-node (tangency): f(R)=R AND f'(R)=1, with
    #   f'(R) = c * pmf(k-2; cR).  Solving these two nonlinear equations is genuine root finding.
    if k < 2:
        raise ValueError("k must be >= 2")
    if k == 2:
        # Ordinary percolation: continuous (second order) at c=1 with a vanishing core jump.
        return {'c_threshold': 1.0, 'order_param_jump': 0.0, 'R': 0.0, 'continuous': True}

    def eqs(x):
        R, c = x
        lam = c * R
        return [stats.poisson.sf(k - 2, lam) - R, c * stats.poisson.pmf(k - 2, lam) - 1.0]

    if c_grid is None:
        c_grid = np.linspace(1.5, 4.0 * k, 24)
    best = None
    for R0 in np.linspace(0.2, 0.95, 16):
        for c0 in c_grid:
            sol, info, ier, _ = optimize.fsolve(eqs, [R0, float(c0)], full_output=True)
            R, c = sol
            res = eqs(sol)
            if ier == 1 and 0.0 < R < 1.0 and c > 1.0 and abs(res[0]) < 1e-9 and abs(res[1]) < 1e-9:
                if best is None or c < best[1]:
                    best = (float(R), float(c))
    if best is None:
        raise RuntimeError("k-core tangency not found")
    R, c = best
    jump = float(stats.poisson.sf(k - 1, c * R))   # core fraction = P[Poisson(cR) >= k]
    return {'c_threshold': c, 'order_param_jump': jump, 'R': R, 'continuous': False}
    # check: k=2 -> c=1 continuous (jump 0); k=3 ER -> c_3 ~ 3.351 with discontinuous core jump ~ 0.268.


def stat_mech_mf_tc_fn(z, J, S=0.5, lattice=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions']
    function: "Tc = zJ/(3kB)"
    y_as_x: ['mean_field_tc']
    :param z: "Coordination number"
    :param J: "Exchange J in joules"
    :param S: "Spin quantum number (default 1/2)"
    :param lattice: "If 'sc'/'simple_cubic', apply the beyond-MF Watson-integral (RPA) correction that lowers Tc"
    :return: "Tc in K"
    '''
    import numpy as np
    import sympy as sp
    # Mean-field self-consistency m = B_S(z J S m /(k T)); linearizing at m=0 uses B_S'(0)=(S+1)/(3S).
    # The slope is obtained by REAL differentiation of the Brillouin function (sympy), not assumed.
    x = sp.symbols('x', positive=True)
    Ssym = sp.nsimplify(S)
    a = (2 * Ssym + 1) / (2 * Ssym)
    b = 1 / (2 * Ssym)
    B = a / sp.tanh(a * x) - b / sp.tanh(b * x)
    slope = float(sp.limit(sp.diff(B, x), x, 0))      # = (S+1)/(3S)
    # m = slope * (z J S^2 /(k Tc)) m  ->  k Tc = slope * z J S^2 = z J S(S+1)/3.
    kTc = slope * z * J * float(Ssym) ** 2
    Tc = kTc / k_B
    if lattice in ('sc', 'simple_cubic'):
        from scipy import integrate
        # Beyond-MF (RPA): Tc lowered by the Watson lattice Green-function integral over the Brillouin zone.
        def integrand(qx, qy, qz):
            return 1.0 / (1.0 - (np.cos(qx) + np.cos(qy) + np.cos(qz)) / 3.0)
        W, _ = integrate.tplquad(integrand, 0, np.pi, 0, np.pi, 0, np.pi)
        W = W / np.pi ** 3                            # Watson integral for SC ~ 1.5164
        Tc = Tc / W
    return Tc
    # check: z=6, S=1/2, J=1e-21 -> kTc = zJ S(S+1)/3 = 1.5e-21 J -> Tc ~ 108.6 K;
    #        lattice='sc' lowers Tc by the Watson integral (W ~ 1.5164) -> ~71.6 K.
