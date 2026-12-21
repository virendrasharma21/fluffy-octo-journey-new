def stat_mech_neutron_degeneracy_P(n_n, m=m_n, relativistic=True):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics']
    function: "P = (hbar^2/(5mn))*(3pi^2)^(2/3)*n^(5/3)"
    y_as_x: []
    :param n_n: "Neutron density m^-3"
    :param m: "Fermion mass in kg (default neutron mass m_n)"
    :param relativistic: "If True use the full relativistic velocity v(p)=pc^2/sqrt(p^2c^2+m^2c^4); if False use v=p/m"
    :return: "Pressure Pa"
    """
    # Degeneracy pressure as the momentum-space integral over the filled Fermi
    # sea (spin-1/2, g=2), evaluated by quadrature rather than the T=0 closed
    # form. p_F = hbar (3 pi^2 n)^{1/3};
    #   P = (8 pi / (3 h^3)) int_0^{p_F} p^3 v(p) dp,
    # with v(p) = p c^2 / sqrt(p^2 c^2 + m^2 c^4) (relativistic) or v = p/m
    # (nonrelativistic). The nonrel quadrature reproduces the n^{5/3} closed
    # form; the relativistic form smoothly interpolates to the ultrarelativistic
    # P -> (hbar c/4)(3 pi^2)^{1/3} n^{4/3} where no elementary closed form holds.
    p_F = hbar * (3.0 * np.pi**2 * n_n)**(1.0 / 3.0)
    if relativistic:
        def v(p):
            return p * c**2 / np.sqrt((p * c)**2 + (m * c**2)**2)
    else:
        def v(p):
            return p / m
    integral, _ = integrate.quad(lambda p: p**3 * v(p), 0.0, p_F, limit=200)
    P = (8.0 * np.pi / (3.0 * h**3)) * integral
    return float(P)
    # check: n=1e44 m^-3, m=m_n, relativistic=False ->
    #   P_quad == (hbar^2/(5 m_n))*(3 pi^2)^(2/3)*n^(5/3) = 2.738e32 Pa.
    # cross-check: ultrarelativistic scaling (large n) ->
    #   P -> (hbar c/4)*(3 pi^2)^(1/3) * n^(4/3).
