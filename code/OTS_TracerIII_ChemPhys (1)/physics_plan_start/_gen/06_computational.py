# Computational Physics — RLVR ground-truth functions.
# Master module already provides: np, const, special, optimize, integrate, stats and constants.


def metropolis_hastings_ratio(pi_new, pi_old, q_back=1.0, q_fwd=1.0):
    '''
    domain: ['Computational Physics']
    subdomain: ['Monte Carlo', 'Markov Chain Monte Carlo']
    function: "Metropolis-Hastings acceptance probability A = min(1, (pi_new * q_back) / (pi_old * q_fwd)); for symmetric proposals (q_back = q_fwd) this reduces to A = min(1, pi_new/pi_old)."
    y_as_x: []
    :param pi_new: "Target density (unnormalised) at the proposed state, pi(x') (dimensionless, >= 0)"
    :param pi_old: "Target density (unnormalised) at the current state, pi(x) (dimensionless, > 0)"
    :param q_back: "Reverse proposal density q(x | x') (dimensionless; 1 for symmetric proposals)"
    :param q_fwd: "Forward proposal density q(x' | x) (dimensionless; 1 for symmetric proposals)"
    :return: "Acceptance probability A in [0, 1] (dimensionless)"
    '''
    ratio = (pi_new * q_back) / (pi_old * q_fwd)
    return float(min(1.0, ratio))
    # check: pi_new=2, pi_old=1 symmetric -> min(1,2)=1.0; pi_new=0.5, pi_old=1 -> 0.5. OK.


def hamming_window(n, N):
    '''
    domain: ['Computational Physics']
    subdomain: ['Signal Processing', 'Spectral Windows']
    function: "Hamming window coefficient w(n) = 0.54 - 0.46*cos(2*pi*n/(N-1)) for sample index n in a length-N window."
    y_as_x: []
    :param n: "Sample index (integer, 0 <= n <= N-1)"
    :param N: "Window length (number of samples, integer >= 2)"
    :return: "Window coefficient w(n) (dimensionless, in [0.08, 1.0])"
    '''
    return float(0.54 - 0.46 * np.cos(2.0 * np.pi * n / (N - 1)))
    # check: n=0, N=any -> 0.54-0.46=0.08; n=(N-1)/2 -> cos(pi)=-1 -> 0.54+0.46=1.0. OK.


