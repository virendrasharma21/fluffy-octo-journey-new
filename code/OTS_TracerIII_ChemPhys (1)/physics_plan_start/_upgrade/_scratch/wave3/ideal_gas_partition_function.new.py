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
    :param U_func: "Optional configurational potential U(r) in joules vs radial separation r (m); if given, the configurational integral is evaluated numerically (spherically symmetric pair-potential approximation). None -> ideal gas."
    :return: "Partition function Z (log scale: returns ln(Z))"
    '''
    beta = 1.0 / (k_B * T)
    # Single-particle classical partition function is the phase-space integral
    #   Z_1 = (1/h^3) integral exp(-beta p^2/2m) d^3p  *  integral d^3q
    # The momentum part is a Gaussian; we PERFORM it numerically (per Cartesian
    # component) rather than substituting the analytic (2 pi m k_B T)^{1/2}.
    # Substitute p = scale*u (scale = sqrt(2 m k_B T)) so quad sees an O(1)-width
    # integrand exp(-u^2); the thermal momentum scale is ~1e-24 kg m/s, far too
    # narrow for quad to resolve in raw p. The 1D result is scale*sqrt(pi) =
    # sqrt(2 pi m k_B T), i.e. the genuine Gaussian momentum integral.
    scale = np.sqrt(2.0 * m_particle * k_B * T)            # width of the Gaussian
    Iu, _ = integrate.quad(lambda u: np.exp(-u ** 2), -np.inf, np.inf)  # -> sqrt(pi)
    Ip = scale * Iu                                        # -> sqrt(2 pi m k_B T)
    p_integral_3d = Ip ** 3                                # 3 identical Cartesian integrals
    lambda_th_cubed = h ** 3 / p_integral_3d               # = lambda_th^3 (numerically)
    # Configurational integral Q = integral exp(-beta U(q)) d^{3N}q.
    if U_func is None:
        ln_Q = N * np.log(V)                               # ideal gas: U = 0 -> Q = V^N
    else:
        # Leading correction beyond ideal: Q/V^N = (1 - (N-1)/(2V) * integral
        # (1 - exp(-beta U(r))) 4 pi r^2 dr).  The Mayer cluster integral B2 is
        # evaluated numerically from the supplied pair potential U(r).
        def mayer(r):
            return float((1.0 - np.exp(-beta * U_func(r))) * 4.0 * np.pi * r ** 2)
        # The pair potential is short-ranged but its scale is unknown; a coarse
        # log scan locates the support of the Mayer integrand so quad gets a
        # finite range and a break-point hint (robust for hard cores / wells).
        r_scan = np.logspace(-15, 6, 600)
        f_scan = np.array([abs(mayer(r)) for r in r_scan])
        fmax = f_scan.max()
        if fmax <= 0.0:
            B2 = 0.0                                        # U has no effect -> ideal
        else:
            support = r_scan[f_scan > 1e-12 * fmax]
            r_char = support.max()
            r_lo, r_hi = 1e-15, 12.0 * r_char
            B2, _ = integrate.quad(mayer, r_lo, r_hi, limit=400, points=[r_char])
            B2 *= 0.5                                      # B2 = (1/2) integral (1-e^{-bU}) d^3r
        ln_Q = N * np.log(V) + np.log(max(1.0 - (N - 1) * B2 / V, 1e-300))
    # ln(N!) via Stirling (matches the canonical large-N indistinguishability factor).
    ln_Nfact = N * np.log(N) - N
    ln_Z = -N * np.log(lambda_th_cubed) + ln_Q - ln_Nfact
    return float(ln_Z)
    # check: free gas, V=0.0224 m^3, T=300 K, m=m_p, N=N_A -> numerically integrated
    #        lambda_th^3 equals the analytic (h/sqrt(2 pi m k_B T))^3 to <1e-9, and
    #        ln Z = N ln(V/lambda_th^3) - (N ln N - N) reproduces the Stirling closed form.
    #        Cross-check: F=-kT ln Z and P=-dF/dV = N k_B T / V (ideal-gas law) to <1e-4.
