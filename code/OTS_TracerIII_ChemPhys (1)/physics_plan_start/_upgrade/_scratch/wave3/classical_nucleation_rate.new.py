def classical_nucleation_rate(gamma_surface, delta_g_v, T, D_diff, n_density, dG_func=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Nucleation']
    function: "Classical nucleation: Rate ~ n*D*exp(-Delta_G*/(k_B*T)) where Delta_G* = 16*pi*gamma^3/(3*delta_g_v^2)"
    y_as_x: []
    :param gamma_surface: "Surface energy in J/m^2"
    :param delta_g_v: "Volume free energy difference in J/m^3"
    :param T: "Temperature in kelvin"
    :param D_diff: "Diffusion coefficient in m^2/s"
    :param n_density: "Number density in m^-3"
    :param dG_func: "Optional cluster free energy of formation dG(r) in joules vs radius r in metres; default spherical 4*pi*r^2*gamma - (4/3)*pi*r^3*delta_g_v"
    :return: "Nucleation rate in m^-3 s^-1"
    '''
    # The nucleation barrier Delta_G* is the MAXIMUM of the free-energy-of-formation
    # curve Delta_G(r), i.e. the result of solving d(Delta_G)/dr = 0 -- not a constant
    # to be hard-coded.  We locate the critical nucleus by extremizing the cluster free
    # energy, then evaluate the Arrhenius/attachment rate n*D*exp(-Delta_G*/(k_B*T)).
    if dG_func is None:
        def dG_func(r):
            # Spherical cap-free model: surface penalty - bulk gain.
            return 4.0 * np.pi * r**2 * gamma_surface - (4.0 / 3.0) * np.pi * r**3 * delta_g_v

    # Estimate the critical radius scale to bracket the maximum (spherical r* = 2 gamma/dg).
    r_guess = 2.0 * gamma_surface / delta_g_v
    # Maximize dG(r) == minimize -dG(r) on a bracket spanning r*.
    res = optimize.minimize_scalar(lambda r: -dG_func(r),
                                   bounds=(1e-6 * r_guess, 1e3 * r_guess),
                                   method='bounded',
                                   options={'xatol': 1e-12 * r_guess})
    r_star = res.x
    delta_G_star = dG_func(r_star)

    rate = n_density * D_diff * np.exp(-delta_G_star / (k_B * T))

    # check: spherical closed forms r* = 2*gamma/delta_g_v, Delta_G* = 16*pi*gamma^3/(3*delta_g_v^2).
    # gamma=0.1, delta_g_v=1e8 -> r*=2e-9 m, Delta_G* ~= 1.676e-18 J.
    return float(rate)
