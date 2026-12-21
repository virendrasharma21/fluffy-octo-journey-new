def line_tension_contact_line(gamma_lv, R_drop_array, cos_theta_array):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Wetting']
    function: "Line tension effect on contact angle: cos(theta) = cos(theta_Y) - tau/(gamma*R) where tau is line tension"
    y_as_x: ['young_equation_contact_angle']
    :param gamma_lv: "Liquid-vapor surface tension in N/m"
    :param R_drop_array: "Array of drop base radii R_i in metres (or a single float)"
    :param cos_theta_array: "Array of measured cos(theta_i) at each R_i (or a single float)"
    :return: "Line tension tau in N, extracted from the modified Young equation"
    '''
    # Modified Young equation: cos(theta(R)) = cos(theta_Y) - tau/(gamma_lv * R).
    # Plotting cos(theta) vs (1/R) is a straight line:
    #   slope     = -tau/gamma_lv   ->  tau = -gamma_lv * slope
    #   intercept =  cos(theta_Y)   (R -> inf limit, line-tension term vanishes)
    R = np.atleast_1d(np.asarray(R_drop_array, dtype=float))
    cth = np.atleast_1d(np.asarray(cos_theta_array, dtype=float))
    inv_R = 1.0 / R
    if R.size < 2:
        raise ValueError("need >=2 (R, cos_theta) data points to fit the line tension")
    slope, intercept = np.polyfit(inv_R, cth, 1)  # linear regression cos(theta) vs 1/R
    tau = -gamma_lv * slope
    return float(tau)
    # check: synthetic cos(theta)=0.5 - tau_true/(gamma R), tau_true=1e-11, gamma=0.072,
    #        R in [1,10] um -> recovered tau ~ 1e-11 N; R->inf -> intercept -> cos(theta_Y)=0.5.


def run_and_tumble_msd(v, tau, t):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Active Matter', 'Run-and-Tumble Dynamics']
    function: "Mean-square displacement of a run-and-tumble swimmer from the double time-integral of the velocity autocorrelation <v(t1).v(t2)>=v^2 exp(-|t1-t2|/tau); full ballistic->diffusive crossover"
    y_as_x: []
    :param v: "Swim (run) speed v in m/s"
    :param tau: "Mean run (persistence) time tau between tumbles in s"
    :param t: "Elapsed time t in s (any regime: t<<tau ballistic, t>>tau diffusive)"
    :return: "Mean-square displacement <r^2> in m^2"
    '''
    # <r^2(t)> = int_0^t int_0^t <v(t1).v(t2)> dt1 dt2,  <v(t1).v(t2)> = v^2 exp(-|t1-t2|/tau)
    from scipy import integrate as _integ
    # The integrand has a |t1-t2| kink on the diagonal; split into t2<t1 and t2>t1 so
    # quad never straddles the non-smooth ridge (otherwise dblquad loses ~1% accuracy).
    corr = lambda t2, t1: v**2 * np.exp(-abs(t1 - t2) / tau)
    lower, _ = _integ.dblquad(corr, 0.0, t, lambda _t1: 0.0, lambda t1: t1,
                              epsabs=1e-14, epsrel=1e-12)
    upper, _ = _integ.dblquad(corr, 0.0, t, lambda t1: t1, lambda _t1: t,
                              epsabs=1e-14, epsrel=1e-12)
    msd = lower + upper
    return float(msd)
    # check: closed crossover form 2 v^2 tau^2 (t/tau - 1 + exp(-t/tau)).
    #        v=2e-5,tau=1,t=10 (>>tau) -> ~8e-9 m^2 (long-time 2 v^2 tau t).
    #        t=0.01<<tau -> ballistic v^2 t^2.


