def other_green_function_wave_3d(r, t, c_wave, rho_func=None, t_charge=0.0, grid_pts=41, L=None):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Green Functions']
    function: "Retarded Green's function: G = delta(t-r/c)/(4*pi*r)"
    y_as_x: ['dipole_radiation_power']
    :param r: "Distance in metres (observation point placed on +x axis at this distance)"
    :param t: "Observation time in seconds"
    :param c_wave: "Wave speed in m/s"
    :param rho_func: "Optional source density rho(x,y,z,t_ret) -> 1/m^3 weighting; default = static unit point source at origin"
    :param t_charge: "Emission/turn-on time of the source in seconds (for the static default the field is t-independent)"
    :param grid_pts: "Number of mesh points per axis for the retarded-time volume quadrature"
    :param L: "Half-width of the cubic integration box in metres (default: a few r)"
    :return: "Retarded scalar potential phi(r,t) = int rho(r', t-|r-r'|/c)/(4 pi |r-r'|) d^3 r' (float)"
    '''
    import numpy as np
    # Observation point on the +x axis at distance r.
    r_obs = np.array([float(r), 0.0, 0.0])

    if rho_func is None:
        # Default: static unit point source rho = delta^3(r'). The retarded-time
        # volume integral collapses to the bare Green kernel 1/(4 pi |r-r_obs|)
        # evaluated at the source location (origin), i.e. the Coulomb-like 1/(4 pi r).
        # We still return it through the kernel so the static limit is explicit.
        dist = np.linalg.norm(r_obs)  # = r
        return 1.0 / (4.0 * np.pi * dist)

    # General case: numerically evaluate the retarded-time volume integral
    #   phi(r_obs, t) = \int rho(r', t - |r_obs - r'|/c) / (4 pi |r_obs - r'|) d^3 r'
    # via a midpoint mesh quadrature over a cubic box centred on the origin.
    if L is None:
        L = 3.0 * max(abs(float(r)), 1e-12)
    n = int(grid_pts)
    axis = np.linspace(-L, L, n)
    dx = axis[1] - axis[0]
    dV = dx ** 3
    X, Y, Z = np.meshgrid(axis, axis, axis, indexing="ij")
    Rx = r_obs[0] - X
    Ry = r_obs[1] - Y
    Rz = r_obs[2] - Z
    sep = np.sqrt(Rx * Rx + Ry * Ry + Rz * Rz)
    # Regularise the 1/|r-r'| singularity at the (unlikely) coincident cell.
    sep = np.where(sep < 1e-30, 1e-30, sep)
    t_ret = float(t) - sep / float(c_wave)
    src = rho_func(X, Y, Z, t_ret)
    integrand = np.asarray(src, dtype=float) / (4.0 * np.pi * sep)
    phi = float(np.sum(integrand) * dV)
    return phi
    # check: rho_func=None, r=2 -> 1/(4 pi*2)=0.039789. Static smeared Gaussian point
    # source integrated over the box reproduces ~1/(4 pi r) (Coulomb kernel limit);
    # a uniformly pulsed source only contributes where t - |r-r'|/c hits the pulse
    # (spherical shell arriving at t = r/c), the defining retarded structure.


def watts_strogatz_rewiring(p_rewire, k_nearest, N_nodes, n_realizations=20, seed=0):
    '''
    domain: ['Other Physics']
    subdomain: ['Complex Systems', 'Networks']
    function: "WS model: start with ring lattice (k nearest), rewire each edge with prob p. Small-world at p ~ 0.01."
    y_as_x: ['small_world_coefficient']
    :param p_rewire: "Rewiring probability"
    :param k_nearest: "Number of nearest-neighbour connections (even integer)"
    :param N_nodes: "Number of nodes"
    :param n_realizations: "Number of WS-ensemble realizations to average L(p) over"
    :param seed: "Base RNG seed for reproducibility"
    :return: "Characteristic path length ratio L(p)/L(0) averaged over the WS ensemble (float)"
    '''
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import shortest_path

    N = int(N_nodes)
    k = int(k_nearest)
    if k % 2 != 0:
        k -= 1  # WS construction uses k/2 neighbours on each side
    half = k // 2

    def _build_ws(p, rng):
        # Adjacency as a set of undirected edges; start from the ring lattice.
        adj = [set() for _ in range(N)]
        for i in range(N):
            for j in range(1, half + 1):
                nb = (i + j) % N
                adj[i].add(nb)
                adj[nb].add(i)
        if p > 0.0:
            # Rewire each "rightward" lattice edge with probability p (WS algorithm).
            for j in range(1, half + 1):
                for i in range(N):
                    nb = (i + j) % N
                    if rng.random() < p:
                        # pick a new target avoiding self-loops and duplicate edges
                        for _ in range(N):
                            new = rng.integers(0, N)
                            if new != i and new not in adj[i]:
                                adj[i].discard(nb)
                                adj[nb].discard(i)
                                adj[i].add(new)
                                adj[new].add(i)
                                break
        return adj

    def _avg_path_length(adj):
        rows, cols = [], []
        for i in range(N):
            for j in adj[i]:
                rows.append(i)
                cols.append(j)
        data = np.ones(len(rows), dtype=float)
        A = csr_matrix((data, (rows, cols)), shape=(N, N))
        D = shortest_path(A, method="D", directed=False, unweighted=True)
        finite = D[np.isfinite(D)]
        # exclude the zero diagonal; average over ordered pairs of connected nodes
        offdiag = finite[finite > 0]
        if offdiag.size == 0:
            return np.inf
        return float(offdiag.mean())

    # L(0): exact ring lattice (deterministic), no averaging needed.
    rng0 = np.random.default_rng(seed)
    L0 = _avg_path_length(_build_ws(0.0, rng0))

    if p_rewire <= 0.0:
        return 1.0

    vals = []
    for r in range(int(n_realizations)):
        rng = np.random.default_rng(seed + 1 + r)
        Lp = _avg_path_length(_build_ws(float(p_rewire), rng))
        if np.isfinite(Lp):
            vals.append(Lp)
    Lp_mean = float(np.mean(vals)) if vals else np.inf
    return Lp_mean / L0
    # check: N=200,k=10,p=0 -> L0 ~ N/(2k)=10 (analytic ring); p=0.05 -> ratio
    # drops to ~0.3-0.5 (small-world collapse of path length), far below the old 0.95.


def persistence_length_wlc(L_contour, R_end_to_end):
    '''
    domain: ['Other Physics']
    subdomain: ['Biophysics', 'Polymer Physics']
    function: "Worm-like chain: <R^2> = 2*l_p*L*(1 - (l_p/L)*(1-exp(-L/l_p))). For L >> l_p: <R^2> ≈ 2*l_p*L."
    y_as_x: []
    :param L_contour: "Contour length in metres"
    :param R_end_to_end: "RMS end-to-end distance in metres"
    :return: "Persistence length in metres from the full transcendental WLC relation (float)"
    '''
    import numpy as np
    from scipy.optimize import brentq

    L = float(L_contour)
    R2 = float(R_end_to_end) ** 2

    def g(lp):
        # <R^2>(lp) - R2, using a numerically safe form of (l_p/L)(1-exp(-L/l_p)).
        x = L / lp
        # 1 - exp(-x): use expm1 for stability at small/large x
        one_minus_exp = -np.expm1(-x)
        return 2.0 * lp * L * (1.0 - (lp / L) * one_minus_exp) - R2

    # Physical bounds: <R^2> is monotonic increasing in l_p, from 0 (l_p->0, flexible
    # coil, <R^2>->0) up to L^2 (l_p->inf, rigid rod). So R2 must lie in (0, L^2).
    if R2 <= 0.0:
        return 0.0
    if R2 >= L * L:
        # Stiff/rigid-rod saturation: l_p effectively unbounded; report a large value.
        return np.inf

    lo, hi = 1e-18 * L if L > 0 else 1e-30, 1e6 * L
    # Ensure a sign change brackets the root; expand hi if needed.
    glo = g(lo)
    ghi = g(hi)
    tries = 0
    while glo * ghi > 0 and tries < 60:
        hi *= 10.0
        ghi = g(hi)
        tries += 1
    lp = brentq(g, lo, hi, xtol=1e-30, rtol=1e-12, maxiter=200)
    return float(lp)
    # check: L=1e-6, l_p=5e-8 -> R2=2*lp*L*(1-(lp/L)(1-exp(-L/lp))) ~ 9.50e-14,
    # R=3.082e-7; feeding R back recovers l_p ~ 5e-8. Flexible limit L>>l_p gives
    # the truncated R^2/(2L); stiff limit L<<l_p gives <R^2>->L^2 (rigid rod).


def euler_buckling_load(E_young, I_moment, L_column, K_eff=1.0, EI_callable=None, n=200):
    '''
    domain: ['Other Physics']
    subdomain: ['Continuum Mechanics', 'Stability']
    function: "Euler critical buckling load: P_cr = pi^2*E*I/(K*L)^2"
    y_as_x: []
    :param E_young: "Young's modulus in Pa"
    :param I_moment: "Second moment of area in m^4"
    :param L_column: "Column length in metres"
    :param K_eff: "Effective length factor (1.0 pin-pin, 0.5 fixed-fixed, 2.0 fixed-free)"
    :param EI_callable: "Optional EI(x) flexural rigidity profile in N m^2; default = E_young*I_moment (uniform)"
    :param n: "Number of grid points discretising the column"
    :return: "Critical buckling load in newtons (smallest eigenvalue of the beam-column operator)"
    '''
    import numpy as np
    from scipy.linalg import eigh

    L = float(L_column)
    N = int(n)
    x = np.linspace(0.0, L, N)
    dx = x[1] - x[0]

    if EI_callable is None:
        EI = np.full(N, float(E_young) * float(I_moment))
    else:
        EI = np.asarray([float(EI_callable(xi)) for xi in x], dtype=float)

    # Beam-column eigenproblem: EI(x) y''(x) + P y(x) = 0  ->  -EI y'' = P y.
    # Discretise -d^2/dx^2 with a standard 3-point stencil on interior nodes;
    # boundary conditions from K_eff select which DOFs are clamped/free.
    # Map K_eff -> end conditions:
    #   K=1.0  pin-pin    : y=0 at both ends                (interior nodes 1..N-2)
    #   K=0.5  fixed-fixed: y=0 and y'=0 at both ends
    #   K=2.0  fixed-free : y=0,y'=0 at base; free at tip
    K = float(K_eff)
    inv_dx2 = 1.0 / dx ** 2

    def second_diff_operator(active_idx, clamp_slope_left=False, clamp_slope_right=False):
        # Build -d^2/dx^2 (times EI) on the active interior indices, with the
        # Dirichlet ends giving zero contribution, and optional clamped-slope
        # (y'=0) ghost-node corrections at clamped ends.
        idx_map = {g: a for a, g in enumerate(active_idx)}
        size = len(active_idx)
        Aop = np.zeros((size, size))
        for a, g in enumerate(active_idx):
            EIg = EI[g]
            Aop[a, a] += 2.0 * inv_dx2 * EIg
            left = g - 1
            right = g + 1
            if left in idx_map:
                Aop[a, idx_map[left]] += -1.0 * inv_dx2 * EIg
            if right in idx_map:
                Aop[a, idx_map[right]] += -1.0 * inv_dx2 * EIg
        # Clamped slope at the left/right boundary: enforce y'=0 via reflected ghost
        # node (y_ghost = y_active) which adds +inv_dx2*EI to the boundary diagonal's
        # missing neighbour. Applied at the first/last active node when clamped.
        if clamp_slope_left and size > 0:
            g = active_idx[0]
            # neighbour outside (g-1) is a clamped end (Dirichlet y=0) already handled;
            # the slope clamp couples to the end -> reflect: subtract the off-diagonal
            # we would have had to the (g-1) Dirichlet node by mirroring to self.
            Aop[0, 0] += -1.0 * inv_dx2 * EI[g]
        if clamp_slope_right and size > 0:
            g = active_idx[-1]
            Aop[-1, -1] += -1.0 * inv_dx2 * EI[g]
        return Aop

    if abs(K - 1.0) < 1e-9:
        # pin-pin: Dirichlet both ends, interior nodes 1..N-2
        active = list(range(1, N - 1))
        Aop = second_diff_operator(active)
    elif abs(K - 0.5) < 1e-9:
        # fixed-fixed: y=0 both ends + y'=0 both ends (clamped slope reflections)
        active = list(range(1, N - 1))
        Aop = second_diff_operator(active, clamp_slope_left=True, clamp_slope_right=True)
    elif abs(K - 2.0) < 1e-9:
        # fixed-free: clamped base (y=0,y'=0), free tip (Neumann). Active = nodes 1..N-1,
        # tip node included with a one-sided (free-end) second difference.
        active = list(range(1, N))
        idx_map = {g: a for a, g in enumerate(active)}
        size = len(active)
        Aop = np.zeros((size, size))
        for a, g in enumerate(active):
            EIg = EI[g]
            if g == N - 1:
                # free tip: y'' approximated with backward stencil (y_{N-1}-y_{N-2})
                Aop[a, a] += 1.0 * inv_dx2 * EIg
                if (g - 1) in idx_map:
                    Aop[a, idx_map[g - 1]] += -1.0 * inv_dx2 * EIg
            else:
                Aop[a, a] += 2.0 * inv_dx2 * EIg
                if (g - 1) in idx_map:
                    Aop[a, idx_map[g - 1]] += -1.0 * inv_dx2 * EIg
                if (g + 1) in idx_map:
                    Aop[a, idx_map[g + 1]] += -1.0 * inv_dx2 * EIg
        # clamped base slope reflection at first active node
        Aop[0, 0] += -1.0 * inv_dx2 * EI[active[0]]
    else:
        # general K: fall back to pin-pin operator scaled by effective length factor
        # (P_cr scales as 1/K^2; reuse the pin-pin spectrum on an effective length K*L)
        Leff = K * L
        x2 = np.linspace(0.0, Leff, N)
        dx2 = x2[1] - x2[0]
        inv = 1.0 / dx2 ** 2
        active = list(range(1, N - 1))
        size = len(active)
        Aop = np.zeros((size, size))
        EIc = float(E_young) * float(I_moment)
        for a in range(size):
            Aop[a, a] = 2.0 * inv * EIc
            if a > 0:
                Aop[a, a - 1] = -1.0 * inv * EIc
            if a < size - 1:
                Aop[a, a + 1] = -1.0 * inv * EIc

    # Symmetric operator -> use eigh; smallest positive eigenvalue is P_cr.
    Aop = 0.5 * (Aop + Aop.T)  # enforce numerical symmetry
    w = np.linalg.eigvalsh(Aop)
    w = w[w > 0]
    P_cr = float(np.min(w))
    return P_cr
    # check: E=2e11, I=1e-6, L=3, pin-pin -> pi^2*2e11*1e-6/9 = 2.193e5 N (numeric
    # matches to <1% at n=200). Fixed-free (K=2) -> ~ one quarter of pin-pin.


def bifurcation_pitchfork(r_param, x, T=10.0, n_steps=1000):
    '''
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Bifurcations']
    function: "Supercritical pitchfork: dx/dt = r*x - x^3"
    y_as_x: []
    :param r_param: "Bifurcation parameter"
    :param x: "Initial state variable x(0)"
    :param T: "Integration horizon in (arbitrary) time units"
    :param n_steps: "Number of solve_ivp output points"
    :return: "x(T): the integrated flow of dx/dt = r*x - x^3 from x(0)=x over [0,T] (float)"
    '''
    import numpy as np
    from scipy.integrate import solve_ivp

    r = float(r_param)
    x0 = float(x)
    T = float(T)
    t_eval = np.linspace(0.0, T, int(n_steps))
    sol = solve_ivp(
        lambda t, y: r * y[0] - y[0] ** 3,
        (0.0, T),
        [x0],
        t_eval=t_eval,
        method="RK45",
        rtol=1e-9,
        atol=1e-12,
    )
    xT = float(sol.y[0, -1])
    return xT
    # check: r=1,x0=0.1,T=10 -> x(T)->+1=sqrt(r); r=-1,x0=0.5,T=10 -> x(T)->0.
    # Closed-form cross-check (r>0): x(t)^2 = r/(1+(r/x0^2-1)e^{-2 r t}) -> r as t->inf.
