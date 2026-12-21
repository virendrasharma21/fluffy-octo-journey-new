def gr_blackhole_specific_heat_hawking_luminosity(M):
    '''
    domain: ['General Relativity', 'Black Hole Thermodynamics']
    subdomain: ['Surface Gravity', 'Hawking Radiation', 'Heat Capacity', 'Greybody Emission']
    function: "Composite Schwarzschild black-hole thermodynamics chained from the metric. (1) Surface gravity kappa = (c^2/2) d_r(f)/sqrt(f g_rr) with lapse f=-g_tt=1-r_s/r and g_rr=1/f is computed by sympy symbolic differentiation of the metric and evaluated at the horizon r=r_s, giving kappa = c^4/(4 G M). (2) Hawking temperature T_H = hbar kappa/(2 pi c k_B). (3) Bekenstein-Hawking entropy S = k_B c^3 A/(4 G hbar) with A=4 pi r_s^2. (4) Heat capacity C = dE/dT_H = d(Mc^2)/dT_H obtained as a thermodynamic derivative via sympy.diff of T_H(M) (negative -> thermodynamic instability). (5) Hawking luminosity of the hole treated as a grey body radiating from its geometric-optics photon-capture cross-section A_geo = 27 pi r_s^2/4: L = A_geo * sigma_eff * T_H^4, where the effective Stefan-Boltzmann constant sigma_eff = (k_B^4/(4 pi^2 hbar^3 c^2)) * INT, and INT = integral_0^inf x^3/(e^x - 1) dx is evaluated numerically with scipy.integrate.quad (no closed form in the body; INT -> pi^4/15). Returns kappa, T_H, S, C, L."
    y_as_x: ['surface_gravity_schwarzschild', 'hawking_temperature', 'bekenstein_hawking_entropy', 'hawking_radiation_power']
    :param M: "black-hole mass in kg"
    :return: "dict with keys 'surface_gravity' (m/s^2), 'hawking_temperature' (K), 'entropy' (J/K), 'heat_capacity' (J/K, negative), 'luminosity' (W)"
    '''
    import sympy as _sp
    import numpy as _np
    import math
    from scipy.integrate import quad as _quad

    r, Msym = _sp.symbols('r M', positive=True)
    r_s_sym = 2 * _sp.Symbol('G', positive=True) * Msym / _sp.Symbol('c', positive=True) ** 2
    # symbolic Schwarzschild metric components (geometrized horizon structure)
    Gs, cs = _sp.Symbol('G', positive=True), _sp.Symbol('c', positive=True)
    rs = 2 * Gs * Msym / cs ** 2
    f_lapse = 1 - rs / r          # lapse function squared, f = -g_tt
    g_rr = 1 / f_lapse
    # surface gravity kappa = (c^2/2) (d_r f) / sqrt(f g_rr), evaluated at the horizon limit.
    # f = -g_tt > 0 so the metric derivative d_r f is positive -> kappa > 0; sqrt(f g_rr)=1 here.
    df = _sp.diff(f_lapse, r)
    kappa_expr = (cs ** 2 / 2) * df / _sp.sqrt(f_lapse * g_rr)
    kappa_horizon = _sp.simplify(_sp.limit(kappa_expr, r, rs))           # -> c^4/(4 G M)
    subs = {Gs: G, cs: c, Msym: M}
    kappa = float(kappa_horizon.subs(subs))

    # Hawking temperature from surface gravity
    T_H_expr = _sp.Symbol('hbar', positive=True) * kappa_horizon / (2 * _sp.pi * cs * _sp.Symbol('k_B', positive=True))
    subs_full = {Gs: G, cs: c, Msym: M, _sp.Symbol('hbar', positive=True): hbar, _sp.Symbol('k_B', positive=True): k_B}
    T_H = float(T_H_expr.subs(subs_full))

    # horizon area and Bekenstein-Hawking entropy
    r_s = 2.0 * G * M / c ** 2
    A_horizon = 4.0 * math.pi * r_s ** 2
    S = k_B * c ** 3 * A_horizon / (4.0 * G * hbar)

    # heat capacity C = d(M c^2)/dT_H = c^2 / (dT_H/dM)  via sympy.diff of T_H(M)
    dTH_dM = _sp.diff(T_H_expr.subs({Gs: G, cs: c, _sp.Symbol('hbar', positive=True): hbar,
                                     _sp.Symbol('k_B', positive=True): k_B}), Msym)
    C_heat = float((cs ** 2).subs({cs: c}) / dTH_dM.subs({Msym: M}))      # negative for Schwarzschild

    # greybody luminosity: numerically integrate the Planck spectral integral
    def _planck_integrand(x):
        if x <= 0.0:
            return 0.0
        em = math.exp(-x)            # exp(-x) -> 0 for large x, no overflow
        return x ** 3 * em / (1.0 - em)
    INT, _err = _quad(_planck_integrand, 0.0, _np.inf)                     # -> pi^4/15
    sigma_eff = (k_B ** 4 / (4.0 * math.pi ** 2 * hbar ** 3 * c ** 2)) * INT
    A_geo = 27.0 * math.pi * r_s ** 2 / 4.0                               # photon-capture cross section
    L = A_geo * sigma_eff * T_H ** 4

    return {'surface_gravity': kappa, 'hawking_temperature': T_H,
            'entropy': S, 'heat_capacity': C_heat, 'luminosity': L}
    # check (M=M_sun=1.989e30): kappa = c^4/(4GM) = 1.516e13 m/s^2;
    #   T_H = hbar c^3/(8 pi G M k_B) = 6.17e-8 K; C = -8 pi G M^2 k_B/(hbar c) < 0;
    #   INT -> pi^4/15 = 6.4939; L = (27 pi r_s^2/4) sigma_SB T_H^4 (Stefan-Boltzmann, geometric optics)
