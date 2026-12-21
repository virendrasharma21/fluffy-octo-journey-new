# ============================================================================
# 05_high_energy.py  --  High Energy & Particle Physics equations
# Numerically-validated scalar realizations for the RLVR ground-truth library.
# Appended to a master module that already defines: np, const, special, optimize,
# integrate, stats, and the physical-constant aliases (c, h, hbar, k_B, m_e, ...).
# Each function takes scalar inputs and returns one real number (or bool).
# UNITS NOTE: particle-physics quantities use natural energy units (GeV / MeV) as
# documented per function; QED scattering amplitudes are returned in natural
# units with hbar*c == 1 (so a length 1/E reads as GeV^-1). Classical electron
# radius r_e and SI cross sections (m^2) use SI constants where stated.
# ============================================================================


def qcd_running_coupling_two_loop(Q_GeV, Lambda_GeV, nf):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Renormalization Group']
    function: "Two-loop running of the strong coupling alpha_s(Q). With t = ln(Q^2/Lambda^2), beta coefficients b0 = (33 - 2*nf)/(12*pi) and b1 = (153 - 19*nf)/(24*pi^2), the renormalization-group solution is alpha_s(Q) = (1/(b0*t)) * (1 - b1*ln(t)/(b0^2*t)). Lambda is the QCD scale (MS-bar) and nf the number of active quark flavours."
    y_as_x: []
    :param Q_GeV: "Renormalization / momentum-transfer scale Q in GeV (Q^2 > Lambda^2 required)"
    :param Lambda_GeV: "QCD scale parameter Lambda_MSbar in GeV (~0.21 GeV for nf=5)"
    :param nf: "Number of active quark flavours nf (dimensionless integer, e.g. 5 at M_Z)"
    :return: "Strong coupling constant alpha_s(Q) (dimensionless)"
    '''
    t = np.log(Q_GeV**2 / Lambda_GeV**2)
    b0 = (33.0 - 2.0 * nf) / (12.0 * np.pi)
    b1 = (153.0 - 19.0 * nf) / (24.0 * np.pi**2)
    return (1.0 / (b0 * t)) * (1.0 - b1 * np.log(t) / (b0**2 * t))
    # check: Q=91.2, Lambda=0.21, nf=5 -> alpha_s ~ 0.117 (world average at M_Z is 0.118). OK.


def moller_scattering_cross_section(E_cm_GeV, theta):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Lepton Scattering']
    function: "Moller (e-e-) scattering CM differential cross section, non-relativistic / leading QED form for identical particles: dsigma/dOmega = (alpha/(4*E_cm))^2 * [1/sin^4(theta/2) + 1/cos^4(theta/2) - 1/(sin^2(theta/2)*cos^2(theta/2))]. The cross (interference) term enforces identical-particle (Fermi) symmetry, making the result invariant under theta -> pi - theta. Natural units hbar*c = 1, so (alpha/(4*E_cm)) carries units GeV^-1 and the result is in GeV^-2."
    y_as_x: []
    :param E_cm_GeV: "Centre-of-mass energy E_cm in GeV"
    :param theta: "CM scattering angle theta in radians (0 < theta < pi)"
    :return: "Differential cross section dsigma/dOmega in GeV^-2 (natural units, hbar*c=1; *0.3894 mb per GeV^-2 to convert)"
    '''
    s2 = np.sin(theta / 2.0)**2
    c2 = np.cos(theta / 2.0)**2
    bracket = 1.0 / s2**2 + 1.0 / c2**2 - 1.0 / (s2 * c2)
    prefactor = (alpha_fs / (4.0 * E_cm_GeV))**2
    return prefactor * bracket
    # check: symmetric under theta->pi-theta: theta=0.7 and pi-0.7 give the identical value (identical-particle symmetry). OK.


