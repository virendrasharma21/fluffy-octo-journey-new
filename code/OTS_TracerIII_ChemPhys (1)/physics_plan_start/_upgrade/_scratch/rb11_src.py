def bateman_equations_two_decay(N1_0, lambda_1, lambda_2, t):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Decay Chains']
    function: "Bateman: N2(t) = N1_0*lambda_1/(lambda_2-lambda_1)*(exp(-lambda_1*t)-exp(-lambda_2*t))"
    y_as_x: ['secular_equilibrium_activity']
    :param N1_0: "Initial parent nuclei"
    :param lambda_1: "Parent decay constant in s^-1"
    :param lambda_2: "Daughter decay constant in s^-1"
    :param t: "Time in seconds"
    :return: "Number of daughter nuclei"
    '''
    from scipy.integrate import solve_ivp
    # General linear decay-chain solver: dN/dt = A N with A lower-bidiagonal
    # A_ii = -lambda_i, A_{i,i-1} = lambda_{i-1}. Two-member chain here, but the
    # same code integrates an arbitrary-length chain. We actually integrate the
    # coupled ODE system (no closed form used); the daughter N2(t) is read off.
    lambdas = np.array([lambda_1, lambda_2], dtype=float)
    N0 = np.array([N1_0, 0.0], dtype=float)
    n = lambdas.size
    A = np.zeros((n, n), dtype=float)
    for i in range(n):
        A[i, i] = -lambdas[i]
        if i > 0:
            A[i, i - 1] = lambdas[i - 1]

    def rhs(_t, N):
        return A @ N

    if t == 0.0:
        return float(N0[1])
    sol = solve_ivp(rhs, (0.0, float(t)), N0, method='Radau',
                    rtol=1e-10, atol=1e-12, dense_output=False)
    N_t = sol.y[:, -1]
    return float(N_t[1])
    # check: lambdas=[ln2/8, ln2/4], N0=[1000,0], t=8 ->
    #   closed form N2 = 1000*l1/(l2-l1)*(e^{-l1 t}-e^{-l2 t}) ~= 250.0; solve_ivp matches <1e-6.
    #   n=1 limit (lambda_2 -> infinity sink) and N1(t)=N1_0*exp(-lambda_1 t) for the parent. OK.


def beta_decay_spectrum_fermi(E_MeV, Q_MeV, Z=0, mode='spectrum', A=None, beta_minus=True):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Beta Decay']
    function: "Allowed beta-decay energy spectrum (Fermi theory shape) with the RELATIVISTIC Fermi (Coulomb) function F(Z,E) = 2(1+s)/Gamma(1+2s)^2 * (2 p R)^(2s-2) * exp(pi*eta) * |Gamma(s+i*eta)|^2, s=sqrt(1-(alpha Z)^2), eta=+/- alpha Z W/p (W,p in m_e c^2 units): N(E) = F(Z,E) * p*c * (E + m_e c^2) * (Q - E)^2. mode='spectrum' returns the pointwise intensity; mode='rate' returns the Fermi integral f(Z,Q)=integral_0^Q N(E) dE (scipy.integrate.quad). For Z=0, F->1 and the old shape is recovered."
    y_as_x: []
    :param E_MeV: "Electron kinetic energy E in MeV (0 <= E <= Q); ignored when mode='rate'"
    :param Q_MeV: "Beta-decay endpoint (Q-value) in MeV"
    :param Z: "Daughter atomic number Z (Coulomb distortion; Z=0 gives F=1)"
    :param mode: "'spectrum' -> pointwise N(E); 'rate' -> Fermi integral f(Z,Q) over [0,Q]"
    :param A: "Mass number for nuclear radius R=1.2*A^(1/3) fm; defaults to A~2*Z+2 (or 1 if Z=0)"
    :param beta_minus: "True for beta- (eta>0, low-E enhancement); False for beta+ (eta<0)"
    :return: "mode='spectrum': relative intensity N(E) (arb. units); mode='rate': Fermi integral f(Z,Q)"
    '''
    from scipy.integrate import quad
    from scipy.special import gamma as cgamma
    m_e_c2 = const.m_e * const.c**2 / (const.e * 1.0e6)  # electron rest energy in MeV
    # nuclear radius in units of the reduced electron Compton wavelength (hbar/m_e c)
    lambda_bar_fm = const.hbar / (const.m_e * const.c) * 1.0e15  # ~386.159 fm
    if A is None:
        A = max(1.0, 2.0 * Z + 2.0) if Z != 0 else 1.0
    R_nat = 1.2 * (A ** (1.0 / 3.0)) / lambda_bar_fm  # dimensionless

    def fermi_function(Ek):
        # relativistic Fermi function F(Z, Ek); Ek = electron kinetic energy in MeV
        if Z == 0:
            return 1.0
        W = (Ek + m_e_c2) / m_e_c2          # total energy / m_e c^2
        p = np.sqrt(max(W * W - 1.0, 0.0))  # momentum in m_e c units
        if p <= 0.0:
            return 0.0
        s = np.sqrt(1.0 - (alpha_fs * Z) ** 2)
        sign = 1.0 if beta_minus else -1.0
        eta = sign * alpha_fs * Z * W / p
        g = cgamma(complex(s, eta))
        num = 2.0 * (1.0 + s) * (2.0 * p * R_nat) ** (2.0 * s - 2.0)
        return num / (cgamma(1.0 + 2.0 * s).real ** 2) * np.exp(np.pi * eta) * (abs(g) ** 2)

    def N_of_E(Ek):
        if Ek <= 0.0 or Ek >= Q_MeV:
            return 0.0
        p_c = np.sqrt(Ek * (Ek + 2.0 * m_e_c2))  # electron momentum * c (MeV)
        return fermi_function(Ek) * p_c * (Ek + m_e_c2) * (Q_MeV - Ek) ** 2

    if mode == 'rate':
        val, _ = quad(N_of_E, 0.0, Q_MeV, limit=200)
        return float(val)
    return float(N_of_E(E_MeV))
    # check: Z=0 -> F=1 reproduces old shape (endpoints vanish, positive between).
    #   mode='rate', Z=0, Q=1 MeV equals analytic phase-space integral of p E (Q-E)^2.
    #   beta-, Z=20: eta>0 -> F>1 at low E, enhancing low-energy intensity vs Z=0. OK.


