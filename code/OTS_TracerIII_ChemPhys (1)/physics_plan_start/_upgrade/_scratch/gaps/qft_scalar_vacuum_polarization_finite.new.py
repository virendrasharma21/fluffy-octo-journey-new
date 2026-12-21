def qft_scalar_vacuum_polarization_finite(q2_GeV2, m_GeV, mu_GeV=1.0):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Field Theory', 'Renormalization']
    function: "Finite part of the one-loop scalar self-energy / vacuum-polarisation bubble Pi(q^2) in d = 4 - 2*eps dimensions, MS-bar subtracted. Combining the two propagators with a single Feynman parameter x and doing the loop-momentum integral leaves the 1D Feynman-parameter integral Pi_fin(q^2) = integral_0^1 dx (-ln[Delta(x)/mu^2]) with Delta(x) = m^2 - x*(1-x)*q^2 (the 1/eps - gamma_E + ln 4pi pole is removed by MS-bar, mu the renormalisation scale). The integral is done numerically (scipy.integrate.quad); for spacelike q^2 < 0 Delta(x) > 0 is smooth, while timelike q^2 > 4 m^2 develops an absorptive (imaginary) part that this real finite part omits. There is no elementary closed form for general q^2; only the q^2 -> 0 limit Pi_fin(0) = -ln(m^2/mu^2) is closed."
    y_as_x: ['electron_self_energy_one_loop']
    :param q2_GeV2: "External momentum invariant q^2 in GeV^2 (spacelike q^2 < 0 keeps Delta > 0; small/zero recovers -ln(m^2/mu^2))"
    :param m_GeV: "Mass m of the particles running in the loop, in GeV"
    :param mu_GeV: "MS-bar renormalisation scale mu in GeV (default 1 GeV)"
    :return: "Finite part of the renormalised scalar bubble Pi_fin(q^2) (dimensionless)"
    '''
    m2 = float(m_GeV) ** 2
    q2 = float(q2_GeV2)
    mu2 = float(mu_GeV) ** 2

    def integrand(x):
        Delta = m2 - x * (1.0 - x) * q2
        # Spacelike / small q^2 keeps Delta > 0; clamp the threshold edge for safety.
        if Delta <= 0.0:
            Delta = 1e-300
        return -np.log(Delta / mu2)

    val, _ = integrate.quad(integrand, 0.0, 1.0, limit=200)
    return float(val)
    # check: q2=0, m=sqrt(2) GeV, mu=1 -> Pi_fin = -ln(m^2/mu^2) = -ln(2) = -0.69315 (exact).
    #        q2=-3, m=sqrt(2), mu=1 -> -0.91210, matches sympy int_0^1 -ln(2 + x(1-x)*3) dx.
