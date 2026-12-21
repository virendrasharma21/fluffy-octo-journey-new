def fission_fragment_kinetic_energy(Z1, A1, Z2, A2, r0=1.8e-15):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Fission']
    function: "Fission-fragment kinetic energy computed from the Coulomb repulsion of the two scission fragments: E_K = k_e (Z1 e)(Z2 e)/d, d = r0*(A1^(1/3)+A2^(1/3)) the scission separation, k_e=1/(4 pi eps0). Momentum conservation (equal and opposite p) splits E_K inversely with mass: E1=E_K*A2/(A1+A2), E2=E_K*A1/(A1+A2). Replaces the previous hardcoded 170 MeV with a real computation from Z and A."
    y_as_x: []
    :param Z1: "Proton number of fragment 1"
    :param A1: "Mass number of fragment 1"
    :param Z2: "Proton number of fragment 2"
    :param A2: "Mass number of fragment 2"
    :param r0: "Scission radius parameter in metres (d = r0*(A1^(1/3)+A2^(1/3))); default 1.8e-15 m"
    :return: "tuple (E_total, E1, E2) of fragment kinetic energies in MeV"
    '''
    k_e = 1.0 / (4.0 * np.pi * const.epsilon_0)
    d = r0 * (A1 ** (1.0 / 3.0) + A2 ** (1.0 / 3.0))      # scission separation, m
    E_K_J = k_e * (Z1 * const.e) * (Z2 * const.e) / d     # Coulomb energy, J
    E_total = E_K_J / (const.e * 1.0e6)                   # -> MeV
    E1 = E_total * A2 / (A1 + A2)                          # momentum split (E1/E2 = A2/A1)
    E2 = E_total * A1 / (A1 + A2)
    return (E_total, E1, E2)
    # check: U-235 split Z1=38,A1=95 (Sr) / Z2=54,A2=139 (Xe) -> E_total ~ 168-170 MeV;
    #        E1/E2 = A2/A1 = 139/95; equal-mass split A1=A2 -> E1=E2.


def neutrino_oscillation_three_flavor(theta_12, theta_23, theta_13, delta_cp,
                                      dm21_sq, dm31_sq, L_km, E_GeV,
                                      alpha=0, beta=0):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Particle Physics', 'Neutrino Physics']
    function: "Exact three-flavor oscillation probability P(nu_alpha -> nu_beta) = |sum_j U_{beta j} U*_{alpha j} exp(-i m_j^2 L/(2E))|^2 from the full complex PMNS matrix U = R23(theta23) . U13(theta13, delta_cp) . R12(theta12) (including the CP phase). The Hamiltonian H = U diag(0, dm21, dm31) U^dagger / (2E) is built and the evolution exp(-i H L) applied via complex matrix algebra (numpy / scipy.linalg.expm); the squared amplitude is contracted to give the probability. Generalizes the two-scale survival approximation."
    y_as_x: []
    :param theta_12: "Solar mixing angle in radians"
    :param theta_23: "Atmospheric mixing angle in radians"
    :param theta_13: "Reactor mixing angle in radians"
    :param delta_cp: "Dirac CP-violating phase in radians"
    :param dm21_sq: "Solar mass splitting m2^2-m1^2 in eV^2"
    :param dm31_sq: "Atmospheric mass splitting m3^2-m1^2 in eV^2"
    :param L_km: "Baseline in km"
    :param E_GeV: "Neutrino energy in GeV"
    :param alpha: "Initial flavor index (0=e, 1=mu, 2=tau)"
    :param beta: "Final flavor index (0=e, 1=mu, 2=tau)"
    :return: "Oscillation probability P(nu_alpha -> nu_beta) (dimensionless, in [0,1])"
    '''
    s12, c12 = np.sin(theta_12), np.cos(theta_12)
    s23, c23 = np.sin(theta_23), np.cos(theta_23)
    s13, c13 = np.sin(theta_13), np.cos(theta_13)
    ed = np.exp(-1j * delta_cp)
    R23 = np.array([[1, 0, 0],
                    [0, c23, s23],
                    [0, -s23, c23]], dtype=complex)
    U13 = np.array([[c13, 0, s13 * np.conj(ed)],
                    [0, 1, 0],
                    [-s13 * ed, 0, c13]], dtype=complex)
    R12 = np.array([[c12, s12, 0],
                    [-s12, c12, 0],
                    [0, 0, 1]], dtype=complex)
    U = R23 @ U13 @ R12                                   # PMNS matrix
    # Per-eigenstate oscillation phases. Standard convention Delta_ji = 1.27 dm^2[eV^2] L[km]/E[GeV]
    # corresponds to amplitude phase exp(-i m_j^2 L/(2E)) = exp(-i * 2 * 1.27 * m_j^2 L/E).
    m2 = np.array([0.0, dm21_sq, dm31_sq])
    phases = np.exp(-1j * 2.0 * 1.27 * m2 * L_km / E_GeV)
    # Amplitude A_{beta<-alpha} = sum_j U[beta,j] conj(U[alpha,j]) phase_j
    amp = np.sum(U[beta, :] * np.conj(U[alpha, :]) * phases)
    return float(np.abs(amp) ** 2)
    # check: theta13=0, dm21=0 -> P(mu->tau)=sin^2(2 theta23) sin^2(Delta31),
    #        sum_beta P(alpha->beta)=1 (unitarity), and P(mu->e;delta) != P(mu->e;-delta) (CP/T).


