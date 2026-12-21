def electronic_specific_heat_coefficient(n_density, E_F, T_probe=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'Fermi Gas']
    function: "Sommerfeld coefficient gamma = C_el/T of a 3D free electron gas obtained from the heat-capacity integral C_el(T) = integral_0^inf g(E)(E-mu)(df/dT)_mu dE with the free-electron density of states g(E)=(3 n/2) E^{1/2}/E_F^{3/2} and the Fermi-Dirac derivative df/dT evaluated analytically (scipy.integrate.quad). gamma is read off as C_el(T_probe)/T_probe at a low probe temperature; the closed-form leading term gamma = (pi^2/3) k_B^2 g(E_F) = pi^2 n k_B^2 / (2 E_F) is the cross-check, recovered only as T_probe/T_F -> 0."
    y_as_x: ['sommerfeld_electronic_heat_capacity']
    :param n_density: "Electron density in m^-3"
    :param E_F: "Fermi energy in joules"
    :param T_probe: "Low probe temperature in kelvin for gamma=C_el/T (default 1e-3 * T_F)"
    :return: "Electronic specific heat coefficient gamma in J/(m^3 K^2)"
    '''
    T_F = E_F / k_B
    if T_probe is None:
        T_probe = 1e-3 * T_F                   # deep in the degenerate (low-T) regime
    mu = E_F                                    # leading order; mu(T)=E_F+O(T^2)

    def g_of_E(E):
        return (3.0 * n_density) / (2.0 * E_F) * np.sqrt(np.clip(E, 0.0, None) / E_F)

    def integrand(E):
        x = (E - mu) / (k_B * T_probe)
        ex = np.exp(-np.abs(x))                 # stable logistic derivative
        dfermi_dT = (E - mu) / (k_B * T_probe**2) * ex / (1.0 + ex)**2
        return g_of_E(E) * (E - mu) * dfermi_dT

    E_max = mu + 40.0 * k_B * T_probe
    C_el, _ = integrate.quad(integrand, 0.0, E_max, limit=200)
    return float(C_el / T_probe)
    # check: Cu n=8.5e28 m^-3, E_F=7 eV -> gamma ~ pi^2 n k_B^2/(2 E_F) ~ 70.9 J/(m^3 K^2);
    #        numeric C_el/T agrees to <0.5% for T_probe << T_F.
