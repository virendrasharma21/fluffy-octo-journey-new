def plate_bending_deflection(P_load, a_plate, D_rigidity, x, y, b_plate=None, n_terms=49):
    '''
    domain: ['Other Physics']
    subdomain: ['Continuum Mechanics', 'Plate Theory']
    function: "Navier solution of the biharmonic plate PDE D*nabla^4 w = q for a simply-supported rectangular plate under uniform load q: w(x,y) = (16q/(pi^6 D)) sum_{m,n odd} sin(m pi x/a) sin(n pi y/b) / (m n [(m/a)^2+(n/b)^2]^2). Summed numerically over odd m,n; the centre value of a square plate converges to the tabulated 0.00406 q a^4/D."
    y_as_x: []
    :param P_load: "Uniform pressure load q in Pa"
    :param a_plate: "Plate side length a (x-direction) in metres"
    :param D_rigidity: "Plate flexural rigidity E*h^3/(12*(1-nu^2)) in N m"
    :param x: "x-position at which to evaluate the deflection in metres (0..a)"
    :param y: "y-position at which to evaluate the deflection in metres (0..b)"
    :param b_plate: "Plate side length b (y-direction) in metres; defaults to a_plate (square plate)"
    :param n_terms: "Highest odd index summed in each direction (series truncation)"
    :return: "Transverse deflection w(x,y) in metres"
    '''
    a = float(a_plate)
    b = float(a_plate) if b_plate is None else float(b_plate)
    q = float(P_load)
    D = float(D_rigidity)
    # odd indices 1,3,5,... up to n_terms
    odd = np.arange(1, int(n_terms) + 1, 2, dtype=float)
    m = odd[:, None]
    n = odd[None, :]
    denom = m * n * ((m / a) ** 2 + (n / b) ** 2) ** 2
    terms = (np.sin(m * np.pi * float(x) / a) *
             np.sin(n * np.pi * float(y) / b)) / denom
    w = (16.0 * q / (np.pi ** 6 * D)) * np.sum(terms)
    return float(w)
    # check: a=b=1, q=1 Pa, D=1 N*m, centre (0.5,0.5), n_terms=49 ->
    #   w = 0.004061... matching the tabulated coefficient 0.00406 q a^4/D.
    #   Edge x=0 (or x=a) -> w=0 (simply-supported boundary, all sin(m*pi*0)=0).


def kelvin_voigt_creep(sigma_0, G_elastic, eta_visc, t, n_eval=200):
    '''
    domain: ['Other Physics']
    subdomain: ['Continuum Mechanics', 'Viscoelasticity']
    function: "Kelvin-Voigt strain from integrating the constitutive ODE eta*deps/dt + G*eps = sigma(t). sigma_0 may be a constant stress (step load) or a callable sigma(t); the strain is obtained by solve_ivp from 0 to t. Step load reproduces eps(t)=sigma0/G*(1-exp(-t/tau)), tau=eta/G."
    y_as_x: []
    :param sigma_0: "Applied stress in Pa: a float (constant/step load) or a callable sigma(t) returning Pa"
    :param G_elastic: "Elastic modulus G in Pa"
    :param eta_visc: "Viscosity eta in Pa s"
    :param t: "Final time in seconds at which strain is reported"
    :param n_eval: "Number of internal evaluation points for the ODE solver"
    :return: "Creep strain eps(t) (dimensionless)"
    '''
    G = float(G_elastic)
    eta = float(eta_visc)
    t_end = float(t)
    if callable(sigma_0):
        sig = sigma_0
    else:
        s0 = float(sigma_0)
        sig = lambda tt: s0
    def rhs(tt, eps):
        return (sig(tt) - G * eps[0]) / eta
    if t_end == 0.0:
        return 0.0
    t_grid = np.linspace(0.0, t_end, int(n_eval))
    sol = integrate.solve_ivp(rhs, (0.0, t_end), [0.0], t_eval=t_grid,
                              rtol=1e-9, atol=1e-12, dense_output=True)
    return float(sol.y[0, -1])
    # check: G=2e9, eta=1e10 (tau=5 s), step sigma0=1e6, t=5 s ->
    #   eps = sigma0/G*(1-e^{-1}) = 5e-4*(0.6321) = 3.1606e-4 (closed-form cross-check).
    #   Sinusoidal sigma0*sin(w t): steady-state amplitude sigma0/(G*sqrt(1+(w*tau)^2)).


def standard_linear_solid_relaxation(G_inf, G_1, tau_1, t, eps_func=None, eps_0=1.0):
    '''
    domain: ['Other Physics']
    subdomain: ['Continuum Mechanics', 'Viscoelasticity']
    function: "Standard-linear-solid response via the Boltzmann hereditary integral sigma(t) = G(t) eps(0+) + integral_0^t G(t-s) eps'(s) ds with relaxation modulus G(t)=G_inf+G_1 exp(-t/tau_1). For a unit step strain (eps_func=None) this returns the relaxation modulus G(t)=sigma(t)/eps0; for a general strain history eps_func(s) it returns the stress sigma(t)."
    y_as_x: []
    :param G_inf: "Equilibrium (long-time) modulus G_inf in Pa"
    :param G_1: "Relaxation strength G_1 in Pa"
    :param tau_1: "Relaxation time tau_1 in seconds"
    :param t: "Time in seconds at which the response is evaluated"
    :param eps_func: "Optional callable eps(s) giving the strain history; if None a step strain of magnitude eps_0 at t=0 is assumed and G(t) is returned"
    :param eps_0: "Step strain magnitude (used only when eps_func is None); also the assumed value of eps(0+) for a supplied history"
    :return: "Relaxation modulus in Pa (step strain) or stress in Pa (general strain history)"
    '''
    Gi = float(G_inf)
    G1 = float(G_1)
    tau = float(tau_1)
    t_end = float(t)
    G_kernel = lambda u: Gi + G1 * np.exp(-u / tau)
    if eps_func is None:
        # unit/step strain: sigma(t) = eps_0 * G(t); return the modulus G(t)=sigma/eps_0
        return float(G_kernel(t_end))
    # General strain history -> Boltzmann superposition integral.
    # sigma(t) = G(t) eps(0+) + integral_0^t G(t-s) eps'(s) ds
    eps0 = float(eps_func(0.0))
    de = 1e-6
    def eps_prime(s):
        sp_ = s + de
        sm_ = max(s - de, 0.0)
        return (float(eps_func(sp_)) - float(eps_func(sm_))) / (sp_ - sm_)
    if t_end == 0.0:
        return float(G_kernel(0.0) * eps0)
    conv, _ = integrate.quad(lambda s: G_kernel(t_end - s) * eps_prime(s),
                             0.0, t_end, limit=200)
    sigma = G_kernel(t_end) * eps0 + conv
    return float(sigma)
    # check: step strain (eps_func=None), G_inf=1e6, G_1=5e6, tau_1=2 s, t=2 s ->
    #   G = 1e6 + 5e6*e^{-1} = 2.8394e6 Pa (matches supplied closed form).
    #   ramp eps=rate*t: sigma -> G_inf*rate*t + G_1*rate*tau1*(1-e^{-t/tau1}).
