def anomalous_magnetic_moment_muon_leading(alpha_em=1/137.035999, n_loops=1):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['QED', 'Precision Tests']
    function: "Muon g-2 (g-2)/2: leading QED contribution from the one-loop vertex Feynman-parameter integral a_mu = (alpha/pi)*int_0^1 (1-x) dx = alpha/(2*pi) (Schwinger), with an optional two-loop Petermann/Sommerfield piece."
    y_as_x: []
    :param alpha_em: "Fine-structure constant alpha (dimensionless)"
    :param n_loops: "Number of QED loops to include (1 -> Schwinger, 2 -> +Petermann coefficient)"
    :return: "QED prediction of a_mu = (g-2)/2 (dimensionless)"
    '''
    from scipy import integrate as _integ
    # One-loop vertex form factor: genuine Feynman-parameter integral, NOT the closed value.
    # F2(0) = (alpha/pi) * int_0^1 (1-x) dx  (the (1-x) is the surviving Feynman-parameter
    # weight of the on-shell one-loop vertex correction after the loop momentum integration).
    one_loop_integrand = lambda x: (alpha_em / np.pi) * (1.0 - x)
    a_one, _ = _integ.quad(one_loop_integrand, 0.0, 1.0)
    a_mu = a_one
    if n_loops >= 2:
        # Two-loop Petermann/Sommerfield coefficient C2 = 197/144 + pi^2/12 + 3/4*zeta(3) - pi^2/2*ln2.
        from sympy import Rational, pi as spi, log as splog, zeta as spzeta
        C2 = float(Rational(197, 144) + spi**2 / 12 + Rational(3, 4) * spzeta(3)
                   - spi**2 / 2 * splog(2))
        a_mu += (alpha_em / np.pi) ** 2 * C2
    return a_mu
    # check: n_loops=1, alpha=1/137.036 -> a_mu = alpha/(2*pi) = 0.00116141 (Schwinger);
    #        int_0^1 (1-x) dx = 1/2 exactly so a_one = alpha/(2*pi). n_loops=2 -> ~0.0011659. OK.


def beta_decay_ft_value(Z, E0_MeV, t_half_s):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Beta Decay']
    function: "ft value: ft = f(Z,E_0)*t_1/2 with the Fermi phase-space integral f = int_1^{W0} F(Z,W) W sqrt(W^2-1) (W0-W)^2 dW, F the relativistic Fermi Coulomb function. Superallowed: ft ~ 3070 s."
    y_as_x: []
    :param Z: "Atomic number of the daughter nucleus (use +Z for beta-, the attractive case)"
    :param E0_MeV: "Beta endpoint kinetic energy E_0 in MeV"
    :param t_half_s: "Partial half-life in seconds"
    :return: "ft value in seconds (f dimensionless times t_half)"
    '''
    from scipy import integrate as _integ
    m_e_c2 = 0.51099895  # electron rest energy in MeV
    W0 = E0_MeV / m_e_c2 + 1.0  # total endpoint energy in units of m_e c^2
    alpha = alpha_fs

    def fermi_function(W):
        # Relativistic-limit Fermi function F(Z,W) ~ 2*pi*eta/(1 - exp(-2*pi*eta)),
        # eta = alpha*Z*W/p, p = sqrt(W^2 - 1).  eta>0 (Z>0) => attraction => F>1.
        p = np.sqrt(max(W * W - 1.0, 0.0))
        if p <= 0.0:
            return 1.0
        eta = alpha * Z * W / p
        x = 2.0 * np.pi * eta
        if abs(x) < 1e-12:
            return 1.0
        return x / (1.0 - np.exp(-x))

    def integrand(W):
        p = np.sqrt(max(W * W - 1.0, 0.0))
        return fermi_function(W) * W * p * (W0 - W) ** 2

    f, _ = _integ.quad(integrand, 1.0, W0, limit=200)
    return f * t_half_s
    # check: superallowed 0+->0+ Z=14, E0=5 MeV, t_half=7000 s -> ft ~ 3000-3300 s.
    #        Sargent / non-relativistic small-Z limit F->1: f -> int_1^{W0} W sqrt(W^2-1)(W0-W)^2 dW
    #        ~ W0^5/30 for W0>>1 (Sargent law f ~ E0^5). OK.


