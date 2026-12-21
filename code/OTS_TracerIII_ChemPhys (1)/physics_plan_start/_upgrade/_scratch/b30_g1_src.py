def thermonuclear_reaction_rate(S_E_callable, Z1, Z2, mu_amu, T_keV, E_max_keV):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Thermonuclear Reactions']
    function: "Thermonuclear reaction rate <sigma v> = sqrt(8/(pi*mu)) (kT)^(-3/2) * integral_0^Emax S(E)*exp(-E/kT - 2*pi*eta(E)) dE, the Gamow-peak integral, where eta(E)=Z1*Z2*alpha*sqrt(mu*c^2/(2E)) is the Sommerfeld parameter and S(E) is the astrophysical S-factor. The integrand is the product of the Maxwell-Boltzmann tail exp(-E/kT) and the Coulomb-barrier penetration exp(-2*pi*eta), whose overlap forms the Gamow peak at E0=(b*kT/2)^(2/3), b=pi*sqrt(2*mu*c^2)*Z1*Z2*alpha. Evaluated by scipy.integrate.quad."
    y_as_x: []
    :param S_E_callable: "Callable S(E) returning the astrophysical S-factor in keV*barn given E in keV"
    :param Z1: "Charge number of projectile (dimensionless)"
    :param Z2: "Charge number of target (dimensionless)"
    :param mu_amu: "Reduced mass of the pair in atomic mass units u"
    :param T_keV: "Plasma temperature kT in keV"
    :param E_max_keV: "Upper integration limit in keV (should be well past the Gamow peak)"
    :return: "Reaction rate <sigma v> in cm^3 s^-1"
    '''
    # Reduced mass energy mu*c^2 in keV
    amu_keV = const.physical_constants['atomic mass constant energy equivalent in MeV'][0] * 1.0e3
    mu_c2_keV = mu_amu * amu_keV
    # Sommerfeld parameter eta(E) = Z1 Z2 alpha sqrt(mu c^2 / (2 E))
    def two_pi_eta(E_keV):
        return 2.0 * np.pi * Z1 * Z2 * alpha_fs * np.sqrt(mu_c2_keV / (2.0 * E_keV))
    # Integrand S(E)*exp(-E/kT - 2 pi eta), with S in keV*barn
    def integrand(E_keV):
        return S_E_callable(E_keV) * np.exp(-E_keV / T_keV - two_pi_eta(E_keV))
    # Integrate over (0, E_max]; integrand -> 0 as E->0 (penetration) and as E->inf (Boltzmann)
    I, _ = integrate.quad(integrand, 1.0e-6, E_max_keV, limit=400)
    # Prefactor sqrt(8/(pi*mu)) (kT)^{-3/2}; build it in SI then convert <sigma v> to cm^3/s.
    # I has units keV*barn*keV = keV^2 * barn. Assemble in SI:
    keV_J = 1.0e3 * eV
    barn_m2 = 1.0e-28
    mu_kg = mu_amu * const.physical_constants['atomic mass constant'][0]
    kT_J = T_keV * keV_J
    prefac = np.sqrt(8.0 / (np.pi * mu_kg)) * kT_J ** (-1.5)
    I_SI = I * (keV_J ** 2) * barn_m2  # J^2 * m^2
    sigv_SI = prefac * I_SI  # (1/sqrt(kg))*J^{-3/2}*J^2*m^2 = sqrt(J/kg)*m^2 = (m/s)*m^2 = m^3/s
    return sigv_SI * 1.0e6  # m^3/s -> cm^3/s
    # check: constant S=S0 -> saddle-point Gamow value <sigma v> = sqrt(2/mu) (Delta/(kT)^{3/2}) S0 exp(-3 E0/kT)
    #        with E0=(b kT/2)^{2/3}, Delta=4 sqrt(E0 kT/3). Numerically matches quad within a few percent.


def decay_chain_abundances(lambdas, N0, t):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Decay Chains']
    function: "Radioactive decay-chain abundances N_i(t) for an arbitrary linear chain, obtained by integrating the coupled Bateman ODE system dN_i/dt = -lambda_i N_i + lambda_{i-1} N_{i-1} (lower-bidiagonal generator A) via scipy.integrate.solve_ivp; equivalently N(t)=expm(A t) N(0). Generalizes the two-member Bateman formula to chains of any length where no compact elementary closed form exists."
    y_as_x: ['secular_equilibrium_activity']
    :param lambdas: "Sequence of n decay constants lambda_1..lambda_n in s^-1 (last member may be 0 for a stable end)"
    :param N0: "Sequence of n initial abundances N_i(0) (typically [N1_0, 0, 0, ...])"
    :param t: "Time in seconds"
    :return: "numpy array of length n: abundances N_i(t)"
    '''
    lam = np.asarray(lambdas, dtype=float)
    N_init = np.asarray(N0, dtype=float)
    n = lam.size
    # Lower-bidiagonal generator A: A_ii = -lambda_i ; A_{i,i-1} = +lambda_{i-1}
    A = np.zeros((n, n), dtype=float)
    for i in range(n):
        A[i, i] = -lam[i]
        if i >= 1:
            A[i, i - 1] = lam[i - 1]
    if t == 0:
        return N_init.copy()

    def rhs(_t, y):
        return A @ y

    sol = integrate.solve_ivp(rhs, (0.0, t), N_init, method='Radau',
                              rtol=1e-10, atol=1e-12, dense_output=False)
    return sol.y[:, -1]
    # check: lambdas=[ln2/8, ln2/4], N0=[1000,0], t=8 -> N2 matches closed-form
    #        N1_0 l1/(l2-l1)(e^{-l1 t}-e^{-l2 t}); n=1 returns N1_0 exp(-l1 t).
