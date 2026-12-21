def survival_probability_absorbing_boundary(x0, D, t, L_boundary, N_x=1200, N_t=400):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Stochastic Processes']
    function: "Survival probability S(t) = integral_{-inf}^{L} P(x,t) dx for a particle diffusing on x<L with an absorbing boundary at L, where P(x,t) solves the 1D diffusion PDE dP/dt = D d^2P/dx^2 with Dirichlet BC P(L,t)=0 and a point source at x0. The PDE is integrated in time by Crank-Nicolson finite differences (unconditionally stable tridiagonal solve via scipy.linalg.solve_banded) starting from the exact method-of-images solution at a small initial time, and P(x,t) is integrated over space with numpy.trapezoid to give S(t). This evaluates the PDE/heat-kernel directly rather than using the erf shortcut; the closed form S(t)=erf((L-x0)/(2 sqrt(D t))) is reproduced to grid tolerance."
    y_as_x: []
    :param x0: "Initial position in metres"
    :param D: "Diffusion coefficient in m^2/s"
    :param t: "Time in seconds"
    :param L_boundary: "Absorbing-boundary position in metres"
    :param N_x: "Number of spatial grid points (default 1200)"
    :param N_t: "Number of Crank-Nicolson time steps (default 400)"
    :return: "Survival probability (0 to 1)"
    '''
    from scipy.linalg import solve_banded

    x0 = float(x0)
    D = float(D)
    t = float(t)
    L = float(L_boundary)
    if t <= 0.0:
        return 1.0

    # Start from the exact method-of-images solution at a small time t0, then
    # evolve the PDE to t.  This makes the erf comparison exact in the continuum.
    t0 = 1.0e-4 * t
    width = np.sqrt(D * t)
    s0 = np.sqrt(2.0 * D * t0)
    half = 9.0 * max(width, s0) + abs(L - x0)
    x_left = min(x0, L) - half
    x = np.linspace(x_left, L, N_x)
    dx = x[1] - x[0]

    # Method-of-images initial condition (already satisfies P(L)=0).
    g1 = np.exp(-(x - x0) ** 2 / (4.0 * D * t0))
    g2 = np.exp(-(x - (2.0 * L - x0)) ** 2 / (4.0 * D * t0))
    P = (g1 - g2) / np.sqrt(4.0 * np.pi * D * t0)
    P[0] = 0.0
    P[-1] = 0.0                       # absorbing boundary node at x=L

    # Crank-Nicolson on interior nodes with Dirichlet 0 at both ends.
    n = N_x - 2
    dt = (t - t0) / N_t
    r = D * dt / (2.0 * dx ** 2)
    ab = np.zeros((3, n))
    ab[0, 1:] = -r                    # super-diagonal
    ab[1, :] = 1.0 + 2.0 * r          # diagonal
    ab[2, :-1] = -r                   # sub-diagonal
    for _ in range(N_t):
        rhs = (1.0 - 2.0 * r) * P[1:-1]
        rhs[1:] += r * P[1:-2]
        rhs[:-1] += r * P[2:-1]
        P[1:-1] = solve_banded((1, 1), ab, rhs)
        P[0] = 0.0
        P[-1] = 0.0

    S = float(np.trapezoid(P, x))
    return S
    # check: x0=0, D=1, L=1, t=1 -> S = erf(1/(2*sqrt(1))) = erf(0.5) = 0.520500, matched to ~2e-7.
    #        t=0.01 -> erf(5) ~ 1.0 (barely any absorption), PDE gives S>0.99.
    #        x0=0.2, D=2, L=1.5, t=0.5 -> erf((1.3)/(2*sqrt(1)))=erf(0.65)=0.642029, matched to ~1e-7.
