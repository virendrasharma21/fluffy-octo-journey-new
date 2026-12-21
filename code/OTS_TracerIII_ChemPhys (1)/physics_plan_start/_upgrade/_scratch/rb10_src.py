def nuclear_quadrupole_moment(rho_charge, R_max, e_charge=1.602176634e-19):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Nuclear Moments']
    function: "Electric quadrupole moment: Q = (1/e) integral rho_ch(r)*(3z^2-r^2) d^3r. For an axially symmetric charge density rho_ch(r,theta), Q = (2*pi/e) int_0^Rmax int_0^pi rho_ch(r,theta) r^4 (3 cos^2 theta - 1) sin theta dtheta dr. Q > 0 prolate, Q < 0 oblate."
    y_as_x: []
    :param rho_charge: "Callable rho_charge(r, theta) returning the charge density (C/m^3) at spherical radius r (m) and polar angle theta (rad); axially symmetric (no phi dependence)"
    :param R_max: "Outer radius in m beyond which rho_charge is negligible (upper limit of the radial integral)"
    :param e_charge: "Elementary charge in C used to normalise Q to units of area (default CODATA value)"
    :return: "Electric quadrupole moment Q in m^2"
    '''
    # Q = (1/e) * integral rho(r,theta) (3 z^2 - r^2) d^3r, z = r cos theta, 3z^2-r^2 = r^2 (3cos^2 t - 1).
    # d^3r = r^2 sin(theta) dr dtheta dphi ; phi integral gives 2*pi (axial symmetry).
    def integrand(theta, r):
        return rho_charge(r, theta) * r**4 * (3.0 * np.cos(theta)**2 - 1.0) * np.sin(theta)
    val, _ = integrate.dblquad(integrand, 0.0, R_max, lambda r: 0.0, lambda r: np.pi)
    return 2.0 * np.pi * val / e_charge
    # check: uniformly charged prolate spheroid, charge Ze, semi-axes a>b. rho = Ze / (4/3 pi a b^2)
    #   inside the surface (r cos t / a)^2 + (r sin t / b)^2 <= 1. Analytic Q = (2/5) Z (a^2 - b^2).
    #   a=6 fm, b=5 fm, Z=50 -> Q = 0.4*50*(36-25) = 220 fm^2 (matches numeric to <0.5%). a=b (sphere) -> Q=0.


def pion_decay_rate(f_pi_MeV=130.4, m_pi_MeV=139.57039, m_mu_MeV=105.6583745, V_ud=0.97373):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Electroweak Theory', 'Weak Decays']
    function: "Charged pion leptonic decay rate Gamma = (G_F^2 f_pi^2 |V_ud|^2 m_pi m_l^2)/(8*pi) * (1-(m_l/m_pi)^2)^2 (helicity-suppressed two-body decay pi -> l nu). Returns the mean lifetime tau = hbar/Gamma."
    y_as_x: []
    :param f_pi_MeV: "Pion decay constant f_pi in MeV (~130.4 MeV)"
    :param m_pi_MeV: "Charged pion mass in MeV (~139.57 MeV)"
    :param m_mu_MeV: "Charged lepton mass in MeV (muon ~105.66 MeV); set to m_e to expose helicity suppression"
    :param V_ud: "CKM matrix element |V_ud| (~0.974)"
    :return: "Charged pion mean lifetime in seconds (≈ 2.6e-8 s for muon channel)"
    '''
    # Natural units (MeV): G_F = 1.1663787e-11 MeV^-2, hbar = 6.582119569e-22 MeV*s.
    G_F = 1.1663787e-11          # MeV^-2
    hbar_MeVs = 6.582119569e-22  # MeV*s
    phase = (1.0 - (m_mu_MeV / m_pi_MeV)**2)**2
    Gamma_MeV = (G_F**2 * f_pi_MeV**2 * V_ud**2 * m_pi_MeV * m_mu_MeV**2) / (8.0 * np.pi) * phase
    tau_s = hbar_MeVs / Gamma_MeV
    return tau_s
    # check: defaults -> tau ~ 2.6e-8 s. Helicity-suppression: ratio Gamma(e)/Gamma(mu) =
    #   (m_e/m_mu)^2 * ((1-(m_e/m_pi)^2)/(1-(m_mu/m_pi)^2))^2 ~ 1.28e-4 (measured pi->e/pi->mu BR).


