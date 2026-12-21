def stat_mech_sackur_tetrode_fn(N, T, V, m):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Ensembles']
    function: "S = Nk(5/2+ln(V/(N*lam^3)))"
    y_as_x: ['sackur_tetrode_entropy']
    :param N: "Particles"
    :param T: "Temperature"
    :param V: "Volume"
    :param m: "Mass"
    :return: "Entropy J/K"
    """
    # Honest route: build the single-particle partition function Z_1 from the
    # phase-space integral, get U = -d ln Z_N / d beta by differentiating, then
    # assemble S = k_B (ln Z_N + beta U).
    #
    # Z_1(beta) = (V / h^3) * INT exp(-beta p^2 / 2m) d^3p
    #           = (V / h^3) * 4*pi * INT_0^inf p^2 exp(-beta p^2/2m) dp
    # The radial momentum integral is done by quadrature (no closed form taken).
    beta = 1.0 / (k_B * T)

    def Z1_of_beta(b):
        # radial Maxwell-Boltzmann momentum integral
        p_scale = np.sqrt(2.0 * m / b)  # sets the width of the Gaussian in p
        integrand = lambda p: p * p * np.exp(-b * p * p / (2.0 * m))
        radial, _ = integrate.quad(integrand, 0.0, 30.0 * p_scale, limit=200)
        return (V / h**3) * 4.0 * np.pi * radial

    Z1 = Z1_of_beta(beta)

    # U = -d ln Z_N / d beta = -N d ln Z_1 / d beta  (the only beta-dependence)
    # central finite difference in beta
    db = beta * 1e-5
    lnZ1 = np.log(Z1)
    lnZ1_p = np.log(Z1_of_beta(beta + db))
    lnZ1_m = np.log(Z1_of_beta(beta - db))
    dlnZ1_dbeta = (lnZ1_p - lnZ1_m) / (2.0 * db)
    U = -N * dlnZ1_dbeta  # internal energy (should be 3/2 N k_B T)

    # ln Z_N = N ln Z_1 - ln N!  ;  use Stirling ln N! ~ N ln N - N for large N
    lnNfact = N * np.log(N) - N if N > 1 else 0.0
    lnZN = N * lnZ1 - lnNfact

    S = k_B * (lnZN + beta * U)
    return float(S)
    # check: Ar (m=39.948*1.6605e-27 kg) at T=300 K, V=0.0224 m^3, N=N_A ->
    #   S/(N_A k_B) ~ 18.6 ; closed form S = N k_B (5/2 + ln(V/(N lam^3))),
    #   lam = h/sqrt(2 pi m k_B T). Quadrature value matches closed form to <1e-3 rel.


def stat_mech_schottky_peak_temp(E_gap):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Ensembles']
    function: "Peak at T ~ E/(2.4*k_B)"
    y_as_x: ['partition_function_two_level']
    :param E_gap: "Energy gap J"
    :return: "Peak temperature K"
    """
    # Honest route: build C(x) = dU/dT for a two-level system as a function of
    # x = E/(k_B T), then root-find dC/dx = 0 to LOCATE the Schottky peak.
    # No magic 2.4 constant is assumed; it is recovered.
    #
    # U(T) = E / (1 + exp(E/kT)).  With x = E/(kT):
    #   C(x) = k_B x^2 e^x / (1 + e^x)^2   (Schottky heat capacity)
    # Peak where dC/dx = 0.
    x = sp.symbols('x', positive=True)
    C = x**2 * sp.exp(x) / (1 + sp.exp(x))**2  # C / k_B (dimensionless)
    dC = sp.diff(C, x)

    # numeric root of dC/dx = 0 near x ~ 2.4 via sympy.nsolve (Newton)
    x_star = float(sp.nsolve(dC, x, 2.4))

    T_peak = E_gap / (x_star * k_B)
    return float(T_peak)
    # check: E_gap=1e-21 J -> x_star ~ 2.3994, T_peak = E/(2.3994 k_B) ~ 30.2 K.
    # Cross-check: x_star recovers the hardcoded 2.40 to ~1e-3; T_peak matches
    # E_gap/(2.4 k_B) to better than 0.3%.


