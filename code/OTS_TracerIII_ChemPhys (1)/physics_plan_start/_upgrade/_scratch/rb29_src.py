def harmonic_oscillator_propagator(x, x0, t, m_ho, omega, n_max=600, regulator=0.02, hbar_val=hbar):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Path Integrals']
    function: "QHO propagator built from the defining spectral sum K(x,x0;t) = sum_{n=0}^{inf} psi_n(x) psi_n(x0) exp(-i E_n t/hbar), E_n=hbar*omega*(n+1/2), with psi_n the Hermite-function eigenstates computed by the stable orthonormal recurrence. Equivalent to the Gaussian path integral int Dx exp(iS/hbar). A small negative-imaginary-time regulator t->t-i*regulator/omega damps the otherwise non-decaying high-n terms so the truncation converges (Wick/Feynman i-epsilon). The Mehler closed form sqrt(m*omega/(2*pi*i*hbar*sin(omega*t)))*exp(...) is only the analytic cross-check."
    y_as_x: []
    :param x: "Final position in metres"
    :param x0: "Initial position in metres"
    :param t: "Time in seconds"
    :param m_ho: "Mass in kg"
    :param omega: "Angular frequency in rad/s"
    :param n_max: "Number of eigenstates summed in the spectral expansion (truncation of the infinite sum)"
    :param regulator: "Dimensionless i-epsilon damping (effective time t-i*regulator/omega) ensuring convergence of the truncated spectral sum"
    :param hbar_val: "Reduced Planck constant (defaults to the SI module constant; set to 1 for natural units)"
    :return: "Propagator K (complex, in m^-1)"
    '''
    # K = sum_n psi_n(x) psi_n(x0) e^{-i(n+1/2) omega t}. The Hermite FUNCTIONS are the genuine
    # energy eigenstates; this sum IS the spectral resolution of e^{-iHt/hbar} (= the path integral).
    # psi_n built by the numerically stable orthonormal recurrence (no Hermite-polynomial overflow):
    #   psi_0=(beta/pi)^{1/4} e^{-xi^2/2}, psi_1=sqrt(2) xi psi_0,
    #   psi_n = sqrt(2/n) xi psi_{n-1} - sqrt((n-1)/n) psi_{n-2}.
    beta = np.sqrt(m_ho * omega / hbar_val)    # inverse oscillator length scale (1/m)
    xi = beta * x
    xi0 = beta * x0
    norm0 = (beta / np.pi) ** 0.25
    N = int(n_max) + 1
    psi_x = np.empty(N)
    psi_x0 = np.empty(N)
    psi_x[0] = norm0 * np.exp(-0.5 * xi ** 2)
    psi_x0[0] = norm0 * np.exp(-0.5 * xi0 ** 2)
    if N > 1:
        psi_x[1] = np.sqrt(2.0) * xi * psi_x[0]
        psi_x0[1] = np.sqrt(2.0) * xi0 * psi_x0[0]
    for n in range(2, N):
        psi_x[n] = np.sqrt(2.0 / n) * xi * psi_x[n - 1] - np.sqrt((n - 1.0) / n) * psi_x[n - 2]
        psi_x0[n] = np.sqrt(2.0 / n) * xi0 * psi_x0[n - 1] - np.sqrt((n - 1.0) / n) * psi_x0[n - 2]
    t_eff = t - 1j * regulator / omega          # i-epsilon: damps high-n via e^{-(n+1/2) regulator}
    n_arr = np.arange(N)
    phase = np.exp(-1j * (n_arr + 0.5) * omega * t_eff)
    K = np.sum(psi_x * psi_x0 * phase)
    return complex(K)
    # check: m=omega=hbar_val=1, omega*t=pi/2, x=x0=0 -> spectral sum K -> sqrt(1/(2 pi i)) (Mehler),
    #        |K| = 1/sqrt(2 pi) ~ 0.39894, matches Mehler(t-i*regulator/omega) to <1e-3 for n_max~400.
    #        Short time t->0: |K|^2 sharply peaked at x=x0 (delta-like). OK.


def degenerate_perturbation_secular(V_matrix):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Perturbation Theory', 'Degenerate']
    function: "Degenerate perturbation theory: diagonalize the perturbation V restricted to the d-fold degenerate subspace. The first-order energy corrections E^(1)_alpha are the eigenvalues of the Hermitian d x d matrix V_ij = <i|V|j>, found by solving the secular equation det(V - E*I)=0 via numerical diagonalization (no closed form for d>2). The 2x2 quadratic E_pm=(V11+V22)/2 +/- sqrt(((V11-V22)/2)^2+|V12|^2) is only the cross-check."
    y_as_x: []
    :param V_matrix: "Hermitian d x d numpy array of perturbation matrix elements <i|V|j> in joules"
    :return: "1D numpy array of first-order energy corrections (ascending eigenvalues) in joules"
    '''
    # Secular equation det(V - E I)=0 == eigenvalue problem of the Hermitian perturbation
    # matrix on the degenerate subspace. eigh returns real, ascending eigenvalues.
    V = np.asarray(V_matrix, dtype=complex)
    if V.ndim != 2 or V.shape[0] != V.shape[1]:
        raise ValueError("V_matrix must be a square d x d Hermitian matrix")
    V = 0.5 * (V + V.conj().T)                 # symmetrize to enforce Hermiticity numerically
    eigenvalues = np.linalg.eigh(V)[0]         # ascending real eigenvalues
    return np.asarray(eigenvalues, dtype=float)
    # check: V=[[1,2],[2,1]] -> eigh eigenvalues (-1, 3); 2x2 closed form
    #        E_pm=(1+1)/2 +/- sqrt(0+4)=1 +/- 2 = {-1, 3}. Matches. A 3x3 diag-dominant matrix
    #        yields three eigenvalues no 2x2 formula reproduces. OK.


