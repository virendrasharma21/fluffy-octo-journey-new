def hellmann_feynman_force(E_of_R, R0, h=1e-6):
    '''
    domain: ['Computational Physics']
    subdomain: ['Density Functional Theory', 'Forces']
    function: "Hellmann-Feynman theorem: F = -dE/dR where E is total electronic energy. Differentiates the supplied energy curve E(R) numerically (central difference) at R0 and negates it."
    y_as_x: []
    :param E_of_R: "Callable E(R) giving total electronic energy (joules) as a function of nuclear coordinate R (metres)"
    :param R0: "Nuclear coordinate at which to evaluate the force, in metres"
    :param h: "Finite-difference step in metres (default 1e-6)"
    :return: "Force on nucleus in newtons, F = -dE/dR|_{R0}"
    '''
    # Central finite-difference of the supplied energy curve (Richardson 2nd order).
    dE_dR = (E_of_R(R0 + h) - E_of_R(R0 - h)) / (2.0 * h)
    return -float(dE_dR)
    # check: harmonic E(R)=0.5*k*(R-Re)^2, k=100, Re=1.0e-10 ->
    #   at R=1.5e-10, dE/dR = k*(R-Re)=100*0.5e-10=5e-9 -> F=-5e-9 N; at R=Re, F=0.


def comp_bdf2_step(f, y_n, y_nm1, t_np1, dt):
    '''
    domain: ['Computational Physics']
    subdomain: ['Numerical Methods', 'Stiff ODEs']
    function: "BDF2 implicit step: solve y_{n+1} = (4*y_n - y_{n-1})/3 + (2*dt/3)*f(t_{n+1}, y_{n+1}) by a root find on G(y)=y-(4 y_n - y_nm1)/3-(2 dt/3) f(t_np1,y)=0."
    y_as_x: ['implicit_euler_step']
    :param f: "Callable f(t, y) giving the ODE right-hand side dy/dt"
    :param y_n: "State at time t_n"
    :param y_nm1: "State at time t_{n-1}"
    :param t_np1: "Time t_{n+1} at which the implicit RHS is evaluated"
    :param dt: "Time step"
    :return: "State y_{n+1} obtained by the implicit BDF2 solve"
    '''
    from scipy.optimize import brentq
    a = (4.0 * y_n - y_nm1) / 3.0
    b = 2.0 * dt / 3.0
    G = lambda y: y - a - b * f(t_np1, y)
    # Bracket around an explicit-Euler predictor; widen until sign change.
    y_pred = y_n + dt * f(t_np1, y_n)
    span = abs(y_pred - y_n) + abs(y_n) + abs(dt) + 1.0
    lo, hi = y_pred - span, y_pred + span
    for _ in range(60):
        if G(lo) * G(hi) <= 0:
            break
        span *= 2.0
        lo, hi = y_pred - span, y_pred + span
    return float(brentq(G, lo, hi, xtol=1e-14, rtol=1e-12))
    # check: y'=-15 y (linear) so f(t,y)=-15y -> closed form of one BDF2 step:
    #   y=(4 y_n - y_nm1)/3 / (1 + 10*dt). With y_n=y_nm1=1, dt=0.1 -> 1/(2)=0.5?
    #   actually (4-1)/3=1, denom 1+10*0.1=2 -> 0.5. Matches stiff-stable behaviour.


def chebyshev_spectral_derivative(u, N):
    '''
    domain: ['Computational Physics']
    subdomain: ['Numerical Methods', 'Spectral Methods']
    function: "Chebyshev differentiation matrix: builds the full (N+1)x(N+1) Chebyshev-Gauss-Lobatto derivative matrix D_N and returns D_N @ u (global spectral derivative)."
    y_as_x: ['spectral_poisson_solver_1d']
    :param u: "Function values sampled at the N+1 Chebyshev-Gauss-Lobatto nodes x_j=cos(pi j/N)"
    :param N: "Spectral order; there are N+1 nodes"
    :return: "Spectral derivative values D_N @ u at the same CGL nodes"
    '''
    u = np.asarray(u, dtype=float)
    if N == 0:
        return np.zeros_like(u)
    j = np.arange(N + 1)
    x = np.cos(np.pi * j / N)                      # CGL nodes, x_0=1 ... x_N=-1
    c = np.ones(N + 1)
    c[0] = 2.0
    c[N] = 2.0
    c = c * (-1.0) ** j
    X = np.tile(x, (N + 1, 1)).T                   # X[i,j] = x_i
    dX = X - X.T                                   # x_i - x_j
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))  # off-diagonal entries
    D = D - np.diag(D.sum(axis=1))                 # diagonal by negative-sum trick
    return D @ u
    # check: u=exp(x) at CGL nodes, N=16 -> D@u matches exp(x) to ~1e-10;
    #   u=x^2 -> derivative 2x exactly.


def topological_charge_lattice(F, a_lattice):
    '''
    domain: ['Computational Physics']
    subdomain: ['Lattice Methods', 'Topology']
    function: "Topological charge Q = (1/(32*pi^2)) sum_x a^4 epsilon^{mu nu rho sigma} tr(F_{mu nu}(x) F_{rho sigma}(x)); contracts the Levi-Civita with two field-strength tensors and the color trace, summed over all lattice sites."
    y_as_x: []
    :param F: "Field-strength tensor array of shape (..., 4, 4, Nc, Nc): the spatial leading axes index lattice sites, axes -4,-3 are the Lorentz indices mu,nu, axes -2,-1 the color matrix"
    :param a_lattice: "Lattice spacing a in (natural) length units; the measure is a^4 per site"
    :return: "Topological charge Q (dimensionless, integer in the continuum limit)"
    '''
    F = np.asarray(F, dtype=complex)
    # Levi-Civita epsilon^{mu nu rho sigma} in 4D.
    eps = np.zeros((4, 4, 4, 4))
    from itertools import permutations
    base = (0, 1, 2, 3)
    for p in permutations(base):
        # sign of permutation
        sign = 1
        seq = list(p)
        for i in range(4):
            for jj in range(i + 1, 4):
                if seq[i] > seq[jj]:
                    sign = -sign
        eps[p] = sign
    # tr( F_{mu nu} F_{rho sigma} ) per site: contract color indices (last two axes).
    # F has indices (site..., mu, nu, a, b). Build trace over color of product F_{mu nu} F_{rho sigma}.
    # tr = sum_{a,b} F[...,mu,nu,a,b] * F[...,rho,sigma,b,a]
    tr = np.einsum('...mnab,...rsba->...mnrs', F, F)
    site_sum = np.einsum('mnrs,...mnrs->...', eps, tr)  # contract epsilon with the 4 Lorentz indices
    total = np.sum(site_sum)
    Q = (a_lattice ** 4) / (32.0 * np.pi ** 2) * total
    return float(np.real(Q))
    # check: zero field -> Q=0. A single-site "self-dual" Abelian (Nc=1) field with
    #   F_{01}=F_{23}=B, others zero gives eps-contraction tr = 8*B^2, Q=a^4*8B^2/(32 pi^2).