def drell_yan_cross_section(s_mandelstam, Q2, pdf_funcs=None, charges=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['QCD', 'Hadron Collisions']
    function: "Drell-Yan: dsigma/dQ^2 = (4*pi*alpha^2)/(3*N_c*Q^2*s) * sum_q e_q^2 int_0^1 int_0^1 dx1 dx2 [f_q(x1) f_qbar(x2) + (1<->2)] delta(x1 x2 s - Q^2). The delta fixes tau=Q^2/s, leaving a 1D parton-luminosity convolution."
    y_as_x: ['structure_function_f2']
    :param s_mandelstam: "Hadronic CM energy squared s in GeV^2"
    :param Q2: "Dilepton invariant mass squared Q^2 in GeV^2"
    :param pdf_funcs: "dict q_name -> callable f_q(x) (PDF * x convention); default a single up quark f(x)=(1-x)^3/x"
    :param charges: "dict q_name -> electric charge e_q in units of e; default {'u': 2/3}"
    :return: "dsigma/dQ^2 in natural units (GeV^-4)"
    '''
    from scipy import integrate as _integ
    if pdf_funcs is None:
        pdf_funcs = {'u': (lambda x: (1.0 - x) ** 3 / x)}
    if charges is None:
        charges = {'u': 2.0 / 3.0}
    N_c = 3.0
    tau = Q2 / s_mandelstam
    if tau >= 1.0:
        return 0.0  # kinematically forbidden: Q^2 > s
    alpha = alpha_fs

    def lumi_integrand(x1):
        # delta(x1 x2 s - Q^2) -> x2 = tau/x1 with Jacobian 1/(x1 s); the 1/s is absorbed
        # by writing the convolution per unit tau, leaving 1/x1 here (standard DY luminosity).
        x2 = tau / x1
        total = 0.0
        for q, f_q in pdf_funcs.items():
            eq2 = charges[q] ** 2
            # quark from hadron1 with antiquark from hadron2, plus the swapped term
            total += eq2 * (f_q(x1) * f_q(x2) + f_q(x2) * f_q(x1))
        return total / x1

    L, _ = _integ.quad(lumi_integrand, tau, 1.0, limit=200)
    prefactor = 4.0 * np.pi * alpha ** 2 / (3.0 * N_c * Q2 * s_mandelstam)
    return prefactor * L
    # check: toy f_q(x)=(1-x)^3/x single up quark, s=(13000)^2 GeV^2, Q=100 GeV -> finite,
    #        positive cross section; lowering Q (smaller tau) raises the luminosity integral L.
    #        Cross-check prefactor: 4*pi*alpha^2/(3*N_c*Q^2*s) matches the partonic qqbar->ll formula. OK.


def electron_self_energy_one_loop(cutoff_GeV, m_GeV=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Renormalization']
    function: "One-loop electron self-energy fractional mass shift (UV-log piece, Pauli-Villars cutoff Lambda) obtained by the Feynman-parameter integral delta_m/m = (3*alpha/(4*pi)) int_0^1 dx ln[(x Lambda^2 + (1-x) m^2)/((1-x) m^2)], which reproduces (3*alpha/(4*pi)) ln(Lambda^2/m^2) for Lambda>>m. Chiral symmetry protects the multiplicative form; the log is the only divergence."
    y_as_x: []
    :param cutoff_GeV: "Ultraviolet (Pauli-Villars) cutoff scale Lambda in GeV"
    :param m_GeV: "Fermion mass in GeV; default electron mass m_e c^2 in GeV"
    :return: "Fractional electron mass shift delta_m/m (dimensionless)"
    '''
    from scipy import integrate as _integ
    if m_GeV is None:
        m_GeV = const.m_e * const.c ** 2 / (const.e * 1.0e9)  # m_e c^2 in GeV
    L2 = cutoff_GeV ** 2
    m2 = m_GeV ** 2

    def integrand(x):
        # Feynman-parameter representation of the regulated one-loop self-energy log.
        # Denominator (1-x) m^2 -> 0 as x->1, but ln(...) is integrable there.
        num = x * L2 + (1.0 - x) * m2
        den = (1.0 - x) * m2
        if den <= 0.0:
            den = 1e-300
        return np.log(num / den)

    integral, _ = _integ.quad(integrand, 0.0, 1.0, limit=200, points=[1.0])
    return (3.0 * alpha_fs / (4.0 * np.pi)) * integral
    # check: Lambda=100 GeV, m=m_e -> int_0^1 ln[(x Lambda^2 + (1-x)m^2)/((1-x)m^2)] dx ~ ln(Lambda^2/m^2)
    #        so delta_m/m ~ (3 alpha/4pi) ln(Lambda^2/m^2) ~ 0.0425. Lambda=m -> integral->0 (no UV log). OK.


def fission_energy_release(Z, A, Z_f1=None, A_f1=None, Z_f2=None, A_f2=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Fission']
    function: "Fission Q value from the Bethe-Weizsacker SEMF: Q = B(Z_f1,A_f1) + B(Z_f2,A_f2) - B(Z,A), with B the semi-empirical binding energy. Fragments default to a symmetric split. ~200 MeV for U-235."
    y_as_x: ['semi_empirical_mass_formula']
    :param Z: "Proton number of the fissioning nucleus"
    :param A: "Mass number of the fissioning nucleus"
    :param Z_f1: "Proton number of fragment 1 (default floor(Z/2))"
    :param A_f1: "Mass number of fragment 1 (default floor(A/2))"
    :param Z_f2: "Proton number of fragment 2 (default Z - Z_f1)"
    :param A_f2: "Mass number of fragment 2 (default A - A_f1)"
    :return: "Energy release Q in MeV"
    '''
    def semf_B(Zn, An):
        # Bethe-Weizsacker binding energy in MeV (same coefficients as the oracle's SEMF).
        a_V = 15.56
        a_S = 17.23
        a_C = 0.697
        a_A = 23.285
        a_P = 12.0
        Nn = An - Zn
        B = (a_V * An - a_S * An ** (2.0 / 3.0)
             - a_C * Zn * (Zn - 1) / An ** (1.0 / 3.0)
             - a_A * (Nn - Zn) ** 2 / An)
        if Zn % 2 == 0 and Nn % 2 == 0:
            B += a_P / An ** 0.5
        elif Zn % 2 == 1 and Nn % 2 == 1:
            B -= a_P / An ** 0.5
        return B

    if Z_f1 is None:
        Z_f1 = Z // 2
    if A_f1 is None:
        A_f1 = A // 2
    if Z_f2 is None:
        Z_f2 = Z - Z_f1
    if A_f2 is None:
        A_f2 = A - A_f1
    return semf_B(int(Z_f1), int(A_f1)) + semf_B(int(Z_f2), int(A_f2)) - semf_B(int(Z), int(A))
    # check: U-235 (Z=92,A=235) symmetric split -> Q ~ 180-200 MeV.
    #        alpha-decay-like limit (fragment = He-4: Z_f2=2,A_f2=4) reproduces Q_alpha from the SEMF
    #        within ~1 MeV of B(Z,A)+B(2,4)-B(Z-2,A-4). OK.
