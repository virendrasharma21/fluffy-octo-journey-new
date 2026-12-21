def beta_decay_spectrum_fermi(E_MeV, Q_MeV, Z=0, mode='spectrum', A=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Beta Decay']
    function: "Allowed beta-decay spectrum with the RELATIVISTIC Fermi (Coulomb) function F(Z,E) = 2(1+s)/Gamma(1+2s)^2 (2 p R)^(2s-2) e^(pi*eta) |Gamma(s+i*eta)|^2, s=sqrt(1-(alpha Z)^2), eta=+/-alpha Z W/p (+ for beta-): N(E)=F(Z,E)*p*(E+m c^2)*(Q-E)^2. With mode='rate' the total decay rate / Fermi integral f(Z,Q)=integral_0^Q N(E) dE is computed by scipy.integrate.quad. Setting Z=0 gives F->1 and recovers the bare phase-space shape; F is evaluated with the complex Gamma function (scipy.special.gamma)."
    y_as_x: []
    :param E_MeV: "Electron kinetic energy E in MeV (0 <= E <= Q); ignored when mode='rate'"
    :param Q_MeV: "Beta-decay endpoint (Q-value) in MeV"
    :param Z: "Daughter atomic number Z (Z>0 beta-, Z<0 i.e. negative integer for beta+ via sign of eta)"
    :param mode: "'spectrum' returns N(E) at the given E; 'rate' returns the Fermi integral f(Z,Q)"
    :param A: "Daughter mass number A for the nuclear radius R=1.2*A^(1/3) fm; if None uses A~2.5*Z (rough)"
    :return: "mode='spectrum': relative intensity N(E) (arb. units); mode='rate': Fermi integral f(Z,Q) (arb. units)"
    '''
    from scipy import special
    m_e_c2 = const.m_e * const.c**2 / (const.e * 1.0e6)  # electron rest energy in MeV

    # nuclear radius R in units of the reduced electron Compton wavelength hbar/(m_e c)
    lam_C = const.hbar / (const.m_e * const.c)            # reduced Compton wavelength, m
    if A is None:
        A_eff = max(1.0, 2.5 * abs(Z)) if Z != 0 else 1.0
    else:
        A_eff = float(A)
    R = (1.2e-15 * A_eff ** (1.0 / 3.0)) / lam_C          # dimensionless

    def fermi_function(E_kin):
        if Z == 0 or E_kin <= 0.0:
            return 1.0
        W = (E_kin + m_e_c2) / m_e_c2                     # total energy / (m_e c^2)
        p = np.sqrt(W * W - 1.0)                          # momentum / (m_e c)
        if p <= 0.0:
            return 1.0
        aZ = alpha_fs * Z                                 # signed: + for beta-
        s = np.sqrt(1.0 - (alpha_fs * abs(Z)) ** 2)
        eta = aZ * W / p                                  # Sommerfeld parameter (signed)
        gamma_c = special.gamma(complex(s, eta))
        gamma_2s1 = special.gamma(1.0 + 2.0 * s)
        F = (2.0 * (1.0 + s) / (gamma_2s1 ** 2)
             * (2.0 * p * R) ** (2.0 * s - 2.0)
             * np.exp(np.pi * eta) * abs(gamma_c) ** 2)
        return float(F)

    def spectrum(E_kin):
        if E_kin <= 0.0 or E_kin >= Q_MeV:
            return 0.0
        p_c = np.sqrt(E_kin * (E_kin + 2.0 * m_e_c2))     # p*c (MeV)
        return fermi_function(E_kin) * p_c * (E_kin + m_e_c2) * (Q_MeV - E_kin) ** 2

    if mode == 'rate':
        f, _ = integrate.quad(spectrum, 0.0, Q_MeV, limit=300)
        return f
    return spectrum(E_MeV)
    # check: Z=0 -> F=1, endpoints vanish (E=0 and E=Q give 0). For Z=20 (beta-), eta>0 so
    #        F>1 and the low-E intensity is enhanced relative to Z=0. Fermi integral f for
    #        Z=0,Q=1 MeV equals the bare phase-space integral computed two ways.
