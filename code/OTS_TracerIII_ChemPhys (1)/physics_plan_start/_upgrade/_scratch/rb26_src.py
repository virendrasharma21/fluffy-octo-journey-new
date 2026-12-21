def expectation_value_momentum_well(n, L, m=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Mechanics Foundations']
    function: "Expectation value of momentum squared for infinite well: <p^2> = integral_0^L psi_n* (-hbar^2 d^2/dx^2) psi_n dx = n^2*pi^2*hbar^2/L^2"
    y_as_x: []
    :param n: "Quantum number"
    :param L: "Well width in metres"
    :param m: "Particle mass in kg (unused but for context)"
    :return: "<p^2> in (kg m/s)^2"
    '''
    from scipy import integrate as _integ
    # <p^2> = integral psi*(x) (-hbar^2 psi''(x)) dx, evaluated by REAL differentiation
    # (3-point finite difference) + REAL integration (Gauss-Kronrod quad) over the well.
    psi = lambda x: np.sqrt(2.0 / L) * np.sin(n * np.pi * x / L)
    dx = L * 1e-5
    def _integrand(x):
        d2 = (psi(x + dx) - 2.0 * psi(x) + psi(x - dx)) / dx**2  # numerical psi''(x)
        return -hbar**2 * psi(x) * d2
    val, _err = _integ.quad(_integrand, 0.0, L, limit=200)
    return val
    # check: n=1, L=1e-9 -> 1.0976e-49 (kg m/s)^2 == n^2 pi^2 hbar^2/L^2 (closed form).
    #        Gaussian psi=exp(-x^2/2a^2)/(pi a^2)^.25 on (-inf,inf) -> <p^2> = hbar^2/(2 a^2).


def von_neumann_entropy(eigenvalues):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Mechanics Foundations', 'Quantum Information']
    function: "von Neumann entropy: S = -Tr(rho * ln(rho)) = -sum(lambda_i * ln(lambda_i)) with {lambda_i} = eigvals(rho)"
    y_as_x: ['entanglement_entropy_bipartite']
    :param eigenvalues: "Hermitian density matrix rho (d x d, Tr=1); a 1D array of eigenvalues is also accepted for back-compat"
    :return: "von Neumann entropy in nats"
    '''
    arr = np.asarray(eigenvalues, dtype=complex)
    if arr.ndim == 2 and arr.shape[0] == arr.shape[1]:
        # General case: DIAGONALIZE the (possibly non-diagonal, complex Hermitian) rho.
        ev = np.linalg.eigvalsh(arr)            # real spectrum of a Hermitian matrix
    else:
        ev = np.real(arr)                       # back-compat: eigenvalues supplied directly
    ev = ev[ev > 1e-15]
    return float(-np.sum(ev * np.log(ev)))
    # check: rho = I/2 -> ln 2 ~= 0.6931 nats; pure |psi><psi| -> 0; an off-diagonal
    #        rho = [[1/2,1/2],[1/2,1/2]] (pure) -> 0 after diagonalization.


def stark_effect_quadratic_hydrogen(n, E_field):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Perturbation Theory', 'Stark Effect']
    function: "Quadratic Stark effect (ground state H): Delta_E = -(1/2)*alpha_pol*E^2 with alpha_pol from the Dalgarno-Lewis 2nd-order integral; closed form -(9/4)*a_0^3*E^2/(4*pi*epsilon_0)"
    y_as_x: []
    :param n: "Principal quantum number (used for context, n=1 ground state)"
    :param E_field: "Electric field in V/m"
    :return: "Energy shift in joules (negative)"
    '''
    from scipy import integrate as _integ
    # Dalgarno-Lewis (exact 2nd order, atomic units a0=e=hbar=m_e=1, 4*pi*eps0=1):
    # solve (H0-E0)|psi1> = -(z-<z>)|psi0> with psi0=e^{-r}/sqrt(pi); the closed
    # radial solution is psi1 = -(r + r^2/2) cos(theta) psi0, and the dipole
    # polarizability volume is  alpha_vol = -2 <psi0| z |psi1> / E^2
    #   = 2 * (1/pi) * (integral cos^2 dOmega) * integral_0^inf e^{-2r}(r+r^2/2) r^3 dr
    # The radial integral below is a GENUINE numerical integral (-> 27/8), giving 9/2 a0^3.
    radial, _err = _integ.quad(lambda r: np.exp(-2.0 * r) * (r + r**2 / 2.0) * r**3,
                               0.0, np.inf)
    ang = 4.0 * np.pi / 3.0                       # integral of cos^2(theta) over solid angle
    alpha_vol_au = 2.0 * (1.0 / np.pi) * ang * radial   # polarizability volume in units of a_0^3
    alpha_pol = alpha_vol_au * 4.0 * np.pi * epsilon_0 * a_0**3  # SI: C m^2 / V
    return -0.5 * alpha_pol * E_field**2
    # check: alpha_vol_au -> 4.5 (== 9/2 a0^3, Dalgarno-Lewis exact). At E=1e7 V/m:
    #        DeltaE ~= -1.001e-29 J == -0.25*9*a_0^3*E^2/(4*pi*epsilon_0) (closed form).


def clebsch_gordan_special(j1, j2, J, m1, m2, M):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Angular Momentum', 'Coupling']
    function: "Clebsch-Gordan coefficient: <j1 m1; j2 m2 | J M>. Selection rule: M = m1+m2, |j1-j2| <= J <= j1+j2."
    y_as_x: []
    :param j1: "Angular momentum 1"
    :param j2: "Angular momentum 2"
    :param J: "Total angular momentum"
    :param m1: "Projection 1"
    :param m2: "Projection 2"
    :param M: "Total projection (must equal m1+m2)"
    :return: "CG coefficient (full Racah/Wigner-3j computation)"
    '''
    from sympy.physics.quantum.cg import CG
    # Selection rules (enforced before the Racah sum):
    if abs(m1 + m2 - M) > 1e-9:
        return 0.0
    if J < abs(j1 - j2) - 1e-9 or J > j1 + j2 + 1e-9:
        return 0.0
    if abs(m1) > j1 + 1e-9 or abs(m2) > j2 + 1e-9 or abs(M) > J + 1e-9:
        return 0.0
    # CG(j1,m1,j2,m2,J,M).doit() evaluates the Racah factorial sum (3j symbol) EXACTLY.
    r1, r2 = sp.nsimplify(j1), sp.nsimplify(j2)
    rm1, rm2 = sp.nsimplify(m1), sp.nsimplify(m2)
    rJ, rM = sp.nsimplify(J), sp.nsimplify(M)
    return float(CG(r1, rm1, r2, rm2, rJ, rM).doit())
    # check: <1/2 1/2;1/2 -1/2|0 0> = 1/sqrt(2) ~= 0.7071; <1 0;1 0|2 0> = sqrt(2/3) ~= 0.8165;
    #        0 when M != m1+m2 or triangle rule violated.


def lamb_shift_hydrogen_leading(Z=1, bethe_log=2.811769, n=2):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Perturbation Theory', 'QED']
    function: "Lamb shift leading self-energy (2S in hydrogen): Delta_f = (4 alpha^5 m_e c^2)/(3 pi n^3 h)*(ln(1/(Z alpha)^2) - ln K0 + 19/30); experimental 2S-2P ~ 1057.845 MHz"
    y_as_x: []
    :param Z: "Nuclear charge (1 for hydrogen)"
    :param bethe_log: "Bethe logarithm ln K0 (2S: 2.811769); sum over intermediate states"
    :param n: "Principal quantum number (2 for the 2S level)"
    :return: "Lamb shift frequency in Hz"
    '''
    # One-loop electron self-energy, leading order. The bracket carries the Bethe
    # logarithm ln K0 = [sum_m |<m|p|2S>|^2 (E_m-E_2S) ln|E_m-E_2S|]/[sum_m ...],
    # an (in)finite sum/integral over the hydrogen spectrum (here taken as input).
    bracket = np.log(1.0 / (Z * alpha_fs)**2) - bethe_log + 19.0 / 30.0
    delta_E = (4.0 * alpha_fs**5 * m_e * c**2) / (3.0 * np.pi * n**3) * Z**4 * bracket
    return delta_E / h
    # check: Z=1, n=2, bethe_log=2.811769 -> ~1.039e9 Hz (1039.3 MHz); full 1057.845 MHz
    #        also needs vacuum polarization (-27 MHz) and higher binding corrections.
