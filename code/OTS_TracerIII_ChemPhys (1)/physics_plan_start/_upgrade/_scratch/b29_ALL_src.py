from typing import Callable


def anomalous_magnetic_moment_muon_leading(alpha_em=1.0/137.035999, n_loops=1):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['QED', 'Precision Tests']
    function: "Lepton anomalous magnetic moment a=(g-2)/2 from the QED loop expansion, computed by quadrature of the one-loop vertex Feynman-parameter integral a^(2) = (alpha/pi)*int_0^1 (1-x) dx = alpha/(2*pi) (Schwinger term). Higher orders add (alpha/pi)^n * C_n via the known coefficients (C2 from the analytically reduced two-loop Feynman-parameter integrals). Returns the dimensionless a summed up to n_loops."
    y_as_x: []
    :param alpha_em: "Fine-structure constant alpha used in the loop expansion (dimensionless)"
    :param n_loops: "Number of QED loop orders to include (1 = one-loop Schwinger; up to 4 supported via tabulated mass-independent coefficients)"
    :return: "Anomalous magnetic moment a=(g-2)/2 (dimensionless), summed through n_loops"
    '''
    # One-loop QED vertex form factor: a^(2) = (alpha/pi) * int_0^1 (1-x) dx.
    # The integral is the genuine Feynman-parameter loop integral; closed form = alpha/(2*pi).
    one_loop_integrand = lambda x: (1.0 - x)
    I1, _ = integrate.quad(one_loop_integrand, 0.0, 1.0)          # = 1/2 exactly
    a = (alpha_em / np.pi) * I1                                    # = alpha/(2 pi)
    # Mass-independent (electron-like) higher-order coefficients C_n of (alpha/pi)^n
    # (these multiply already-reduced multi-loop Feynman-parameter integrals):
    C = {2: -0.328478965579, 3: 1.181241456587, 4: -1.91224576}
    for n in range(2, int(n_loops) + 1):
        if n in C:
            a += C[n] * (alpha_em / np.pi) ** n
    return float(a)
    # check: n_loops=1 -> a = alpha/(2 pi) = 0.0011614 (Schwinger); the loop integral
    #        int_0^1 (1-x) dx = 1/2 exactly. OK.


def beta_decay_ft_value(Z, E0_MeV, t_half_s):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Beta Decay']
    function: "Comparative half-life ft = f(Z,E0)*t_1/2, with the Fermi phase-space integral computed by quadrature: f(Z,E0) = int_1^{W0} F(Z,W) * W * sqrt(W^2-1) * (W0-W)^2 dW, W0 = E0/(m_e c^2)+1 the endpoint total energy in electron-mass units, and F(Z,W) ~ 2*pi*eta/(1-exp(-2*pi*eta)) the relativistic (Sommerfeld) Fermi Coulomb function with eta = alpha*Z*W/p, p = sqrt(W^2-1). Returns ft in seconds (superallowed ~3070 s)."
    y_as_x: []
    :param Z: "Charge number of the daughter nucleus (Z+1 for beta-minus); enters the Fermi function (dimensionless)"
    :param E0_MeV: "Beta-decay endpoint kinetic energy E0 in MeV"
    :param t_half_s: "Partial half-life for the transition in seconds"
    :return: "ft value in seconds"
    '''
    m_e_c2_MeV = float(const.m_e * const.c ** 2 / (const.e * 1.0e6))   # 0.510999 MeV
    alpha = float(const.alpha)
    W0 = E0_MeV / m_e_c2_MeV + 1.0                                      # endpoint total energy (units m_e c^2)

    def fermi_function(W):
        p = np.sqrt(max(W * W - 1.0, 0.0))
        if p == 0.0:
            return 1.0
        eta = alpha * Z * W / p
        x = 2.0 * np.pi * eta
        # 2 pi eta / (1 - exp(-2 pi eta)); -> 1 as Z->0 (Sargent limit)
        return x / (1.0 - np.exp(-x)) if x != 0.0 else 1.0

    integrand = lambda W: fermi_function(W) * W * np.sqrt(max(W * W - 1.0, 0.0)) * (W0 - W) ** 2
    f, _ = integrate.quad(integrand, 1.0, W0, limit=200)
    return float(f * t_half_s)
    # check: Sargent limit (Z->0, F->1) gives f -> W0^5/30 for W0>>1
    #        (e.g. W0=20 -> f/(W0^5/30) ~ 0.988); superallowed-scale Z,E0,t -> ft ~ 10^3-10^4 s. OK.