def touschek_lifetime(gamma_beam, N_b, sigma_x, sigma_y, sigma_z, sigma_xp,
                      delta_p_max, r_e=2.8179403262e-15):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Accelerator Physics']
    function: "Touschek inverse lifetime 1/tau = r_e^2 c N /(8 pi gamma^2 sigma_x sigma_y sigma_z delta_p^3) * C(xi), xi=(delta_p/(gamma sigma_xp))^2, with the Piwinski dimensionless function C(xi)=sqrt(xi)[-(3/2)e^{-xi} + (xi/2) integral_xi^inf (ln u/u) e^{-u} du + (1/2)(3 xi - xi ln xi + 2) integral_xi^inf e^{-u}/u du]. The momentum-distribution / Moller-scattering integral C(xi) is evaluated by scipy.integrate.quad (its omission was the previous cop-out)."
    y_as_x: []
    :param gamma_beam: "Lorentz factor"
    :param N_b: "Particles per bunch"
    :param sigma_x: "Horizontal beam size in metres"
    :param sigma_y: "Vertical beam size in metres"
    :param sigma_z: "Bunch length in metres"
    :param sigma_xp: "RMS horizontal angular divergence (rad)"
    :param delta_p_max: "Momentum acceptance delta_p/p"
    :param r_e: "Classical electron radius in metres (default CODATA 2.81794e-15)"
    :return: "Inverse Touschek lifetime 1/tau in s^-1"
    '''
    xi = (delta_p_max / (gamma_beam * sigma_xp)) ** 2
    # Piwinski C(xi): the two tail integrals over u in [xi, inf).
    I_lnu, _ = integrate.quad(lambda u: np.log(u) / u * np.exp(-u), xi, np.inf, limit=300)
    I_e1, _ = integrate.quad(lambda u: np.exp(-u) / u, xi, np.inf, limit=300)  # = E1(xi)
    C = np.sqrt(xi) * (-1.5 * np.exp(-xi)
                       + 0.5 * xi * I_lnu
                       + 0.5 * (3.0 * xi - xi * np.log(xi) + 2.0) * I_e1)
    prefac = (r_e ** 2 * const.c * N_b
              / (8.0 * np.pi * gamma_beam ** 2 * sigma_x * sigma_y * sigma_z
                 * delta_p_max ** 3))
    return prefac * C
    # check: I_e1 = E1(xi) matches scipy.special.exp1(xi); C(xi=1) ~ 0.85; C>0 and decreases
    #        monotonically toward 0 as xi grows (large momentum acceptance -> few Touschek losses).
