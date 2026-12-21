def sm_einstein_solid_energy(T, theta_E, N):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics']
    function: "U = 3N*hbar*omega*(1/2+1/(exp(hbar*omega/kT)-1))"
    y_as_x: ['einstein_model_heat_capacity']
    :param T: "Temperature"
    :param theta_E: "Einstein temperature"
    :param N: "Atoms"
    :return: "Energy J"
    """
    # Honest thermodynamics: U = -d(ln Z)/d_beta for the 3N-mode Einstein solid.
    # Each of the 3N independent quantum harmonic oscillators has
    #   Z_1 = 1/(2 sinh(beta hbar omega / 2)),  ln Z = -3N ln(2 sinh(beta hbar omega/2)).
    # We differentiate ln Z w.r.t. beta SYMBOLICALLY (sympy) rather than emitting the
    # Bose-occupation closed form, then substitute beta = 1/(k_B T).
    # Einstein temperature defines the mode frequency: hbar*omega = k_B*theta_E.
    beta = sp.Symbol('beta', positive=True)
    hb_omega = k_B * float(theta_E)          # = hbar*omega  (since theta_E = hbar*omega/k_B)
    lnZ = -3 * sp.Integer(1) * sp.log(2 * sp.sinh(beta * hb_omega / 2))  # per oscillator block (N factored below)
    U_per_N = -sp.diff(lnZ, beta)            # internal energy of 3 modes (one atom)
    beta_val = 1.0 / (k_B * float(T))
    U = float(N) * float(U_per_N.subs(beta, beta_val))
    return U
    # check: theta_E=300, T=300, N=1 ->
    #   x = 300/300 = 1; U = 3*k_B*300*(0.5 + 1/(e^1 - 1))
    #     = 3*1.380649e-23*300*(0.5+0.581977) = 1.3447e-20 J.
    #   Symbolic -d(lnZ)/dbeta = 3N*hb_omega*(1/2 + 1/(exp(beta*hb_omega)-1)) reproduces this.
    # cross-check (Dulong-Petit, high T): theta_E=10, T=1e6, N=1 -> U -> 3 N k_B T = 4.142e-17 J.
    # cross-check (zero-point, low T): theta_E=300, T=1 -> U -> 3N k_B theta_E/2 = 6.213e-21 J.
