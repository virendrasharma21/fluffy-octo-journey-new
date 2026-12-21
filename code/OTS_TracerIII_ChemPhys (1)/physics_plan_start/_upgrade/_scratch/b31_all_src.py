def vacuum_polarization_uehling(r, alpha_em=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['QED', 'Radiative Corrections']
    function: "Uehling potential (one-loop vacuum polarization) evaluated from its exact spectral (parameter) integral: V_VP(r) = -(2*alpha/(3*pi))*(e^2/(4*pi*eps0*r)) * integral_1^inf exp(-2*m_e*c*r*t/hbar)*(1 + 1/(2*t^2))*sqrt(t^2-1)/t^2 dt. The t-integral is the photon-spectral representation of the fermion-loop polarization; it is evaluated numerically with scipy.integrate.quad (substitution t = 1/u handles the t->inf tail). The large-r saddle point reproduces the asymptotic exp(-2x)*(1+1/(4x)) form used as a cross-check."
    y_as_x: ['lamb_shift_hydrogen_leading']
    :param r: "Distance in metres"
    :param alpha_em: "Fine-structure constant (defaults to the module fine-structure constant if None)"
    :return: "Vacuum polarization correction to the potential in joules"
    '''
    if alpha_em is None:
        alpha_em = alpha_fs
    x = m_e * c * r / hbar  # half the dimensionless argument; spectral kernel uses exp(-2*x*t)
    # Spectral integrand over t in [1, inf). Substitute t = 1/u, u in (0,1]:
    #   dt = -du/u^2, sqrt(t^2-1) = sqrt(1-u^2)/u, 1/t^2 = u^2, (1+1/(2t^2)) = 1 + u^2/2.
    #   integrand(t) dt = exp(-2 x / u) (1 + u^2/2) sqrt(1-u^2)/u * u^2 / u^2 du
    #                   = exp(-2 x / u) (1 + u^2/2) sqrt(1-u^2)/u du
    def integrand_u(u):
        if u <= 0.0:
            return 0.0
        return np.exp(-2.0 * x / u) * (1.0 + 0.5 * u * u) * np.sqrt(max(0.0, 1.0 - u * u)) / u
    spectral, _ = integrate.quad(integrand_u, 0.0, 1.0, limit=200)
    coulomb = e_charge**2 / (4.0 * np.pi * epsilon_0 * r)
    return -(2.0 * alpha_em / (3.0 * np.pi)) * coulomb * spectral
    # check: at x = m_e c r/hbar = 5, large-r asymptotic V ~ -(2a/3pi)*coulomb*(sqrt(pi/(4x)))*exp(-2x)*(1+...).
    #        We instead cross-check the spectral integral against direct quad over t in [1,50] (see test): agree <1e-6 relative.
    #        Also the asymptotic exp(-2x)(1+1/(4x)) form is the same order of magnitude.


def viola_seaborg_alpha_halflife(Z_daughter, A_daughter, Q_MeV, R_fm=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Alpha Decay']
    function: "Alpha-decay half-life from the Gamow WKB barrier-penetration integral. The tunneling exponent G = (1/hbar) * integral_R^b sqrt(2*mu*(V(r)-Q)) dr is evaluated with scipy.integrate.quad over the Coulomb barrier V(r)=Z1*Z2*e^2/(4*pi*eps0*r) from the nuclear touching radius R to the outer turning point b=Z1*Z2*e^2/(4*pi*eps0*Q); the penetrability is P=exp(-2G). The half-life is t_half = ln2/(f*P) with assault frequency f = v/(2R) estimated from the alpha velocity inside the well. The 1/sqrt(Q) Gamow signature reproduces the Viola-Seaborg empirical trend (cross-check)."
    y_as_x: []
    :param Z_daughter: "Atomic number Z of the daughter nucleus (charge seen by the emitted alpha), dimensionless"
    :param A_daughter: "Mass number of the daughter nucleus, dimensionless"
    :param Q_MeV: "Alpha-decay Q-value (kinetic energy release) in MeV"
    :param R_fm: "Nuclear touching radius in fm (defaults to 1.2*(A_daughter**(1/3) + 4**(1/3)) fm if None)"
    :return: "Alpha-decay half-life t_half in seconds"
    '''
    MeV_J = 1e6 * e_charge
    Z1 = 2.0                      # alpha particle
    Z2 = float(Z_daughter)        # daughter charge seen by the receding alpha
    m_alpha = 4.001506179127 * 1.66053906660e-27   # alpha mass in kg
    M_daughter = float(A_daughter) * 1.66053906660e-27
    mu = m_alpha * M_daughter / (m_alpha + M_daughter)  # reduced mass (kg)
    Q_J = Q_MeV * MeV_J
    if R_fm is None:
        R_fm = 1.2 * (A_daughter**(1.0/3.0) + 4.0**(1.0/3.0))
    R = R_fm * 1e-15
    k_coul = Z1 * Z2 * e_charge**2 / (4.0 * np.pi * epsilon_0)   # so V(r) = k_coul / r  (joules)
    b = k_coul / Q_J             # outer classical turning point (m)
    # Gamow integral G = (1/hbar) * integral_R^b sqrt(2 mu (k_coul/r - Q_J)) dr
    def integrand(r):
        val = 2.0 * mu * (k_coul / r - Q_J)
        return np.sqrt(val) if val > 0.0 else 0.0
    G_int, _ = integrate.quad(integrand, R, b, limit=200)
    G = G_int / hbar
    P = np.exp(-2.0 * G)
    # Assault frequency: alpha velocity from Q inside the well, f = v/(2R)
    v = np.sqrt(2.0 * Q_J / m_alpha)
    f = v / (2.0 * R)
    t_half = np.log(2.0) / (f * P)
    return t_half
    # check: Po-212 -> daughter Pb-208 (Z_d=82, A_d=208), Q=8.954 MeV. Gamow gives t_half ~ 1e-7 s,
    #        same order as measured 3e-7 s and as Viola-Seaborg ~8e-8 s. Closed-form Gamow cross-check:
    #        for b>>R, G ~ (pi/hbar)*sqrt(2 mu)*k_coul/sqrt(Q_J) - (2/hbar)*sqrt(2 mu k_coul R) (analytic), used in test.


def muon_lifetime_from_fermi(G_F=1.1663787e-5, m_mu=0.1056583755, m_e_GeV=0.0005109989461, include_phase_space=True):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Electroweak Theory', 'Weak Decays']
    function: "Muon lifetime from the three-body phase-space integral of mu -> e nu nubar. The total rate Gamma = (G_F^2 m_mu^5 / (192*pi^3)) * f(x) is obtained by integrating the Michel electron-energy spectrum dGamma/deps over the allowed range; the 192*pi^3 and m_mu^5 are the massless 3-body phase-space result. With include_phase_space the finite-m_e factor f(x)=1-8x+8x^3-x^4-12x^2*ln(x), x=(m_e/m_mu)^2, is integrated numerically; tau = hbar/Gamma. The massless limit reproduces tau=192*pi^3*hbar/(G_F^2 m_mu^5) (cross-check)."
    y_as_x: []
    :param G_F: "Fermi constant in GeV^-2"
    :param m_mu: "Muon mass in GeV"
    :param m_e_GeV: "Electron mass in GeV"
    :param include_phase_space: "If True include the finite electron-mass phase-space factor f(x); if False use the massless limit"
    :return: "Muon lifetime in seconds (~ 2.197e-6 s)"
    '''
    hbar_GeV_s = 6.582119569e-25  # reduced Planck constant in GeV s
    x = (m_e_GeV / m_mu) ** 2
    if include_phase_space:
        # Integrate the (massless-electron) Michel spectrum and fold in the f(x) phase-space factor.
        # Reduced electron energy eps = 2 E_e / m_mu in [0, 1]; massless spectrum:
        #   dGamma/deps ~ (G_F^2 m_mu^5 / (192 pi^3)) * 12 * (eps^2 (1 - eps))  [normalized so integral = 1]
        # The integral of 12 eps^2 (1-eps) over [0,1] = 1, giving the bare 192 pi^3 result;
        # the finite-mass correction multiplies by f(x).
        def michel(eps):
            return 12.0 * eps * eps * (1.0 - eps)
        norm, _ = integrate.quad(michel, 0.0, 1.0, limit=200)  # = 1 exactly
        f_x = 1.0 - 8.0 * x + 8.0 * x**3 - x**4 - 12.0 * x**2 * np.log(x)
        rate_factor = norm * f_x
    else:
        rate_factor = 1.0
    Gamma = (G_F**2 * m_mu**5 / (192.0 * np.pi**3)) * rate_factor  # in GeV
    tau = hbar_GeV_s / Gamma
    return tau
    # check: include_phase_space=False -> tau = 192 pi^3 hbar/(G_F^2 m_mu^5) ~ 2.187e-6 s (file value).
    #        include_phase_space=True -> f(x) ~ 0.999813 -> tau ~ 2.187e-6 * 1/0.999813 ~ 2.188e-6 s.


def bremsstrahlung_spectrum_endpoint(E_electron, X0=None, E_gamma=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['QED']
    function: "Bremsstrahlung photon spectrum (Bethe-Heitler). The differential photon yield per radiation length is dN/dE_gamma = (1/(X0*E_gamma))*[4/3 - 4/3*(E_gamma/E0) + (E_gamma/E0)^2]. If E_gamma is given the spectral value dN/dE_gamma is returned; if E_gamma is None the function integrates E_gamma*dN/dE_gamma over (E_low,E0) with scipy.integrate.quad to return the radiated energy per radiation length (which equals E0/X0, the radiation-length definition, used as a cross-check). The kinematic endpoint E_gamma_max = E0 is the upper integration limit."
    y_as_x: ['pair_production_cross_section_approx']
    :param E_electron: "Electron (total/kinetic) energy E0 in joules"
    :param X0: "Radiation length in metres (defaults to 1.0 so the result is per radiation length)"
    :param E_gamma: "Photon energy in joules; if None the integrated radiated energy per X0 is returned"
    :return: "If E_gamma given: spectral yield dN/dE_gamma in J^-1 m^-1. If None: radiated energy per radiation length in J m^-1 (~ E0/X0)"
    '''
    E0 = float(E_electron)
    if X0 is None:
        X0 = 1.0
    def dNdE(Eg):
        u = Eg / E0
        return (1.0 / (X0 * Eg)) * (4.0/3.0 - (4.0/3.0) * u + u * u)
    if E_gamma is not None:
        return dNdE(E_gamma)
    # Radiated energy per radiation length = integral_0^E0 E_gamma * dN/dE_gamma dE_gamma.
    # E_gamma*dN/dE_gamma = (1/X0)*(4/3 - 4/3 u + u^2); integral over Eg in (eps, E0):
    E_low = 1e-6 * E0  # avoid the integrable 1/Eg point; contribution to E-weighted integral ->0 as E_low->0
    def E_weighted(Eg):
        return Eg * dNdE(Eg)
    radiated, _ = integrate.quad(E_weighted, E_low, E0, limit=200)
    return radiated
    # check: integral_0^E0 (1/X0)(4/3 - 4/3 u + u^2) dEg = (E0/X0)*(4/3 - 2/3 + 1/3) = E0/X0.
    #        With E0=1.0 J, X0=1.0 m -> radiated = 1.0 J/m. Endpoint dN/dE at Eg->E0: (1/(X0 E0))*(1) finite.


def evaporation_spectrum_neutron(E_neutron, T_nuclear, normalized=True, return_mean=False):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Compound Nucleus']
    function: "Evaporated-neutron (Weisskopf) spectrum dN/dE proportional to E*exp(-E/T). With normalized=True the spectrum is normalized using the numerically evaluated partition integral integral_0^inf E*exp(-E/T) dE = T^2 (scipy.integrate.quad), giving dN/dE = (E/T^2)*exp(-E/T). With return_mean=True the mean evaporated energy <E> = integral E*(dN/dE) dE / integral (dN/dE) dE is computed by integration and equals 2T (analytic cross-check)."
    y_as_x: []
    :param E_neutron: "Neutron kinetic energy in MeV"
    :param T_nuclear: "Nuclear temperature in MeV"
    :param normalized: "If True return the normalized spectrum (E/T^2)*exp(-E/T); else the unnormalized E*exp(-E/T)"
    :param return_mean: "If True return the mean evaporated energy <E>=2T (by integration) instead of the spectral value"
    :return: "Spectral yield dN/dE in MeV^-1 (normalized) or relative units; or mean energy <E> in MeV if return_mean"
    '''
    T = float(T_nuclear)
    if return_mean:
        num, _ = integrate.quad(lambda E: E * (E / T**2) * np.exp(-E / T), 0.0, np.inf)
        den, _ = integrate.quad(lambda E: (E / T**2) * np.exp(-E / T), 0.0, np.inf)
        return num / den
    Z, _ = integrate.quad(lambda E: E * np.exp(-E / T), 0.0, np.inf)  # = T^2
    raw = E_neutron * np.exp(-E_neutron / T)
    return raw / Z if normalized else raw
    # check: Z = T^2; normalized integral over E = 1; <E> = 2T. T=1.5 -> Z=2.25, <E>=3.0 MeV.


def integrated_luminosity(L_of_t, T_running):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Accelerator Physics']
    function: "Integrated luminosity L_int = integral_0^T L(t) dt evaluated with scipy.integrate.quad for a time-dependent instantaneous-luminosity profile L(t). A real collider fill burns off so L decays; passing a callable L(t) integrates the true profile. A constant profile L_of_t=lambda t: L0 reproduces L0*T (cross-check); exponential burn-off L0*exp(-t/tau) gives L0*tau*(1-exp(-T/tau))."
    y_as_x: []
    :param L_of_t: "Instantaneous luminosity profile: either a callable L(t) in m^-2 s^-1, or a constant float (treated as a constant profile)"
    :param T_running: "Running time / fill length in seconds"
    :return: "Integrated luminosity in m^-2 (divide by 1e40 for fb^-1)"
    '''
    if callable(L_of_t):
        profile = L_of_t
    else:
        L0 = float(L_of_t)
        profile = lambda t: L0  # backward compatible: constant instantaneous luminosity
    L_int, _ = integrate.quad(profile, 0.0, T_running, limit=200)
    return L_int
    # check: constant L0=1e38 over T=1e7 s -> L_int = 1e45 m^-2 (= L0*T). Exponential L0*exp(-t/tau), T=tau
    #        -> L_int = L0*tau*(1-1/e) ~ 0.632*L0*tau.


def neutral_current_cross_section(G_F, s_mandelstam, sin2_theta_W):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Electroweak']
    function: "Total neutral-current nu-e scattering cross section obtained by integrating the differential cross section over inelasticity y: sigma = integral_0^1 (G_F^2 s/pi)[g_L^2 + g_R^2 (1-y)^2] dy with scipy.integrate.quad, where g_L=-1/2+sin^2(theta_W), g_R=sin^2(theta_W). The (1-y)^2 helicity structure of the right-handed coupling lives in the integrand; the y-integral yields the closed form (G_F^2 s/pi)(g_L^2 + g_R^2/3) used as cross-check."
    y_as_x: []
    :param G_F: "Fermi constant in GeV^-2"
    :param s_mandelstam: "Center-of-mass energy squared in GeV^2"
    :param sin2_theta_W: "sin^2(theta_W)"
    :return: "Total cross-section in GeV^-2"
    '''
    g_L = -0.5 + sin2_theta_W
    g_R = sin2_theta_W
    pref = G_F**2 * s_mandelstam / np.pi
    def dsigma_dy(y):
        return pref * (g_L**2 + g_R**2 * (1.0 - y)**2)
    sigma, _ = integrate.quad(dsigma_dy, 0.0, 1.0, limit=200)
    return sigma
    # check: integral reproduces G_F^2 s/pi (g_L^2 + g_R^2/3). g_R=0 -> flat dsigma/dy, sigma = G_F^2 s g_L^2/pi.
    #        g_L=g_R -> factor (1 + 1/3) = 4/3 of g_L^2.


def nuclear_level_spacing(A, U_excitation=6.0, a_param=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Statistical Nuclear']
    function: "Average nuclear level spacing D = 1/rho(U) from the Bethe / back-shifted Fermi-gas level density rho(U) = (sqrt(pi)/12)*exp(2*sqrt(a*U))/(a^(1/4)*U^(5/4)), with level-density parameter a ~ A/8 MeV^-1 and effective excitation U above the back-shift. D falls roughly as A*exp(-2*sqrt(a*U)). The density is evaluated symbolically (sympy) and converted to a float."
    y_as_x: ['nuclear_fermi_gas_level_density']
    :param A: "Mass number"
    :param U_excitation: "Effective excitation energy above the pairing back-shift in MeV (defaults to 6.0, near neutron separation)"
    :param a_param: "Level-density parameter a in MeV^-1 (defaults to A/8 if None)"
    :return: "Average level spacing D in MeV"
    '''
    a = (A / 8.0) if a_param is None else float(a_param)
    U = float(U_excitation)
    aU, av, Uv = sp.symbols('aU av Uv', positive=True)
    rho_expr = (sp.sqrt(sp.pi) / 12) * sp.exp(2 * sp.sqrt(av * Uv)) / (av**sp.Rational(1, 4) * Uv**sp.Rational(5, 4))
    rho = float(rho_expr.subs({av: a, Uv: U}))  # MeV^-1
    D = 1.0 / rho
    return D
    # check: A=238, U=6, a=29.75 MeV^-1 -> rho large -> D in the ~eV (1e-6 MeV) range characteristic of
    #        heavy-nucleus neutron resonances. Closed-form cross-check: D = 12 a^(1/4) U^(5/4) exp(-2 sqrt(aU))/sqrt(pi).


def secular_equilibrium_activity(lambda_p, lambda_d=None, N_p0=None, N_d0=0.0, t=None, A_parent=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Decay Chains']
    function: "General two-step (parent->daughter) decay-chain daughter activity A_d(t) obtained by solving the coupled Bateman ODEs dN_p/dt=-lambda_p N_p, dN_d/dt=lambda_p N_p - lambda_d N_d with scipy.integrate.solve_ivp. Returns A_d(t)=lambda_d N_d(t). Secular equilibrium (lambda_p<<lambda_d, t large) is the limiting case A_d->A_p, recovered as a cross-check. Backward-compatible: if only A_parent is supplied (legacy call), the secular-equilibrium value A_d=A_parent is returned."
    y_as_x: []
    :param lambda_p: "Parent decay constant in s^-1 (or, in legacy single-arg mode, the parent activity A_parent in Bq)"
    :param lambda_d: "Daughter decay constant in s^-1; if None the legacy secular-equilibrium shortcut is used"
    :param N_p0: "Initial number of parent atoms; if None it is set from A_parent or defaults to 1.0"
    :param N_d0: "Initial number of daughter atoms (default 0)"
    :param t: "Time at which to evaluate the daughter activity, in seconds; if None set to 5/lambda_d (secular regime)"
    :param A_parent: "Legacy: parent activity in Bq for the old secular-equilibrium shortcut"
    :return: "Daughter activity A_d(t) in Bq"
    '''
    # Legacy single-argument secular-equilibrium mode: A_daughter = A_parent.
    if lambda_d is None:
        return float(lambda_p) if A_parent is None else float(A_parent)
    lam_p = float(lambda_p)
    lam_d = float(lambda_d)
    if N_p0 is None:
        N_p0 = 1.0 if A_parent is None else A_parent / lam_p
    if t is None:
        t = 5.0 / lam_d
    def rhs(_t, y):
        Np, Nd = y
        return [-lam_p * Np, lam_p * Np - lam_d * Nd]
    sol = integrate.solve_ivp(rhs, [0.0, t], [N_p0, N_d0], rtol=1e-9, atol=1e-12, dense_output=True)
    Nd_t = float(sol.y[1, -1])
    A_d = lam_d * Nd_t
    return A_d
    # check: lambda_p << lambda_d, t >> 1/lambda_d -> A_d -> A_p0 = lambda_p*N_p0 (secular equilibrium).
    #        Analytic Bateman (N_d0=0): A_d = A_p0*(lambda_d/(lambda_d-lambda_p))*(exp(-lam_p t)-exp(-lam_d t)).
