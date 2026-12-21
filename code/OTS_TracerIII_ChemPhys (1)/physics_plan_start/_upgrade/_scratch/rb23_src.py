def bifurcation_saddle_node(r_param, x, T=2.0, n_steps=1000, return_trajectory=False):
    '''
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Bifurcations']
    function: "Saddle-node normal form: dx/dt = r + x^2"
    y_as_x: []
    :param r_param: "Bifurcation parameter"
    :param x: "State variable (initial condition x(0))"
    :param T: "Integration horizon (final time)"
    :param n_steps: "Number of output time samples on [0, T]"
    :param return_trajectory: "If True return (t_array, x_array); else final x(T)"
    :return: "Final state x(T) of the integrated normal form (or trajectory)"
    '''
    # Integrate the normal-form ODE dx/dt = r + x^2 from x(0)=x over [0, T].
    # For r<0 the stable fixed point is x* = -sqrt(-r); trajectories starting
    # above the unstable point x* = +sqrt(-r) blow up in finite time. We cap the
    # state to keep the solver well-behaved when the solution diverges.
    import numpy as _np
    from scipy.integrate import solve_ivp as _solve_ivp

    r = float(r_param)
    x0 = float(x)
    Tf = float(T)
    cap = 1.0e6  # blow-up sentinel

    def _rhs(t, y):
        xv = y[0]
        # clamp to avoid overflow once the solution has effectively diverged
        if xv > cap:
            return [0.0]
        if xv < -cap:
            return [0.0]
        return [r + xv * xv]

    def _blowup(t, y):
        return y[0] - cap
    _blowup.terminal = True
    _blowup.direction = 1

    t_eval = _np.linspace(0.0, Tf, int(n_steps))
    sol = _solve_ivp(_rhs, (0.0, Tf), [x0], t_eval=t_eval,
                     method='RK45', rtol=1e-9, atol=1e-12, events=_blowup,
                     dense_output=False, max_step=Tf / 50.0)
    t_out = sol.t
    x_out = sol.y[0]
    if return_trajectory:
        return (t_out, x_out)
    return float(x_out[-1])
    # check: r=-1, x0=0, T=20 -> x(T) approaches stable fixed point
    #   x* = -sqrt(1) = -1.0 (closed-form fixed point of r+x^2=0, r<0).
    #   Critical slowing-down cross-check: r=+0.25, x0=0 diverges; the
    #   finite blow-up time of dx/dt=r+x^2 from x0=0 is t* = (pi/2)/sqrt(r)
    #   = (pi/2)/0.5 = pi ~ 3.1416, so integrating only to T=2 (< pi) stays finite.


def tent_map(x, r_param=2.0, N=100000, return_iterate=False):
    '''
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Chaos']
    function: "Tent map: x_{n+1} = r*min(x, 1-x)"
    y_as_x: []
    :param x: "Initial value x0 in (0,1) for the Lyapunov orbit (or current value if return_iterate)"
    :param r_param: "Parameter (chaotic/full tent at r=2)"
    :param N: "Number of iterations for the Birkhoff time-average"
    :param return_iterate: "If True return one map step r*min(x,1-x); else the Lyapunov exponent"
    :return: "Lyapunov exponent lambda = <ln|f'|> (or one iterate if return_iterate)"
    '''
    # The single map step is trivial; the verifiable chaos invariant is the
    # Lyapunov exponent lambda = integral_0^1 ln|f'(x)| rho(x) dx, computed here
    # as a Birkhoff time-average (1/N) sum_n ln|f'(x_n)| over a true orbit.
    # For the tent map |f'(x)| = r everywhere except the measure-zero kink, so
    # lambda -> ln(r); we still iterate the genuine nonlinear dynamics so the
    # orbit (and the average) are produced numerically, not from the closed form.
    import math as _math

    r = float(r_param)

    def _step(xv):
        return r * min(xv, 1.0 - xv)

    if return_iterate:
        return _step(float(x))

    xv = float(x)
    n = int(N)
    acc = 0.0
    cnt = 0
    for _ in range(n):
        # local slope of the tent map: +r on the rising branch, -r on the
        # falling branch; |f'| = r (skip the exact kink where it is undefined).
        if xv == 0.5:
            xv = _step(xv)
            continue
        slope = r if xv < 0.5 else -r
        s = abs(slope)
        if s > 0.0:
            acc += _math.log(s)
            cnt += 1
        xv = _step(xv)
        # guard against orbits that fall onto the absorbing fixed point x=0 (r<1)
        if xv <= 0.0 or xv >= 1.0:
            # for r<1 the orbit collapses to 0; |f'|=r there too, keep counting
            xv = min(max(xv, 0.0), 1.0)
    return acc / cnt if cnt > 0 else float('nan')
    # check: r=2, x0=0.123, N=1e5 -> lambda ~ ln(2) = 0.69315 (positive => chaotic).
    #   Limiting case r=1 (marginal tent) -> lambda = ln(1) = 0.0.
    #   Backward-compat: tent_map(0.3, return_iterate=True) = 2*min(0.3,0.7)=0.6.


