# ================================================================================
# DOMAIN 08: STATISTICAL MECHANICS — combinatorics, ensembles, virial/EOS,
# kinetic-theory corrections, nonequilibrium operators.
# Generated for RLVR ground-truth library. SI units. Standard textbook forms
# (Pathria & Beale, Statistical Mechanics, 3rd ed.; McQuarrie, Statistical
# Mechanics; Chapman & Cowling, Mathematical Theory of Non-Uniform Gases;
# Zubarev, Nonequilibrium Statistical Thermodynamics).
# Available names (no imports/redefines): np; scipy special, optimize, integrate,
# stats; constants c, h, hbar, k_B, e_charge, m_e, m_p, m_n, N_A, G, epsilon_0,
# mu_0, sigma_SB, R_gas, alpha_fs, a_0, Ry_eV, mu_B, mu_N, Phi_0, eV.
# Abstract operator/expansion laws (Burnett, Zubarev) return a documented
# REPRESENTATIVE SCALAR magnitude of the leading term.
# ================================================================================


def multinomial_coefficient(N, counts):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Combinatorics', 'Microstate Counting']
    function: "Multinomial coefficient (number of distinguishable arrangements / microstates): W = N! / (n1! n2! ... nk!), with sum_i n_i = N"
    y_as_x: []
    :param N: "Total number of objects/particles N (dimensionless integer count)"
    :param counts: "List/array of group occupation numbers [n1, n2, ..., nk] (dimensionless integer counts) that must sum to N"
    :return: "Multinomial coefficient W (dimensionless count, returned as float for large-N stability)"
    '''
    counts = np.asarray(counts, dtype=float)
    if not np.isclose(counts.sum(), float(N)):
        raise ValueError("counts must sum to N")
    # gammaln for numerical stability: ln W = ln(N!) - sum_i ln(n_i!)
    log_w = special.gammaln(N + 1.0) - np.sum(special.gammaln(counts + 1.0))
    return float(np.round(np.exp(log_w)))
    # check: N=4, counts=[2,2] -> 4!/(2!2!) = 24/4 = 6; N=6, counts=[3,2,1] -> 720/(6*2*1) = 60


def gibbs_factor(E, mu, N, T):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Ensembles', 'Grand Canonical Ensemble']
    function: "Grand-canonical Gibbs factor (unnormalized weight of a microstate): g = exp(-(E - mu*N)/(k_B*T)); the grand partition function is Xi = sum over states of g"
    y_as_x: []
    :param E: "Energy of the microstate E in J"
    :param mu: "Chemical potential mu in J (energy per particle)"
    :param N: "Number of particles in the microstate N (dimensionless count)"
    :param T: "Absolute temperature T in K"
    :return: "Gibbs factor g (dimensionless)"
    '''
    return float(np.exp(-(E - mu * N) / (k_B * T)))
    # check: E = mu*N -> exponent 0 -> g = 1 (independent of T)


