def renormalization_group_flow(beta_callable, g0, l_max, n=500):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Renormalization Group']
    function: "RG flow: dg/d(ln b) = beta(g). Fixed point at beta(g*) = 0."
    y_as_x: ['rg_beta_function_phi4']
    :param beta_callable: "Beta function beta(g) as a callable taking coupling g"
    :param g0: "Initial coupling constant g(0)"
    :param l_max: "Maximum RG 'time' l = ln(b) to integrate to"
    :param n: "Number of output sample points along the flow"
    :return: "Dict with flow trajectory l, g(l), fixed points g*, and critical exponents d(beta)/dg|_{g*}"
    '''
    import numpy as np
    from scipy import integrate, optimize
    # Real calculus #1: integrate the RG flow ODE dg/dl = beta(g) from g(0)=g0.
    l_eval = np.linspace(0.0, l_max, n)
    sol = integrate.solve_ivp(
        lambda l, g: beta_callable(g[0]),
        [0.0, l_max], [float(g0)], t_eval=l_eval,
        rtol=1e-9, atol=1e-12, method='RK45',
    )
    l_arr = sol.t
    g_arr = sol.y[0]

    # Real calculus #2: locate fixed points beta(g*) = 0 by scanning beta for sign
    # changes on a grid, then bracketing each with brentq. The search window spans a
    # generous coupling range (not just the visited trajectory, which may flow to 0
    # while a relevant/unstable fixed point sits further out, e.g. Wilson-Fisher).
    span = max(abs(float(g0)), float(np.max(np.abs(g_arr))), 1.0)
    g_lo = min(0.0, float(np.min(g_arr))) - 10.0 * span
    g_hi = max(float(np.max(g_arr)), float(g0), 1.0) + 10.0 * span
    grid = np.linspace(g_lo, g_hi, 8001)
    bvals = np.array([beta_callable(gg) for gg in grid])
    fixed_points = []
    for i in range(len(grid) - 1):
        b1, b2 = bvals[i], bvals[i + 1]
        if np.isfinite(b1) and np.isfinite(b2) and b1 * b2 < 0.0:
            root = optimize.brentq(beta_callable, grid[i], grid[i + 1], xtol=1e-12)
            if not any(abs(root - r) < 1e-6 for r in fixed_points):
                fixed_points.append(float(root))
        elif abs(b1) < 1e-12 and not any(abs(grid[i] - r) < 1e-6 for r in fixed_points):
            fixed_points.append(float(grid[i]))
    fixed_points.sort()

    # Real calculus #3: critical exponent y* = d(beta)/dg|_{g*} via central finite difference
    # (the RG eigenvalue: y>0 relevant/unstable, y<0 irrelevant/stable direction).
    eigenvalues = []
    for gs in fixed_points:
        hstep = 1e-6 * max(1.0, abs(gs))
        deriv = (beta_callable(gs + hstep) - beta_callable(gs - hstep)) / (2.0 * hstep)
        eigenvalues.append(float(deriv))

    return {
        "l": l_arr.tolist(),
        "g": g_arr.tolist(),
        "g_final": float(g_arr[-1]),
        "fixed_points": fixed_points,
        "critical_exponents": eigenvalues,
    }
    # check: phi^4 beta(g)=-0.1*g+3*g^2/(16*pi^2), eps=0.1.
    #   Wilson-Fisher fixed point g* = 16*pi^2*eps/3 ~= 5.2638 with eigenvalue
    #   d(beta)/dg|_{g*} = +eps = +0.1 (relevant/unstable); trivial point g*=0 has slope -eps=-0.1.
    #   Flow from g0=1 (below g*) therefore runs DOWN to g=0; starting above g* it runs away.


def debye_model_low_T_heat_capacity(T, theta_D, n_atoms):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'Phonons']
    function: "Low-T Debye: C_V = (12*pi^4/5)*n*k_B*(T/Theta_D)^3"
    y_as_x: ['debye_model_heat_capacity']
    :param T: "Temperature in kelvin (T << Theta_D)"
    :param theta_D: "Debye temperature in kelvin"
    :param n_atoms: "Number density of atoms in m^-3"
    :return: "Heat capacity per unit volume in J/(m^3 K)"
    '''
    import numpy as np
    from scipy import integrate
    # Real calculus: evaluate the full Debye integral instead of its low-T limit.
    # C_V = 9 n k_B (T/Theta_D)^3 * integral_0^{x_D} x^4 e^x / (e^x - 1)^2 dx, x_D = Theta_D/T.
    x_D = theta_D / T

    def _integrand(x):
        # x^4 e^x / (e^x - 1)^2.  Multiply top & bottom by e^{-x} to get the
        # overflow-free form  x^4 e^{-x} / (1 - e^{-x})^2 (-> x^4 e^{-x} for large x).
        # x->0 limit handled explicitly (integrand -> x^2).
        if x < 1e-8:
            return x * x
        em = np.exp(-x)
        one_m = -np.expm1(-x)   # = 1 - e^{-x}, accurate for small x
        return x**4 * em / (one_m * one_m)

    # The integrand ~ x^4 e^{-x} is utterly negligible beyond x ~ 50, so cap the upper
    # limit to keep quad's adaptive sampling on the peak (prevents it from missing the
    # peak and returning ~0 when x_D is enormous, i.e. the T->0 / low-T regime).
    x_top = min(x_D, 60.0)
    integral, _ = integrate.quad(_integrand, 0.0, x_top, limit=200)
    return 9.0 * n_atoms * k_B * (T / theta_D)**3 * integral
    # check: copper Theta_D=428 K. Low-T (T=10 K) -> within ~0.3% of (12*pi^4/5)*n*k_B*(T/Theta)^3.
    #   High-T (T=4280 K, x_D=0.1) -> C_V -> 3 n k_B (Dulong-Petit), ~3.51e6 J/(m^3 K) for Cu.
    #   Limiting integral (x_D>=60 ~ "infinity") = 4*pi^4/15 = 25.97586 (zeta-integral limit).


