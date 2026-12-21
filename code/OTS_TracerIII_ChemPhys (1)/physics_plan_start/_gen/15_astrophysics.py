# ================================================================================
# DOMAIN 15: ASTROPHYSICS — missing-equation completions
# Generated for RLVR ground-truth library. SI units. Standard textbook forms.
# Available names (no imports/redefines): np; scipy special, optimize, integrate,
# stats; constants c, h, hbar, k_B, e_charge, m_e, m_p, m_n, N_A, G, epsilon_0,
# mu_0, sigma_SB, R_gas, alpha_fs, a_0, Ry_eV, mu_B, mu_N, Phi_0, eV.
# ================================================================================


def bow_shock_standoff(R_obstacle, gamma=5.0/3.0):
    '''
    domain: ['Astrophysics']
    subdomain: ['Plasma Astrophysics', 'Shocks']
    function: "Gas-dynamic bow-shock standoff distance ahead of a blunt obstacle (Spreiter): Delta = 1.1*R*(rho1/rho2), with the strong-shock density jump rho2/rho1 = (gamma+1)/(gamma-1), giving Delta = 1.1*R*(gamma-1)/(gamma+1)"
    y_as_x: []
    :param R_obstacle: "Effective (nose) radius of the obstacle/magnetopause in metres"
    :param gamma: "Adiabatic index of the upstream gas (default 5/3 monatomic)"
    :return: "Bow-shock standoff distance Delta in metres"
    '''
    return 1.1 * R_obstacle * (gamma - 1.0) / (gamma + 1.0)
    # check: gamma=5/3 -> 1.1*(2/3)/(8/3)=1.1*0.25=0.275*R (Spreiter ~0.27-0.3); R=1 -> 0.275 m; dimensions [m]


def maser_condition(n_upper, g_upper, n_lower, g_lower):
    '''
    domain: ['Astrophysics']
    subdomain: ['Radiative Processes', 'Masers']
    function: "Maser / population-inversion criterion (negative optical depth): returns True when the upper-level population per statistical weight exceeds the lower, n_upper/g_upper > n_lower/g_lower"
    y_as_x: []
    :param n_upper: "Number density of the upper energy level in m^-3"
    :param g_upper: "Statistical weight (degeneracy) of the upper level (dimensionless)"
    :param n_lower: "Number density of the lower energy level in m^-3"
    :param g_lower: "Statistical weight (degeneracy) of the lower level (dimensionless)"
    :return: "Boolean: True if the populations are inverted (maser action possible, tau<0)"
    '''
    return bool(n_upper / g_upper > n_lower / g_lower)
    # check: (10,1,5,1)->True (inverted); (5,1,10,1)->False (thermal); equal-g LTE non-inversion -> False


def photoionization_cross_section(frequency, nu_threshold, sigma_0=6.3e-22):
    '''
    domain: ['Astrophysics']
    subdomain: ['Radiative Processes', 'Photoionization']
    function: "Hydrogenic photoionization cross-section near threshold (Kramers leading term): sigma(nu) = sigma_0*(nu_threshold/nu)^3 for nu >= nu_threshold, else 0; sigma_0 ~ 6.3e-22 m^2 (6.3e-18 cm^2) for ground-state H at threshold"
    y_as_x: []
    :param frequency: "Photon frequency nu in Hz"
    :param nu_threshold: "Ionization threshold frequency nu_threshold in Hz (nu_t = chi/h; 3.288e15 Hz for H)"
    :param sigma_0: "Cross-section at threshold in m^2 (default 6.3e-22 m^2 for hydrogen ground state)"
    :return: "Photoionization cross-section in m^2 (0 below threshold)"
    '''
    if frequency < nu_threshold:
        return 0.0
    return sigma_0 * (nu_threshold / frequency)**3
    # check: nu=nu_t -> sigma_0=6.3e-22 m^2; nu=2*nu_t -> sigma_0/8=7.875e-23; nu<nu_t -> 0; dimensions [m^2]


def plummer_model_potential(M_total, a_scale, r):
    '''
    domain: ['Astrophysics']
    subdomain: ['Galactic Dynamics', 'Mass Models']
    function: "Plummer-sphere gravitational potential: Phi(r) = -G*M/sqrt(r^2 + a^2)"
    y_as_x: []
    :param M_total: "Total mass of the Plummer sphere in kg"
    :param a_scale: "Plummer scale radius a in metres"
    :param r: "Spherical radius from the centre in metres"
    :return: "Gravitational potential Phi in J/kg (m^2/s^2), negative"
    '''
    return -G * M_total / np.sqrt(r**2 + a_scale**2)
    # check: r=0 -> -G*M/a (central potential); r>>a -> -G*M/r (Keplerian); always <=0; dimensions [m^2/s^2]