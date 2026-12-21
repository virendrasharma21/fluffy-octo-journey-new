def instanton_action_double_well(V_callable, m_inst, x_minus, x_plus):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Path Integrals', 'Tunneling']
    function: "Instanton (bounce) action for a symmetric double well, computed as the defining integral S_inst = integral_{x_-}^{x_+} sqrt(2*m*V(x)) dx across the classically forbidden region between the degenerate minima. For the quartic V(x)=lambda*(x^2-a^2)^2 with omega_0^2 = 8*lambda*a^2/m this evaluates to (2/3)*m*omega_0*a^2. The tunneling level splitting scales as exp(-S_inst/hbar)."
    y_as_x: ['tunnel_probability_rectangular']
    :param V_callable: "Double-well potential as a callable x (m) -> V(x) (J), with V=0 at the two degenerate minima"
    :param m_inst: "Particle mass in kg"
    :param x_minus: "Left minimum / turning point in m"
    :param x_plus: "Right minimum / turning point in m"
    :return: "Instanton action in units of hbar"
    '''
    # WKB / bounce action: integrate sqrt(2 m V(x)) over the forbidden interval.
    def integrand(x):
        Vx = V_callable(x)
        # Guard tiny negative values from floating-point noise near the minima.
        return np.sqrt(2.0 * m_inst * max(Vx, 0.0))

    S, _err = integrate.quad(integrand, x_minus, x_plus, limit=400)
    return float(S)
    # check: quartic V(x)=lambda*(x^2-a^2)^2 with a=1e-10 m, lambda chosen so
    # omega_0^2 = 8*lambda*a^2/m, m=m_e. Then S = (2/3)*m*omega_0*a^2.
    # E.g. omega_0=1e14 rad/s, a=1e-10 -> lambda = m_e*omega_0^2/(8 a^2),
    # numeric integral over [-a, a] = sqrt(2 m lambda)*(4 a^3/3) = (2/3) m_e omega_0 a^2
    # = 0.6667*9.109e-31*1e14*1e-20 = 6.07e-37 J*s.
