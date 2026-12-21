def stat_mech_entropy_microcanonical(hamiltonian, N_dof, E, delta_E, bounds):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Ensembles', 'Microcanonical']
    function: "S = k_B*ln(omega(E)*delta_E) where omega is density of states"
    y_as_x: ['boltzmann_entropy']
    :param hamiltonian: "Hamiltonian H(z) over the flat phase-space vector z (callable)"
    :param N_dof: "Number of phase-space coordinates integrated (len of z)"
    :param E: "Energy at which the shell entropy is evaluated, in J"
    :param delta_E: "Energy shell width in J"
    :param bounds: "Sequence of (lo, hi) integration limits, one per phase-space coordinate"
    :return: "Entropy in J/K"
    '''
    # Honest microcanonical entropy: the value-bearing object is the density of
    # states omega(E) = dSigma/dE, with Sigma(E) the phase-space VOLUME
    #   Sigma(E) = integral_{H(z) <= E} d^{N_dof} z   (the n-fold phase-space integral).
    # Integrating the sharp indicator Theta(E-H) converges slowly (jump at H=E),
    # so we integrate the CONTINUOUS ramp A(E) = integral (E - H(z))_+ d^{N_dof}z.
    # By construction A'(E) = Sigma(E) and A''(E) = omega(E); evaluating A at
    # E, E+/-h and taking the centred 2nd derivative gives omega(E) accurately.
    # Then S = k_B * ln(omega * delta_E).
    bounds = [tuple(b) for b in bounds]
    if len(bounds) != int(N_dof):
        raise ValueError("len(bounds) must equal N_dof")

    def ramp_integral(Ec):
        def integrand(*z):
            d = Ec - hamiltonian(np.asarray(z, dtype=float))
            return d if d > 0.0 else 0.0
        val, _ = integrate.nquad(integrand, bounds,
                                 opts={"epsabs": 1e-9, "epsrel": 1e-6, "limit": 80})
        return val

    # A modest step (a few % of E) keeps the 2nd-difference well conditioned
    # (the h^2 denominator otherwise amplifies quadrature noise) while leaving
    # truncation error far below the verification tolerances.
    h = abs(E) * 5e-2 if E != 0.0 else 5e-2
    A_p, A_0, A_m = ramp_integral(E + h), ramp_integral(E), ramp_integral(E - h)
    omega = (A_p - 2.0 * A_0 + A_m) / (h * h)          # A''(E) = dSigma/dE = omega(E)
    return float(k_B * np.log(omega * delta_E))
    # check: 2 free particles in 1D, H=(p1^2+p2^2)/(2m). Region H<=E is a disc of
    # radius R=sqrt(2mE); phase-space volume Sigma(E)=pi*R^2=pi*2*m*E (linear in E)
    # so omega=dSigma/dE=2*pi*m (constant). With m=1 -> omega=2*pi; for delta_E=1e-3
    # S = k_B*ln(2*pi*1e-3) ~ -6.9997e-23 J/K.
    # cross-check (large-N analytic limit): ideal monatomic gas
    # Sigma(E) ~ V^N (2 pi m E)^{3N/2}/Gamma(3N/2+1) reproduces Sackur-Tetrode
    # S/(N k_B) = ln[(V/N)(4 pi m E/(3 N h^2))^{3/2}] + 5/2.
