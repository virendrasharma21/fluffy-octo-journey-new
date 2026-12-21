def poiseuille_velocity_profile(R_pipe, dp_dx, mu_visc, r, geometry='circle', R_inner=None):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Viscous Flow', 'Internal Flow']
    function: "Fully-developed axial velocity u(r) for pressure-driven Stokes flow in a pipe, obtained by SOLVING the radial momentum BVP (1/r) d/dr(r du/dr) = (1/mu) dp/dx with no-slip walls via scipy.integrate.solve_bvp. geometry='circle' uses u'(0)=0, u(R)=0; geometry='annulus' uses u(R_inner)=u(R_pipe)=0 (log-corrected profile, no parabola). The circular closed form u=(|dp/dx|/4mu)(R^2-r^2) and Hagen-Poiseuille Q=pi R^4|dp/dx|/(8mu) are the cross-checks."
    y_as_x: []
    :param R_pipe: "Outer pipe radius in metres"
    :param dp_dx: "Pressure gradient magnitude in Pa/m (driving |dp/dx|)"
    :param mu_visc: "Dynamic viscosity in Pa s"
    :param r: "Radial position(s) in metres at which to evaluate u; scalar or array"
    :param geometry: "Cross-section type: 'circle' (default) or 'annulus'"
    :param R_inner: "Inner radius in metres for geometry='annulus' (no-slip on both walls)"
    :return: "Axial velocity in m/s at r (float if r scalar, else numpy array)"
    '''
    G = float(np.abs(dp_dx)) / float(mu_visc)   # = (1/mu)|dp/dx| >= 0 (driving term)
    r_arr = np.atleast_1d(np.asarray(r, dtype=float))

    # Radial momentum BVP in state y=[u, du/dr] for the regular-singular operator
    # (1/r) d/dr(r du/dr) = u'' + u'/r = -G  ->  u'' = -G - u'/r.
    def rhs(rr, y):
        rr_safe = np.where(np.abs(rr) < 1e-30, 1e-30, rr)
        return np.vstack((y[1], -G - y[1] / rr_safe))

    if geometry == 'annulus':
        if R_inner is None or R_inner <= 0.0:
            raise ValueError("annulus geometry requires R_inner > 0")
        a, b = float(R_inner), float(R_pipe)

        def bc(ya, yb):
            return np.array([ya[0], yb[0]])           # u(a)=0, u(b)=0
        rg = np.linspace(a, b, 400)
        u0 = (G / 4.0) * (b - rg) * (rg - a)          # guess vanishing at both walls
        y_guess = np.vstack((u0, np.gradient(u0, rg)))
    else:
        # Start a small distance off the axis; the regularity condition u'(0)=0 plus
        # the exact once-integrated relation u'(r) = -G r/2 gives a non-stiff Neumann
        # BC u'(a) = -G a/2 at the inner cutoff (avoids the 1/r singularity at r=0).
        a, b = 1e-3 * float(R_pipe), float(R_pipe)

        def bc(ya, yb):
            return np.array([ya[1] + G * a / 2.0, yb[0]])   # u'(a)=-G a/2 ; u(b)=0
        rg = np.linspace(a, b, 400)
        u0 = (G / 4.0) * (b**2 - rg**2)
        y_guess = np.vstack((u0, -G * rg / 2.0))

    sol = integrate.solve_bvp(rhs, bc, rg, y_guess, max_nodes=50000, tol=1e-9)
    if not sol.success:
        raise RuntimeError(f"solve_bvp failed: {sol.message}")

    out = sol.sol(np.clip(r_arr, a, b))[0]
    if geometry == 'annulus':
        # fluid only for R_inner <= r <= R_pipe; elsewhere no fluid -> 0.
        out = np.where((r_arr < a - 1e-12) | (r_arr > b + 1e-12), 0.0, out)
    else:
        # circle: valid for 0 <= r <= R_pipe (r<a just below cutoff is the near-axis core).
        out = np.where(r_arr > b + 1e-12, 0.0, out)
    return float(out[0]) if np.isscalar(r) or np.asarray(r).ndim == 0 else out
    # check: R=0.01, |dp/dx|=1000, mu=1e-3, r=0 -> u=(1000/4e-3)(1e-4)=25.0 m/s;
    #        closed form (R^2-r^2)|dp/dx|/(4mu) matches to <1e-4. Integrating
    #        Q=int_0^R u 2 pi r dr = pi R^4 |dp/dx|/(8 mu) = pi*1e-8*1000/8e-3 = 3.927e-3 m^3/s.
    #        Annulus a=0.5R,b=R: u(a)=u(b)=0, interior u>0 (log-corrected, no parabola).


def von_karman_momentum_integral(U_of_x, nu, x_span, theta0=1e-5, profile='pohlhausen',
                                  rho=1.0, n_eval=200):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Boundary Layers']
    function: "Integrates the von Karman momentum-integral ODE d(theta)/dx = C_f/2 - (2+H)(theta/U) dU/dx with a Pohlhausen polynomial closure (C_f and shape factor H from theta via the laminar momentum-thickness Reynolds number) using scipy.integrate.solve_ivp for a supplied edge-velocity distribution U(x). Returns the momentum-thickness theta(x), skin-friction C_f(x) and wall shear tau_w(x). Flat-plate cross-check: theta ~ x^{1/2}, C_f ~ 0.646/sqrt(Re_x) (vs Blasius 0.664)."
    y_as_x: []
    :param U_of_x: "Callable U(x) giving boundary-layer edge velocity in m/s vs streamwise position x (m)"
    :param nu: "Kinematic viscosity in m^2/s"
    :param x_span: "Tuple (x0, x1) streamwise integration range in metres (x0>0 to avoid the leading-edge singularity)"
    :param theta0: "Initial momentum thickness at x0 in metres (default 1e-5)"
    :param profile: "Velocity-profile closure: 'pohlhausen' cubic (default); used to relate C_f and H to theta"
    :param rho: "Density in kg/m^3 (default 1.0; only scales tau_w = 0.5 rho U^2 C_f)"
    :param n_eval: "Number of output sample points along x_span (default 200)"
    :return: "Dict with keys 'x','theta','Cf','tau_w' (numpy arrays) plus scalar 'Cf_end' at x1"
    '''
    x0, x1 = float(x_span[0]), float(x_span[1])

    def U(x):
        return float(U_of_x(x))

    def dUdx(x):
        dx = 1e-6 * max(abs(x), 1.0)
        return (U(x + dx) - U(x - dx)) / (2.0 * dx)

    # Cubic (Pohlhausen-type) profile u/U = 1.5 eta - 0.5 eta^3 over the BL of thickness delta:
    #   theta/delta = 39/280, H = delta*/theta = (3/8)/(39/280) = 105/39 ~ 2.692,
    #   tau_w = mu * (3 U)/(2 delta) -> C_f/2 = tau_w/(rho U^2) = nu*(1.5/delta)/U.
    # Closing delta = theta/(39/280) makes the closure purely a function of (theta, U, nu).
    th_over_del = 39.0 / 280.0
    H_shape = (3.0 / 8.0) / th_over_del           # displacement/momentum thickness ratio
    if profile != 'pohlhausen':
        raise ValueError("only 'pohlhausen' closure implemented")

    def closure_Cf(theta, x):
        Ux = max(U(x), 1e-12)
        delta = max(theta, 1e-12) / th_over_del
        tau_over_rhoU2 = nu * (1.5 / delta) / Ux   # = C_f/2  (since tau_w/rho = nu*1.5*U/delta)
        return 2.0 * tau_over_rhoU2

    def rhs(x, y):
        theta = max(float(y[0]), 1e-15)
        Ux = max(U(x), 1e-12)
        Cf = closure_Cf(theta, x)
        return [Cf / 2.0 - (2.0 + H_shape) * (theta / Ux) * dUdx(x)]

    xs = np.linspace(x0, x1, int(n_eval))
    sol = integrate.solve_ivp(rhs, (x0, x1), [float(theta0)], t_eval=xs,
                              rtol=1e-9, atol=1e-12, dense_output=True, method='RK45')
    if not sol.success:
        raise RuntimeError(f"solve_ivp failed: {sol.message}")
    theta_x = sol.y[0]
    Cf_x = np.array([closure_Cf(th, xx) for th, xx in zip(theta_x, xs)])
    tau_x = 0.5 * float(rho) * np.array([U(xx)**2 for xx in xs]) * Cf_x
    return {'x': xs, 'theta': theta_x, 'Cf': Cf_x, 'tau_w': tau_x,
            'Cf_end': float(Cf_x[-1])}
    # check: flat plate U=const=10, nu=1.5e-5, x in [1e-3,1]. theta(x) grows ~x^{1/2};
    #        at x=1, Re_x=10/1.5e-5=6.67e5, Blasius C_f=0.664/sqrt(Re_x)=8.13e-4,
    #        cubic-profile gives ~0.646/sqrt(Re_x)=7.91e-4 (within ~3% of Blasius).
    #        At Re_x=1e5 (x=0.15): C_f ~ 0.646/sqrt(1e5)=2.04e-3 ~ proposed 0.0021.