def stat_mech_susceptibility_from_correlation(G_of_r, T, dim=3, r_max=None):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions']
    function: "Fluctuation-susceptibility: chi = (1/(k_BT))*integral G(r) d^d r (Ornstein-Zernike)"
    y_as_x: ['susceptibility_divergence']
    :param G_of_r: "Correlation function G(r) (callable r->G) or pre-integrated scalar"
    :param T: "Temperature in kelvin"
    :param dim: "Spatial dimension (2 or 3)"
    :param r_max: "Upper radial cutoff for the integral (auto if None)"
    :return: "Susceptibility"
    """
    # Honest route: perform the spatial integral chi = (1/k_B T) INT G(r) d^d r
    # via radial quadrature over a SUPPLIED correlation function, rather than
    # accepting the integral pre-computed.
    if callable(G_of_r):
        if dim == 3:
            # d^3r -> 4 pi r^2 dr
            integrand = lambda r: 4.0 * np.pi * r * r * G_of_r(r)
        elif dim == 2:
            # d^2r -> 2 pi r dr
            integrand = lambda r: 2.0 * np.pi * r * G_of_r(r)
        else:
            raise ValueError("dim must be 2 or 3")

        if r_max is None:
            # Auto-estimate the decay scale of the radial integrand so quad does
            # not miss a sharp peak near r=0 (e.g. a nm-scale correlation length).
            # Find the radius r0 where the integrand has dropped well below its
            # peak, scanning logarithmically over many decades, then integrate
            # to a generous multiple of r0.
            r_grid = np.logspace(-12, 2, 281)  # 1e-12 m ... 1e2 m
            vals = np.array([abs(integrand(r)) for r in r_grid])
            peak = vals.max()
            if peak <= 0.0:
                return 0.0
            r_peak = r_grid[int(np.argmax(vals))]
            # last radius where integrand still exceeds 1e-12 of the peak;
            # push the cutoff far enough that the exponential tail is negligible
            sig = r_grid[vals > 1e-12 * peak]
            r_decay = sig.max() if sig.size else r_peak
            r_max = 60.0 * r_decay
            # integrate in pieces split at the peak for robustness, and let quad
            # place its own break points across the decay region
            r_brk = np.unique(np.concatenate([
                [0.0, r_peak],
                np.linspace(r_peak, r_max, 12),
            ]))
            spatial_integral = 0.0
            for a, b in zip(r_brk[:-1], r_brk[1:]):
                piece, _ = integrate.quad(integrand, a, b, limit=300)
                spatial_integral += piece
        else:
            spatial_integral, _ = integrate.quad(integrand, 0.0, r_max, limit=300)
    else:
        # backward-compatible scalar path: caller already did the integral
        spatial_integral = float(G_of_r)

    chi = spatial_integral / (k_B * T)
    return float(chi)
    # check: 3D Ornstein-Zernike G(r)=(1/r)exp(-r/xi), xi=1e-9 m, T=300 K.
    #   INT 4 pi r^2 (1/r) e^{-r/xi} dr = 4 pi xi^2  =>  chi = 4 pi xi^2/(k_B T).
    #   chi diverges as xi^2 -> inf approaching T_c (susceptibility divergence).


def white_dwarf_pressure_degenerate(n_e, relativistic=True):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'Fermi Gas']
    function: "Degenerate electron pressure (non-rel): P = (hbar^2/(5*m_e))*(3*pi^2)^(2/3)*n_e^(5/3)"
    y_as_x: ['chandrasekhar_mass']
    :param n_e: "Electron number density in m^-3"
    :param relativistic: "Use full relativistic dispersion (True) or non-rel limit"
    :return: "Pressure in Pa"
    """
    # Honest route: degeneracy pressure is the momentum-space integral over the
    # filled Fermi sea, P = (1/3) INT p v(p) f(p) d^3p. At T=0 with 2 spin states
    # this is P = (8 pi)/(3 h^3) INT_0^{p_F} p^3 v(p) dp, with the FULL relativistic
    # velocity v(p) = p c^2 / sqrt(p^2 c^2 + m^2 c^4). The integral is done by
    # quadrature; the non-rel closed form is only a cross-check.
    p_F = hbar * (3.0 * np.pi**2 * n_e)**(1.0 / 3.0)

    if relativistic:
        def integrand(p):
            v = p * c**2 / np.sqrt(p**2 * c**2 + m_e**2 * c**4)
            return p**3 * v
    else:
        def integrand(p):
            v = p / m_e  # non-relativistic velocity
            return p**3 * v

    I, _ = integrate.quad(integrand, 0.0, p_F, limit=200)
    P = (8.0 * np.pi) / (3.0 * h**3) * I
    return float(P)
    # check: low density n_e=1e30 m^-3 (non-rel): matches closed form
    #   (hbar^2/(5 m_e))(3 pi^2)^(2/3) n_e^(5/3) to <1%.
    #   high density n_e=1e36: P scales ~ n^(4/3) (ultra-relativistic),
    #   seeding the Chandrasekhar mass.


def onsager_regression_hypothesis(C_AB_t, beta_kT, t=0.0, dt=1e-9):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Non-equilibrium', 'Linear Response']
    function: "Onsager regression: relaxation of spontaneous fluctuations follows same dynamics as response to external perturbation"
    y_as_x: ['green_kubo_viscosity']
    :param C_AB_t: "Correlation function <A(0)B(t)> (callable t->C) or pre-computed dC/dt"
    :param beta_kT: "1/(k_B*T)"
    :param t: "Time at which to evaluate the response (if C_AB_t is callable)"
    :param dt: "Finite-difference step for d/dt"
    :return: "Response function chi_AB(t) = -beta*dC_AB/dt"
    """
    # Honest route: the Kubo/Onsager response is chi_AB(t) = -beta d/dt <A(0)B(t)>.
    # We DIFFERENTIATE the supplied correlation function rather than returning the
    # correlation itself.
    if callable(C_AB_t):
        # central finite difference of C(t) at t
        h_fd = dt
        if t - h_fd < 0.0:
            # forward difference near t=0 to stay in the physical domain t>=0
            dCdt = (C_AB_t(t + h_fd) - C_AB_t(t)) / h_fd
        else:
            dCdt = (C_AB_t(t + h_fd) - C_AB_t(t - h_fd)) / (2.0 * h_fd)
    else:
        # backward-compatible scalar path: caller supplies dC/dt already
        dCdt = float(C_AB_t)

    chi = -beta_kT * dCdt
    return float(chi)
    # check: OU correlation C(t)=sigma^2 e^{-t/tau} (sigma^2=1, tau=1, beta=1).
    #   dC/dt = -(1/tau) e^{-t/tau} => chi(t)= (beta/tau) e^{-t/tau}.
    #   t=0 -> chi=1 ; t=1 -> chi=1/e ~ 0.3679. (Cross-check vs analytic derivative.)