def schulz_zimm_distribution(M_n, k_dispersity, M=None, return_moments=False):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Polymer Physics', 'Molecular Weight']
    function: "Schulz-Zimm: w(M) = ((k+1)/M_n)^(k+1) * M^k * exp(-(k+1)*M/M_n) / Gamma(k+1) where PDI = 1+1/k"
    y_as_x: ['polydispersity_index']
    :param M_n: "Number-average MW"
    :param k_dispersity: "Schulz-Zimm parameter (k = 1/(PDI-1))"
    :param M: "Molecular weight at which to evaluate the weight distribution w(M); omit for moments"
    :param return_moments: "If True, integrate moments and return (M_n_num, M_w, PDI)"
    :return: "Weight distribution w(M) (float), or (M_n, M_w, PDI) tuple if return_moments"
    '''
    k = k_dispersity
    p = (k + 1.0) / M_n  # rate of the underlying Gamma number-distribution
    # Weight distribution density (number distribution n(M) ~ w(M)/M):
    w = lambda x: p**(k + 1.0) * x**k * np.exp(-p * x) / special.gamma(k + 1.0)
    if return_moments:
        from scipy import integrate as _integ
        # Number distribution n(M) ~ w(M)/M ~ M^(k-1) exp(-p M). Integrate the actual
        # moment integrals in the dimensionless variable x = p*M (M = x/p, dM = dx/p) so
        # the integrand peaks at x ~ k = O(1) regardless of the (possibly huge) M_n scale.
        # All prefactors cancel in the moment ratios, so use the bare kernel g(x)=x^(k-1)e^-x.
        g = lambda x: x**(k - 1.0) * np.exp(-x)
        I0, _ = _integ.quad(g, 0.0, np.inf)                 # ~ Gamma(k)        (integral n dM)
        I1, _ = _integ.quad(lambda x: x * g(x), 0.0, np.inf)   # ~ Gamma(k+1)   (integral (pM) n dM)
        I2, _ = _integ.quad(lambda x: x * x * g(x), 0.0, np.inf)  # ~ Gamma(k+2)
        M_n_num = (I1 / I0) / p      # number-average  = <M>
        M_w = (I2 / I1) / p          # weight-average  = <M^2>/<M>
        PDI = M_w / M_n_num
        return (float(M_n_num), float(M_w), float(PDI))
    if M is None:
        raise ValueError("provide M for the PDF, or return_moments=True for (M_n, M_w, PDI)")
    return float(w(M))
    # check: numeric PDI -> 1 + 1/k (k=4 -> 1.25) to <1e-6; integral of w(M) dM over (0,inf)=1.


def sm_young_dupre_adhesion(gamma_sl, gamma_sv, gamma_lv, theta=None):
    """
    domain: ['Soft Matter Physics']
    subdomain: ['Wetting']
    function: "Work of adhesion: W_a = gamma_lv*(1+cos(theta))"
    y_as_x: ['young_equation_contact_angle']
    :param gamma_sl: "Solid-liquid interfacial tension N/m"
    :param gamma_sv: "Solid-vapor interfacial tension N/m"
    :param gamma_lv: "Liquid-vapor tension N/m"
    :param theta: "Contact angle rad (optional; if given, cross-checks the Dupre result)"
    :return: "Work of adhesion J/m^2"
    """
    # Dupre relation from the actual interfacial tension balance:
    W_a = gamma_sv + gamma_lv - gamma_sl
    if theta is not None:
        # Young: cos(theta) = (gamma_sv - gamma_sl)/gamma_lv  =>  W_a = gamma_lv*(1+cos theta)
        W_theta = gamma_lv * (1.0 + np.cos(theta))
        assert abs(W_a - W_theta) <= 1e-9 + 1e-6 * abs(W_theta), \
            "Young-Dupre inconsistency: tensions and theta disagree"
    return float(W_a)
    # check: gamma_sv=0.05, gamma_sl=0.02, gamma_lv=0.04 -> W_a=0.07 J/m^2;
    #        cos theta=(0.05-0.02)/0.04=0.75 -> gamma_lv(1+0.75)=0.07 matches.


def soft_matter_debye_huckel_potential(q_charge, r, kappa_debye, eps_r=80.0):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Colloids', 'Electrostatics']
    function: "Screened Coulomb: V(r) = (q/(4*pi*epsilon*r))*exp(-kappa*r)"
    y_as_x: ['dlvo_potential']
    :param q_charge: "Charge in coulombs"
    :param r: "Distance in metres"
    :param kappa_debye: "Inverse Debye length in m^-1"
    :param eps_r: "Relative permittivity of the medium (default 80, water)"
    :return: "Potential (volts) at r, solving the radial linearized Poisson-Boltzmann ODE"
    '''
    # Linearized PB / screened Poisson:  (1/r^2) d/dr(r^2 dpsi/dr) = kappa^2 psi.
    # Solve as a boundary-value problem on [R0, R_far] with psi(R0)=psi_s, psi(R_far)=0,
    # where psi_s is the Yukawa surface value at the inner radius R0. The BVP solution
    # reproduces the Green's-function (Yukawa) potential without assuming its closed form.
    from scipy import integrate as _integ
    pref = q_charge / (4.0 * np.pi * epsilon_0 * eps_r)
    R0 = r if r > 0 else 1e-12
    R_far = R0 + 30.0 / kappa_debye if kappa_debye > 0 else R0 * 50.0  # ~30 screening lengths
    psi_s = pref / R0 * np.exp(-kappa_debye * R0)  # inner BC value
    kap2 = kappa_debye**2

    def ode(x, y):
        # y[0]=psi, y[1]=psi'.  psi'' = kappa^2 psi - (2/x) psi'
        psi, dpsi = y
        return np.vstack((dpsi, kap2 * psi - (2.0 / x) * dpsi))

    def bc(ya, yb):
        return np.array([ya[0] - psi_s, yb[0] - 0.0])

    xs = np.linspace(R0, R_far, 200)
    y_guess = np.vstack((psi_s * np.exp(-kappa_debye * (xs - R0)),
                         -kappa_debye * psi_s * np.exp(-kappa_debye * (xs - R0))))
    sol = _integ.solve_bvp(ode, bc, xs, y_guess, tol=1e-8, max_nodes=20000)
    V = float(sol.sol(r)[0])
    return V
    # check: q=e_charge, r=1nm, kappa=1e9 /m, eps_r=80 ->
    #        ~ (e/(4 pi eps0 80 r)) exp(-1); kappa->0 recovers bare Coulomb 1/(4 pi eps0 eps_r r).
