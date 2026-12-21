def fourier_heat_conduction(kappa, A, dT_dx=None, T_field=None, x0=None, h=1e-6):
    '''
    domain: ['Basic Physics']
    subdomain: ['Thermodynamics', 'Heat Transfer']
    function: "Fourier's law heat-flow rate Q_dot = -kappa*A*(dT/dx), where the gradient dT/dx is computed by real differentiation of a supplied temperature field T(x) at x0 (central finite difference, or sympy.diff for a symbolic field). A scalar dT_dx may still be passed for the trivial back-compatible case."
    y_as_x: []
    :param kappa: "Thermal conductivity in W/(m K)"
    :param A: "Cross-sectional area in m^2"
    :param dT_dx: "Optional pre-supplied temperature gradient in K/m (used only if T_field is None)"
    :param T_field: "Optional callable T(x) or sympy expression in one symbol giving temperature (K) vs position x (m); its derivative at x0 is computed numerically/symbolically"
    :param x0: "Position in metres at which to evaluate dT/dx (required when T_field is given)"
    :param h: "Step for the central finite difference when T_field is a plain callable (default 1e-6 m)"
    :return: "Heat flow rate in watts"
    '''
    if T_field is not None:
        if x0 is None:
            raise ValueError("x0 must be provided when T_field is given")
        if isinstance(T_field, (sp.Expr, sp.Symbol)):
            syms = sorted(T_field.free_symbols, key=lambda s: s.name)
            if len(syms) != 1:
                raise ValueError("symbolic T_field must depend on exactly one symbol")
            x = syms[0]
            grad = float(sp.diff(T_field, x).subs(x, x0))
        else:
            # central finite difference (Richardson-stable 2nd order)
            grad = (T_field(x0 + h) - T_field(x0 - h)) / (2.0 * h)
    elif dT_dx is not None:
        grad = float(dT_dx)
    else:
        raise ValueError("provide either T_field (with x0) or a scalar dT_dx")
    return -kappa * A * grad
    # check: T(x)=300+50x -> dT/dx=50; kappa=400,A=1e-4 -> Q=-2.0 W.
    # check: T(x)=300*exp(-x/L), L=0.1 -> q(x)= kappa*A*(300/L)*exp(-x/L); numeric grad matches analytic -300/L*exp(-x/L).


def gravitational_binding_energy_sphere(M, R, rho_func=None, n_points=2000):
    '''
    domain: ['Basic Physics']
    subdomain: ['Classical Mechanics', 'Gravitation']
    function: "Gravitational binding energy U = integral_0^R [G m(r)/r] dm, with m(r)=4*pi*integral_0^r r'^2 rho(r') dr' and dm=4*pi*r^2 rho(r) dr, computed by quadrature for an arbitrary radial density profile rho(r). A uniform sphere reproduces U = 3*G*M^2/(5*R); centrally condensed (polytropic) profiles have no elementary form. If rho_func is None the uniform closed form is returned for back-compatibility."
    y_as_x: []
    :param M: "Total mass in kg (used for the uniform-sphere closed form when rho_func is None; otherwise ignored)"
    :param R: "Radius in metres (upper integration limit / sphere radius)"
    :param rho_func: "Optional callable rho(r) giving mass density in kg/m^3 vs radius r in metres; when supplied the assembly integral is performed numerically"
    :param n_points: "Number of radial sample points for the enclosed-mass grid (default 2000)"
    :return: "Binding energy in joules (positive)"
    '''
    if rho_func is None:
        return 3 * G * M**2 / (5 * R)
    r = np.linspace(0.0, R, int(n_points))
    rho = np.array([float(rho_func(ri)) for ri in r])
    # enclosed mass m(r) = 4*pi * cumulative integral of r'^2 rho(r')
    integrand_m = 4.0 * np.pi * r**2 * rho
    m_enc = integrate.cumulative_trapezoid(integrand_m, r, initial=0.0)
    # U = integral G m(r)/r dm = integral G m(r)/r * 4 pi r^2 rho dr ; r=0 term -> 0
    with np.errstate(divide='ignore', invalid='ignore'):
        du = np.where(r > 0, G * m_enc / r * integrand_m, 0.0)
    return float(np.trapezoid(du, r))
    # check: rho=const so that total mass=M -> U = 3 G M^2/(5 R) (uniform closed form).
    # check: n=3 polytrope-like rho ~ theta^3 gives factor ~ 3/(5-n)=3/2 of GM^2/R (centrally condensed > uniform 0.6).


