def stat_mech_helmholtz_ig(N, T, V, m):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Ensembles']
    function: "F = -NkT*(ln(V/(N*lam^3))+1)"
    y_as_x: ['helmholtz_free_energy_from_Z']
    :param N: "Particles"
    :param T: "Temperature K"
    :param V: "Volume m^3"
    :param m: "Mass kg"
    :return: "F in J"
    """
    import numpy as np
    from scipy import integrate

    kB = float(k_B)
    hP = float(h)
    # Single-particle partition function from the *phase-space* integral that defines Z:
    #   Z_1 = (V / h^3) * integral exp(-beta p^2 / 2m) d^3p
    #       = (V / h^3) * integral_0^inf 4 pi p^2 exp(-p^2 / (2 m kB T)) dp.
    # Non-dimensionalise with the thermal momentum p_th = sqrt(2 m kB T): p = p_th * u,
    #   integral = 4 pi p_th^3 * integral_0^inf u^2 exp(-u^2) du   (the Gaussian momentum integral).
    p_th = np.sqrt(2.0 * float(m) * kB * float(T))

    def integrand(u):
        return u * u * np.exp(-u * u)

    gauss, _ = integrate.quad(integrand, 0.0, np.inf)     # -> sqrt(pi)/4
    mom_integral = 4.0 * np.pi * p_th**3 * gauss          # -> (2 pi m kB T)^(3/2)
    Z1 = (float(V) / hP**3) * mom_integral                # = V / lambda_th^3

    # Indistinguishable particles: Z_N = Z_1^N / N!; F = -kB T ln Z_N.
    # Stirling: ln N! ~ N ln N - N  ->  F = -N kB T (ln(Z_1/N) + 1).
    F = -float(N) * kB * float(T) * (np.log(Z1 / float(N)) + 1.0)
    return float(F)
    # check: lambda^3 from the quad must equal (h/sqrt(2 pi m kB T))^3 to ~1e-12
    #   (gauss = sqrt(pi)/4 = 0.443113); N=N_A Ar (m=6.63e-26), T=300, V=0.0224 m^3
    #   -> F matches -N kB T(ln(V/(N lam^3))+1) (Sackur-Tetrode-consistent).