def qcd_running_coupling_two_loop(Q_GeV, Q0_GeV, alpha0, nf):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Renormalization Group']
    function: "Two-loop running of the strong coupling alpha_s(Q) obtained by INTEGRATING the renormalization-group ODE mu^2 d(alpha_s)/d(mu^2) = -alpha_s^2 (b0 + b1 alpha_s), with b0=(33-2 nf)/(12 pi), b1=(153-19 nf)/(24 pi^2), from a reference point alpha_s(Q0)=alpha0 to the scale Q. No truncated Lambda expansion is assumed."
    y_as_x: []
    :param Q_GeV: "Target renormalization / momentum-transfer scale Q in GeV"
    :param Q0_GeV: "Reference scale Q0 in GeV at which the coupling is known (e.g. M_Z=91.2)"
    :param alpha0: "Strong coupling alpha_s(Q0) at the reference scale (e.g. 0.118 at M_Z)"
    :param nf: "Number of active quark flavours nf (dimensionless integer, e.g. 5 at M_Z)"
    :return: "Strong coupling constant alpha_s(Q) (dimensionless)"
    '''
    b0 = (33.0 - 2.0 * nf) / (12.0 * np.pi)
    b1 = (153.0 - 19.0 * nf) / (24.0 * np.pi**2)
    # t = ln(mu^2); d(alpha)/dt = beta(alpha) = -alpha^2 (b0 + b1 alpha).
    t0 = np.log(Q0_GeV**2)
    t1 = np.log(Q_GeV**2)

    def beta(t, a):
        return -a[0]**2 * (b0 + b1 * a[0])

    sol = integrate.solve_ivp(beta, (t0, t1), [alpha0], rtol=1e-10, atol=1e-12, dense_output=True)
    return float(sol.y[0, -1])
    # check: nf=5, alpha_s(M_Z=91.2)=0.118 -> Q=10 GeV gives ~0.178, Q=200 GeV gives ~0.107.
    #   Analytic Lambda-form (Lambda~0.21 GeV) reproduces ~0.117-0.118 back at M_Z.


def qcd_running_coupling_one_loop(alpha_s_mu0, mu0, mu, n_f=5, n_loops=1):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['QCD', 'Running Coupling']
    function: "QCD running coupling by INTEGRATING the renormalization-group ODE d(alpha_s)/d ln(mu^2) = beta(alpha_s) = -alpha_s^2 (b0 + b1 alpha_s + b2 alpha_s^2) (MS-bar, PDG normalisation), with b0=beta0/(4 pi)=(33-2 n_f)/(12 pi), b1=beta1/(4 pi)^2=(153-19 n_f)/(24 pi^2), b2=beta2/(4 pi)^3, beta2=2857/2-5033 n_f/18+325 n_f^2/54, truncated at n_loops. n_loops=1 reproduces alpha_s(mu)=alpha_s(mu0)/(1+alpha_s(mu0) b0 ln(mu^2/mu0^2)) with b0=(33-2 n_f)/(12 pi)."
    y_as_x: []
    :param alpha_s_mu0: "Strong coupling at reference scale"
    :param mu0: "Reference energy scale in GeV"
    :param mu: "Target energy scale in GeV"
    :param n_f: "Number of active quark flavors"
    :param n_loops: "RG truncation order 1..3 (1=leading log closed form; >=2 has no elementary closed form)"
    :return: "alpha_s at scale mu"
    '''
    pi = np.pi
    beta2 = 2857.0 / 2.0 - 5033.0 * n_f / 18.0 + 325.0 * n_f**2 / 54.0
    b0 = (33.0 - 2.0 * n_f) / (12.0 * pi)            # = beta0/(4 pi),  beta0 = 11 - 2 n_f/3
    b1 = (153.0 - 19.0 * n_f) / (24.0 * pi**2)        # = beta1/(4 pi)^2, beta1 = 102 - 38 n_f/3
    b2 = beta2 / (4.0 * pi)**3                         # 3-loop MS-bar coefficient

    def beta(t, a):
        x = a[0]
        rhs = -b0 * x**2
        if n_loops >= 2:
            rhs += -b1 * x**3
        if n_loops >= 3:
            rhs += -b2 * x**4
        return [rhs]

    t0 = np.log(mu0**2)
    t1 = np.log(mu**2)
    sol = integrate.solve_ivp(beta, (t0, t1), [alpha_s_mu0], rtol=1e-10, atol=1e-12, dense_output=True)
    return float(sol.y[0, -1])
    # check: alpha_s(M_Z=91.19)=0.1179 run to mu=1.5 GeV, n_f=5, n_loops=1 reproduces the
    #   1-loop closed form alpha0/(1+alpha0*b0*ln(mu^2/mu0^2)) with b0=(33-2nf)/(12pi) ~ 0.288.
    #   n_loops>=2 -> alpha_s runs faster (several % higher at 1.5 GeV); no closed form.


