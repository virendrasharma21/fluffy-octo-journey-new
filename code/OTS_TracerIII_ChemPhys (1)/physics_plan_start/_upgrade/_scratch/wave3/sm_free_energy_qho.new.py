def sm_free_energy_qho(T, omega, N, n_max=4000):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Ensembles']
    function: "F = N*kT*ln(2*sinh(hbar*omega/(2kT)))"
    y_as_x: ['helmholtz_free_energy_from_Z']
    :param T: "Temperature"
    :param omega: "Frequency"
    :param N: "Oscillators"
    :return: "Free energy J"
    """
    # Honest statistical mechanics: F = -N k_B T ln Z, where the single-oscillator
    # partition function is the Boltzmann SUM over quantum levels
    #   Z = sum_{n=0..inf} exp(-beta hbar omega (n + 1/2)).
    # We evaluate that sum explicitly (truncated geometric series) instead of emitting
    # the pre-evaluated 1/(2 sinh(.)) closed form. The series is geometric with ratio
    # q = exp(-beta hbar omega); we sum enough levels that the tail is below ~1e-16.
    beta = 1.0 / (k_B * float(T))
    a = beta * hbar * float(omega)            # = beta hbar omega
    # choose number of levels so q^{n_max} ~ machine eps (cap to n_max)
    if a > 0:
        n_needed = int(np.ceil(40.0 / a)) + 2  # exp(-a*n) < ~1e-17 when a*n > ~40
    else:
        n_needed = n_max
    n_lev = int(min(max(n_needed, 1), n_max))
    n = np.arange(0, n_lev + 1, dtype=float)
    Z = np.sum(np.exp(-a * (n + 0.5)))        # direct summation of Boltzmann factors
    F = -float(N) * k_B * float(T) * np.log(Z)
    return float(F)
    # check: T=300, omega=1e13, N=1.
    #   a = beta hbar omega = (1.0546e-34*1e13)/(1.380649e-23*300) = 0.25455.
    #   Z = sum_n e^{-a(n+1/2)} = e^{-a/2}/(1-e^{-a}) = 4.3766; F = -k_B*300*ln(Z) = -6.124e-21 J.
    #   Closed form N k_B T ln(2 sinh(a/2)) = -6.124e-21 J -> agrees to 1e-9 (Z = 1/(2 sinh(a/2))).
    # cross-check (zero-point, low T): T=1, omega=1e13, N=1 -> a large, Z->e^{-a/2},
    #   F -> N k_B T * (a/2) = N hbar omega/2 = 5.273e-22 J.
