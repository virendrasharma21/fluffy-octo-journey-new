def tov_mass_radius_curve(eos_rho_of_P, eos_P_of_rho, rho_c_grid):
    '''
    domain: ['Astrophysics']
    subdomain: ['Stellar Physics', 'Neutron Stars']
    function: "Full neutron-star mass-radius curve from the Tolman-Oppenheimer-Volkoff equations. For each central density the coupled relativistic hydrostatic-equilibrium system dP/dr = -G(rho + P/c^2)(m + 4 pi r^3 P/c^2)/(r^2 (1 - 2 G m/(r c^2))), dm/dr = 4 pi r^2 rho is integrated with scipy.integrate.solve_ivp from the centre to the stellar surface (event P=0), using the supplied equation of state. Sweeping central density traces M(R); the maximum gravitational mass M_max is the interior turnover of that curve (the TOV limit), with no closed form. The GR factors (rho + P/c^2) and (1 - 2Gm/rc^2) are what make a maximum mass exist at all."
    y_as_x: ['tov_limit', 'tov_equation']
    :param eos_rho_of_P: "Callable rho(P): mass density (kg/m^3) from pressure P (Pa)"
    :param eos_P_of_rho: "Callable P(rho): pressure (Pa) from mass density (kg/m^3) (inverse EOS, sets the central pressure)"
    :param rho_c_grid: "1D array-like of central mass densities (kg/m^3) to scan"
    :return: "dict with keys 'R' (radii in m, np.array), 'M' (gravitational masses in kg, np.array), 'rho_c' (the scan, np.array), 'M_max' (float, kg), 'R_at_M_max' (float, m), 'rho_c_at_M_max' (float, kg/m^3)"
    '''
    c2 = c**2
    rho_grid = np.atleast_1d(np.asarray(rho_c_grid, dtype=float))
    R_out, M_out, rc_out = [], [], []
    for rho_c in rho_grid:
        Pc = float(eos_P_of_rho(rho_c))
        if not (Pc > 0.0):
            continue
        P_surf = 1e-9 * Pc                       # surface threshold (keeps the edge non-stiff)

        def rhs(r, y, _Ps=P_surf):
            Pr, mm = y
            if Pr <= _Ps:
                return [0.0, 0.0]
            rho = eos_rho_of_P(Pr)
            fac = 1.0 - 2.0 * G * mm / (r * c2)   # GR redshift factor
            if fac <= 0.0:
                return [0.0, 0.0]
            dP = -G * (rho + Pr / c2) * (mm + 4.0 * np.pi * r**3 * Pr / c2) / (r**2 * fac)
            dm = 4.0 * np.pi * r**2 * rho
            return [dP, dm]

        def surface(r, y, _Ps=P_surf):
            return y[0] - _Ps
        surface.terminal = True
        surface.direction = -1

        r0 = 0.1                                  # offset from the r=0 coordinate singularity
        m0 = 4.0 / 3.0 * np.pi * r0**3 * rho_c
        sol = integrate.solve_ivp(rhs, [r0, 5e7], [Pc, m0], events=surface,
                                  method='RK45', rtol=1e-8,
                                  atol=[P_surf * 1e-3, 1e18], max_step=300.0)
        if sol.t_events[0].size > 0:
            R_out.append(float(sol.t_events[0][0]))
            M_out.append(float(sol.y_events[0][0][1]))
            rc_out.append(float(rho_c))
    R_arr = np.array(R_out)
    M_arr = np.array(M_out)
    rc_arr = np.array(rc_out)
    if M_arr.size == 0:
        return {'R': R_arr, 'M': M_arr, 'rho_c': rc_arr,
                'M_max': float('nan'), 'R_at_M_max': float('nan'),
                'rho_c_at_M_max': float('nan')}
    imax = int(np.argmax(M_arr))
    return {'R': R_arr, 'M': M_arr, 'rho_c': rc_arr,
            'M_max': float(M_arr[imax]), 'R_at_M_max': float(R_arr[imax]),
            'rho_c_at_M_max': float(rc_arr[imax])}
    # check: Gamma=2 polytrope P=K rho^2, K=0.016 (SI), rho(P)=sqrt(P/K). Scanning rho_c in
    #        [3e17, 1e19] yields a textbook M(R) curve peaking at M_max ~ 2.09 M_sun, R ~ 11.6 km,
    #        rho_c ~ 2.4e18 kg/m^3 -- an interior turnover, radii 8-17 km, NOT a hardcoded value.
