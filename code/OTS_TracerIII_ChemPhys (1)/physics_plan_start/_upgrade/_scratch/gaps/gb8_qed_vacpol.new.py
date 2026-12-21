def qed_vacuum_polarization_pi_finite(q_sq_GeV2, m_GeV=None, alpha=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Vacuum Polarization']
    function: "Renormalized one-loop QED vacuum-polarization function Pi_hat(q^2) for a single fermion of mass m, obtained from the Feynman-parameter integral after the d=4-2*eps loop-momentum integration and on-shell (Pi_hat(0)=0) subtraction: Pi_hat(q^2) = -(2*alpha/pi) * integral_0^1 dx x*(1-x) * ln[ m^2 / (m^2 - x*(1-x)*q^2 - i*0) ]. This is the gauge-invariant, UV-finite object that drives the running of the electromagnetic coupling, alpha(q^2)=alpha/(1-Pi_hat(q^2)). The integral is done with scipy.integrate.quad; for spacelike q^2<0 it is manifestly real. The low-q^2 limit reproduces the Uehling/g-2 leading coefficient Pi_hat -> -(alpha/(15*pi))*(q^2/m^2)."
    y_as_x: ['qed_running_coupling']
    :param q_sq_GeV2: "Photon virtuality q^2 in GeV^2 (spacelike q^2<0 keeps it real; |q^2|<4 m^2 stays below the pair threshold)"
    :param m_GeV: "Fermion mass in GeV; default electron mass m_e c^2 in GeV"
    :param alpha: "Fine-structure constant; default scipy CODATA value"
    :return: "Renormalized vacuum polarization Pi_hat(q^2) (dimensionless); alpha_run = alpha/(1-Pi_hat)"
    '''
    from scipy import integrate as _integ
    if m_GeV is None:
        m_GeV = const.m_e * const.c ** 2 / (const.e * 1.0e9)  # m_e c^2 in GeV
    if alpha is None:
        alpha = alpha_fs
    m2 = m_GeV ** 2

    def integrand(x):
        Delta = m2 - x * (1.0 - x) * q_sq_GeV2
        if Delta <= 0.0:
            Delta = 1e-300  # below-threshold guard
        return x * (1.0 - x) * np.log(m2 / Delta)

    val, _err = _integ.quad(integrand, 0.0, 1.0, limit=200)
    return float(-(2.0 * alpha / np.pi) * val)
    # check: small spacelike q^2: Pi_hat -> -(alpha/(15 pi)) q^2/m^2.
    #   q^2=-1e-6 GeV^2, m=m_e(=5.11e-4 GeV): leading slope dPi/dq^2|_0 = -alpha/(15 pi m^2).
    #   integral_0^1 x(1-x)*[x(1-x)q^2/m^2] dx = (q^2/m^2)/30 -> Pi_hat=-(2a/pi)(q^2/m^2)/30
    #   = -(a/(15 pi)) q^2/m^2. OK. Spacelike q^2<0 -> Pi_hat>0 -> alpha(q^2)>alpha (screening:
    #   coupling grows toward short distance). Timelike below threshold (0<q^2<4m^2) -> Pi_hat<0.