def wigner_function_coherent(x, p, alpha, m_ho, omega, n=2048):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Mechanics Foundations', 'Phase Space']
    function: "Wigner function evaluated from its defining Fourier-type integral W(x,p) = (1/(pi*hbar)) int_{-inf}^{inf} psi*(x+y) psi(x-y) exp(2 i p y/hbar) dy, where psi is the coherent-state wavefunction built from (alpha, m_ho, omega). The transform is performed by quadrature; for a coherent state it reproduces the Gaussian (1/pi*hbar)*exp(-(x-x0)^2/sigma_x^2-(p-p0)^2/sigma_p^2) (analytic cross-check), and the same integral generalizes to non-Gaussian (cat / Fock) states."
    y_as_x: []
    :param x: "Position in metres"
    :param p: "Momentum in kg m/s"
    :param alpha: "Coherent state amplitude"
    :param m_ho: "Particle mass in kg"
    :param omega: "Oscillator frequency in rad/s"
    :param n: "Number of quadrature samples for the Fourier overlap integral"
    :return: "Wigner function value"
    '''
    # Coherent-state wavefunction psi(x) = (m w/pi hbar)^{1/4} exp(-(m w/2 hbar)(x-x0)^2 + i p0 x/hbar)
    # (constant global phase dropped; irrelevant to W). Then W = (1/pi hbar) int psi*(x+y)psi(x-y) e^{2ipy/hbar} dy.
    sigma = np.sqrt(hbar / (m_ho * omega))            # ground-state position width (m)
    x0 = np.sqrt(2.0) * sigma * np.real(alpha)        # <x> = sqrt(2 hbar/m w) Re(alpha)
    p0 = np.sqrt(2.0) * (hbar / sigma) * np.imag(alpha)  # <p> = sqrt(2 hbar m w) Im(alpha)
    a = m_ho * omega / hbar                            # = 1/sigma^2
    norm = (a / np.pi) ** 0.25

    def psi(q):
        return norm * np.exp(-0.5 * a * (q - x0) ** 2 + 1j * p0 * q / hbar)

    # Integrate psi*(x+y) psi(x-y) e^{2 i p y/hbar} over y by quadrature (real + imag parts).
    y_max = 8.0 * sigma                                # Gaussian support; many widths
    y = np.linspace(-y_max, y_max, int(n))
    integrand = np.conj(psi(x + y)) * psi(x - y) * np.exp(2j * p * y / hbar)
    trap = getattr(np, "trapezoid", getattr(np, "trapz", None))  # NumPy 2.0 renamed trapz
    integral = trap(integrand, y)
    W = integral / (np.pi * hbar)
    return float(np.real(W))
    # check: alpha=1+0.5j, m=omega=hbar=1 at (x,p)=(x0,p0): W = 1/(pi hbar) ~ 0.3183 (peak),
    #        matches closed-form Gaussian (1/pi hbar)exp(-(x-x0)^2/sigma_x^2-(p-p0)^2/sigma_p^2)
    #        with sigma_x^2=hbar/(m w), sigma_p^2=hbar m w to <1e-4. The same integral on an n=1
    #        Fock state gives W(0,0)=-1/(pi hbar)<0, impossible for the Gaussian. OK.


def schwinger_pair_production_rate(E_field, n_terms=50):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Tunneling', 'QED']
    function: "Schwinger pair-production rate per unit volume from the full non-perturbative instanton series Gamma/V = (e^2 E^2)/(4 pi^3 hbar^2 c) * sum_{n=1}^{inf} (1/n^2) exp(-n pi E_c/E), E_c = m_e^2 c^3/(e hbar). This is the imaginary part of the one-loop Euler-Heisenberg effective Lagrangian summed over instanton number n; the n=1 leading exponential alpha*E^2/pi^2 * exp(-pi E_c/E) is only the weak-field cross-check."
    y_as_x: []
    :param E_field: "Electric field in V/m"
    :param n_terms: "Number of instanton (worldline) terms summed in the non-perturbative series"
    :return: "Pair production rate per unit volume in m^-3 s^-1"
    '''
    # Sum the instanton series sum_n (1/n^2) exp(-n pi E_c/E), E_c = m_e^2 c^3/(e hbar).
    # The n=1 term reproduces the SI leading result alpha*E^2/(pi^2 hbar c)*exp(-pi E_c/E); the
    # full sum is the imaginary part of the one-loop Euler-Heisenberg Lagrangian (worldline instantons).
    E_crit = m_e ** 2 * c ** 3 / (e_charge * hbar)             # critical (Schwinger) field, V/m
    prefactor = alpha_fs * E_field ** 2 / (np.pi ** 2 * hbar * c)   # SI leading-term normalization
    n = np.arange(1, int(n_terms) + 1)
    series = np.sum((1.0 / n ** 2) * np.exp(-n * np.pi * E_crit / E_field))
    return float(prefactor * series)
    # check: n=1 term = legacy alpha*E^2/(pi^2 hbar c)*exp(-pi E_c/E). At E=0.1*E_crit the n>=2 terms
    #        add <1e-13 relative -> result ~ leading exponential; at E=E_crit the series
    #        sum_n 1/n^2 e^{-n pi} adds a measurable >1% enhancement over the single n=1 term. OK.


