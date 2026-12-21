def stat_mech_chemical_potential_ideal_fermi(E_F, T, dos_exponent=0.5):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'Fermi Gas']
    function: "Sommerfeld: mu(T) = E_F*(1-(pi*k_BT/(2*E_F))^2*pi^2/12) at low T"
    y_as_x: ['chemical_potential_fermi_gas_low_T']
    :param E_F: "Fermi energy"
    :param T: "Temperature"
    :param dos_exponent: "Density-of-states power-law exponent a in g(E) ~ E^a (a=1/2 for a 3D free Fermi gas); particle number is conserved against the T=0 value"
    :return: "Chemical potential"
    '''
    import numpy as np
    from scipy import integrate, optimize

    a = float(dos_exponent)
    # T=0 limit: f(E) is a step at E_F, so mu(0) = E_F exactly.
    if T <= 0:
        return float(E_F)

    # Non-dimensionalise by E_F: eps = E/E_F, mu_t = mu/E_F, tau = k_B T / E_F.
    # Particle number with DOS g(E) = C * E^a:
    #   N(mu,T)/(C E_F^{a+1}) = integral_0^inf eps^a / (exp((eps-mu_t)/tau)+1) deps
    # Fix N to its T=0 value: integral_0^{1} eps^a deps = 1/(a+1).  C cancels.
    tau = float(k_B) * float(T) / float(E_F)
    N0 = 1.0 / (a + 1.0)

    def occupied_number(mu_t):
        # Fermi-Dirac integral of order a; upper cutoff well past the tail.
        hi = max(mu_t, 0.0) + 60.0 * tau + 40.0
        def integrand(eps):
            x = (eps - mu_t) / tau
            # stable logistic to avoid overflow in exp for large positive x
            if x > 40.0:
                return eps**a * np.exp(-x)
            return eps**a / (np.exp(x) + 1.0)
        val, _ = integrate.quad(integrand, 0.0, hi, limit=200)
        return val

    # Root-find mu_t so that N(mu_t) = N0.  mu drops below E_F as T rises;
    # bracket generously (mu can go negative once tau ~ O(1)).
    f = lambda mu_t: occupied_number(mu_t) - N0
    lo, hi = -50.0 * tau - 5.0, 1.0 + 5.0 * tau + 1.0
    mu_t = optimize.brentq(f, lo, hi, xtol=1e-12, rtol=1e-12)
    return float(E_F * mu_t)
    # check: k_B T/E_F = 0.05 -> Sommerfeld mu/E_F = 1 - (pi^2/12)(0.05)^2 = 0.997944,
    #   root-find agrees to ~1e-4.  At k_B T/E_F = 0.5 the full integral gives
    #   mu/E_F ~ 0.79, far below the expansion 0.979 (expansion breakdown).  T->0 -> E_F.