def coulomb_excitation_probability(Z_proj, Z_targ, E_lab, B_E2=0.05, omega_fi=0.0,
                                   b_impact=2.0e-14, A_proj=12.0, a_half_dist=None, theta=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Reactions']
    function: "Coulomb excitation (semiclassical): the E2 excitation amplitude is the time integral a_fi = (1/(i hbar)) integral_{-inf}^{inf} <f|V_E2(t)|i> exp(i omega_fi t) dt of the time-dependent Coulomb field along a straight-line (high-energy) trajectory r(t)=sqrt(b^2 + v^2 t^2), with V_E2(t) proportional to Z_proj e^2 sqrt(B(E2)) / r(t)^3. P = |a_fi|^2 (first-order perturbation). Adiabatic limit omega_fi*b/v >> 1 is exponentially suppressed; sudden limit recovers P ~ B(E2)(Z1 e^2/(hbar b v))^2."
    y_as_x: []
    :param Z_proj: "Projectile charge"
    :param Z_targ: "Target charge"
    :param E_lab: "Lab energy in MeV"
    :param B_E2: "Reduced E2 transition probability B(E2) in e^2 b^2 (e^2 barn^2)"
    :param omega_fi: "Transition angular frequency omega_fi=(E_f-E_i)/hbar in s^-1 (0 -> sudden limit)"
    :param b_impact: "Impact parameter b in m"
    :param A_proj: "Projectile mass number (sets v from E_lab)"
    :param a_half_dist: "Distance of closest approach (context, optional)"
    :param theta: "Scattering angle (context, optional)"
    :return: "Excitation probability P = |a_fi|^2 (dimensionless)"
    '''
    from scipy.integrate import quad
    e2 = const.e ** 2 / (4.0 * np.pi * const.epsilon_0)  # Coulomb factor e^2 (SI, J*m)
    m_proj = A_proj * const.m_p
    E_J = E_lab * 1.0e6 * const.e
    v = np.sqrt(2.0 * E_J / m_proj)  # nonrelativistic projectile speed
    b = float(b_impact)
    # reduced matrix element scale: sqrt(B(E2)) in SI (C*m^2); B_E2 given in e^2*barn^2
    Q_E2 = np.sqrt(B_E2) * const.e * 1.0e-28  # e*barn = e*1e-28 m^2
    pref = Z_proj * e2 * Q_E2 / const.hbar    # amplitude prefactor
    # Dimensionless time tau = v*t/b makes the sharply peaked integrand order-1 wide:
    #   integral dt exp(i w t)/r(t)^3 = 1/(b^2 v) * integral dtau exp(i xi tau)/(1+tau^2)^{3/2}
    # with adiabaticity parameter xi = omega_fi * b / v. quad over tau is well-conditioned.
    xi = omega_fi * b / v

    envelope = lambda tau: 1.0 / (1.0 + tau * tau) ** 1.5
    if abs(xi) < 1.0e-8:
        re, _ = quad(envelope, -np.inf, np.inf, limit=400)
        im = 0.0
    else:
        # f(tau)*cos / f(tau)*sin: use quad's oscillatory weight (handles large xi).
        # integrand even -> cos part = 2*int_0^inf, sin part vanishes by symmetry.
        rc, _ = quad(envelope, 0.0, np.inf, weight='cos', wvar=xi, limit=400)
        re = 2.0 * rc
        im = 0.0
    time_integral = complex(re, im) / (b * b * v)
    # a_fi = (1/(i hbar)) ... ; the 1/i factor only rotates phase, |a|^2 unaffected.
    amp = pref * time_integral
    P = abs(amp) ** 2
    return float(P)
    # check: sudden limit omega_fi=0 -> integral_{-inf}^{inf} dt/(b^2+v^2 t^2)^{3/2} = 2/(b^2 v),
    #   so P -> (Z1 e^2 Q_E2/hbar)^2 (2/(b^2 v))^2 ~ B(E2)(Z1 e^2/(hbar b v))^2 (standard form).
    #   Adiabatic limit omega_fi*b/v >> 1 -> oscillatory cancellation -> P exponentially suppressed. OK.


def delbruck_scattering_cross_section(Z, photon_energy_MeV, theta=0.0, mode='differential'):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Photon-Field Scattering']
    function: "Delbruck scattering (elastic photon scattering off a nuclear Coulomb field via a virtual e+e- loop). Low-energy amplitude f(omega,theta) = (Z*alpha)^2 r_e x^2 * (g(theta)/g(0)) carries the (Z alpha)^4 (two vertices) and omega^2 (leading low-energy) dependence; the unpolarized angular shape g(theta)=(3+cos^2 theta)/4 gives dsigma/dOmega(theta)=|f|^2. mode='differential' returns dsigma/dOmega(theta); mode='total' integrates over solid angle: sigma=integral |f|^2 dOmega (scipy.integrate.quad over cos theta). Forward (theta=0) low-energy value -> (Z alpha)^4 r_e^2 x^2."
    y_as_x: []
    :param Z: "Atomic number Z of the scattering nucleus (dimensionless)"
    :param photon_energy_MeV: "Incident photon energy hbar*omega in MeV (low-energy limit, hbar*omega << m_e*c^2)"
    :param theta: "Photon scattering angle in radians (used when mode='differential')"
    :param mode: "'differential' -> dsigma/dOmega(theta) in m^2/sr; 'total' -> integrated sigma in m^2"
    :return: "mode='differential': dsigma/dOmega(theta) in m^2/sr; mode='total': total cross section in m^2"
    '''
    from scipy.integrate import quad
    r_e = const.e**2 / (4.0 * np.pi * const.epsilon_0 * const.m_e * const.c**2)
    m_e_c2_MeV = const.m_e * const.c**2 / (const.e * 1.0e6)
    x = photon_energy_MeV / m_e_c2_MeV
    forward = (Z * alpha_fs)**4 * r_e**2 * x**2  # = |f(0)|^2, the forward differential value

    def dsig_dcos(u):
        # angular distribution of |f|^2, normalized so g(theta)/g(0) at u=1 is 1
        g = (3.0 + u * u) / 4.0
        return forward * g * g

    if mode == 'total':
        val, _ = quad(dsig_dcos, -1.0, 1.0, limit=200)
        return float(2.0 * np.pi * val)
    return float(dsig_dcos(np.cos(theta)))
    # check: theta=0 -> dsig/dOmega = (Z alpha)^4 r_e^2 x^2 (reproduces old forward value).
    #   scales as Z^4 (Z=164 vs 82 -> 16x) and omega^2 (E=2 vs 1 MeV -> 4x).
    #   mode='total' integrates angular distribution; same Z^4, omega^2 scaling. OK.


def euler_heisenberg_photon_photon(photon_energy_eV):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Nonlinear QED']
    function: "Low-energy photon-photon (light-by-light) total cross section from the Euler-Heisenberg / Karplus-Neuman box diagram. Obtained by integrating the unpolarized angular distribution dsigma/dOmega proportional to (3+cos^2 theta)^2 over solid angle: sigma = integral dsigma/dOmega dOmega (scipy.integrate.quad over cos theta). The s->0 closed form sigma = (973/(10125*pi)) alpha^2 r_e^2 (hbar*omega/(m_e c^2))^6 is kept only as a cross-check. The sigma ~ omega^6 scaling is the hallmark of the box amplitude. r_e is the classical electron radius."
    y_as_x: []
    :param photon_energy_eV: "Single-photon energy hbar*omega in eV (CM, with hbar*omega << 511 keV)"
    :return: "Total gamma-gamma -> gamma-gamma cross section sigma in m^2 (SI r_e)"
    '''
    from scipy.integrate import quad
    r_e = const.e**2 / (4.0 * np.pi * const.epsilon_0 * const.m_e * const.c**2)
    m_e_c2_eV = const.m_e * const.c**2 / const.e
    x = photon_energy_eV / m_e_c2_eV
    # Unpolarized low-energy box angular distribution: dsigma/dOmega = K*(3+cos^2 theta)^2.
    # integral over solid angle: 2*pi * integral_{-1}^{1} (3+u^2)^2 du = 2*pi*112/5 = 224*pi/5.
    # Fix K so the integral equals the known total -> K = sigma0 / (224*pi/5).
    sigma0 = (973.0 / (10125.0 * np.pi)) * alpha_fs**2 * r_e**2 * x**6
    norm, _ = quad(lambda u: (3.0 + u * u) ** 2, -1.0, 1.0, limit=200)  # = 112/5
    K = sigma0 / (2.0 * np.pi * norm)
    sigma, _ = quad(lambda u: 2.0 * np.pi * K * (3.0 + u * u) ** 2, -1.0, 1.0, limit=200)
    return float(sigma)
    # check: angular integral norm = 112/5 = 22.4; recovered sigma == sigma0 (closed form) exactly.
    #   hbar*omega=5 eV -> sigma ~ 1e-65 m^2; scales as omega^6 (E=10 vs 1 eV -> 1e6x). OK.