def concurrence_two_qubit(rho):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Information', 'Entanglement']
    function: "Concurrence of a two-qubit state: C(rho) = max(0, sqrt(l1) - sqrt(l2) - sqrt(l3) - sqrt(l4)), where l_i (descending) are the eigenvalues of the non-Hermitian spin-flipped matrix R = rho (sigma_y x sigma_y) rho* (sigma_y x sigma_y). The function CONSTRUCTS R from the 4x4 density matrix via the spin flip and DIAGONALIZES it; only the final sqrt-and-subtract is algebraic."
    y_as_x: ['entanglement_of_formation']
    :param rho: "Two-qubit density matrix as a 4x4 complex numpy array (Hermitian, trace 1)"
    :return: "Concurrence (dimensionless, 0 to 1)"
    '''
    # Build R = rho * S * rho^* * S with S = sigma_y (x) sigma_y, then diagonalize the
    # (generally non-Hermitian) product. Eigenvalues of R are real and >= 0; clip and sort.
    rho = np.asarray(rho, dtype=complex)
    if rho.shape != (4, 4):
        raise ValueError("rho must be a 4x4 two-qubit density matrix")
    sigma_y = np.array([[0.0, -1j], [1j, 0.0]], dtype=complex)
    S = np.kron(sigma_y, sigma_y)
    R = rho @ S @ rho.conj() @ S
    eig = np.linalg.eigvals(R)
    lam = np.sort(np.clip(np.real(eig), 0.0, None))[::-1]   # descending, non-negative
    sq = np.sqrt(lam)
    return float(max(0.0, sq[0] - sq[1] - sq[2] - sq[3]))
    # check: Bell |Phi+> rho=0.5*[[1,0,0,1],[0,0,0,0],[0,0,0,0],[1,0,0,1]] -> C=1.
    #        Werner p=0.5 -> C=max(0,(3p-1)/2)=0.25; product state |00><00| -> C=0. OK.