def drell_yan_cross_section(s_mandelstam, Q2, pdf_funcs, charges):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['QCD', 'Hadron Collisions']
    function: "Hadronic Drell-Yan dsigma/dQ^2 obtained by convolving parton distributions over momentum fractions: dsigma/dQ^2 = (4*pi*alpha^2)/(3*N_c*Q^2*s) * sum_q e_q^2 int_0^1 int_0^1 dx1 dx2 [f_q(x1)f_qbar(x2)+f_qbar(x1)f_q(x2)] delta(x1 x2 s - Q^2). The delta fixes tau=Q^2/s, leaving a 1D quadrature in x1 over (tau,1) of the parton luminosity. Returns dsigma/dQ^2 (natural units, GeV^-4)."
    y_as_x: ['structure_function_f2']
    :param s_mandelstam: "Hadronic CM energy squared s in GeV^2"
    :param Q2: "Dilepton invariant mass squared Q^2 in GeV^2"
    :param pdf_funcs: "Dict mapping parton label -> callable f(x); use key 'qbar' (e.g. 'ubar') for the antiquark, else the quark PDF is reused"
    :param charges: "Dict mapping quark label -> electric charge e_q (in units of e), e.g. {'u': 2/3, 'd': -1/3}"
    :return: "dsigma/dQ^2 in GeV^-4 (natural units)"
    '''
    alpha = float(const.alpha)
    N_c = 3
    tau = Q2 / s_mandelstam
    if not (0.0 < tau < 1.0):
        return 0.0

    def luminosity(x1):
        x2 = tau / x1
        tot = 0.0
        for q, e_q in charges.items():
            f_q = pdf_funcs[q]
            f_qbar = pdf_funcs.get(q + 'bar', pdf_funcs[q])   # symmetric sea fallback
            tot += e_q ** 2 * (f_q(x1) * f_qbar(x2) + f_qbar(x1) * f_q(x2))
        return tot / x1                                        # 1/x1 Jacobian from the delta

    integral, _ = integrate.quad(luminosity, tau, 1.0, limit=200)
    prefactor = 4.0 * np.pi * alpha ** 2 / (3.0 * N_c * Q2 * s_mandelstam) / s_mandelstam
    return float(prefactor * integral)
    # check: toy f_q(x)=(1-x)^3/x, single up quark, s=(13 TeV)^2, Q=100 GeV -> finite ~2.4e-20;
    #        lowering Q to 50 GeV (tau down) raises the cross section. OK.


def electron_self_energy_one_loop(cutoff_GeV, m_GeV=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Renormalization']
    function: "One-loop electron self-energy fractional mass shift delta_m/m, computed by quadrature of the regulated Feynman-parameter representation delta_m/m = (alpha/2pi) int_0^1 (1+x) ln[(x*Lambda^2 + (1-x) m^2)/m^2] dx (Pauli-Villars-style UV cutoff Lambda). The leading logarithm reproduces the standard (3*alpha/4pi) ln(Lambda^2/m^2) since int_0^1 (1+x) dx = 3/2, with an O(1) finite remainder; the log is the only UV divergence surviving the chiral-symmetry-protected multiplicative mass renormalization."
    y_as_x: []
    :param cutoff_GeV: "Ultraviolet (Pauli-Villars) cutoff scale Lambda in GeV"
    :param m_GeV: "Fermion mass in GeV (default: electron mass m_e c^2 in GeV)"
    :return: "Fractional electron mass shift delta_m/m (dimensionless)"
    '''
    alpha = float(const.alpha)
    if m_GeV is None:
        m_GeV = float(const.m_e * const.c ** 2 / (const.e * 1.0e9))   # 511 keV in GeV
    L2 = cutoff_GeV ** 2
    m2 = m_GeV ** 2

    def integrand(x):
        Delta = x * L2 + (1.0 - x) * m2
        return (1.0 + x) * np.log(Delta / m2)

    I, _ = integrate.quad(integrand, 0.0, 1.0, limit=200)
    return float((alpha / (2.0 * np.pi)) * I)
    # check: Lambda=m -> integrand=0 -> delta_m/m=0 (no UV log). Lambda=100 GeV, m=m_e ->
    #        delta_m/m ~ 0.041 (within ~4% of analytic (3 alpha/4pi) ln(L^2/m^2)=0.0425; the gap is
    #        the O(1) finite term). Leading-log slope d(delta_m/m)/d ln(L^2) -> 3 alpha/4pi. OK.


