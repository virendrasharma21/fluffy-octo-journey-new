def dark_energy_density_evolution(rho_de_0, w_of_a, z):
    '''
    domain: ['Cosmology']
    subdomain: ['Dark Energy']
    function: "DE density from the continuity equation for a GENERAL equation of state w(a): rho_DE(z) = rho_DE(0)*exp[3*integral_a^1 (1+w(a'))/a' da'] with a=1/(1+z). The integral is done numerically (scipy.integrate.quad); for CPL w=w0+wa(1-a) it reduces to the closed form (cross-check)."
    y_as_x: ['friedmann_equation_flat']
    :param rho_de_0: "Present DE density in kg/m^3"
    :param w_of_a: "Dark-energy equation of state as a callable of the scale factor a, w(a) (dimensionless). E.g. CPL: lambda a: w0 + wa*(1-a)"
    :param z: "Redshift"
    :return: "DE density at z in kg/m^3"
    '''
    a = 1.0 / (1.0 + z)
    integrand = lambda ap: (1.0 + w_of_a(ap)) / ap
    integral, _ = integrate.quad(integrand, a, 1.0, limit=200)
    return float(rho_de_0 * np.exp(3.0 * integral))
    # check: cosmological constant w(a)=-1 -> integrand 0 -> rho == rho0 at every z.
    # CPL w0=-0.9, wa=-0.1, z=1 (a=0.5): closed form rho/rho0 = (1+z)^{3(1+w0+wa)} exp(-3 wa z/(1+z))
    #   = 2^{0} * exp(-3*(-0.1)*1/2) = exp(0.15) ~ 1.16183.


def fisher_matrix_element(model_callable, theta0, C_inv, i, j, dtheta=1e-5):
    '''
    domain: ['Cosmology']
    subdomain: ['Observational Cosmology', 'Statistics']
    function: "Fisher matrix element F_ij = (dmu/dtheta_i)^T C^-1 (dmu/dtheta_j), where the model derivatives are computed by central finite differences of a model observable vector mu(theta) about theta0 (the hard part is the derivative, not the contraction)."
    y_as_x: []
    :param model_callable: "Callable mapping a parameter vector theta (array of length p) to a predicted data/observable vector mu (array of length n)"
    :param theta0: "Fiducial parameter vector (length p) at which the Fisher matrix is evaluated"
    :param C_inv: "Inverse data covariance matrix C^-1 (n x n array)"
    :param i: "Index of the first parameter (0-based)"
    :param j: "Index of the second parameter (0-based)"
    :param dtheta: "Relative/absolute step for the central finite difference (default 1e-5)"
    :return: "Fisher matrix element F_ij (float)"
    '''
    theta0 = np.asarray(theta0, dtype=float)
    C_inv = np.asarray(C_inv, dtype=float)

    def dmu(idx):
        step = dtheta * max(1.0, abs(theta0[idx]))
        tp = theta0.copy(); tp[idx] += step
        tm = theta0.copy(); tm[idx] -= step
        return (np.asarray(model_callable(tp), dtype=float)
                - np.asarray(model_callable(tm), dtype=float)) / (2.0 * step)

    dmu_i = dmu(i)
    dmu_j = dmu(j)
    return float(np.einsum('a,ab,b->', dmu_i, C_inv, dmu_j))
    # check: linear model mu = A theta, A = [[1,0],[0,2]], C_inv = I -> F = A^T A = diag(1,4),
    #   so F_00=1, F_11=4, F_01=0, independent of theta0; marginalized sigma_i = sqrt((F^-1)_ii).