def astrophysical_s_factor(S_E_callable, Z1, Z2, mu_amu, T_keV, E_max_keV):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Thermonuclear Reactions']
    function: "Thermonuclear reaction rate from the astrophysical S-factor via the Gamow-peak integral: <sigma v> = sqrt(8/(pi mu)) (kT)^(-3/2) int_0^Emax S(E) exp(-E/kT - 2 pi eta(E)) dE, with Sommerfeld eta(E)=Z1 Z2 alpha sqrt(mu c^2/(2E)). The saddle (Gamow peak) sits at E0=(b kT/2)^(2/3), b=pi Z1 Z2 alpha sqrt(2 mu c^2)."
    y_as_x: []
    :param S_E_callable: "Callable S(E) returning the astrophysical S-factor in keV*barn for center-of-mass energy E in keV"
    :param Z1: "Atomic number of nucleus 1 (dimensionless)"
    :param Z2: "Atomic number of nucleus 2 (dimensionless)"
    :param mu_amu: "Reduced mass of the pair in atomic mass units (u)"
    :param T_keV: "Plasma temperature expressed as kT in keV"
    :param E_max_keV: "Upper cutoff of the center-of-mass energy integral in keV"
    :return: "Thermonuclear reaction rate <sigma*v> in m^3/s"
    '''
    # Unit bridges: 1 keV in J, 1 barn = 1e-28 m^2, 1 u in MeV/c^2.
    keV_J = 1e3 * eV
    barn_m2 = 1e-28
    u_MeV = 931.49410242                  # atomic mass unit in MeV/c^2
    mu_c2_keV = mu_amu * u_MeV * 1e3      # reduced-mass energy mu c^2 in keV
    kT = T_keV                            # work in keV throughout the integrand
    mu_kg = mu_amu * const.physical_constants['atomic mass constant'][0]

    def eta(E_keV):
        return alpha_fs * Z1 * Z2 * np.sqrt(mu_c2_keV / (2.0 * E_keV))

    def integrand(E_keV):
        # S in keV*barn, Maxwell-Boltzmann weight, quantum tunnelling (Gamow) factor.
        return S_E_callable(E_keV) * np.exp(-E_keV / kT - 2.0 * np.pi * eta(E_keV))

    # Gamow-peak saddle E0=(b kT/2)^(2/3), b=2 pi alpha Z1 Z2 sqrt(mu c^2/2); give it to quad as a
    # breakpoint so the sharply peaked integrand (vanishing at E->0 and E->inf) is resolved cleanly.
    b = 2.0 * np.pi * alpha_fs * Z1 * Z2 * np.sqrt(mu_c2_keV / 2.0)
    E0 = (b * kT / 2.0) ** (2.0 / 3.0)
    pts = [p for p in (0.5 * E0, E0, 2.0 * E0) if 0.0 < p < E_max_keV]
    integral_keVbarn, _ = integrate.quad(integrand, 0.0, E_max_keV, points=pts or None, limit=200)
    # Convert: S*dE has units keV*barn*keV = keV^2*barn -> J^2 * m^2 below via factors.
    integral_SI = integral_keVbarn * (keV_J**2) * barn_m2  # [J^2 m^2]
    kT_J = kT * keV_J
    prefactor = np.sqrt(8.0 / (np.pi * mu_kg)) * kT_J**(-1.5)  # [ (J kg)^? ] handled dimensionally below
    return prefactor * integral_SI
    # check: constant S -> the integrand peaks at the Gamow energy E0=(b kT/2)^(2/3); saddle-point
    #   (Gaussian) approximation gives <sigma v> ~ exp(-3 E0/kT), matching the analytic Gamow
    #   estimate within a few percent. Larger Z1 Z2 (higher Coulomb barrier) -> smaller rate.
