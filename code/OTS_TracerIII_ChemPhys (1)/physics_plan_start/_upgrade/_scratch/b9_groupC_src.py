def pbe_exchange_correlation(n_up, n_down, grad_n_up, grad_n_down):
    '''
    domain: ['Computational Physics']
    subdomain: ['Density Functional Theory', 'GGA']
    function: "PBE GGA exchange energy density: n*eps_x^LDA(n)*F_x(s), enhancement F_x(s)=1+kappa-kappa/(1+mu s^2/kappa) with reduced gradient s=|grad n|/(2 (3 pi^2)^(1/3) n^(4/3)), kappa=0.804, mu=0.21951. The total density gradient (grad_n_up+grad_n_down) now enters through F_x, restoring the gradient-dependent physics."
    y_as_x: []
    :param n_up: "Spin-up density in m^-3"
    :param n_down: "Spin-down density in m^-3"
    :param grad_n_up: "Magnitude of the spin-up density gradient in m^-4"
    :param grad_n_down: "Magnitude of the spin-down density gradient in m^-4"
    :return: "Exchange energy density (J/m^3)"
    '''
    n_total = n_up + n_down
    grad_n = grad_n_up + grad_n_down          # total density gradient magnitude
    # LDA (Dirac) exchange energy per particle.
    eps_x_lda = -(3.0 / 4) * (3 * n_total / np.pi) ** (1.0 / 3) * e_charge ** 2 / (4 * np.pi * epsilon_0)
    # Reduced density gradient s = |grad n| / (2 k_F n), k_F = (3 pi^2 n)^(1/3).
    kF = (3 * np.pi ** 2 * n_total) ** (1.0 / 3)
    s = grad_n / (2.0 * kF * n_total)
    kappa = 0.804
    mu = 0.21951
    F_x = 1.0 + kappa - kappa / (1.0 + mu * s ** 2 / kappa)
    return float(n_total * eps_x_lda * F_x)
    # check: grad_n=0 -> s=0 -> F_x=1 -> exact LDA (old output).
    #   s->inf -> F_x -> 1+kappa = 1.804 (saturation).


def comp_ewald_real_fn(charges, positions, L, alpha, n_real=2, k_max=6):
    '''
    domain: ['Computational Physics']
    subdomain: ['Molecular Dynamics']
    function: "Full Ewald lattice energy E = E_real + E_recip + E_self for point charges in a cubic periodic box. E_real sums erfc-screened pair interactions over periodic images; E_recip is the reciprocal-lattice Fourier sum of the structure factor; E_self removes the Gaussian self-interaction. Splits the conditionally-convergent 1/r Coulomb lattice sum into two absolutely-convergent parts."
    y_as_x: []
    :param charges: "Array of point charges q_j in coulombs, shape (N,)"
    :param positions: "Array of positions r_j in metres, shape (N,3), inside the cubic box of side L"
    :param L: "Cubic box edge length in metres"
    :param alpha: "Ewald splitting parameter in 1/m (large alpha -> short real-space, long reciprocal)"
    :param n_real: "Half-width of the real-space periodic-image sum (images in [-n_real..n_real]^3)"
    :param k_max: "Half-width of the reciprocal-lattice sum (m in [-k_max..k_max]^3, excluding 0)"
    :return: "Total electrostatic energy of the periodic system in joules"
    '''
    from scipy.special import erfc as _erfc
    from itertools import product
    q = np.asarray(charges, dtype=float)
    r = np.asarray(positions, dtype=float)
    N = len(q)
    V = L ** 3
    pref = 1.0 / (4.0 * np.pi * epsilon_0)

    # --- Real-space sum: (1/2) sum'_{n,i,j} q_i q_j erfc(alpha|r_ij + nL|)/|...| ---
    E_real = 0.0
    rng = range(-n_real, n_real + 1)
    for nx, ny, nz in product(rng, rng, rng):
        shift = np.array([nx, ny, nz]) * L
        for i in range(N):
            for j in range(N):
                if nx == 0 and ny == 0 and nz == 0 and i == j:
                    continue
                d = np.linalg.norm(r[i] - r[j] + shift)
                E_real += q[i] * q[j] * _erfc(alpha * d) / d
    E_real *= 0.5 * pref

    # --- Reciprocal-space sum: (1/(2 eps0 V)) sum_{k!=0} exp(-k^2/4a^2)/k^2 |S(k)|^2 ---
    E_recip = 0.0
    two_pi_L = 2.0 * np.pi / L
    krange = range(-k_max, k_max + 1)
    for mx, my, mz in product(krange, krange, krange):
        if mx == 0 and my == 0 and mz == 0:
            continue
        kvec = two_pi_L * np.array([mx, my, mz])
        k2 = kvec.dot(kvec)
        S = np.sum(q * np.exp(1j * (r @ kvec)))
        E_recip += np.exp(-k2 / (4.0 * alpha ** 2)) / k2 * (S.real ** 2 + S.imag ** 2)
    E_recip *= 1.0 / (2.0 * epsilon_0 * V)

    # --- Self-energy correction ---
    E_self = -alpha / (4.0 * np.pi ** 1.5 * epsilon_0) * np.sum(q ** 2)

    return float(E_real + E_recip + E_self)
    # check: +e,-e in cubic box L=1nm: total energy independent of alpha (+/-30% -> <1%).
    #   Self-dual convergence to Madelung-type lattice energy.