def lennard_jones_second_virial(T, epsilon, sigma):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Imperfect Gases', 'Virial Expansion']
    function: "Second virial coefficient via the Mayer f-function for a Lennard-Jones (12-6) potential: B2(T) = -2*pi*N_A * integral_0^inf (exp(-u(r)/(k_B*T)) - 1) * r^2 dr, with u(r) = 4*epsilon*[(sigma/r)^12 - (sigma/r)^6]"
    y_as_x: []
    :param T: "Absolute temperature T in K"
    :param epsilon: "Lennard-Jones well depth epsilon in J"
    :param sigma: "Lennard-Jones zero-crossing distance sigma in m (u(sigma)=0)"
    :return: "Second virial coefficient B2(T) in m^3/mol"
    '''
    # Work in reduced coordinate x = r/sigma and reduced temperature T* = k_B*T/eps:
    #   u/(k_B*T) = (4/T*)*(x^-12 - x^-6),  B2 = -2*pi*N_A*sigma^3 * int_0^inf (e^{-u/kT}-1) x^2 dx.
    # Dimensionless form + splitting at the potential minimum (x=1) keeps quad's
    # adaptive sampling well-conditioned against the steep r^-12 hard core.
    T_star = k_B * T / epsilon

    def integrand(x):
        with np.errstate(over="ignore"):
            phi = (4.0 / T_star) * (x ** -12 - x ** -6)
        return (np.exp(-phi) - 1.0) * x * x

    # Mayer f -> -1 as x->0 (hard core, integrand ~ -x^2); -> 0 as x->inf.
    core, _ = integrate.quad(integrand, 1.0e-3, 1.0, limit=400)
    tail, _ = integrate.quad(integrand, 1.0, 30.0, limit=400)
    return float(-2.0 * np.pi * N_A * sigma ** 3 * (core + tail))
    # check: B2 < 0 for kT/eps < 3.42 (attraction dominates) and B2 > 0 above; Boyle
    # temperature B2=0 at kT/eps ~ 3.42 (LJ reduced Boyle temperature, Pathria Tab. 9.x)


def law_of_corresponding_states(T_r, V_r):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Van der Waals Equation of State']
    function: "Reduced (dimensionless) van der Waals equation of state — law of corresponding states: P_r = 8*T_r/(3*V_r - 1) - 3/V_r^2, with P_r=P/P_c, V_r=V/V_c, T_r=T/T_c"
    y_as_x: []
    :param T_r: "Reduced temperature T_r = T/T_c (dimensionless)"
    :param V_r: "Reduced molar volume V_r = V/V_c (dimensionless)"
    :return: "Reduced pressure P_r = P/P_c (dimensionless)"
    '''
    return float(8.0 * T_r / (3.0 * V_r - 1.0) - 3.0 / V_r ** 2)
    # check: critical point T_r=1, V_r=1 -> 8/(3-1) - 3 = 4 - 3 = 1 = P_r


def burnett_equations(mu, rho, p, d2u_dx2, K_burnett=0.5):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Kinetic Theory', 'Burnett Hydrodynamics']
    function: "Representative Burnett (second-order Knudsen) correction to the normal viscous stress, a scalar magnitude of the leading second-derivative Burnett term: sigma_B = K_burnett * (mu^2/(rho*p)) * d2u_dx2. Burnett terms are O(Kn^2): the prefactor mu^2/(rho*p) carries dimensions of (length)^2*(time) per the Chapman-Enskog second-order expansion, so for a velocity curvature d2u/dx2 (units 1/(m*s)) the product mu^2/(rho*p)*d2u/dx2 has units of Pa."
    y_as_x: []
    :param mu: "Dynamic (shear) viscosity mu in Pa*s"
    :param rho: "Mass density rho in kg/m^3"
    :param p: "Pressure p in Pa"
    :param d2u_dx2: "Second spatial derivative of a velocity component, d^2u/dx^2, in 1/(m*s) (= (m/s)/m^2)"
    :param K_burnett: "Dimensionless Burnett coefficient O(1) collecting the omega-type kinetic constants (default 0.5, representative)"
    :return: "Representative Burnett-order stress sigma_B in Pa"
    '''
    return float(K_burnett * (mu * mu / (rho * p)) * d2u_dx2)
    # check: d2u_dx2 = 0 -> sigma_B = 0; magnitude scales as (mu/p)^2 ~ (mean-free-path)^2
    # i.e. second order in Knudsen number Kn (Chapman & Cowling, Burnett terms ~ Kn^2)


def zubarev_nonequilibrium_operator(E, F, A, T):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Nonequilibrium Statistical Mechanics', 'Zubarev NSO']
    function: "Representative unnormalized local-equilibrium weight of the Zubarev nonequilibrium statistical operator for one conjugate (thermodynamic-force, observable) pair: w = exp(-(E - F*A)/(k_B*T)). The full Zubarev NSO is rho ~ exp(-(H - sum_n F_n(t)*A_n)); this returns the single-pair statistical weight (generalized Gibbs factor) at the local temperature T."
    y_as_x: []
    :param E: "Microstate energy E in J (matrix element of H)"
    :param F: "Thermodynamic conjugate force F in J per unit of A (Lagrange multiplier times k_B*T)"
    :param A: "Value of the conserved/observable quantity A (units conjugate to F such that F*A is in J)"
    :param T: "Local absolute temperature T in K"
    :return: "Representative Zubarev local-equilibrium weight w (dimensionless)"
    '''
    return float(np.exp(-(E - F * A) / (k_B * T)))
    # check: F*A = E -> exponent 0 -> w = 1 (local-equilibrium reference reduces to unity)