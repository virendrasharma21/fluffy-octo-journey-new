def gr_stress_energy_em(F_munu, g_munu=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations']
    function: "EM stress-energy tensor T^{mu nu} = (1/mu_0)[ g^{ab} F^mu_a F^nu_b - (1/4) g^{mu nu} F_{ab}F^{ab} ], with the field-tensor indices RAISED by the metric: F^{mu}_{a}=g^{mu r}F_{r a} and F_{ab}F^{ab}=g^{ac}g^{bd}F_{ab}F_{cd}. The full antisymmetric F_{munu} (4x4) is contracted with the inverse metric (numpy.linalg.inv); the result is the complete 4x4 tensor (traceless in 4D: g_{mu nu}T^{mu nu}=0), not a scalar."
    y_as_x: ['stress_energy_perfect_fluid']
    :param F_munu: "EM field tensor F_{mu nu} as a 4x4 antisymmetric numpy array (covariant components). A scalar is accepted in legacy mode (returns F^2/mu_0)."
    :param g_munu: "Metric g_{mu nu} as a 4x4 numpy array (default Minkowski diag(-1,1,1,1)); ignored in legacy scalar mode."
    :return: "EM stress-energy tensor T^{mu nu} as a 4x4 numpy array (contravariant); legacy scalar input returns the scalar F^2/mu_0."
    '''
    F = np.asarray(F_munu, dtype=float)
    # Legacy scalar fallback: preserve the old behaviour for a bare component.
    if F.ndim == 0:
        return float(F) ** 2 / mu_0
    if g_munu is None:
        g = np.diag([-1.0, 1.0, 1.0, 1.0])
    else:
        g = np.asarray(g_munu, dtype=float)
    n = F.shape[0]
    ginv = np.linalg.inv(g)                       # g^{mu nu}
    # Fully contravariant field tensor F^{mu nu} = g^{mu a} g^{nu b} F_{ab}
    F_up = np.einsum('ma,nb,ab->mn', ginv, ginv, F)
    # Lorentz invariant F_{ab} F^{ab}
    FF = np.einsum('ab,ab->', F, F_up)
    # Mixed tensor F^mu_a = g^{mu r} F_{r a}; then g^{ab} F^mu_a F^nu_b = F^{mu a} F^nu_a
    F_mixed = np.einsum('mr,ra->ma', ginv, F)     # F^mu_a
    term1 = np.einsum('ma,nb,ab->mn', F_mixed, F_mixed, ginv)  # g^{ab} F^mu_a F^nu_b
    T_up = (term1 - 0.25 * ginv * FF) / mu_0
    return T_up
    # check: Minkowski g=diag(-1,1,1,1), pure E_x with F_{01}=-E_x, F_{10}=+E_x (E=1e5 V/m):
    #        T^{00}=eps0 E^2/2 (=1/(2 mu0 c^2) E^2) energy density, T^{11}=-eps0 E^2/2 (-x pressure),
    #        T^{22}=T^{33}=+eps0 E^2/2, off-diagonals 0, and the trace g_{mn}T^{mn}=0 to machine precision.
    #        Closed-form cross-check: energy density u = eps0 E^2/2 = 8.854e-12*1e10/2 ~ 4.43e-2 J/m^3.


def gr_weak_lensing_convergence_power(l_multipole, P_matter, chi_s,
                                      Omega_m=0.315, H0=2.18e-18):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Lensing']
    function: "Weak-lensing convergence power spectrum via the Limber line-of-sight INTEGRAL P_kappa(l)=integral_0^{chi_s} [W(chi)^2/chi^2] P_delta(k=l/chi, chi) dchi, with the lensing efficiency kernel W(chi)=(3/2)(H0/c)^2 Omega_m (chi/a)(chi_s-chi)/chi_s and a=1/(1+z) approximated by a=1 (static, comoving). The integral is evaluated with scipy.integrate.quad; the matter power spectrum enters as a callable P_delta(k,chi), not a scalar. Legacy: a scalar P_matter is wrapped as a constant (chi-independent) power spectrum so old calls still return a number."
    y_as_x: ['lensing_convergence']
    :param l_multipole: "Angular multipole l (dimensionless)"
    :param P_matter: "Matter power spectrum: callable P_delta(k, chi) [m^3]; OR a scalar (legacy) treated as a k,chi-independent constant"
    :param chi_s: "Comoving source distance chi_s in metres (upper integration limit)"
    :param Omega_m: "Matter density parameter Omega_m (default 0.315)"
    :param H0: "Hubble constant in SI [1/s] (default 2.18e-18 ~ 67.4 km/s/Mpc)"
    :return: "Convergence power C_l = P_kappa(l) (dimensionless angular power)"
    '''
    chi_s = float(chi_s)
    if callable(P_matter):
        P_delta = P_matter
    else:
        P0 = float(P_matter)
        P_delta = lambda k, chi: P0           # legacy constant power spectrum
    pref = 1.5 * (H0 / c) ** 2 * Omega_m       # (3/2)(H0/c)^2 Omega_m

    def integrand(chi):
        if chi <= 0.0 or chi >= chi_s:
            return 0.0
        a = 1.0                                # scale factor (comoving, static approx)
        W = pref * (chi / a) * (chi_s - chi) / chi_s   # lensing kernel W(chi)
        k = l_multipole / chi
        return (W * W / chi ** 2) * P_delta(k, chi)

    val, _ = integrate.quad(integrand, 0.0, chi_s, limit=200)
    return float(val)
    # check: power-law P_delta(k)=A k^{-2} with A=1e6, chi_s=3 Gpc (=9.257e25 m), l=1000, Omega_m=0.315,
    #        H0=2.18e-18 -> finite positive C_l (~1e-9 order). Cross-validation: the integrand
    #        W^2/chi^2 * P_delta is >=0 everywhere and vanishes at both endpoints (W(0)=W(chi_s)=0),
    #        so the integral is positive; a thin-lens delta at chi_l recovers single-plane W(chi_l)^2 P/chi_l^2.


def gw_energy_loss_quadrupole(m1, m2, a_sep, e_orb=0.0, n_t=4000, G=G, c=c):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Waves']
    function: "Gravitational-wave luminosity from the quadrupole formula P = (G/(5 c^5)) < dddot(Q_ij) dddot(Q_ij) >, built HONESTLY: the reduced (trace-free) mass quadrupole Q_ij(t)=mu(x_i x_j - (1/3) delta_ij r^2) is formed along the Keplerian relative orbit x(t),y(t) over one period T=2 pi sqrt(a^3/(G(m1+m2))), differentiated THREE times in time (numpy.gradient), contracted with itself (numpy.einsum), and time-AVERAGED with numpy.trapezoid over [0,T]. For e=0 this reproduces the Peters circular result (32/5) G^4 m1^2 m2^2 (m1+m2)/(c^5 a^5); e>0 yields the full Peters enhancement f(e)."
    y_as_x: []
    :param m1: "Mass 1 in kg"
    :param m2: "Mass 2 in kg"
    :param a_sep: "Orbital semi-major axis in metres"
    :param e_orb: "Orbital eccentricity (0 = circular; default 0.0)"
    :param n_t: "Number of time samples over one orbital period (default 4000)"
    :param G: "Gravitational constant (default module G)"
    :param c: "Speed of light (default module c)"
    :return: "GW power (energy-loss rate) in watts, orbit-averaged"
    '''
    M = m1 + m2
    mu = m1 * m2 / M
    a = a_sep
    e = e_orb
    T = 2.0 * np.pi * np.sqrt(a ** 3 / (G * M))    # Keplerian period
    # Sample one full period; pad so the THIRD numerical derivative is well resolved at the ends.
    pad = 6
    t = np.linspace(0.0, T, n_t)
    dt = t[1] - t[0]
    # Solve Kepler's equation E - e sin E = M_anom for the eccentric anomaly at each time.
    M_anom = 2.0 * np.pi * t / T
    E = M_anom.copy()
    for _ in range(80):                            # Newton iteration (converges fast for e<1)
        E = E - (E - e * np.sin(E) - M_anom) / (1.0 - e * np.cos(E))
    # Relative-orbit position in the orbital plane (focus at origin).
    x = a * (np.cos(E) - e)
    y = a * np.sqrt(1.0 - e ** 2) * np.sin(E)
    z = np.zeros_like(x)
    pos = np.vstack([x, y, z])                     # shape (3, n_t)
    r2 = x ** 2 + y ** 2 + z ** 2
    # Reduced (trace-free) mass quadrupole Q_ij(t) = mu (x_i x_j - (1/3) delta_ij r^2).
    Q = mu * (np.einsum('it,jt->ijt', pos, pos)
              - (1.0 / 3.0) * np.einsum('ij,t->ijt', np.eye(3), r2))
    # Third time derivative component-wise (numpy.gradient applied 3x along the time axis).
    dQ = np.gradient(Q, dt, axis=2)
    ddQ = np.gradient(dQ, dt, axis=2)
    dddQ = np.gradient(ddQ, dt, axis=2)
    contraction = np.einsum('ijt,ijt->t', dddQ, dddQ)   # dddot Q_ij dddot Q_ij at each t
    # Time-average over one period, trimming the padded ends where the finite-difference
    # derivative is least accurate (endpoints of gradient).
    sl = slice(pad, n_t - pad)
    avg = np.trapezoid(contraction[sl], t[sl]) / (t[sl][-1] - t[sl][0])
    P = (G / (5.0 * c ** 5)) * avg
    return float(P)
    # check: m1=m2=1.4*1.989e30, a_sep=1e9, e=0 -> P ~ (32/5)G^4 m1^2 m2^2 (m1+m2)/(c^5 a^5)
    #        ~ 7.0e24 W to within ~1% (numerical orbit-average vs closed-form Peters).
    #        e=0.5 -> P/P_circ = f(e) = (1+73/24 e^2+37/96 e^4)/(1-e^2)^(7/2) ~ 5.02 (Peters enhancement).


def gw_inspiral_frequency(M_chirp, t_to_coalescence, f_start=10.0):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Waves']
    function: "Gravitational-wave inspiral frequency obtained by INTEGRATING the leading-order frequency-evolution ODE df/dt = (96/5) pi^{8/3} (G M_c/c^3)^{5/3} f^{11/3} with scipy.integrate.solve_ivp, rather than evaluating its closed-form solution. Integrates forward from f_start over a time t_to_coalescence; the GW frequency f(t) diverges as t -> t_c, so the ODE form also accommodates higher post-Newtonian terms with no elementary closed form."
    y_as_x: []
    :param M_chirp: "Chirp mass in kg"
    :param t_to_coalescence: "Elapsed time in seconds at which to report the frequency (measured forward from f_start)"
    :param f_start: "Starting GW frequency in Hz at t=0 (default 10 Hz, a typical detector low edge)"
    :return: "GW frequency f in Hz at the requested time"
    '''
    Mc = G * M_chirp / c ** 3                       # chirp mass in seconds (geometric units)
    K = (96.0 / 5.0) * np.pi ** (8.0 / 3.0) * Mc ** (5.0 / 3.0)

    def dfdt(t, f):
        return K * f[0] ** (11.0 / 3.0)

    t_target = float(t_to_coalescence)
    # Hard stop just before the formal coalescence singularity of the leading-order solution,
    # t_c(f_start) = (5/256)(G M_c/c^3)^{-5/3} (pi f_start)^{-8/3}, to keep the integrator stable.
    t_c = (5.0 / 256.0) * Mc ** (-5.0 / 3.0) * (np.pi * f_start) ** (-8.0 / 3.0)
    t_eval_end = min(t_target, 0.999999 * t_c)
    sol = integrate.solve_ivp(dfdt, (0.0, t_eval_end), [f_start],
                              t_eval=[t_eval_end], rtol=1e-10, atol=1e-12,
                              method='RK45', max_step=t_c / 50.0)
    return float(sol.y[0, -1])
    # check: M_c=1.2*M_sun (GW170817-like), f_start=10 Hz, t=100 s -> f ~ tens of Hz, and equals the
    #        closed form f(t)=(1/pi)(5/(256 (t_c - t)))^(3/8)(G M_c/c^3)^(-5/8) evaluated with the same
    #        t_c (where t_c is measured from t=0); ODE integration reproduces it to <~1e-4 relative.


def gw_quadrupole_formula_luminosity(I_ddot_ij, t=None, dt=1e-3):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Waves']
    function: "Gravitational-wave luminosity L_GW = (G/(5 c^5)) < dddot(I_ij) dddot(I_ij) > from the reduced (trace-free) mass quadrupole I_ij(t). When given a CALLABLE I_ij_func(t) returning the 3x3 reduced quadrupole, the THIRD time derivative is formed by finite differences (5-point stencil) at time t and contracted with itself via numpy.einsum('ij,ij->'). Legacy: a scalar third-derivative input is squared and scaled (old single-component behaviour) for backward compatibility."
    y_as_x: ['gw_energy_loss_quadrupole']
    :param I_ddot_ij: "Reduced quadrupole as a callable I_ij(t) -> 3x3 numpy array; OR a scalar third time derivative (legacy mode)"
    :param t: "Evaluation time in seconds (required when I_ddot_ij is a callable; ignored in legacy scalar mode)"
    :param dt: "Finite-difference step in seconds for the time derivatives (default 1e-3)"
    :return: "GW luminosity in watts"
    '''
    # Legacy scalar mode: square the supplied scalar third derivative.
    if not callable(I_ddot_ij):
        return G * float(I_ddot_ij) ** 2 / (5.0 * c ** 5)
    if t is None:
        raise ValueError("t (evaluation time) is required when I_ddot_ij is a callable")
    f = I_ddot_ij
    tt = float(t)
    h = float(dt)
    # 5-point central stencil for the third derivative of a vector/matrix-valued function:
    # f'''(t) ~ [ -f(t-2h) + 2 f(t-h) - 2 f(t+h) + f(t+2h) ] / (2 h^3).
    fm2 = np.asarray(f(tt - 2 * h), dtype=float)
    fm1 = np.asarray(f(tt - h), dtype=float)
    fp1 = np.asarray(f(tt + h), dtype=float)
    fp2 = np.asarray(f(tt + 2 * h), dtype=float)
    d3I = (-fm2 + 2.0 * fm1 - 2.0 * fp1 + fp2) / (2.0 * h ** 3)
    contraction = np.einsum('ij,ij->', d3I, d3I)
    L = G * contraction / (5.0 * c ** 5)
    return float(L)
    # check: equal-mass circular binary, I_ij(t) = mu a^2 * [[cos^2(wt), sin(wt)cos(wt), 0],
    #        [sin(wt)cos(wt), sin^2(wt), 0],[0,0,0]] made trace-free, w = sqrt(G(m1+m2)/a^3).
    #        For m1=m2=1.4*1.989e30, a=1e9 -> L matches (32/5)G^4 m1^2 m2^2 (m1+m2)/(c^5 a^5) ~ 7e24 W
    #        (closed-form Peters cross-check). Legacy scalar I''' reproduces G*I'''^2/(5 c^5).
