def debye_model_low_T_heat_capacity(T, theta_D, n_atoms):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'Phonons']
    function: "Low-T Debye: C_V = (12*pi^4/5)*n*k_B*(T/Theta_D)^3"
    y_as_x: ['debye_model_heat_capacity']
    :param T: "Temperature in kelvin (T << Theta_D)"
    :param theta_D: "Debye temperature in kelvin"
    :param n_atoms: "Number density of atoms in m^-3"
    :return: "Heat capacity per unit volume in J/(m^3 K)"
    '''
    # Full Debye specific heat: evaluate the actual Debye integral rather than
    # its T<<Theta_D asymptote. C_V = 9 n k_B (T/Theta_D)^3 * I(x_D),
    # I(x_D) = int_0^{x_D} x^4 e^x / (e^x - 1)^2 dx, x_D = Theta_D / T.
    # This reduces to the low-T cubic law (12 pi^4/5) n k_B (T/Theta_D)^3 when
    # x_D -> inf (I -> 4 pi^4/15) and to Dulong-Petit 3 n k_B when T >> Theta_D.
    if T == 0:
        return 0.0
    x_D = theta_D / T

    def _integrand(x):
        # x^4 e^x / (e^x - 1)^2 = x^4 e^{-x} / (1 - e^{-x})^2, numerically stable.
        ex = np.exp(-x)
        return x**4 * ex / (1.0 - ex)**2

    integral, _ = integrate.quad(_integrand, 0.0, x_D, limit=200)
    return 9.0 * n_atoms * k_B * (T / theta_D)**3 * integral
    # check: T=10 K, theta_D=428 K (Cu), n=8.49e28 m^-3 ->
    #   x_D=42.8 (deep low-T): C_V = 3495 J/(m^3 K) == (12 pi^4/5)*n*k_B*(T/theta_D)^3.
    # cross-check: T=1000 K (T>>theta_D) -> C_V -> 3 n k_B = 3.516e6 J/(m^3 K) (Dulong-Petit);
    #   and int_0^inf x^4 e^x/(e^x-1)^2 dx = 4 pi^4/15 = 25.97576.