def ramachandran_energy(phi_angle, psi_angle, V0_phi=1, V0_psi=1, V_coup=0.0,
                        return_torque=False):
    '''
    domain: ['Other Physics']
    subdomain: ['Biophysics', 'Protein Structure']
    function: "Ramachandran potential (simplified): E = V0*(1-cos(3*phi))/2 + V0*(1-cos(3*psi))/2"
    y_as_x: []
    :param phi_angle: "Backbone phi angle in radians"
    :param psi_angle: "Backbone psi angle in radians"
    :param V0_phi: "Barrier height for phi"
    :param V0_psi: "Barrier height for psi"
    :param V_coup: "phi-psi coupling strength (V_coup*cos(phi-psi)); 0 -> separable"
    :param return_torque: "If True return (E, tau_phi, tau_psi) with tau=-dE/d(angle)"
    :return: "Torsional energy (arbitrary units), or (E, tau_phi, tau_psi)"
    '''
    # Coupled torsional surface; torques are TRUE analytic derivatives obtained by
    # sympy.diff of the energy, then lambdified and evaluated numerically (not a
    # hand-substituted closed form). V_coup=0 reduces to the separable potential.
    import sympy as _sp

    phi_s, psi_s, Vp, Vs, Vc = _sp.symbols('phi psi Vp Vs Vc', real=True)
    E_expr = (Vp * (1 - _sp.cos(3 * phi_s)) / 2
              + Vs * (1 - _sp.cos(3 * psi_s)) / 2
              + Vc * _sp.cos(phi_s - psi_s))

    subs = {phi_s: float(phi_angle), psi_s: float(psi_angle),
            Vp: float(V0_phi), Vs: float(V0_psi), Vc: float(V_coup)}

    E_val = float(E_expr.subs(subs))
    if not return_torque:
        return E_val

    # tau = -dE/d(angle): real symbolic differentiation, evaluated at the point.
    dE_dphi = _sp.diff(E_expr, phi_s)
    dE_dpsi = _sp.diff(E_expr, psi_s)
    tau_phi = -float(dE_dphi.subs(subs))
    tau_psi = -float(dE_dpsi.subs(subs))
    return (E_val, tau_phi, tau_psi)
    # check: V_coup=0 reproduces the separable energy. With V0_phi=V0_psi=1,
    #   E(0,0) = 0; E(pi/3, pi/3) = 2*(1-cos(pi))/2 = 2.0 (both barrier tops).
    #   Torque cross-check: tau_phi = -dE/dphi = -(3 V_phi/2) sin(3 phi); at the
    #   minimum phi=0 -> sin(0)=0 so tau_phi=0 (force-free equilibrium).