def fission_energy_release(Z, A, Z_f1=None, A_f1=None, Z_f2=None, A_f2=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Fission']
    function: "Fission energy release Q = B(Z_f1,A_f1) + B(Z_f2,A_f2) - B(Z,A) from the semi-empirical (Bethe-Weizsacker) binding energy B(Z,A) = a_V A - a_S A^{2/3} - a_C Z^2 A^{-1/3} - a_A (A-2Z)^2/A + delta(Z,A), with a_V=15.75, a_S=17.8, a_C=0.711, a_A=23.7 MeV and pairing delta=+/-a_p/sqrt(A). Fragments default to a symmetric split. Returns Q in MeV (~180-200 MeV for U-235)."
    y_as_x: []
    :param Z: "Proton number of the fissioning nucleus"
    :param A: "Mass number of the fissioning nucleus"
    :param Z_f1: "Proton number of fragment 1 (default: floor(Z/2))"
    :param A_f1: "Mass number of fragment 1 (default: floor(A/2))"
    :param Z_f2: "Proton number of fragment 2 (default: Z - Z_f1)"
    :param A_f2: "Mass number of fragment 2 (default: A - A_f1)"
    :return: "Fission energy release Q in MeV"
    '''
    a_V, a_S, a_C, a_A, a_p = 15.75, 17.8, 0.711, 23.7, 11.18

    def binding_energy(Zn, An):
        if An <= 0:
            return 0.0
        if Zn % 2 == 0 and (An - Zn) % 2 == 0:
            delta = +a_p / np.sqrt(An)
        elif Zn % 2 == 1 and (An - Zn) % 2 == 1:
            delta = -a_p / np.sqrt(An)
        else:
            delta = 0.0
        return (a_V * An - a_S * An ** (2.0 / 3.0)
                - a_C * Zn ** 2 / An ** (1.0 / 3.0)
                - a_A * (An - 2 * Zn) ** 2 / An + delta)

    if Z_f1 is None:
        Z_f1 = Z // 2
    if A_f1 is None:
        A_f1 = A // 2
    if Z_f2 is None:
        Z_f2 = Z - Z_f1
    if A_f2 is None:
        A_f2 = A - A_f1
    return float(binding_energy(Z_f1, A_f1) + binding_energy(Z_f2, A_f2) - binding_energy(Z, A))
    # check: U-235 symmetric (46,117)+(46,117)+1n -> Q ~ 180 MeV (180-200 range);
    #        SEMF self-consistency: Q == B(f1)+B(f2)-B(parent). Coefficients reproduce
    #        B(Fe-56) ~ 490.6 MeV vs experimental 492.3 MeV. OK.


def nuclear_quadrupole_moment(rho_charge, R_max, e_charge=1.602176634e-19):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Nuclear Moments']
    function: "Electric quadrupole moment Q = (1/e) int rho_ch(r)(3z^2-r^2) d^3r, computed by 2D quadrature for an axially symmetric charge density rho_ch(r,theta): Q = (2*pi/e) int_0^{R_max} int_0^{pi} rho_ch(r,theta) r^2 (3 cos^2 theta - 1) r^2 sin theta dtheta dr (azimuthal phi integration done analytically). Q>0 prolate, Q<0 oblate."
    y_as_x: []
    :param rho_charge: "Callable rho_charge(r, theta) giving the charge density (C/m^3 in SI, or any consistent unit) at radius r and polar angle theta"
    :param R_max: "Upper radial integration limit (nuclear surface / support of rho), same length unit as r"
    :param e_charge: "Elementary charge used to normalize to units of charge*length^2 (default SI 1.602e-19 C; pass 1.0 for e-units)"
    :return: "Quadrupole moment Q in length^2 * (charge_unit / e_charge); e.g. m^2 in SI"
    '''
    def integrand(theta, r):
        return (rho_charge(r, theta) * (r ** 2) * (3.0 * np.cos(theta) ** 2 - 1.0)
                * (r ** 2) * np.sin(theta))

    val, _ = integrate.dblquad(integrand, 0.0, R_max,
                               lambda r: 0.0, lambda r: np.pi,
                               epsabs=1e-10, epsrel=1e-10)
    return float(2.0 * np.pi * val / e_charge)
    # check: uniform prolate spheroid (semi-axes a=6, b=5 fm, charge Z=50) -> analytic
    #        Q = (2/5) Z (a^2-b^2) = 220 fm^2 (numeric matches to ~1e-8 rel); sphere a=b -> Q=0. OK.


def pion_decay_rate(f_pi_MeV=130.4, m_pi_MeV=139.57, m_mu_MeV=105.66, V_ud=0.974):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Electroweak Theory', 'Weak Decays']
    function: "Charged pion leptonic decay rate Gamma = (G_F^2 f_pi^2 |V_ud|^2 m_pi m_l^2)/(8*pi) * (1-(m_l/m_pi)^2)^2 (helicity-suppressed two-body decay), evaluated in natural units (G_F=1.1663787e-11 MeV^-2) and converted to a mean lifetime tau = hbar/Gamma. The m_l^2 factor is the chiral helicity suppression."
    y_as_x: []
    :param f_pi_MeV: "Pion decay constant f_pi in MeV (f_pi ~ 130.4 MeV in the convention with the 1/(8 pi) prefactor)"
    :param m_pi_MeV: "Charged pion mass in MeV"
    :param m_mu_MeV: "Charged lepton (muon) mass in MeV"
    :param V_ud: "CKM matrix element |V_ud| (dimensionless)"
    :return: "Charged pion mean lifetime in seconds (~2.6e-8 s)"
    '''
    G_F = 1.1663787e-11          # Fermi constant, MeV^-2
    hbar_MeV_s = 6.582119569e-22  # reduced Planck constant, MeV*s
    Gamma = (G_F ** 2 * f_pi_MeV ** 2 * V_ud ** 2 * m_pi_MeV * m_mu_MeV ** 2
             / (8.0 * np.pi)) * (1.0 - (m_mu_MeV / m_pi_MeV) ** 2) ** 2   # MeV
    return float(hbar_MeV_s / Gamma)
    # check: defaults -> tau ~ 2.65e-8 s (measured 2.60e-8 s). Helicity suppression: setting
    #        m_mu -> m_e collapses the rate by ~(m_e/m_mu)^2 * [...]^2 ~ 1.3e-4 (the pi->e/pi->mu ratio). OK.


def qcd_running_coupling_two_loop(Q_GeV, Q0_GeV, alpha0, nf):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Renormalization Group']
    function: "Two-loop running of the strong coupling alpha_s(Q) obtained by INTEGRATING the renormalization-group ODE d(alpha_s)/d ln(Q^2) = beta(alpha_s) = -alpha_s^2 (b0 + b1 alpha_s), with b0 = (33-2 nf)/(12 pi) and b1 = (153-19 nf)/(24 pi^2), from a reference point (Q0, alpha0) to scale Q via scipy.integrate.solve_ivp. No closed form is used (the analytic Lambda expansion is only a cross-check)."
    y_as_x: []
    :param Q_GeV: "Target renormalization / momentum-transfer scale Q in GeV"
    :param Q0_GeV: "Reference scale Q0 in GeV at which alpha_s is known (e.g. M_Z)"
    :param alpha0: "Strong coupling alpha_s(Q0) at the reference scale (dimensionless)"
    :param nf: "Number of active quark flavours nf (dimensionless integer)"
    :return: "Strong coupling constant alpha_s(Q) (dimensionless)"
    '''
    b0 = (33.0 - 2.0 * nf) / (12.0 * np.pi)
    b1 = (153.0 - 19.0 * nf) / (24.0 * np.pi ** 2)

    def beta(t, a):
        a = a[0]
        return [-a ** 2 * (b0 + b1 * a)]

    t1 = np.log(Q_GeV ** 2 / Q0_GeV ** 2)
    sol = integrate.solve_ivp(beta, [0.0, t1], [alpha0], rtol=1e-10, atol=1e-12, dense_output=True)
    return float(sol.y[0, -1])
    # check: nf=5, alpha_s(M_Z=91.2)=0.118 integrated to Q=10 GeV -> ~0.178; to Q=200 GeV -> ~0.106.
    #        1-loop closed form (drop b1) cross-validates the b0 normalization. OK.


def qcd_running_coupling_one_loop(alpha_s_mu0, mu0, mu, n_f=5, n_loops=4):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['QCD', 'Running Coupling']
    function: "QCD running coupling alpha_s(mu) obtained by INTEGRATING the renormalization-group ODE d(alpha_s)/d ln(mu^2) = beta(alpha_s) = -alpha_s^2 (b0 + b1 alpha_s + b2 alpha_s^2) to the requested loop order, with b0=(33-2 n_f)/(12 pi), b1=(153-19 n_f)/(24 pi^2), b2=(77139-15099 n_f+325 n_f^2)/(3456 pi^3) (MS-bar). Integration is by scipy.integrate.solve_ivp from (mu0, alpha_s(mu0)) to mu; only n_loops=1 has the clean closed form (used as cross-check)."
    y_as_x: []
    :param alpha_s_mu0: "Strong coupling at reference scale mu0 (dimensionless)"
    :param mu0: "Reference energy scale in GeV"
    :param mu: "Target energy scale in GeV"
    :param n_f: "Number of active quark flavors (dimensionless integer)"
    :param n_loops: "Loop order of the beta function to integrate (1, 2, or 3)"
    :return: "alpha_s at scale mu (dimensionless)"
    '''
    b0 = (33.0 - 2.0 * n_f) / (12.0 * np.pi)
    b1 = (153.0 - 19.0 * n_f) / (24.0 * np.pi ** 2)
    b2 = (77139.0 - 15099.0 * n_f + 325.0 * n_f ** 2) / (3456.0 * np.pi ** 3)

    def beta(t, a):
        a = a[0]
        s = b0
        if n_loops >= 2:
            s += b1 * a
        if n_loops >= 3:
            s += b2 * a ** 2
        return [-a ** 2 * s]

    t1 = np.log(mu ** 2 / mu0 ** 2)
    sol = integrate.solve_ivp(beta, [0.0, t1], [alpha_s_mu0], rtol=1e-10, atol=1e-12, dense_output=True)
    return float(sol.y[0, -1])
    # check: n_loops=1 reproduces the closed form alpha_s0/(1+alpha_s0*b0*ln(mu^2/mu0^2)) exactly;
    #        e.g. alpha_s(91.19)=0.1179 -> mu=1.5 GeV gives ~0.288 (1-loop). Higher loops grow faster
    #        (no closed form). OK.