def stefan_boltzmann_from_partition(T):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'Photon Gas']
    function: "Stefan-Boltzmann from photon gas: u = (pi^2*k_B^4*T^4)/(15*hbar^3*c^3) = a_rad*T^4"
    y_as_x: ['stefan_boltzmann_power']
    :param T: "Temperature in kelvin"
    :return: "Energy density in J/m^3"
    '''
    import numpy as np
    from scipy import integrate
    # Real calculus: perform the defining Planck frequency integral rather than baking in pi^2/15.
    # u = integral_0^inf [hbar*omega^3/(pi^2 c^3)] / (exp(hbar*omega/kT) - 1) d(omega)
    #   = (k_B^4 T^4)/(pi^2 hbar^3 c^3) * integral_0^inf x^3/(e^x - 1) dx,  x = hbar*omega/(k_B T).
    def _integrand(x):
        if x < 1e-8:
            return x * x  # x^3/(e^x-1) -> x^2 as x->0
        # overflow-free form: x^3/(e^x-1) = x^3 e^{-x}/(1 - e^{-x})
        return x**3 * np.exp(-x) / (-np.expm1(-x))

    dimensionless, _ = integrate.quad(_integrand, 0.0, np.inf, limit=200)
    prefactor = k_B**4 * T**4 / (np.pi**2 * hbar**3 * c**3)
    return prefactor * dimensionless
    # check: integral_0^inf x^3/(e^x-1) dx = pi^4/15 = 6.493939; so u = a_rad*T^4 with
    #   a_rad = 4*sigma_SB/c = 7.5657e-16 J/m^3/K^4. T=300 K -> u ~= 6.13e-6 J/m^3.


def stratonovich_correction(g_diffusion, x=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Stochastic Processes', 'Stochastic Calculus']
    function: "Stratonovich to Ito: f_Ito = f_Strat + (1/2)*g*dg/dx (noise-induced drift)"
    y_as_x: ['ito_stochastic_integral']
    :param g_diffusion: "Diffusion function g(x) as a callable (or, legacy, a scalar g value)"
    :param x: "State point x at which to evaluate the correction (required when g_diffusion is callable)"
    :return: "Noise-induced (spurious) drift correction (1/2)*g(x)*g'(x)"
    '''
    import numpy as np
    # Real calculus: differentiate the diffusion function g(x) to get the spurious drift.
    if callable(g_diffusion):
        if x is None:
            raise ValueError("x is required when g_diffusion is a callable g(x)")
        gx = float(g_diffusion(x))
        # central finite difference for g'(x), step scaled to x
        hstep = 1e-6 * max(1.0, abs(x))
        gprime = (float(g_diffusion(x + hstep)) - float(g_diffusion(x - hstep))) / (2.0 * hstep)
        return 0.5 * gx * gprime
    # Legacy fallback: g_diffusion scalar, x interpreted as the precomputed dg/dx.
    return 0.5 * float(g_diffusion) * float(x)
    # check: g(x)=x^2 at x=3 -> g'(x)=2x=6, correction=0.5*9*6=27.0.
    #   multiplicative noise g(x)=0.4*x at x=5 -> g'=0.4, correction=0.5*2.0*0.4=0.4.