def fft_cooley_tukey(signal, k):
    '''
    domain: ['Computational Physics']
    subdomain: ['Spectral Methods', 'Fast Fourier Transform']
    function: "Magnitude |X[k]| of frequency bin k from a recursive radix-2 decimation-in-time Cooley-Tukey FFT, X[k] = sum_{n=0}^{N-1} x[n]*exp(-2*pi*i*k*n/N); no np.fft used in the transform."
    y_as_x: []
    :param signal: "Input samples (list/array of real numbers, length N a power of 2)"
    :param k: "Frequency bin index (integer, 0 <= k < N)"
    :return: "Magnitude |X[k]| of the FFT at bin k (same units as the input samples)"
    '''
    def _fft(x):
        N = len(x)
        if N == 1:
            return [complex(x[0])]
        even = _fft(x[0::2])
        odd = _fft(x[1::2])
        out = [0j] * N
        for m in range(N // 2):
            tw = np.exp(-2j * np.pi * m / N) * odd[m]
            out[m] = even[m] + tw
            out[m + N // 2] = even[m] - tw
        return out

    x = [float(v) for v in np.asarray(signal, dtype=float).tolist()]
    spectrum = _fft(x)
    return float(abs(spectrum[k]))
    # check: signal=[1,1,1,1], k=0 -> |sum|=4=N; k=1,2,3 -> ~0.
    #        random length-8 input reproduces |np.fft.fft| to ~1e-12 (verified in scratch). OK.


def adi_method(u, u_xm, u_xp, u_ym, u_yp, r):
    '''
    domain: ['Computational Physics']
    subdomain: ['Finite Difference', 'Alternating-Direction Implicit']
    function: "Single interior-point ADI explicit-equivalent half-step update for 2D diffusion: u_new = u + 0.5*r*(u_xm + u_xp + u_ym + u_yp - 4*u), with diffusion number r = alpha*dt/h^2."
    y_as_x: []
    :param u: "Field value at the central node u[i,j] (field units)"
    :param u_xm: "Neighbour value u[i-1,j] (field units)"
    :param u_xp: "Neighbour value u[i+1,j] (field units)"
    :param u_ym: "Neighbour value u[i,j-1] (field units)"
    :param u_yp: "Neighbour value u[i,j+1] (field units)"
    :param r: "Diffusion number r = alpha*dt/h^2 (dimensionless)"
    :return: "Updated central field value u_new (field units)"
    '''
    laplacian_term = u_xm + u_xp + u_ym + u_yp - 4.0 * u
    return float(u + 0.5 * r * laplacian_term)
    # check: uniform field u=u_xm=u_xp=u_ym=u_yp -> Laplacian term 0 -> u_new=u (unchanged). OK.


def ftcs_scheme(u_i, u_im, u_ip, r):
    '''
    domain: ['Computational Physics']
    subdomain: ['Finite Difference', 'Heat Equation']
    function: "Forward-Time Centred-Space explicit update for the 1D heat equation: u_new = u_i + r*(u_ip - 2*u_i + u_im), with r = alpha*dt/dx^2 (stable for r <= 1/2)."
    y_as_x: []
    :param u_i: "Field value at node i, u_i (field units)"
    :param u_im: "Field value at node i-1, u_{i-1} (field units)"
    :param u_ip: "Field value at node i+1, u_{i+1} (field units)"
    :param r: "Diffusion number r = alpha*dt/dx^2 (dimensionless)"
    :return: "Updated field value u_new at node i (field units)"
    '''
    return float(u_i + r * (u_ip - 2.0 * u_i + u_im))
    # check: linear profile u_im+u_ip=2*u_i -> second difference 0 -> unchanged.
    #        peak u_i=1,u_im=u_ip=0,r=0.5 -> 1+0.5*(-2)=0 (diffuses away). OK.


def l_bfgs(s, y):
    '''
    domain: ['Computational Physics']
    subdomain: ['Numerical Optimization', 'Quasi-Newton']
    function: "Initial inverse-Hessian scaling gamma_k = (s . y)/(y . y) used to seed H0 = gamma*I before the L-BFGS two-loop recursion; s = x_{k+1} - x_k, y = grad_{k+1} - grad_k."
    y_as_x: []
    :param s: "Step difference vector s = x_{k+1} - x_k (list/array, units of the variables)"
    :param y: "Gradient difference vector y = grad_{k+1} - grad_k (list/array, units of the gradient)"
    :return: "Scalar inverse-Hessian scaling gamma (units of |s|/|y|)"
    '''
    s_arr = np.asarray(s, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    return float(np.dot(s_arr, y_arr) / np.dot(y_arr, y_arr))
    # check: s=[2,0], y=[1,0] -> (2*1)/(1*1)=2.0. OK.


def hohenberg_kohn_functional(F_HK, integral_vext_n):
    '''
    domain: ['Computational Physics']
    subdomain: ['Density Functional Theory', 'Hohenberg-Kohn Theorems']
    function: "Total ground-state energy as a density functional, E[n] = F_HK[n] + integral(v_ext(r) * n(r) d^3r), where F_HK is the universal (kinetic + electron-electron) functional."
    y_as_x: []
    :param F_HK: "Universal Hohenberg-Kohn functional value F_HK[n] (energy, e.g. Hartree)"
    :param integral_vext_n: "External-potential energy integral, int v_ext * n d^3r (same energy units as F_HK)"
    :return: "Total ground-state energy E[n] (same energy units as the inputs)"
    '''
    return float(F_HK + integral_vext_n)
    # check: F_HK=5, integral=-8 -> 5+(-8)=-3 (additive). OK.


def pulay_force_correction(matrix_element, occupation=1.0):
    '''
    domain: ['Computational Physics']
    subdomain: ['Density Functional Theory', 'Atomic Forces']
    function: "Representative single-term Pulay (incomplete-basis) force correction F_Pulay = -2 * sum_i occ_i * <dphi_i/dR | H - eps_i | phi_i>; here the scalar -2*occupation*matrix_element for one orbital. Vanishes for a complete (basis-set-independent) basis."
    y_as_x: []
    :param matrix_element: "Hellmann-Feynman-residual matrix element <dphi/dR | H - eps | phi> (energy/length, e.g. Hartree/Bohr)"
    :param occupation: "Orbital occupation number (dimensionless; default 1)"
    :return: "Pulay force-correction term -2*occupation*matrix_element (force units, e.g. Hartree/Bohr)"
    '''
    return float(-2.0 * occupation * matrix_element)
    # check: matrix_element=0 -> 0; matrix_element=3, occupation=1 -> -6. OK.


def correlation_energy_lda(r_s):
    '''
    domain: ['Computational Physics']
    subdomain: ['Density Functional Theory', 'LDA Correlation']
    function: "Chachiyo (2016) closed-form LDA correlation energy per electron: eps_c = a*ln(1 + b/r_s + b/r_s^2), with a = (ln2 - 1)/(2*pi^2) Hartree and b = 20.4562557 (atomic units)."
    y_as_x: []
    :param r_s: "Wigner-Seitz radius r_s = (3/(4*pi*n))^(1/3) (atomic units, Bohr)"
    :return: "Correlation energy per electron eps_c (Hartree)"
    '''
    a = (np.log(2.0) - 1.0) / (2.0 * np.pi**2)
    b = 20.4562557
    return float(a * np.log(1.0 + b / r_s + b / r_s**2))
    # check: r_s=1 -> a*ln(1+2b) ~ -0.0581 Ha (Chachiyo 2016); r_s->inf -> ln(1)=0. OK.


def domain_wall_fermion_mass(C, alpha, Ls):
    '''
    domain: ['Computational Physics']
    subdomain: ['Lattice QCD', 'Domain-Wall Fermions']
    function: "Residual chiral-symmetry-breaking mass for domain-wall fermions decaying exponentially with the fifth-dimension extent: m_res = C * exp(-alpha * Ls)."
    y_as_x: []
    :param C: "Prefactor / amplitude C (mass units, e.g. lattice units or MeV)"
    :param alpha: "Exponential decay rate alpha (dimensionless, per unit Ls; > 0)"
    :param Ls: "Extent of the fifth dimension Ls (number of slices, dimensionless)"
    :return: "Residual mass m_res (same mass units as C)"
    '''
    return float(C * np.exp(-alpha * Ls))
    # check: Ls=0 -> C*exp(0)=C; larger Ls -> smaller m_res (monotonic decrease). OK.


def iterative_refinement(x, A, b, A_approx=None):
    '''
    domain: ['Computational Physics']
    subdomain: ['Numerical Linear Algebra', 'Iterative Refinement']
    function: "One step of iterative refinement for the scalar/1D system A*x = b: compute residual r = b - A*x, solve the correction A_approx*d = r, update x_new = x + r/A_approx (with A_approx = A when not supplied -> exact in 1D)."
    y_as_x: []
    :param x: "Current solution estimate x (units of the unknown)"
    :param A: "System coefficient A (units such that A*x has the units of b)"
    :param b: "Right-hand side b (units of A*x)"
    :param A_approx: "Approximate coefficient used to solve for the correction (defaults to A for an exact 1D solve)"
    :return: "Refined solution estimate x_new (units of the unknown)"
    '''
    if A_approx is None:
        A_approx = A
    r = b - A * x
    return float(x + r / A_approx)
    # check: A=2, b=4, x=1 -> r=4-2=2 -> x_new=1+2/2=2 (exact solution). OK.