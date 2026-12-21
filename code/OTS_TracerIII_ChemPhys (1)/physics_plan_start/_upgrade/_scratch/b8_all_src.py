def basic_displacement_current(E_of_t, t, epsilon=epsilon_0):
    '''
    domain: ['Basic Physics']
    subdomain: ['Electromagnetics', 'Maxwell Equations']
    function: "Maxwell displacement current density J_D = partial D/partial t = epsilon * d/dt E(t), obtained by differentiating a supplied time-dependent electric field E(t) (via sympy if E_of_t is a sympy expression in a single symbol, otherwise by a symmetric finite difference) and multiplying by the permittivity epsilon. Appears in Ampere-Maxwell law nabla x B = mu0*(J + J_D)."
    y_as_x: []
    :param E_of_t: "Time-dependent electric field. Either a python callable E(t) returning V/m, or a sympy expression in a single free symbol (the time variable)."
    :param t: "Time in seconds at which to evaluate the displacement current density."
    :param epsilon: "Permittivity in F/m (defaults to vacuum permittivity epsilon_0). For a linear dielectric use epsilon = epsilon_r*epsilon_0 so that D = epsilon*E."
    :return: "Displacement current density J_D in A/m^2."
    '''
    if isinstance(E_of_t, sp.Expr):
        free = list(E_of_t.free_symbols)
        if len(free) != 1:
            raise ValueError("sympy E_of_t must have exactly one free symbol (time)")
        tsym = free[0]
        dEdt = sp.diff(E_of_t, tsym)
        val = float(dEdt.subs(tsym, t))
    else:
        # symmetric finite difference (central) for a numeric callable
        ht = 1e-6 * max(1.0, abs(float(t)))
        val = (float(E_of_t(t + ht)) - float(E_of_t(t - ht))) / (2.0 * ht)
    return float(epsilon * val)
    # check: E(t)=E0*sin(w*t), E0=1, w=2; sympy t,w,E0 -> dE/dt=E0*w*cos(w*t);
    #        at t=0 -> J_D = eps0*E0*w = eps0*2. DC field E(t)=const -> J_D=0.


def cyclic_coordinate_conservation(L, q_sym, qdot_sym, subs):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Conservation Laws']
    function: "Cyclic (ignorable) coordinate theorem applied to a supplied Lagrangian L(q, qdot, ...). The Euler-Lagrange equation gives pdot = d/dt(dL/dqdot) = dL/dq, so if the partial derivative dL/dq vanishes the conjugate momentum p = dL/dqdot is conserved. This differentiates L symbolically with respect to q_sym (the residual dL/dq, which is 0 for a cyclic coordinate and equals pdot) and with respect to qdot_sym (the conserved conjugate momentum), evaluating both at the numeric point given by subs."
    y_as_x: []
    :param L: "Lagrangian as a sympy expression in the coordinate, velocity and any parameter symbols."
    :param q_sym: "Sympy symbol for the generalized coordinate q being tested for cyclicity."
    :param qdot_sym: "Sympy symbol for the corresponding generalized velocity qdot."
    :param subs: "Dict mapping the symbols in L to numeric values at which to evaluate."
    :return: "Tuple (dLdq_residual, conserved_p): dLdq_residual = (dL/dq) = pdot (0 means q is cyclic); conserved_p = dL/dqdot, the conserved conjugate momentum when q is cyclic."
    '''
    dLdq = sp.diff(L, q_sym)
    dLdqdot = sp.diff(L, qdot_sym)
    residual = float(dLdq.subs(subs))
    conserved_p = float(dLdqdot.subs(subs))
    return (residual, conserved_p)
    # check: axisymmetric L = m/2*(rdot^2 + r^2*phidot^2) - V(r); phi cyclic.
    #        m=1,r=2,phidot=0.5 -> dL/dphi=0, p_phi=m*r^2*phidot=2.0.


def generalized_momentum(L, qdot_sym, subs):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Lagrangian Mechanics']
    function: "Generalized (canonical) momentum conjugate to a coordinate, p = dL/dqdot, computed by symbolically differentiating a supplied Lagrangian L with respect to its velocity symbol qdot_sym and evaluating at a numeric point. Handles velocity-dependent Lagrangians (magnetic coupling A(q)*qdot, curvilinear kinetic terms (1/2)g(q)qdot^2, relativistic L=-mc^2 sqrt(1-qdot^2/c^2)) for which p is not simply m*qdot."
    y_as_x: []
    :param L: "Lagrangian as a sympy expression in the coordinate, velocity and parameter symbols."
    :param qdot_sym: "Sympy symbol for the generalized velocity qdot conjugate to the desired momentum."
    :param subs: "Dict mapping the symbols in L to numeric values at which to evaluate p."
    :return: "Conjugate momentum p = dL/dqdot evaluated at subs, a float (kg*m/s, or kg*m^2/s for an angular coordinate)."
    '''
    p = sp.diff(L, qdot_sym).subs(subs)
    return float(p)
    # check: L = m*qdot**2/2 with m=2,qdot=3 -> p=m*qdot=6 (matches old kinetic case).
    #        Relativistic L=-m*c^2*sqrt(1-qdot^2/c^2), m=1,qdot=0.6c -> p=gamma*m*qdot, gamma=1.25.