def tke_transport_equation_production(reynolds_stress, mean_velocity_gradient):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Turbulence']
    function: "Turbulent-kinetic-energy production by the full tensor double-contraction P_k = -<u_i' u_j'> dU_i/dx_j, summed over all i,j via numpy.einsum. Accepts the 3x3 kinematic Reynolds-stress tensor <u_i'u_j'> (m^2/s^2) and the 3x3 mean-velocity-gradient tensor dU_i/dx_j (s^-1). Equivalently P_k = -tau_ij S_ij with the symmetric strain rate S_ij=0.5(dU_i/dx_j+dU_j/dx_i); eddy-viscosity closure P_k=2 nu_t S_ij S_ij is the cross-check."
    y_as_x: []
    :param reynolds_stress: "Kinematic Reynolds-stress tensor <u_i'u_j'>, 3x3 array in m^2/s^2 (symmetric)"
    :param mean_velocity_gradient: "Mean-velocity-gradient tensor dU_i/dx_j, 3x3 array in s^-1"
    :return: "TKE production rate P_k in m^2/s^3"
    '''
    R = np.asarray(reynolds_stress, dtype=float).reshape(3, 3)
    gradU = np.asarray(mean_velocity_gradient, dtype=float).reshape(3, 3)
    # P_k = -<u_i'u_j'> dU_i/dx_j  (full double contraction over i,j).
    P_k = -np.einsum('ij,ij->', R, gradU)
    return float(P_k)
    # check: pure shear dU1/dx2 = 10 s^-1 (all other grads 0), R_12=R_21=-0.01 m^2/s^2:
    #        P_k = -(R_12*G_12 + R_21*G_21) = -(-0.01*10 + (-0.01)*0) = 0.1 m^2/s^3.
    #        Cross-check via symmetric strain: S_12=S_21=5, P_k=-2*tau_12*S_12 with
    #        tau_12=R_12=-0.01 -> -(-0.01)(5)-( -0.01)(5)... -2*(-0.01)*5 = 0.1. Match.


def trouton_ratio_newtonian(eta_E_func=None, eta_shear_func=None,
                            strain_rate=1.0, shear_rate=None):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Non-Newtonian Fluids', 'Extensional Flow']
    function: "Strain-rate-dependent Trouton ratio Tr(eps_dot) = eta_E(eps_dot)/eta_shear(gamma_dot) from supplied extensional and shear viscosity functions (e.g. carreau_model_viscosity / power_law_viscosity for eta_shear). Reduces to the Newtonian uniaxial limit Tr=3 when both viscosities are rate-independent (eta_E=3 eta_0); planar extension gives 4; strongly shear-thinning fluids give Tr>>3. With no functions supplied returns the Newtonian constant 3.0."
    y_as_x: ['carreau_model_viscosity', 'power_law_viscosity']
    :param eta_E_func: "Callable eta_E(eps_dot) extensional viscosity in Pa s; if None, Newtonian eta_E=3*eta0 limit used"
    :param eta_shear_func: "Callable eta_shear(gamma_dot) shear viscosity in Pa s; if None, Newtonian eta_shear=eta0 used"
    :param strain_rate: "Extensional strain rate eps_dot in s^-1 (default 1.0)"
    :param shear_rate: "Shear rate gamma_dot in s^-1 for eta_shear; defaults to strain_rate if None"
    :return: "Trouton ratio (dimensionless)"
    '''
    if eta_E_func is None and eta_shear_func is None:
        return 3.0   # Newtonian uniaxial limit: eta_E/eta = 3 exactly.
    if shear_rate is None:
        shear_rate = strain_rate
    eta0 = 1.0
    eE = float(eta_E_func(strain_rate)) if callable(eta_E_func) else 3.0 * eta0
    eS = float(eta_shear_func(shear_rate)) if callable(eta_shear_func) else eta0
    return float(eE / eS)
    # check: no args -> 3.0. Newtonian eta_E=lambda e:3*2.0, eta_shear=lambda g:2.0 -> 3.0.
    #        Planar Newtonian eta_E=lambda e:4*2.0 -> 4.0.
    #        Shear-thinning: eta_E const but eta_shear from power_law (n<1) at high gamma_dot
    #        -> eta_shear small -> Tr >> 3.