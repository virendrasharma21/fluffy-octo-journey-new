def soft_matter_zeta_potential_definition(psi_surface, kappa, d_slip, z=1, T=298.0):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Colloids', 'Electrostatics']
    function: "Zeta potential: psi at slip plane ≈ psi_0*exp(-kappa*d) for thin double layer"
    y_as_x: ['smoluchowski_electrophoretic_mobility']
    :param psi_surface: "Surface potential in volts"
    :param kappa: "Inverse Debye length in m^-1"
    :param d_slip: "Slip plane distance in metres"
    :param z: "Symmetric electrolyte valence (default monovalent 1:1)"
    :param T: "Absolute temperature in kelvin (default 298 K)"
    :return: "Zeta potential in volts"
    '''
    # Full 1D nonlinear Poisson-Boltzmann for a symmetric z:z electrolyte.
    # PB: d^2 psi/dx^2 = (kappa^2 k_B T)/(z e) * sinh(z e psi /(k_B T)).
    # First integral (decaying boundary psi(inf)=0, psi'(inf)=0) gives the
    # first-order autonomous ODE integrated below from x=0 outward to d_slip:
    #     dpsi/dx = -(2 kappa k_B T)/(z e) * sinh(z e psi /(2 k_B T)).
    beta = z * e_charge / (k_B * T)          # inverse thermal potential scale, 1/V
    prefac = 2.0 * kappa / beta              # = 2 kappa k_B T /(z e)

    def pb_rhs(x, y):
        # y[0] = psi(x). Decaying branch: sign(psi) keeps |psi| monotonically
        # falling for either polarity of the surface potential.
        psi = y[0]
        return [-prefac * np.sinh(0.5 * beta * psi)]

    sol = integrate.solve_ivp(
        pb_rhs, (0.0, d_slip), [psi_surface],
        method="RK45", rtol=1e-10, atol=1e-14, dense_output=True,
    )
    zeta = float(sol.y[0, -1])
    # check: psi_surface=0.025 V (~k_BT/e), kappa=1e9 /m, d_slip=1e-9 m ->
    #   solve_ivp gives ~0.00904 V, ~2% below the linear limit 0.025*exp(-1)=0.009197 V
    #   (mild nonlinearity at ~k_BT/e). Closed-form Gouy-Chapman cross-check (exact for any psi):
    #     t = tanh(beta*psi/4); zeta_cf = (4/beta)*atanh( tanh(beta*psi_surface/4)*exp(-kappa*d_slip) ).
    #   For psi_surface=0.1 V the nonlinear zeta (~0.0291 V) is suppressed below the
    #   linear 0.1*exp(-1)=0.0368 V, demonstrating the dropped nonlinear curvature.
    return zeta
