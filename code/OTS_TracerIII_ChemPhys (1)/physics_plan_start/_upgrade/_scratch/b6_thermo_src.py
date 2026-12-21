def joule_thomson_coefficient_ideal(V_eos=None, T=300.0, P=1.0e5, Cp=29.1, n=1.0):
    '''
    domain: ['Basic Physics']
    subdomain: ['Thermodynamics']
    function: "Joule-Thomson coefficient mu_JT = (dT/dP)_H = (1/Cp)[T (dV/dT)_P - V] computed from an equation of state V(T,P). The required isobaric derivative (dV/dT)_P is obtained by central finite differences of the supplied callable V_eos (or symbolically if V_eos is a sympy expression in T,P). With the default ideal-gas EOS V = n R T / P the bracket vanishes identically and mu_JT = 0 (no throttling temperature change); a real EOS (e.g. van der Waals) gives a nonzero, sign-changing coefficient whose zero defines the inversion curve."
    y_as_x: []
    :param V_eos: "Callable V(T,P) returning the volume of n moles in m^3 (or a sympy expression in symbols T,P). Default None uses the ideal-gas law V = n R T / P, giving mu_JT = 0."
    :param T: "Temperature in kelvin at which to evaluate the coefficient"
    :param P: "Pressure in pascal at which to evaluate the coefficient"
    :param Cp: "Heat capacity at constant pressure of the same n moles, in J/K (molar Cp when n=1)"
    :param n: "Amount of substance in mol (default 1)"
    :return: "Joule-Thomson coefficient mu_JT = (dT/dP)_H in K/Pa (0 for an ideal gas)"
    '''
    if V_eos is None:
        # ideal gas as a symbolic EOS -> exact (dV/dT)_P = nR/P and exact mu_JT = 0
        Tsy, Psy = sp.symbols('T P', positive=True)
        V_eos = n * R_gas * Tsy / Psy
    if isinstance(V_eos, sp.Expr):
        Tsym = next((s for s in V_eos.free_symbols if s.name == 'T'), None)
        Psym = next((s for s in V_eos.free_symbols if s.name == 'P'), None)
        Vval = float(V_eos.subs({Tsym: T, Psym: P}))
        dVdT = float(sp.diff(V_eos, Tsym).subs({Tsym: T, Psym: P}))
    else:
        Vval = float(V_eos(T, P))
        dT = max(1e-4 * abs(T), 1e-3)
        dVdT = (float(V_eos(T + dT, P)) - float(V_eos(T - dT, P))) / (2 * dT)
    return (T * dVdT - Vval) / Cp
    # check: ideal gas (default) at T=300,P=1e5,Cp=29.1 -> 0 exactly (T*nR/P - nRT/P = 0).
    #        van der Waals N2 (a=0.137,b=3.87e-5) at T=300 -> mu_JT ~ +2.4e-6 K/Pa (cooling);
    #        low-P limit mu_JT ~ (2a/(R T) - b)/Cp; inversion temperature ~ 2a/(R b) ~ 850 K.


def mean_speed_maxwell(T, m_particle, moment=1, f_dist=None):
    '''
    domain: ['Basic Physics']
    subdomain: ['Thermodynamics', 'Kinetic Theory']
    function: "Speed moment <v^moment> = integral_0^inf v^moment f(v) dv of the Maxwell-Boltzmann speed distribution f(v) = 4*pi*(m/(2*pi*k_B*T))^(3/2) * v^2 * exp(-m*v^2/(2*k_B*T)), evaluated by numerical quadrature (scipy.integrate.quad). The default moment=1 returns the mean speed <v> (closed form sqrt(8*k_B*T/(pi*m))); moment=2 returns <v^2> = 3*k_B*T/m (so sqrt gives v_rms). An arbitrary positive weight density f_dist(v) may be supplied to integrate moments of other distributions."
    y_as_x: ['mean_free_path_gas']
    :param T: "Temperature in kelvin"
    :param m_particle: "Particle mass in kg"
    :param moment: "Order of the speed moment to compute (default 1 -> mean speed; 2 -> mean-square speed)"
    :param f_dist: "Optional callable f(v) speed probability density in s/m; defaults to the Maxwell-Boltzmann density at (T, m_particle)"
    :return: "Speed moment <v^moment> in (m/s)^moment (mean speed in m/s for moment=1)"
    '''
    if f_dist is None:
        f_dist = lambda v: maxwell_boltzmann_speed_distribution(v, T, m_particle)
    v_p = np.sqrt(2 * k_B * T / m_particle)  # most probable speed sets the scale
    val, _err = integrate.quad(lambda v: v**moment * f_dist(v), 0.0, 30.0 * v_p, limit=200)
    return float(val)
    # check: T=300, m=4.65e-26 -> <v> ~ 476 m/s, matches sqrt(8 k_B T/(pi m)) to ~1e-6.
    #        moment=2 -> <v^2> = 3 k_B T/m (v_rms = sqrt of it); moment=0 -> 1 (normalization).


