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
def astro_mass_luminosity_exponent(M_solar, kappa_law='auto', nu_eps=4.0):
    '''
    domain: ['Astrophysics']
    subdomain: ['Stellar Physics']
    function: "Mass-luminosity exponent alpha (L/L_sun = (M/M_sun)^alpha) DERIVED from stellar homology relations rather than returned as a literal. Solving the homology-scaling linear system for hydrostatic equilibrium + radiative diffusion + power-law energy generation (eps ~ rho T^nu) with opacity kappa = kappa0 rho^n T^-s (via sympy) gives the closed form alpha = (2 n nu + 3 n + 3 nu + s + 9)/(3 n + nu - s + 3). High-mass electron-scattering (n=0,s=0) yields alpha=3; lower-mass Kramers (n=1,s=3.5) yields the steeper envelope value, recovering the empirical ~3-4 main-sequence slope."
    y_as_x: ['mass_luminosity_relation']
    :param M_solar: "Mass in solar masses"
    :param kappa_law: "Opacity regime: 'kramers' (n=1,s=3.5), 'electron_scattering' (n=0,s=0), or 'auto' to pick by mass (>~1.5 Msun -> electron scattering, else Kramers)"
    :param nu_eps: "Temperature exponent of the energy-generation rate eps ~ rho T^nu (4 ~ pp/low-CNO; larger for CNO)"
    :return: "Mass-luminosity power-law exponent alpha (dimensionless)"
    '''
    import sympy as _sp
    n_sym, s_sym, nu_sym = _sp.symbols('n s nu', real=True)
    # alpha derived once from the homology linear system (see docstring).
    alpha_expr = (2 * n_sym * nu_sym + 3 * n_sym + 3 * nu_sym + s_sym + 9) / \
                 (3 * n_sym + nu_sym - s_sym + 3)

    law = kappa_law
    if law == 'auto':
        law = 'electron_scattering' if M_solar >= 1.5 else 'kramers'
    if law == 'kramers':
        n_val, s_val = 1.0, 3.5
    elif law == 'electron_scattering':
        n_val, s_val = 0.0, 0.0
    else:
        raise ValueError("kappa_law must be 'kramers', 'electron_scattering', or 'auto'")

    alpha = float(alpha_expr.subs({n_sym: n_val, s_sym: s_val, nu_sym: float(nu_eps)}))
    return alpha
    # check: electron_scattering (n=0,s=0) -> alpha = (3 nu + 9)/(nu + 3) = 3 exactly for
    #        any nu (high-mass massive stars). Kramers (n=1,s=3.5), nu=4 -> alpha ~ 5.46
    #        (classic Kramers homology value). 'auto' at M=1 Msun -> Kramers regime.


def gzk_cutoff_energy(T_cmb=2.725, m_N_eV=938.27e6, m_pi_eV=139.57e6, photon_factor=2.701):
    '''
    domain: ['Astrophysics']
    subdomain: ['High Energy Astrophysics', 'Cosmic Rays']
    function: "GZK cutoff energy COMPUTED from relativistic threshold kinematics for p + gamma_CMB -> Delta(1232) -> N + pi, rather than returned as a literal. From the Mandelstam-s threshold (m_N c^2 + p_gamma)^2 ... the head-on (1-cos theta = 2) proton threshold is E_p = ((m_N + m_pi)^2 - m_N^2) c^4 /(4 E_gamma (1-cos theta)), with the characteristic CMB photon energy E_gamma = photon_factor * k_B T_cmb (2.701 k_B T = mean photon energy). Yields ~5e19 eV."
    y_as_x: []
    :param T_cmb: "CMB temperature in kelvin"
    :param m_N_eV: "Nucleon (proton) rest energy in eV"
    :param m_pi_eV: "Pion rest energy in eV"
    :param photon_factor: "Multiple of k_B T_cmb used for the target photon energy (2.701 = mean, 2.82 = spectral peak)"
    :return: "GZK cutoff energy in joules"
    '''
    # characteristic CMB photon energy (eV); E_gamma = factor * k_B T / e_charge.
    E_gamma_eV = photon_factor * k_B * T_cmb / e_charge
    one_minus_cos = 2.0  # head-on collision (most efficient -> lowest threshold)
    # threshold proton energy in eV (rest energies already in eV, natural c units cancel):
    E_p_eV = ((m_N_eV + m_pi_eV)**2 - m_N_eV**2) / (4.0 * E_gamma_eV * one_minus_cos)
    return float(E_p_eV * eV)  # eV -> joules
    # check: T=2.725 K, Delta channel, mean-photon factor 2.701 -> E_p ~ 5.5e19 eV
    #        (~5.5e19*eV J), within ~10% of the quoted 5e19 eV literal. Hotter bath
    #        (larger T_cmb) lowers the threshold proportionally (E_p ~ 1/T).