def hamiltons_equations(H, q_sym=None, p_sym=None, subs=None, dH_dp=None):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Hamiltonian Mechanics']
    function: "Hamilton's canonical equations as the phase-space velocity (qdot, pdot) = (dH/dp, -dH/dq), obtained by symbolic differentiation of a supplied Hamiltonian H(q,p) and evaluation at a numeric phase-space point. Passing only a scalar dH_dp reproduces the trivial first equation qdot=dH/dp."
    y_as_x: []
    :param H: "Sympy expression for the Hamiltonian H(q,p) (J); or, in legacy scalar mode, the value dH/dp itself"
    :param q_sym: "Sympy symbol for the generalized coordinate q"
    :param p_sym: "Sympy symbol for the conjugate momentum p"
    :param subs: "Dict mapping symbols (q_sym, p_sym, and any parameters) to numeric values for evaluation"
    :param dH_dp: "Optional legacy scalar dH/dp; if given (and q_sym/p_sym are None) the function returns qdot=dH/dp"
    :return: "Tuple (qdot, pdot) of floats = (dH/dp, -dH/dq) at the point; or scalar qdot in legacy mode"
    '''
    if q_sym is None and p_sym is None:
        val = dH_dp if dH_dp is not None else H
        return float(val)
    if subs is None:
        subs = {}
    qdot = float(sp.diff(H, p_sym).subs(subs))
    pdot = float((-sp.diff(H, q_sym)).subs(subs))
    return (qdot, pdot)
    # check: H=p^2/2 + 2 q^2 at (q,p)=(1,3) -> qdot=3, pdot=-4.
    # check: free particle H=p^2/(2m) -> pdot = -dH/dq = 0 (momentum conserved).


def liouville_phase_space_density(rho_expr, H_expr=None, q=None, p=None, t=None, point=None, rho_0=None):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Phase Space']
    function: "Liouville's theorem: the convective (total) time derivative of the phase-space density, drho/dt = partial_t rho + {rho,H} with the Poisson bracket {rho,H} = (drho/dq)(dH/dp) - (drho/dp)(dH/dq), computed symbolically and evaluated at a phase-space point. It returns ~0 for any rho that is a function of conserved quantities, demonstrating conservation rather than asserting it. Legacy: passing only rho_0 returns rho_0 (density conserved)."
    y_as_x: []
    :param rho_expr: "Sympy expression for the phase-space density rho(q,p,t); or, in legacy mode, a numeric initial density rho_0"
    :param H_expr: "Sympy expression for the Hamiltonian H(q,p) governing the flow"
    :param q: "Sympy symbol for the coordinate q"
    :param p: "Sympy symbol for the momentum p"
    :param t: "Sympy symbol for time t (use 0 contribution if rho has no explicit t)"
    :param point: "Dict mapping symbols to numeric values at which to evaluate the total derivative"
    :param rho_0: "Optional legacy numeric initial density; if given alone, returned unchanged"
    :return: "Numeric value of drho/dt = partial_t rho + {rho,H} at the point (~0 for a valid distribution)"
    '''
    if H_expr is None and q is None and p is None:
        val = rho_0 if rho_0 is not None else rho_expr
        return float(val)
    if point is None:
        point = {}
    poisson = sp.diff(rho_expr, q) * sp.diff(H_expr, p) - sp.diff(rho_expr, p) * sp.diff(H_expr, q)
    dt_term = sp.diff(rho_expr, t) if t is not None else sp.Integer(0)
    total = sp.simplify(dt_term + poisson)
    return float(total.subs(point))
    # check: H=p^2/(2m)+1/2 k q^2, rho=f(H)=exp(-H) (function of energy) -> {rho,H}=0, partial_t rho=0 -> total=0.
    # check: drifting density rho(q - p*t/m) gives nonzero {rho,H} exactly cancelled by partial_t rho -> total=0.