def isothermal_work(P_func, V1, V2):
    '''
    domain: ['Basic Physics']
    subdomain: ['Thermodynamics']
    function: "Isothermal work done BY a gas, W = integral_{V1}^{V2} P(V) dV, computed by numerical quadrature (scipy.integrate.quad) of a supplied pressure-volume relation P(V) along an isotherm. Works for any equation of state: ideal gas P=nRT/V reproduces W=nRT ln(V2/V1), while real gases (van der Waals, virial) give the non-elementary integral."
    y_as_x: []
    :param P_func: "Callable P(V) returning pressure in Pa at fixed temperature T (the isotherm), volume V in m^3."
    :param V1: "Initial volume in m^3."
    :param V2: "Final volume in m^3."
    :return: "Work done by the gas in joules, W = integral_{V1}^{V2} P(V) dV."
    '''
    from scipy import integrate as _integrate
    W, _err = _integrate.quad(lambda V: float(P_func(V)), V1, V2)
    return float(W)
    # check: ideal gas P=nRT/V, n=1,T=300,V1=1e-3,V2=2e-3 -> W=R*300*ln(2)~=1728.94 J
    #        (cross-check vs closed form nRT ln(V2/V1)).
    #        van der Waals P=nRT/(V-nb)-a n^2/V^2 -> W=nRT ln((V2-nb)/(V1-nb))+a n^2(1/V2-1/V1).


def damped_oscillator_amplitude(A0, gamma_damp, t, omega_0, v0=0.0):
    '''
    domain: ['Basic Physics']
    subdomain: ['Classical Mechanics', 'Oscillations']
    function: "Displacement x(t) of a damped harmonic oscillator obtained by integrating the second-order ODE x'' + 2*gamma*x' + omega_0^2*x = 0 from t=0 to t with initial conditions x(0)=A0, x'(0)=v0 (scipy.integrate.solve_ivp on the first-order system [x', v'] = [v, -2*gamma*v - omega_0^2*x]). Handles underdamped, critically-damped and overdamped regimes uniformly rather than reciting the underdamped closed form."
    y_as_x: []
    :param A0: "Initial displacement x(0) in metres."
    :param gamma_damp: "Damping coefficient gamma in s^-1 (the ODE is x'' + 2*gamma*x' + omega_0^2*x = 0)."
    :param t: "Time in seconds at which to evaluate the displacement."
    :param omega_0: "Natural (undamped) angular frequency omega_0 in rad/s."
    :param v0: "Initial velocity x'(0) in m/s (default 0)."
    :return: "Displacement x(t) in metres."
    '''
    from scipy import integrate as _integrate
    if t == 0:
        return float(A0)
    def rhs(_t, y):
        x, v = y
        return [v, -2.0 * gamma_damp * v - omega_0 ** 2 * x]
    sol = _integrate.solve_ivp(rhs, (0.0, float(t)), [float(A0), float(v0)],
                               t_eval=[float(t)], rtol=1e-10, atol=1e-12, dense_output=False)
    return float(sol.y[0, -1])
    # check: A0=1,gamma=0.5,omega_0=2.0 (omega_d=sqrt(3.75)~=1.9365),v0=0,t=1.0 -> x~=-0.07064 m,
    #        matching underdamped closed form A0*exp(-g t)[cos(wd t)+(g/wd) sin(wd t)].
    #        Critically damped gamma=omega_0=2,v0=0 -> x(t)=A0*(1+2t)*exp(-2t); t=1 -> 3*exp(-2)~=0.40601.


def maxwell_relation_dv_dt(G_func, T0, P0):
    '''
    domain: ['Basic Physics']
    subdomain: ['Thermodynamics', 'Maxwell Relations']
    function: "Maxwell relation (dV/dT)_P = -(dS/dP)_T derived and verified from a supplied Gibbs free energy G(T,P). Using dG = -S dT + V dP one has V = (dG/dP)_T and S = -(dG/dT)_P; this forms the two mixed second partials d^2G/dTdP (= (dV/dT)_P) and d^2G/dPdT (= -(dS/dP)_T) symbolically and checks their equality (Clairaut/Schwarz). Returns the computed (dV/dT)_P at (T0,P0) and the residual between the two cross-derivatives."
    y_as_x: []
    :param G_func: "Callable G(T, P) returning Gibbs free energy in J (for the chosen amount of substance), accepting two sympy symbols (T, P)."
    :param T0: "Temperature in kelvin at which to evaluate."
    :param P0: "Pressure in Pa at which to evaluate."
    :return: "Tuple (dVdT_P, residual): dVdT_P = (dV/dT)_P at (T0,P0); residual = (dV/dT)_P - (-(dS/dP)_T), which is ~0 by equality of mixed partials."
    '''
    T, P = sp.symbols('T P', positive=True)
    G = G_func(T, P)
    V = sp.diff(G, P)            # V = (dG/dP)_T
    S = -sp.diff(G, T)           # S = -(dG/dT)_P
    dVdT = sp.diff(V, T)         # (dV/dT)_P = d^2G/dTdP
    neg_dSdP = -sp.diff(S, P)    # -(dS/dP)_T = d^2G/dPdT
    sub = {T: T0, P: P0}
    dVdT_val = float(dVdT.subs(sub))
    residual = float((dVdT - neg_dSdP).subs(sub))
    return (dVdT_val, residual)
    # check: ideal gas (1 mol) G = R*T*ln(P/P_ref) + f(T) -> V=RT/P, (dV/dT)_P=R/P.
    #        T0=300,P0=1e5 -> R/P=8.314e-5 m^3/K; residual=0 (mixed partials equal).