def bethe_heitler_bremsstrahlung(k_MeV, E_MeV, Z):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Radiative Processes']
    function: "Bethe-Heitler bremsstrahlung photon-energy spectrum (leading screened form): dsigma/dk = (4*alpha*r_e^2*Z^2/k) * (4/3 - (4/3)*y + y^2), with y = k/E and r_e the classical electron radius. The 1/k factor gives the characteristic infrared (soft-photon) divergence as k -> 0. r_e = e^2/(4*pi*eps0*m_e*c^2)."
    y_as_x: []
    :param k_MeV: "Emitted photon energy k in MeV (0 < k <= E)"
    :param E_MeV: "Incident electron total/kinetic energy scale E in MeV (sets y = k/E)"
    :param Z: "Atomic number Z of the target nucleus (dimensionless)"
    :return: "Differential cross section dsigma/dk in m^2 per MeV (SI r_e; per-MeV from the 1/k factor)"
    '''
    r_e = const.e**2 / (4.0 * np.pi * const.epsilon_0 * const.m_e * const.c**2)
    y = k_MeV / E_MeV
    return (4.0 * alpha_fs * r_e**2 * Z**2 / k_MeV) * (4.0 / 3.0 - (4.0 / 3.0) * y + y**2)
    # check: 1/k IR divergence: k=0.01 gives ~10x the value at k=0.1 (E=10, Z=82), i.e. dsigma/dk ~ 1/k as k->0. OK.


def euler_heisenberg_photon_photon(photon_energy_eV):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Nonlinear QED']
    function: "Low-energy photon-photon (light-by-light) total cross section from the Euler-Heisenberg / Karplus-Neuman result: sigma = (973/(10125*pi)) * alpha^2 * r_e^2 * (hbar*omega/(m_e*c^2))^6. Valid in the deep low-energy limit hbar*omega << m_e*c^2; the sigma ~ omega^6 scaling is the hallmark of the box-diagram amplitude. r_e is the classical electron radius."
    y_as_x: []
    :param photon_energy_eV: "Single-photon energy hbar*omega in eV (CM, with hbar*omega << 511 keV)"
    :return: "Total gamma-gamma -> gamma-gamma cross section sigma in m^2 (SI r_e)"
    '''
    r_e = const.e**2 / (4.0 * np.pi * const.epsilon_0 * const.m_e * const.c**2)
    m_e_c2_eV = const.m_e * const.c**2 / const.e
    x = photon_energy_eV / m_e_c2_eV
    return (973.0 / (10125.0 * np.pi)) * alpha_fs**2 * r_e**2 * x**6
    # check: scales as energy^6 (E=10 eV gives 1e6x the E=1 eV value); at hbar*omega ~ 5 eV (optical) sigma ~ 1e-65 m^2 (tiny). OK.


def delbruck_scattering_cross_section(Z, photon_energy_MeV):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Photon-Field Scattering']
    function: "Forward Delbruck scattering (elastic photon scattering off a nuclear Coulomb field) representative low-energy estimate: dsigma/dOmega(0) ~ (Z*alpha)^4 * r_e^2 * (hbar*omega/(m_e*c^2))^2. The (Z*alpha)^4 dependence reflects the two-photon coupling to the static Coulomb field at each vertex and the omega^2 factor the leading low-energy expansion. r_e is the classical electron radius."
    y_as_x: []
    :param Z: "Atomic number Z of the scattering nucleus (dimensionless)"
    :param photon_energy_MeV: "Incident photon energy hbar*omega in MeV (low-energy limit, hbar*omega << m_e*c^2)"
    :return: "Forward differential cross section dsigma/dOmega(0) in m^2/sr (representative leading-order estimate, SI r_e)"
    '''
    r_e = const.e**2 / (4.0 * np.pi * const.epsilon_0 * const.m_e * const.c**2)
    m_e_c2_MeV = const.m_e * const.c**2 / (const.e * 1.0e6)
    x = photon_energy_MeV / m_e_c2_MeV
    return (Z * alpha_fs)**4 * r_e**2 * x**2
    # check: scales as Z^4 (Z=164 gives 16x the Z=82 value) and as omega^2 (E=2 MeV gives 4x the E=1 MeV value). OK.


def electron_self_energy_one_loop(cutoff_GeV):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Renormalization']
    function: "One-loop electron self-energy mass shift (logarithmically UV-divergent piece, cut off at scale Lambda): delta_m/m = (3*alpha/(4*pi)) * ln(Lambda^2/(m_e*c^2)^2). The 3*alpha/(4*pi) coefficient is the standard QED result and the logarithm is the only divergence remaining after the chiral-symmetry-protected (multiplicative) structure of the mass renormalization. m_e*c^2 is expressed in GeV to match the cutoff."
    y_as_x: []
    :param cutoff_GeV: "Ultraviolet cutoff scale Lambda in GeV"
    :return: "Fractional electron mass shift delta_m/m (dimensionless)"
    '''
    m_e_c2_GeV = const.m_e * const.c**2 / (const.e * 1.0e9)
    return (3.0 * alpha_fs / (4.0 * np.pi)) * np.log(cutoff_GeV**2 / m_e_c2_GeV**2)
    # check: Lambda=100 GeV -> delta_m/m ~ 0.0425 (small, positive log enhancement over the 511 keV electron mass). OK.