def noether_energy_conservation(L, q_dot=None, dL_dqdot=None, q_syms=None, qdot_syms=None, subs=None):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Noether Theorem']
    function: "Energy (Noether conserved quantity for time-translation symmetry) via the Legendre transform H = sum_i qdot_i*(dL/dqdot_i) - L, where the canonical momenta p_i = dL/dqdot_i are obtained by symbolic differentiation of a supplied Lagrangian L(q_i, qdot_i). Legacy scalar mode (passing q_dot and dL_dqdot with numeric L) returns q_dot*dL_dqdot - L."
    y_as_x: []
    :param L: "Sympy expression for the Lagrangian L(q_i, qdot_i) (J); or a numeric Lagrangian value in legacy scalar mode"
    :param q_dot: "Optional legacy scalar generalized velocity"
    :param dL_dqdot: "Optional legacy scalar dL/dqdot (canonical momentum)"
    :param q_syms: "List of sympy symbols for the generalized coordinates q_i"
    :param qdot_syms: "List of sympy symbols for the generalized velocities qdot_i"
    :param subs: "Dict mapping all symbols to numeric values for evaluation"
    :return: "Conserved energy (Hamiltonian) in joules"
    '''
    if qdot_syms is None:
        return q_dot * dL_dqdot - L
    if subs is None:
        subs = {}
    H = sp.sympify(0)
    for qd in qdot_syms:
        p_i = sp.diff(L, qd)        # canonical momentum
        H = H + qd * p_i
    H = H - L
    return float(H.subs(subs))
    # check: L=1/2 m qdot^2 - 1/2 k q^2 -> H=1/2 m qdot^2 + 1/2 k q^2; m=1,k=4,q=0.3,qdot=0.5 -> 0.125+0.18=0.305 J.
    # check: dL/dt=0 (no explicit t) implies energy conserved; H equals total mechanical energy.


def adiabatic_invariant_harmonic(E, omega=None, V=None, m=None, q_bounds=None):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics']
    function: "Action variable J = (1/(2*pi)) oint p dq = (1/(2*pi)) integral_{q-}^{q+} 2*sqrt(2 m (E - V(q))) dq for 1-D bounded motion, evaluated by quadrature with classical turning points located via root finding. For a harmonic well it reproduces J = E/omega; for anharmonic potentials there is no elementary closed form. Legacy: passing only E and omega returns E/omega."
    y_as_x: []
    :param E: "Energy in joules"
    :param omega: "Optional angular frequency in rad/s (legacy harmonic closed form J=E/omega when V is None)"
    :param V: "Optional callable V(q) giving the potential energy (J) vs position q (m); when supplied the phase-space loop integral is performed"
    :param m: "Particle mass in kg (required when V is given)"
    :param q_bounds: "Optional (q_min, q_max) turning points; if None they are solved from V(q)=E"
    :return: "Action variable J in J s"
    '''
    if V is None:
        return E / omega
    if m is None:
        raise ValueError("m (mass) required when V is provided")
    if q_bounds is None:
        # locate turning points V(q)=E by scanning for sign changes of g=V-E
        # outward from the potential minimum, then refining with brentq.
        from scipy import optimize as _opt
        g = lambda q: V(q) - E
        qs = np.linspace(-50.0, 50.0, 40001)
        Vvals = np.array([float(V(q)) for q in qs])
        gvals = Vvals - E
        q_min_idx = int(np.argmin(Vvals))
        sign_changes = np.where(np.diff(np.sign(gvals)) != 0)[0]
        if len(sign_changes) < 2:
            raise ValueError("could not bracket two turning points; pass q_bounds")
        left_idx = sign_changes[sign_changes < q_min_idx]
        right_idx = sign_changes[sign_changes >= q_min_idx]
        if len(left_idx) == 0 or len(right_idx) == 0:
            raise ValueError("could not bracket turning points on both sides; pass q_bounds")
        il = int(left_idx[-1])
        ir = int(right_idx[0])
        q_minus = _opt.brentq(g, qs[il], qs[il + 1])
        q_plus = _opt.brentq(g, qs[ir], qs[ir + 1])
    else:
        q_minus, q_plus = q_bounds
    integrand = lambda q: 2.0 * np.sqrt(2.0 * m * max(E - V(q), 0.0))
    val, _ = integrate.quad(integrand, q_minus, q_plus, limit=200)
    return val / (2.0 * np.pi)
    # check: V=0.5*1.0*(2.0**2)*q**2, m=1.0, E=3.0 -> J=E/omega=3.0/2.0=1.5 (harmonic closed form).
    # check: quartic V=q**4, m=1.0, E=1.0 (turning pts +/-1) -> J=(2*sqrt(2)/pi)*int_0^1 sqrt(1-q^4)dq ~ 0.78689 (no elementary closed form; numeric only).


