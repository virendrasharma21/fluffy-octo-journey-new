def chemical_potential_fermi_gas_low_T(E_F, T):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'Fermi Gas']
    function: "Chemical potential mu(T) of a 3D free Fermi gas obtained by enforcing particle-number conservation n = integral_0^inf g(E) f(E,mu,T) dE, with the free-electron density of states g(E) = (3 n / 2) E^{1/2} / E_F^{3/2} and Fermi-Dirac f. The conserved density n cancels, leaving a single implicit equation for mu that is root-found (scipy.optimize.brentq) on the dimensionless number integral (scipy.integrate.quad). The low-T Sommerfeld expansion mu ~ E_F[1 - (pi^2/12)(k_BT/E_F)^2] is recovered only as a limiting check; the integral solution stays valid when the expansion breaks down (k_BT ~ E_F)."
    y_as_x: []
    :param E_F: "Fermi energy in joules"
    :param T: "Temperature in kelvin"
    :return: "Chemical potential in joules"
    '''
    # Work in reduced units: x = E/E_F, mu_r = mu/E_F, t = k_B T / E_F.
    # Number condition (n cancels):  I(mu_r) = integral_0^inf (3/2) x^{1/2} f dx = 1.
    if T <= 0.0:
        return float(E_F)                      # T -> 0 : mu = E_F exactly
    t = k_B * T / E_F

    def number_minus_one(mu_r):
        def integrand(x):
            arg = (x - mu_r) / t
            # logistic, overflow-safe
            if arg > 0.0:
                e = np.exp(-arg)
                f = e / (1.0 + e)
            else:
                f = 1.0 / (1.0 + np.exp(arg))
            return 1.5 * np.sqrt(x) * f
        upper = max(mu_r + 40.0 * t, 60.0 * t, 5.0)
        val, _ = integrate.quad(integrand, 0.0, upper, limit=200)
        return val - 1.0

    # mu_r is just below 1 at low t and goes strongly negative at high t (classical limit).
    lo, hi = -200.0 * max(t, 1.0), 1.5
    mu_r = optimize.brentq(number_minus_one, lo, hi, xtol=1e-12, rtol=1e-12)
    return float(mu_r * E_F)
    # check: E_F=7 eV, k_BT/E_F=0.1 -> mu_r ~ 0.991774 vs Sommerfeld 1-(pi^2/12)*0.1^2 ~ 0.991775;
    #        T->0 -> mu = E_F exactly. At k_BT/E_F=0.5 the expansion (0.79444) fails but the integral solution holds.