def linear_growth_rate(Omega_m, z, a_init=1e-3):
    '''
    domain: ['Cosmology']
    subdomain: ['Structure Formation']
    function: "Growth rate f = d ln D/d ln a obtained by integrating the linear growth ODE D'' + (3/a + E'/E) D' - (3/2) Omega_m(a)/a^2 D = 0 in a flat LCDM background (E(a)=sqrt(Omega_m a^-3 + Omega_L), Omega_L=1-Omega_m), then f = a D'/D. The Omega_m(z)^0.55 fit is kept only as cross-check."
    y_as_x: []
    :param Omega_m: "Matter density parameter (present)"
    :param z: "Redshift"
    :param a_init: "Initial scale factor for the ODE integration (matter-era start, default 1e-3)"
    :return: "Growth rate f (dimensionless)"
    '''
    Omega_L = 1.0 - Omega_m
    a_end = 1.0 / (1.0 + z)

    def E2(a):
        return Omega_m * a**-3 + Omega_L

    def dE_over_E(a):
        # E^2 = Om a^-3 + OL -> 2 E E' = -3 Om a^-4 -> E'/E = -3 Om a^-4 / (2 E^2)
        return -3.0 * Omega_m * a**-4 / (2.0 * E2(a))

    def Om_a(a):
        return Omega_m * a**-3 / E2(a)

    def rhs(a, y):
        D, Dp = y
        ddD = -(3.0 / a + dE_over_E(a)) * Dp + 1.5 * Om_a(a) / a**2 * D
        return [Dp, ddD]

    # matter-era growing-mode initial conditions: D ~ a, D' ~ 1
    sol = integrate.solve_ivp(rhs, (a_init, a_end), [a_init, 1.0],
                              rtol=1e-9, atol=1e-12, dense_output=True, method='RK45')
    D, Dp = sol.y[0, -1], sol.y[1, -1]
    return float(a_end * Dp / D)
    # check: EdS Omega_m=1 -> D ~ a exactly so f=1 at all z (integrand reduces to D''+ (3/a) D' -3/(2a^2) D=0,
    #   D=a is the growing solution). LCDM Omega_m=0.3, z=0 -> f ~ 0.51 ~ Omega_m(0)^0.55.


def cmb_angular_power_spectrum_cl(l_multipole, A_s, n_s, eta0_minus_etastar, k_pivot=0.05):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Physics']
    function: "CMB temperature C_l from the Sachs-Wolfe line-of-sight integral C_l = (4 pi/9) integral (dk/k) P_R(k) j_l(k*Delta_eta)^2 with primordial spectrum P_R(k)=A_s (k/k_pivot)^{n_s-1} and SW transfer Delta_l=(1/3) j_l(k*Delta_eta). The k-integral is done numerically (scipy.integrate.quad); the function returns l(l+1)C_l/(2 pi)."
    y_as_x: ['sachs_wolfe_effect']
    :param l_multipole: "Multipole l (integer)"
    :param A_s: "Primordial scalar amplitude A_s (dimensionless, ~2e-9)"
    :param n_s: "Scalar spectral index"
    :param eta0_minus_etastar: "Comoving distance to last scattering eta0 - eta_* (same length units as 1/k_pivot)"
    :param k_pivot: "Pivot wavenumber k0 (default 0.05, units inverse of eta0_minus_etastar)"
    :return: "l(l+1)C_l/(2 pi) (dimensionless)"
    '''
    from scipy import special
    l = int(l_multipole)
    deta = float(eta0_minus_etastar)
    # substitute x = k*Delta_eta (dk/k = dx/x); j_l(x)^2 has support x ~ l .. few*l.
    # P_R(k)/k dk = A_s (k/k0)^{n_s-1} dx/x with k = x/Delta_eta. Factor A_s OUT of the
    # quadrature so the integrand is O(1) (else A_s~1e-9 sits below quad's epsabs and the
    # adaptive rule terminates prematurely with garbage).
    kp_deta = k_pivot * deta  # so (k/k0) = x / kp_deta

    def shape(x):
        jl = special.spherical_jn(l, x)
        return (x / kp_deta)**(n_s - 1.0) * jl * jl / x

    x_lo = 1e-8
    x_hi = max(200.0, 30.0 * (l + 1))
    val, _ = integrate.quad(shape, x_lo, x_hi, limit=600)
    C_l = (4.0 * np.pi / 9.0) * A_s * val
    return float(l * (l + 1) * C_l / (2.0 * np.pi))
    # check: scale-invariant n_s=1 -> integral = (4 pi A_s/9) * int_0^inf j_l(x)^2/x dx
    #   = (4 pi A_s/9) * 1/(2 l(l+1)); thus l(l+1)C_l/(2pi) = A_s/9 = const plateau, independent of l.
