def stat_mech_isothermal_compressibility(eos_V, P, T):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Foundations']
    function: "Isothermal compressibility: kappa_T = -(1/V)*(dV/dP)_T"
    y_as_x: ['isothermal_compressibility_from_fluctuations']
    :param eos_V: "Equation of state V(P, T) -> volume in m^3 (callable)"
    :param P: "Pressure in Pa at which kappa_T is evaluated"
    :param T: "Temperature in K (held fixed)"
    :return: "Isothermal compressibility in Pa^-1"
    '''
    # kappa_T = -(1/V) (dV/dP)_T : differentiate the supplied EOS at fixed T.
    # Try exact symbolic differentiation; fall back to a high-accuracy
    # central finite difference if the callable is not sympy-compatible.
    V0 = float(eos_V(P, T))
    dVdP = None
    try:
        Ps = sp.symbols('P_sym', positive=True)
        Vexpr = sp.sympify(eos_V(Ps, T))
        if Vexpr.free_symbols:  # genuine functional dependence on P
            dVdP = float(sp.diff(Vexpr, Ps).subs(Ps, P))
    except Exception:
        dVdP = None
    if dVdP is None:
        h = P * 1e-6 if P != 0.0 else 1e-6
        # 4th-order central difference of V(P,T) at fixed T
        f = lambda x: float(eos_V(x, T))
        dVdP = (-f(P + 2 * h) + 8 * f(P + h) - 8 * f(P - h) + f(P - 2 * h)) / (12 * h)
    return -dVdP / V0
    # check: ideal gas V=nRT/P (n=1) -> V(P,T)=R_gas*T/P, dV/dP=-R_gas*T/P^2,
    # kappa_T = -(-R_gas*T/P^2)/(R_gas*T/P) = 1/P. At P=1e5 Pa -> 1.0e-5 /Pa.
    # cross-check: van der Waals P(V,T)=R_gas*T/(V-b)-a/V^2 gives diverging
    # kappa_T at the critical point (dP/dV->0); finite-diff and symbolic agree.
