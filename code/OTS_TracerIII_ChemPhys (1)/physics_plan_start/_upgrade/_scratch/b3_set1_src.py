def rosseland_mean_opacity_definition(kappa_nu_func, T, nu_min=1e10, nu_max=1e17):
    '''
    domain: ['Astrophysics']
    subdomain: ['Stellar Physics', 'Opacity']
    function: "Rosseland mean opacity by harmonic, Planck-derivative-weighted frequency integration: 1/kappa_R = [integral (1/kappa_nu) dB_nu/dT dnu] / [integral dB_nu/dT dnu], with dB_nu/dT = (2 h^2 nu^4 / (c^2 k_B T^2)) e^x/(e^x-1)^2, x = h nu/(k_B T). Both integrals are evaluated numerically with scipy.integrate.quad over [nu_min, nu_max]."
    y_as_x: []
    :param kappa_nu_func: "Callable kappa_nu(nu) giving the monochromatic opacity (m^2/kg) at frequency nu in Hz"
    :param T: "Temperature in kelvin"
    :param nu_min: "Lower frequency bound of the integral in Hz (default 1e10)"
    :param nu_max: "Upper frequency bound of the integral in Hz (default 1e17)"
    :return: "Rosseland mean opacity kappa_R in the same units as kappa_nu_func"
    '''
    h_ = h
    c_ = c
    kB = k_B

    def dBnu_dT(nu):
        x = h_ * nu / (kB * T)
        # guard against overflow in exp for large x; integrand -> 0 there
        if x > 700.0:
            return 0.0
        ex = np.exp(x)
        return (2.0 * h_**2 * nu**4 / (c_**2 * kB * T**2)) * ex / (ex - 1.0)**2

    # log-spaced substitution nu = exp(u) for numerical stability over many decades
    def num_integrand(u):
        nu = np.exp(u)
        kv = kappa_nu_func(nu)
        return (1.0 / kv) * dBnu_dT(nu) * nu  # extra nu = dnu/du

    def den_integrand(u):
        nu = np.exp(u)
        return dBnu_dT(nu) * nu

    u_lo, u_hi = np.log(nu_min), np.log(nu_max)
    numerator, _ = integrate.quad(num_integrand, u_lo, u_hi, limit=200)
    denominator, _ = integrate.quad(den_integrand, u_lo, u_hi, limit=200)
    return denominator / numerator
    # check: kappa_nu=const k0 -> numerator=denom/k0 -> kappa_R=k0 exactly (harmonic mean of a constant).
    # denominator integral over full nu -> d/dT(integral B_nu dnu) = d/dT(sigma_SB T^4/pi) = 4 sigma_SB T^3/pi.
    # at T=1e6 K, kappa_nu=0.01 const -> kappa_R=0.01; denom ~ 4*sigma_SB*T^3/pi within wide nu band.


def tov_limit(eos_rho_of_P, rho_c_grid):
    '''
    domain: ['Astrophysics']
    subdomain: ['Stellar Physics', 'Neutron Stars']
    function: "Tolman-Oppenheimer-Volkoff maximum mass by integrating the relativistic hydrostatic-equilibrium ODE dP/dr=-G(rho+P/c^2)(m+4 pi r^3 P/c^2)/(r^2(1-2Gm/(r c^2))), dm/dr=4 pi r^2 rho for each central density and taking the maximum gravitational mass over the scan. EOS supplied as rho(P)."
    y_as_x: []
    :param eos_rho_of_P: "Callable rho(P): mass density (kg/m^3) as a function of pressure P (Pa) for the chosen equation of state"
    :param rho_c_grid: "1D array-like of central mass densities (kg/m^3) to scan"
    :return: "TOV maximum gravitational mass in kg (max over the central-density scan)"
    '''
    from scipy.optimize import brentq
    c2 = c**2

    def P_of_rho(rho_target):
        # invert EOS: find P such that eos_rho_of_P(P) = rho_target, growing the bracket as needed
        P_hi = 1e30
        for _ in range(40):
            if eos_rho_of_P(P_hi) >= rho_target:
                break
            P_hi *= 10.0
        return brentq(lambda P: eos_rho_of_P(P) - rho_target, 1e-30, P_hi)

    masses = []
    for rho_c in np.atleast_1d(rho_c_grid):
        rho_c = float(rho_c)
        try:
            Pc = P_of_rho(rho_c)
        except Exception:
            continue
        # surface defined at a tiny fraction of central pressure (keeps the ODE non-stiff at the edge)
        P_surf = 1e-8 * Pc

        def tov_rhs(r, y, _Ps=P_surf):
            P, mm = y
            if P <= _Ps:
                return [0.0, 0.0]
            rho = eos_rho_of_P(P)
            fac = 1.0 - 2.0 * G * mm / (r * c2)
            if fac <= 0.0:                      # inside Schwarzschild radius: collapse
                return [0.0, 0.0]
            dPdr = -G * (rho + P / c2) * (mm + 4.0 * np.pi * r**3 * P / c2) / (r**2 * fac)
            dmdr = 4.0 * np.pi * r**2 * rho
            return [dPdr, dmdr]

        def hit_surface(r, y, _Ps=P_surf):
            return y[0] - _Ps
        hit_surface.terminal = True
        hit_surface.direction = -1

        r0 = 0.01  # start just off the centre (m) to avoid the r=0 coordinate singularity
        m0 = 4.0 / 3.0 * np.pi * r0**3 * rho_c
        sol = integrate.solve_ivp(tov_rhs, [r0, 1e7], [Pc, m0],
                                  events=hit_surface, method='RK45', rtol=1e-6,
                                  atol=[P_surf * 1e-3, 1e18], max_step=200.0)
        if sol.t_events[0].size > 0:
            masses.append(sol.y_events[0][0][1])
    return float(np.max(masses)) if masses else float('nan')
    # check: polytrope P=K rho^2 (Gamma=2), rho(P)=sqrt(P/K). Scanning central density yields a
    # genuine M(rho_c) curve that rises then turns over -> the TOV maximum (an interior argmax),
    # not the hardcoded 2.1 M_sun. With K=0.016 (SI) the maximum is ~2.1 M_sun at rho_c~2e18 kg/m^3.
