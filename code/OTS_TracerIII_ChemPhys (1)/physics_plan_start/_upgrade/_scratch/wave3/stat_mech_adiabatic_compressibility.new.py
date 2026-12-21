def stat_mech_adiabatic_compressibility(eos_V_isentrope, P):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Foundations']
    function: "Adiabatic compressibility: kappa_S = -(1/V)*(dV/dP)_S = kappa_T*Cv/Cp"
    y_as_x: []
    :param eos_V_isentrope: "Volume along an adiabat V(P) at constant S -> m^3 (callable)"
    :param P: "Pressure in Pa at which kappa_S is evaluated"
    :return: "Adiabatic compressibility in Pa^-1"
    '''
    # kappa_S = -(1/V) (dV/dP)_S : differentiate V(P) ALONG THE ISENTROPE.
    # Exact symbolic derivative when the callable accepts a sympy symbol,
    # otherwise a 4th-order central finite difference.
    V0 = float(eos_V_isentrope(P))
    dVdP = None
    try:
        Ps = sp.symbols('P_sym', positive=True)
        Vexpr = sp.sympify(eos_V_isentrope(Ps))
        if Vexpr.free_symbols:
            dVdP = float(sp.diff(Vexpr, Ps).subs(Ps, P))
    except Exception:
        dVdP = None
    if dVdP is None:
        h = P * 1e-6 if P != 0.0 else 1e-6
        f = lambda x: float(eos_V_isentrope(x))
        dVdP = (-f(P + 2 * h) + 8 * f(P + h) - 8 * f(P - h) + f(P - 2 * h)) / (12 * h)
    return -dVdP / V0
    # check: ideal-gas adiabat P V^gamma = const -> V(P) = (C/P)**(1/gamma),
    # dV/dP = -(1/gamma) (C/P)**(1/gamma) / P, kappa_S = 1/(gamma P).
    # Monatomic gamma=5/3, P=1e5 -> kappa_S = 1/(gamma*P) = 6.0e-6 /Pa.
    # cross-check: kappa_S/kappa_T = Cv/Cp = 1/gamma = 0.6 (since kappa_T=1/P).
