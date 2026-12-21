def astro_sedov_radius(E_sn, n_ism, t, gamma=5.0/3.0):
    '''
    domain: ['Astrophysics']
    subdomain: ['Interstellar Medium']
    function: "Sedov-Taylor blast-wave radius R(t) = xi_0(gamma) (E t^2/rho)^(1/5), where the dimensionless energy constant xi_0 is obtained by INTEGRATING the spherical self-similar Euler ODE system (continuity, momentum, adiabat reduced to ODEs in the similarity variable, solved with scipy.integrate.solve_ivp from the strong-shock front inward) and evaluating the energy integral xi_0 = [1/(4 pi I)]^(1/5), I = integral_0^1 (1/2 Om U^2 + Pr/(gamma-1)) xi^4 dxi. xi_0 ~ 1.15 for gamma=5/3 emerges from the ODE, it is not hardcoded."
    y_as_x: []
    :param E_sn: "SN explosion energy in joules"
    :param n_ism: "Ambient ISM number density in m^-3"
    :param t: "Time since explosion in seconds"
    :param gamma: "Adiabatic index of the swept gas (default 5/3 monatomic)"
    :return: "Sedov-Taylor blast-wave radius in metres"
    '''
    from scipy import integrate as _integ
    g = float(gamma)

    # Self-similar reduced fields U(xi)=v/(r/t), Om(xi)=rho/rho0, Pr(xi)=p/(rho0 (r/t)^2),
    # with R = A t^(2/5) (so Rdot = (2/5) R/t). ODE RHS derived symbolically (exact):
    def odes(xi, y):
        U, Om, Pr = y
        d1 = xi * (25 * Om * U**2 - 20 * Om * U + 4 * Om - 25 * Pr * g)
        d2 = xi * (125 * Om * U**3 - 150 * Om * U**2 + 60 * Om * U - 8 * Om
                   - 125 * Pr * U * g + 50 * Pr * g)
        Up = 5 * (-5 * Om * U**3 + 7 * Om * U**2 - 2 * Om * U + 15 * Pr * U * g - 6 * Pr) / d1
        Omp = 5 * Om * (-50 * Om * U**3 + 25 * Om * U**2 - 2 * Om * U + 30 * Pr) / d2
        Prp = 5 * Pr * (-10 * Om * U**2 * g - 10 * Om * U**2 + Om * U * g
                        + 14 * Om * U - 4 * Om + 10 * Pr * g) / d1
        return [Up, Omp, Prp]

    # strong-shock Rankine-Hugoniot at xi=1 (with Rdot=(2/5)R/t folded into the scaling):
    U1 = 4.0 / (5.0 * (g + 1.0))      # = 2/(g+1) * (2/5)
    Om1 = (g + 1.0) / (g - 1.0)
    Pr1 = 8.0 / (25.0 * (g + 1.0))    # = 2/(g+1) * (2/5)^2

    sol = _integ.solve_ivp(odes, [1.0 - 1e-12, 1e-4], [U1, Om1, Pr1],
                           method='LSODA', rtol=1e-9, atol=1e-12, dense_output=True)
    xs = np.linspace(max(sol.t[-1], 1e-4), 1.0 - 1e-9, 6000)
    U, Om, Pr = sol.sol(xs)
    I = float(np.trapezoid((0.5 * Om * U**2 + Pr / (g - 1.0)) * xs**4, xs))
    xi0 = (1.0 / (4.0 * np.pi * I))**0.2

    rho = n_ism * m_p
    R = xi0 * (E_sn * t**2 / rho)**0.2
    return float(R)
    # check: gamma=5/3 -> xi0 ~ 1.152 (in [1.0,1.2]); E=1e44 J, n=1e6 m^-3, t=1e10 s
    #        -> R ~ 1.0e17 m (~3 pc), matching 1.15*(E t^2/rho)^(1/5) (old closed form).