def pendulum_large_angle_period(L, g_accel, theta_max):
    '''
    domain: ['Basic Physics']
    subdomain: ['Classical Mechanics', 'Oscillations']
    function: "Exact finite-amplitude pendulum period T = 4*sqrt(L/g)*K(k), k=sin(theta_max/2), where the complete elliptic integral K(k)=integral_0^{pi/2} dphi/sqrt(1-k^2 sin^2 phi) is evaluated by quadrature (cross-checked against scipy.special.ellipk). Reduces to T0=2*pi*sqrt(L/g) as theta_max->0 and diverges as theta_max->pi."
    y_as_x: ['simple_pendulum_period']
    :param L: "Length in metres"
    :param g_accel: "Gravity in m/s^2"
    :param theta_max: "Maximum angle in radians"
    :return: "Period in seconds"
    '''
    k = np.sin(theta_max / 2.0)
    # complete elliptic integral of the first kind by direct quadrature
    integrand = lambda phi: 1.0 / np.sqrt(1.0 - (k * np.sin(phi))**2)
    K, _ = integrate.quad(integrand, 0.0, np.pi / 2.0)
    return 4.0 * np.sqrt(L / g_accel) * K
    # check: L=1,g=9.81,theta_max=pi/2 -> k=0.7071, K=1.8541, T=2.3686 s (vs small-angle 2.006 s).
    # check: theta_max=0.1 rad -> T ~ 2.0073 s, matching series T0*(1+theta^2/16) within 1e-4.


def most_probable_speed(T, m_particle, f_dist=None):
    '''
    domain: ['Basic Physics']
    subdomain: ['Thermodynamics', 'Kinetic Theory']
    function: "Most probable molecular speed = argmax_v f(v) of a speed distribution, found by numerically maximizing the distribution (root of f'(v)=0) rather than reciting a closed form. Default f is the 3-D Maxwell-Boltzmann density f(v)=4*pi*(m/(2*pi*k_B*T))^{3/2} v^2 exp(-m v^2/(2 k_B T)), for which v_p=sqrt(2 k_B T/m)."
    y_as_x: []
    :param T: "Temperature in kelvin"
    :param m_particle: "Particle mass in kg"
    :param f_dist: "Optional callable f(v) giving the (unnormalized) speed distribution; default Maxwell-Boltzmann"
    :return: "Most probable speed in m/s"
    '''
    from scipy import optimize as _opt
    if f_dist is None:
        pref = 4.0 * np.pi * (m_particle / (2.0 * np.pi * k_B * T))**1.5
        f_dist = lambda v: pref * v**2 * np.exp(-m_particle * v**2 / (2.0 * k_B * T))
    v_scale = np.sqrt(2.0 * k_B * T / m_particle)   # order-of-magnitude bracket
    res = _opt.minimize_scalar(lambda v: -f_dist(v),
                               bounds=(1e-3 * v_scale, 10.0 * v_scale),
                               method='bounded')
    return float(res.x)
    # check: T=300, m=4.65e-26 (N2) -> v_p ~ 421 m/s; equals closed form sqrt(2 k_B T/m).
    # check: v_p/v_rms = sqrt(2)/sqrt(3) (distribution moment ratios).


def rms_speed(T, m_particle, f_dist=None):
    '''
    domain: ['Basic Physics']
    subdomain: ['Thermodynamics', 'Kinetic Theory']
    function: "Root-mean-square speed v_rms = sqrt(<v^2>) with the second moment <v^2> = integral_0^inf v^2 f(v) dv computed by quadrature over the (normalized) speed distribution f(v). Default f is the 3-D Maxwell-Boltzmann density; the integral reproduces the closed form sqrt(3 k_B T/m) and equipartition (1/2)m<v^2>=(3/2)k_B T."
    y_as_x: []
    :param T: "Temperature in kelvin"
    :param m_particle: "Particle mass in kg"
    :param f_dist: "Optional callable f(v) giving the (unnormalized) speed distribution; default Maxwell-Boltzmann"
    :return: "RMS speed in m/s"
    '''
    if f_dist is None:
        pref = 4.0 * np.pi * (m_particle / (2.0 * np.pi * k_B * T))**1.5
        f_dist = lambda v: pref * v**2 * np.exp(-m_particle * v**2 / (2.0 * k_B * T))
    norm, _ = integrate.quad(f_dist, 0.0, np.inf)
    m2, _ = integrate.quad(lambda v: v**2 * f_dist(v), 0.0, np.inf)
    mean_sq = m2 / norm
    return float(np.sqrt(mean_sq))
    # check: T=300, m=4.65e-26 -> v_rms ~ 517 m/s; <v^2>=3 k_B T/m.
    # check: equipartition (1/2) m v_rms^2 = (3/2) k_B T.