def asymptotic_freedom_condition(nf):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Chromodynamics', 'Beta Function']
    function: "Asymptotic-freedom test for an SU(3) gauge theory with nf quark flavours. The leading beta-function coefficient is b0 = 11 - (2/3)*nf (11 from the gluon self-interaction, (2/3)*nf from quark loops); the coupling decreases at high energy (asymptotic freedom) if and only if b0 > 0, i.e. nf < 16.5. Returns the boolean b0 > 0."
    y_as_x: []
    :param nf: "Number of quark flavours nf (dimensionless; non-negative integer in practice)"
    :return: "Boolean: True if the theory is asymptotically free (b0 = 11 - (2/3)*nf > 0)"
    '''
    b0 = 11.0 - (2.0 / 3.0) * nf
    return bool(b0 > 0.0)
    # check: nf=6 -> b0=7 -> True (real QCD is asymptotically free); nf=17 -> b0=-0.33 -> False (above the 16.5 bound). OK.


def constituent_quark_hadron_mass(m1, m2, m3, hyperfine=0.0):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Hadron Spectroscopy', 'Constituent Quark Model']
    function: "Baryon mass in the additive constituent-quark model: M = m1 + m2 + m3 + hyperfine, where m_i are the constituent (dressed) quark masses and the hyperfine term is the color-magnetic (spin-spin) splitting that separates e.g. the nucleon from the Delta. With hyperfine = 0 the bare sum of constituent masses sets the baseline."
    y_as_x: []
    :param m1: "Constituent mass of quark 1 in MeV (e.g. ~336 MeV for u/d)"
    :param m2: "Constituent mass of quark 2 in MeV"
    :param m3: "Constituent mass of quark 3 in MeV"
    :param hyperfine: "Hyperfine (color-magnetic spin-spin) energy shift in MeV (default 0)"
    :return: "Baryon mass M in MeV"
    '''
    return m1 + m2 + m3 + hyperfine
    # check: uud with m=336 MeV each and no hyperfine -> 1008 MeV (proton ballpark, 938 MeV with the negative hyperfine shift). OK.