def clausius_clapeyron(L, T0, P0, T_target, delta_V_func=None):
    '''
    domain: ['Basic Physics']
    subdomain: ['Thermodynamics', 'Phase Transitions']
    function: "Integrated Clausius-Clapeyron coexistence curve P(T). The local relation dP/dT = L/(T*Delta_V) is an ODE; this integrates it from the reference point (T0, P0) to T_target with scipy.integrate.solve_ivp and returns P(T_target). With the default Clausius gas-phase approximation Delta_V approx R*T/P the ODE becomes dP/dT = L*P/(R*T^2), whose closed-form solution P(T) = P0*exp[-(L/R)(1/T - 1/T0)] is used as a cross-check. A custom delta_V_func(T, P) (molar volume change in m^3/mol) integrates the exact two-phase curve."
    y_as_x: []
    :param L: "Latent heat (molar) in J/mol"
    :param T0: "Reference temperature in kelvin where the pressure P0 is known"
    :param P0: "Known coexistence pressure at T0 in pascal"
    :param T_target: "Temperature in kelvin at which to evaluate the coexistence pressure"
    :param delta_V_func: "Optional callable Delta_V(T, P) giving the molar volume change of the transition in m^3/mol; default uses the Clausius ideal-gas approximation R*T/P"
    :return: "Coexistence pressure P(T_target) in pascal obtained by integrating dP/dT = L/(T*Delta_V)"
    '''
    if delta_V_func is None:
        delta_V_func = lambda T, P: R_gas * T / P  # gas-phase volume dominates (Clausius)

    def dPdT(T, P):
        return L / (T * delta_V_func(T, float(P[0])))

    sol = integrate.solve_ivp(dPdT, (T0, T_target), [P0], rtol=1e-10, atol=1e-8,
                              dense_output=True)
    return float(sol.y[0, -1])
    # check: water L=4.07e4 J/mol, T0=373.15, P0=1.013e5, T_target=363.15 -> P ~ 7.0e4 Pa,
    #        matching P0*exp[-(L/R)(1/T - 1/T0)] to ~1e-4 (boiling-point depression).
    #        local slope at (T0,P0): L/(T0*Delta_V) = L*P0/(R*T0^2).


def dipole_radiation_power(p_func, t, eps0=None, c_light=None, average_over=None, step=None):
    '''
    domain: ['Basic Physics']
    subdomain: ['Electromagnetics', 'Radiation']
    function: "Larmor electric-dipole radiated power from a dipole-moment trajectory p(t): P(t) = |d^2 p/dt^2|^2 / (6*pi*eps0*c^3). The second time derivative is computed by Richardson-extrapolated central finite differences of the supplied callable p_func (scalar or 3-vector), so the radiated power follows from the actual motion rather than a pre-supplied p_ddot. If average_over is set to a period T the cycle-averaged power <P> = (1/T) integral_t^{t+T} |p_ddot|^2 dt /(6*pi*eps0*c^3) is returned via scipy.integrate.quad."
    y_as_x: []
    :param p_func: "Callable t -> dipole moment p(t) in C*m; may return a scalar or a 3-component array"
    :param t: "Time in seconds at which to evaluate the instantaneous power (start time when averaging)"
    :param eps0: "Vacuum permittivity in F/m (default epsilon_0)"
    :param c_light: "Speed of light in m/s (default c)"
    :param average_over: "Optional period T in s; if given, returns the cycle-averaged power over [t, t+T] instead of the instantaneous value"
    :param step: "Optional finite-difference time step in s; default None auto-selects the step on the accuracy plateau (or T/5000 when averaging)"
    :return: "Radiated power in watts: instantaneous P(t), or cycle-averaged <P> over one period if average_over is set"
    '''
    if eps0 is None:
        eps0 = epsilon_0
    if c_light is None:
        c_light = c
    prefac = 1.0 / (6 * np.pi * eps0 * c_light**3)

    def pddot(tau, h):
        # Richardson-extrapolated O(h^4) central second difference
        f0 = np.asarray(p_func(tau), dtype=float)
        a1 = (np.asarray(p_func(tau + h), dtype=float) - 2 * f0
              + np.asarray(p_func(tau - h), dtype=float)) / h**2
        a2 = (np.asarray(p_func(tau + h / 2), dtype=float) - 2 * f0
              + np.asarray(p_func(tau - h / 2), dtype=float)) / (h / 2)**2
        return (4.0 * a2 - a1) / 3.0

    def second_deriv_sq(tau):
        if step is not None:
            a = pddot(tau, step)
            return float(np.sum(a * a))
        # scan h across many decades; pick the value on the stable plateau (min relative
        # change between consecutive estimates) -> robust to unknown timescale of p(t)
        hs = np.logspace(-3, -22, 39)
        ests = [pddot(tau, h) for h in hs]
        best, best_change = ests[0], np.inf
        for i in range(1, len(ests)):
            num = float(np.sqrt(np.sum((ests[i] - ests[i - 1])**2)))
            den = float(np.sqrt(np.sum(ests[i]**2))) + 1e-300
            change = num / den
            if change < best_change:
                best_change, best = change, ests[i]
        return float(np.sum(best * best))

    if average_over is None:
        return prefac * second_deriv_sq(t)
    T = float(average_over)
    h_avg = step if step is not None else T / 5000.0

    def integrand(tau):
        a = pddot(tau, h_avg)
        return float(np.sum(a * a))

    integ, _err = integrate.quad(integrand, t, t + T, limit=200)
    return prefac * integ / T
    # check: p(t)=p0 cos(w t): instantaneous P = p0^2 w^4 cos^2(w t)/(6 pi eps0 c^3);
    #        cycle-averaged <P> = p0^2 w^4/(12 pi eps0 c^3) (factor 1/2 from <cos^2>).
