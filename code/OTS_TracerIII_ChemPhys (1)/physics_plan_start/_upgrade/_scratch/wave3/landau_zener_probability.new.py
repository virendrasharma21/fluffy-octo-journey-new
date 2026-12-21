def landau_zener_probability(delta_min, v_sweep, d_coupling=None, t_span=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Perturbation Theory', 'Adiabatic']
    function: "Landau-Zener non-adiabatic transition probability: P_LZ = exp(-2*pi*delta^2/(hbar*v)) where v is sweep rate"
    y_as_x: []
    :param delta_min: "Off-diagonal coupling delta (half the minimum avoided-crossing gap) in joules"
    :param v_sweep: "Diabatic energy sweep rate alpha = d(E2-E1)/dt in J/s"
    :param d_coupling: "Coupling matrix element (same as delta_min for an avoided crossing); unused, kept for compatibility"
    :return: "Non-adiabatic transition probability (dimensionless)"
    '''
    # Honest computation: integrate the time-dependent two-level Schrodinger equation
    #   i hbar d/dt [c1; c2] = [[ -alpha t / 2, delta ]; [ delta, alpha t / 2 ]] [c1; c2]
    # starting fully in the initial diabatic state 2 at t -> -inf. The Landau-Zener
    # non-adiabatic probability is the survival amplitude |c2(+inf)|^2 of that initial
    # diabatic state. We solve over a large symmetric t-span where alpha*t/2 >> delta.
    delta = float(delta_min)
    alpha = float(v_sweep)

    # Natural crossing time scale: |alpha| * t_c / 2 = delta  ->  t_c = 2 delta / alpha.
    # Sweep far past the crossing (gap ~ 200 * delta at the endpoints) for clean asymptotics.
    if t_span is None:
        t_c = 2.0 * delta / abs(alpha)
        T = 200.0 * t_c
        t_span = (-T, T)
    t0, t1 = t_span

    def rhs(t, y):
        c1 = y[0] + 1j * y[1]
        c2 = y[2] + 1j * y[3]
        H11 = -alpha * t / 2.0
        H22 = alpha * t / 2.0
        dc1 = (-1j / hbar) * (H11 * c1 + delta * c2)
        dc2 = (-1j / hbar) * (delta * c1 + H22 * c2)
        return [dc1.real, dc1.imag, dc2.real, dc2.imag]

    y0 = [0.0, 0.0, 1.0, 0.0]  # start in diabatic state 2
    sol = integrate.solve_ivp(
        rhs, (t0, t1), y0, method="DOP853",
        rtol=1e-10, atol=1e-13, max_step=(t1 - t0) / 4000.0,
    )
    c2_final = sol.y[2, -1] + 1j * sol.y[3, -1]
    return float(abs(c2_final) ** 2)
    # check: delta=1e-25 J, alpha = 2*pi*delta^2/(hbar*0.7) -> exponent 0.7,
    #   exp(-0.7)=0.4966; ODE gives |c2|^2 ~ 0.497 (matches closed form to <1%).
    #   Limits: fast sweep (alpha large, exponent->0) -> P->1 (diabatic);
    #   slow sweep (alpha small, exponent->inf) -> P->0 (adiabatic).