def ideal_gas_partition_function(V, T, m_particle, N, U_func=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Classical Gases']
    function: "Ideal gas canonical Z: Z = (V/lambda_th^3)^N / N! where lambda_th = h/sqrt(2*pi*m*k_B*T)"
    y_as_x: ['helmholtz_free_energy_from_Z']
    :param V: "Volume in m^3"
    :param T: "Temperature in kelvin"
    :param m_particle: "Particle mass in kg"
    :param N: "Number of particles"
    :param U_func: "Optional pair/total interaction energy U(r) callable (per-particle config integral); None for ideal gas"
    :return: "Partition function Z (log scale: returns ln(Z))"
    '''
    import numpy as np
    from scipy import integrate
    from scipy.special import gammaln
    beta = 1.0 / (k_B * T)
    # Real calculus: build lambda_th^{-3} from the Gaussian MOMENTUM integral rather than
    # asserting the closed form. Per axis: integral exp(-beta p^2/2m) dp = sqrt(2 pi m / beta).
    one_axis, _ = integrate.quad(lambda p: np.exp(-beta * p * p / (2.0 * m_particle)),
                                 -np.inf, np.inf)
    momentum_integral = one_axis**3                 # over d^3p
    lam_inv3 = momentum_integral / h**3             # = 1/lambda_th^3
    # Single-particle Z_1 = (V/h^3) * integral exp(-beta p^2/2m) d^3p  (free config integral = V).
    ln_Z1 = np.log(V * lam_inv3)

    if U_func is not None:
        # Real calculus: configurational integral via the second-virial route.
        # Q_2/V = integral exp(-beta U(r)) d^3r ; for a dilute gas
        #   ln Z = N ln Z1 - ln N! - N(N-1)/(2V) * B-like correction, with
        #   B2 = -(1/2) integral [exp(-beta U(r)) - 1] 4 pi r^2 dr (Mayer f-integral).
        f_int, _ = integrate.quad(
            lambda r: (np.exp(-beta * U_func(r)) - 1.0) * 4.0 * np.pi * r * r,
            0.0, np.inf, limit=200)
        B2 = -0.5 * f_int
        # ln Z = ln(Z1^N / N!) - (N^2 / V) * B2   (leading interacting correction)
        return float(N * ln_Z1 - gammaln(N + 1.0) - (N * N / V) * B2)

    # Ideal gas: ln Z = N ln Z1 - ln N!  (exact gammaln, not Stirling).
    return float(N * ln_Z1 - gammaln(N + 1.0))
    # check: free gas momentum integral one-axis = sqrt(2 pi m kT) -> lam_inv3 = 1/lambda_th^3
    #   with lambda_th = h/sqrt(2 pi m kT); ln Z matches N*ln(V/lambda_th^3) - ln N!.
    #   F=-kT ln Z gives P = -dF/dV = N k_B T / V (ideal-gas law) as cross-check.
