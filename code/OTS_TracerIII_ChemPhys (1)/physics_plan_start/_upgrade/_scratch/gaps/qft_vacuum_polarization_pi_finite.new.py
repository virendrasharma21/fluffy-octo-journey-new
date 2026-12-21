def qft_vacuum_polarization_pi_finite(q2, m_GeV=None, alpha=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Vacuum Polarization']
    function: "Renormalised one-loop QED vacuum-polarization scalar Pi_R(q^2) (on-shell scheme, Pi_R(0)=0) from the Feynman-parameter / dimensional-regularization integral. The photon self-energy is Pi(q^2) - Pi(0) = -(2*alpha/pi) int_0^1 dx x*(1-x) * ln(m^2/(m^2 - x*(1-x)*q^2)), obtained after Feynman-combining the two fermion propagators, Wick rotation, and subtracting the 1/eps pole at the on-shell point. scipy.integrate.quad carries the parametric integral; the running of the effective coupling is alpha_eff(q^2) = alpha/(1 - Pi_R(q^2)). Spacelike q^2<0 or timelike q^2 below the pair threshold 4*m^2 give a real result."
    y_as_x: ['vacuum_polarization_uehling', 'qed_running_coupling']
    :param q2: "Photon virtuality q^2 in GeV^2 (spacelike q2<0 or |q2| < 4 m^2 timelike for real output)"
    :param m_GeV: "Fermion mass in GeV in the loop; default electron mass m_e c^2 in GeV"
    :param alpha: "Fine-structure constant; default scipy CODATA alpha"
    :return: "Renormalised vacuum-polarization function Pi_R(q^2) (dimensionless; Pi_R(0)=0)"
    '''
    if m_GeV is None:
        m_GeV = const.m_e * const.c**2 / (const.e * 1.0e9)  # m_e c^2 in GeV
    if alpha is None:
        alpha = alpha_fs
    m2 = m_GeV * m_GeV

    def integrand(x):
        denom = m2 - x * (1.0 - x) * q2
        if denom <= 0.0:
            denom = 1e-300  # above threshold (timelike); integrable
        return x * (1.0 - x) * np.log(m2 / denom)

    val, _ = integrate.quad(integrand, 0.0, 1.0, limit=200)
    return -(2.0 * alpha / np.pi) * float(val)
    # check: Pi_R(0)=0 exactly (integrand vanishes). Low-q^2 limit Pi_R ~ -(alpha/(15*pi))*(q^2/m^2):
    #   m=1, q2=0.001 -> Pi_R/(-(alpha/(15 pi))*0.001) ~ 1.0001. Sign: spacelike q2<0 gives Pi_R>0.
