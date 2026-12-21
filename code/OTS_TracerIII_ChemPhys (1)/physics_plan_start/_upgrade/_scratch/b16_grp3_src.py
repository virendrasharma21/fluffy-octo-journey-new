def mukhanov_sasaki_equation(k, eta_i, eta_f, z_pp_over_z_func, rtol=1e-10, atol=1e-12):
    '''
    domain: ['Cosmology']
    subdomain: ['Cosmological Perturbations', 'Mukhanov-Sasaki Equation']
    function: "Integrate the Mukhanov-Sasaki mode equation v_k'' + (k^2 - z''/z(eta))v_k = 0 from sub-horizon Bunch-Davies vacuum v->e^{-ik eta}/sqrt(2k) at eta_i to eta_f via solve_ivp, returning the mode amplitude |v_k(eta_f)|"
    y_as_x: []
    :param k: "Comoving wavenumber k (1/length or 1/conformal-time, consistent with eta and z''/z)"
    :param eta_i: "Initial (sub-horizon, |k*eta_i|>>1) conformal time where the Bunch-Davies vacuum is imposed; typically large and negative"
    :param eta_f: "Final conformal time at which to report the mode amplitude (e.g. super-horizon, |k*eta_f|<<1)"
    :param z_pp_over_z_func: "Callable eta -> z''/z, the background pump term (e.g. 2/eta^2 in de Sitter)"
    :param rtol: "Relative tolerance for the ODE integrator"
    :param atol: "Absolute tolerance for the ODE integrator"
    :return: "Mode amplitude |v_k(eta_f)| (float) from the integrated complex mode function"
    '''
    import numpy as np
    from scipy import integrate

    sqrt2k = np.sqrt(2.0 * k)
    # Bunch-Davies sub-horizon vacuum: v -> e^{-ik eta}/sqrt(2k), v' -> -ik e^{-ik eta}/sqrt(2k)
    v0 = np.exp(-1j * k * eta_i) / sqrt2k
    vp0 = -1j * k * np.exp(-1j * k * eta_i) / sqrt2k

    def rhs(eta, y):
        v, vp = y
        return [vp, -(k**2 - z_pp_over_z_func(eta)) * v]

    sol = integrate.solve_ivp(rhs, [eta_i, eta_f], [v0, vp0],
                              method='DOP853', rtol=rtol, atol=atol)
    v_f = sol.y[0, -1]
    return float(abs(v_f))
    # check: de Sitter z''/z=2/eta^2, exact v=e^{-ik eta}(1 - i/(k eta))/sqrt(2k);
    #   k=1, eta_i=-1000, eta_f=-0.01 -> |v|->1/(sqrt(2k) k|eta_f|)=70.71 (matches exact);
    #   sub-horizon k^2>>z''/z -> oscillatory |v|~1/sqrt(2k).


def scalar_field_equation_of_state(V_func, dV_func, phi0, phidot0, t_eval,
                                   H_func=None, M_pl=1.0):
    '''
    domain: ['Cosmology']
    subdomain: ['Dark Energy', 'Quintessence']
    function: "Quintessence w(t) along the integrated trajectory: solve the FRW Klein-Gordon equation phi''+3H phi'+dV/dphi=0 with H=sqrt((0.5 phi'^2+V)/(3 M_pl^2)) (8 pi G=M_pl^{-2}), then w=(0.5 phi'^2 - V)/(0.5 phi'^2 + V) at t_eval"
    y_as_x: ['cpl_dark_energy_eos']
    :param V_func: "Callable V(phi): scalar-field potential (reduced-Planck units by default)"
    :param dV_func: "Callable dV/dphi(phi); if None it is obtained by central finite difference of V_func"
    :param phi0: "Initial field value phi(0)"
    :param phidot0: "Initial field velocity phi'(0)"
    :param t_eval: "Time at which to evaluate the equation of state"
    :param H_func: "Optional callable t -> H(t); if None H is taken self-consistently from the Friedmann constraint"
    :param M_pl: "Reduced Planck mass (default 1 for reduced-Planck units; 8 pi G = M_pl^{-2})"
    :return: "Equation-of-state parameter w(t_eval) (dimensionless)"
    '''
    import numpy as np
    from scipy import integrate

    if dV_func is None:
        def dV_func(phi, _V=V_func):
            h = max(abs(phi), 1.0) * 1e-6
            return (float(_V(phi + h)) - float(_V(phi - h))) / (2.0 * h)

    def rhs(t, y):
        phi, phid = y
        if H_func is not None:
            H = float(H_func(t))
        else:
            rho = 0.5 * phid**2 + float(V_func(phi))
            H = np.sqrt(max(rho, 0.0) / (3.0 * M_pl**2))   # Friedmann constraint
        phidd = -3.0 * H * phid - float(dV_func(phi))       # Klein-Gordon in FRW
        return [phid, phidd]

    sol = integrate.solve_ivp(rhs, [0.0, t_eval], [phi0, phidot0],
                              method='RK45', rtol=1e-9, atol=1e-12,
                              max_step=max(t_eval, 1e-6) / 2000.0)
    phi_f, phid_f = sol.y[0, -1], sol.y[1, -1]
    KE = 0.5 * phid_f**2
    Vv = float(V_func(phi_f))
    return float((KE - Vv) / (KE + Vv))
    # check: V=V0 exp(-lambda phi) reaches scaling attractor w=lambda^2/3-1
    #   (lambda=1 -> -2/3, lambda=0.5 -> -11/12); slow-roll V-dominated -> w->-1;
    #   kinetic-dominated (V~0) -> w->+1.
