def stefan_boltzmann_from_partition(T):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'Photon Gas']
    function: "Stefan-Boltzmann from photon gas: u = (pi^2*k_B^4*T^4)/(15*hbar^3*c^3) = a_rad*T^4"
    y_as_x: ['stefan_boltzmann_power']
    :param T: "Temperature in kelvin"
    :return: "Energy density in J/m^3"
    '''
    # Photon-gas energy density is the Planck spectral integral
    #   u = integral_0^inf (hbar*omega) * g(omega) / (exp(hbar*omega/kT) - 1) d omega,
    # with photon mode density g(omega) = omega^2/(pi^2 c^3) (two polarizations).
    # Substituting x = hbar*omega/(k_B T):
    #   u = (k_B^4 T^4)/(pi^2 hbar^3 c^3) * integral_0^inf x^3/(e^x - 1) dx.
    # We PERFORM the dimensionless frequency integral numerically (= pi^4/15 = 6 zeta(4))
    # rather than baking in the Riemann-zeta closed form.
    integrand = lambda x: x ** 3 / np.expm1(x)
    # Upper bound 200 (not inf) avoids a harmless expm1 overflow while truncating a
    # tail of order 200^3*e^-200 ~ 1e-80 (far below float precision).
    I, _ = integrate.quad(integrand, 0.0, 200.0)           # -> pi^4/15 = 6.4939...
    prefactor = k_B ** 4 * T ** 4 / (np.pi ** 2 * hbar ** 3 * c ** 3)
    u = prefactor * I
    return float(u)
    # check: T=300 K -> dimensionless integral I = pi^4/15 = 6.4939; u = (k_B^4 T^4)/(pi^2 hbar^3 c^3)*I
    #        ~ 6.13e-6 J/m^3. Closed-form cross-check: a_rad = pi^2 k_B^4/(15 hbar^3 c^3) = 4 sigma/c
    #        = 7.566e-16 J/m^3/K^4, so u = a_rad*T^4 matches to <1e-8 relative.