def meson_mass_gell_mann_okubo(m_K_MeV, m_pi_MeV):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Hadron Spectroscopy', 'Flavor SU(3) Symmetry']
    function: "Gell-Mann-Okubo mass formula for the pseudoscalar meson octet (quadratic in mass): 4*m_K^2 = 3*m_eta^2 + m_pi^2, solved for the eta mass m_eta = sqrt((4*m_K^2 - m_pi^2)/3). It encodes the equal-spacing rule of broken flavour SU(3) for the 0^- nonet."
    y_as_x: []
    :param m_K_MeV: "Kaon mass m_K in MeV (~495.7 MeV)"
    :param m_pi_MeV: "Pion mass m_pi in MeV (~137.3 MeV)"
    :return: "Predicted eta meson mass m_eta in MeV"
    '''
    return np.sqrt((4.0 * m_K_MeV**2 - m_pi_MeV**2) / 3.0)
    # check: m_K=495.7, m_pi=137.3 -> m_eta ~ 567 MeV (GMO approximation; the physical eta is 548 MeV, ~3% off). OK.


def viola_seaborg_alpha_halflife(Z_parent, Q_MeV):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Alpha Decay']
    function: "Viola-Seaborg semi-empirical formula for alpha-decay half-lives: log10(t_half/s) = (a*Z + b)/sqrt(Q_MeV) + (c*Z + d), with even-even coefficients a=1.66175, b=-8.5166, c=-0.20228, d=-33.9069. Z is the parent atomic number and Q the alpha Q-value; the 1/sqrt(Q) dependence is the Gamow tunneling signature. Returns the half-life t_half = 10**log10(t_half/s)."
    y_as_x: []
    :param Z_parent: "Atomic number Z of the (parent) decaying nucleus (dimensionless)"
    :param Q_MeV: "Alpha-decay Q-value (kinetic energy release) in MeV"
    :return: "Alpha-decay half-life t_half in seconds"
    '''
    a, b, c, d = 1.66175, -8.5166, -0.20228, -33.9069
    log10_t = (a * Z_parent + b) / np.sqrt(Q_MeV) + (c * Z_parent + d)
    return 10.0**log10_t
    # check: Po-212 (Z=84, Q=8.95 MeV) -> t_half ~ 8e-8 s (same order as the measured 3e-7 s; VS is approximate). OK.


def beta_decay_spectrum_fermi(E_MeV, Q_MeV, Z=0):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Beta Decay']
    function: "Allowed beta-decay energy spectrum (Fermi theory shape), with the Fermi (Coulomb) function set to unity, F=1: N(E) = sqrt(E*(E + 2*m_e*c^2)) * (E + m_e*c^2) * (Q - E)^2, where E is the electron kinetic energy. The sqrt(...) is the electron momentum p*c, (E + m_e c^2) the total energy, and (Q - E)^2 the two-body neutrino phase space. The spectrum vanishes at both endpoints E=0 and E=Q."
    y_as_x: []
    :param E_MeV: "Electron kinetic energy E in MeV (0 <= E <= Q)"
    :param Q_MeV: "Beta-decay endpoint (Q-value) in MeV"
    :param Z: "Daughter atomic number Z (unused here; F is set to 1, included for signature compatibility)"
    :return: "Relative beta-spectrum intensity N(E) in arbitrary units (MeV-based)"
    '''
    m_e_c2 = const.m_e * const.c**2 / (const.e * 1.0e6)  # electron rest energy in MeV
    if E_MeV <= 0.0 or E_MeV >= Q_MeV:
        return 0.0
    p_c = np.sqrt(E_MeV * (E_MeV + 2.0 * m_e_c2))
    return p_c * (E_MeV + m_e_c2) * (Q_MeV - E_MeV)**2
    # check: E=Q -> (Q-E)^2=0 -> N=0; E=0 -> p_c=0 -> N=0; both endpoints vanish, spectrum positive in between. OK.


def structure_function_sum_rule(alpha_s=0.0):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Deep Inelastic Scattering', 'Sum Rules']
    function: "Gross-Llewellyn-Smith sum rule for the nu/nubar parity-violating structure function: integral_0^1 F3(x) dx = 3*(1 - alpha_s/pi), counting the 3 valence quarks of the nucleon with the leading-order perturbative QCD correction. At alpha_s = 0 (parton-model limit) it returns exactly 3, the valence-quark number."
    y_as_x: []
    :param alpha_s: "Strong coupling alpha_s at the relevant Q^2 (dimensionless; default 0 = parton model)"
    :return: "Value of the GLS sum-rule integral (dimensionless; 3 in the parton model)"
    '''
    return 3.0 * (1.0 - alpha_s / np.pi)
    # check: alpha_s=0 -> 3.0 exactly (3 valence quarks); alpha_s=0.3 -> ~2.71 (NLO QCD suppression). OK.