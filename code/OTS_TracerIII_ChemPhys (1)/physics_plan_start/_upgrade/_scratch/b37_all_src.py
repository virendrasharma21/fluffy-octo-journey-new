def fourier_transform_lorentzian(gamma_half, k, x_max=None, n=8192):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Fourier Analysis']
    function: "FT of Lorentzian by quadrature: F(k)=int_{-inf}^{inf} (gamma/(pi(x^2+gamma^2))) e^{-i k x} dx, computed as a real cosine integral; closed form exp(-gamma|k|) used only as cross-check"
    y_as_x: []
    :param gamma_half: "Half-width gamma of the Lorentzian"
    :param k: "Frequency (conjugate) variable"
    :param x_max: "Optional finite truncation half-range; if None integrate over (-inf, inf)"
    :param n: "Reserved subdivision/limit hint passed to the quadrature routine"
    :return: "Fourier transform value F(k) (real)"
    '''
    g = float(gamma_half)
    kk = float(k)
    # Lorentzian is even => FT is real: F(k) = int_{-inf}^{inf} L(x) cos(k x) dx
    L = lambda x: g / (np.pi * (x * x + g * g))
    if x_max is None:
        # oscillatory cosine integral over the whole line; use 'weight' for Fourier cosine
        val, _ = integrate.quad(L, 0.0, np.inf, weight='cos', wvar=kk, limit=int(n))
        F = 2.0 * val  # even integrand => 2 * integral over [0, inf)
    else:
        xm = float(x_max)
        integrand = lambda x: L(x) * np.cos(kk * x)
        val, _ = integrate.quad(integrand, -xm, xm, limit=int(n))
        F = val
    return float(F)
    # check: fourier_transform_lorentzian(1.0, 0.0) -> 1.0; (1.0, 2.0) -> exp(-2)=0.13534;
    #        residue/closed form: F(k) = exp(-gamma*|k|).


def other_exterior_derivative_1form(f, point):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Differential Forms']
    function: "Exterior derivative of a 0-form computed from a scalar field: df = (df/dx)dx + (df/dy)dy, partials obtained by symbolic differentiation of f(x,y) and evaluated at the point"
    y_as_x: []
    :param f: "Callable scalar field f(x, y) -> float (the 0-form)"
    :param point: "Tuple (x0, y0) at which to evaluate the components of df"
    :return: "Components (df/dx, df/dy) of the 1-form df at the point"
    '''
    x0, y0 = float(point[0]), float(point[1])
    xs, ys = sp.symbols('x y', real=True)
    expr = f(xs, ys)
    expr = sp.sympify(expr)
    dfx = sp.diff(expr, xs)
    dfy = sp.diff(expr, ys)
    subs = {xs: x0, ys: y0}
    return float(dfx.subs(subs)), float(dfy.subs(subs))
    # check: f(x,y)=x**2*y at (2,3) -> df = (2xy, x^2) = (12.0, 4.0);
    #        for omega-like field f(x,y)=x*y -> df=(y,x)=(3,2) at (2,3).


def other_green_function_heat_1d(x, x0, t, D_diff):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Green Functions']
    function: "Heat-equation Green's function obtained from its Fourier representation G=(1/2pi) int exp(i k (x-x0) - D k^2 t) dk (real cosine integral); analytic Gaussian (4 pi D t)^{-1/2} exp(-(x-x0)^2/4Dt) used only as cross-check"
    y_as_x: ['fokker_planck_drift_diffusion']
    :param x: "Position in metres"
    :param x0: "Source position in metres"
    :param t: "Time in seconds"
    :param D_diff: "Diffusion coefficient in m^2/s"
    :return: "Green's function value in m^-1"
    '''
    dx = float(x) - float(x0)
    D = float(D_diff)
    tt = float(t)
    # G(x,t) = (1/2pi) int_{-inf}^{inf} cos(k dx) exp(-D k^2 t) dk = (1/pi) int_0^inf cos(k dx) e^{-D k^2 t} dk
    integrand = lambda kk: np.exp(-D * kk * kk * tt) * np.cos(kk * dx)
    val, _ = integrate.quad(integrand, 0.0, np.inf, limit=400)
    G = val / np.pi
    return float(G)
    # check: x0=0, D=1, t=0.25 (4Dt=1), x=0 -> 1/sqrt(pi)=0.56419;
    #        Gaussian closed form (4 pi D t)^{-1/2} exp(-(x-x0)^2/4Dt) agrees; int over x of G = 1.


def other_laplace_transform_step(s, f=None, t_max=200.0):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics']
    function: "Laplace transform by quadrature: F(s)=int_0^inf f(t) e^{-s t} dt for an arbitrary causal f(t); default f(t)=1 (Heaviside step) reproduces L[H]=1/s as cross-check"
    y_as_x: []
    :param s: "Laplace variable (Re(s) > 0)"
    :param f: "Optional callable f(t) -> float; default is the unit step f(t)=1"
    :param t_max: "Upper truncation of the time integral when the integrand is not analytically decaying"
    :return: "Transform value F(s) (real for real s and real f)"
    '''
    ss = float(s)
    if f is None:
        f = lambda t: 1.0
    integrand = lambda t: f(t) * np.exp(-ss * t)
    # integrate over [0, inf); quad handles the exponential decay for Re(s)>0
    val, err = integrate.quad(integrand, 0.0, np.inf, limit=400)
    return float(val)
    # check: f=1 (step) -> 1/s; s=2 -> 0.5. f=exp(-t) -> 1/(s+1); s=1 -> 0.5.
    #        f=t -> 1/s^2; s=2 -> 0.25.


def other_stokes_theorem_integral(F, surface_param, u_range, v_range):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics']
    function: "Stokes' theorem verified by real integration: surface integral int_S (curl F).n dA via dblquad over a parametrized surface, and line integral oint_C F.dl around its boundary; returns both (which must agree). curl F computed symbolically from the field"
    y_as_x: []
    :param F: "Callable vector field F(x,y,z) -> (Fx,Fy,Fz)"
    :param surface_param: "Callable r(u,v) -> (x,y,z) parametrizing the surface"
    :param u_range: "Tuple (u_min, u_max)"
    :param v_range: "Tuple (v_min, v_max)"
    :return: "Tuple (surface_integral, line_integral) of (curl F).n dA and F.dl"
    '''
    xs, ys, zs = sp.symbols('x y z', real=True)
    Fx, Fy, Fz = F(xs, ys, zs)
    Fx, Fy, Fz = sp.sympify(Fx), sp.sympify(Fy), sp.sympify(Fz)
    # curl F = (dFz/dy - dFy/dz, dFx/dz - dFz/dx, dFy/dx - dFx/dy)
    curl = (sp.diff(Fz, ys) - sp.diff(Fy, zs),
            sp.diff(Fx, zs) - sp.diff(Fz, xs),
            sp.diff(Fy, xs) - sp.diff(Fx, ys))
    curl_fn = [sp.lambdify((xs, ys, zs), c, 'numpy') for c in curl]

    us, vs = sp.symbols('u v', real=True)
    rx, ry, rz = surface_param(us, vs)
    rx, ry, rz = sp.sympify(rx), sp.sympify(ry), sp.sympify(rz)
    r = sp.Matrix([rx, ry, rz])
    r_u = r.diff(us)
    r_v = r.diff(vs)
    # normal vector r_u x r_v (un-normalized; |..| cancels with the dA scaling)
    normal = r_u.cross(r_v)
    nx = sp.lambdify((us, vs), normal[0], 'numpy')
    ny = sp.lambdify((us, vs), normal[1], 'numpy')
    nz = sp.lambdify((us, vs), normal[2], 'numpy')
    rxf = sp.lambdify((us, vs), rx, 'numpy')
    ryf = sp.lambdify((us, vs), ry, 'numpy')
    rzf = sp.lambdify((us, vs), rz, 'numpy')

    def surf_integrand(v, u):
        X, Y, Z = rxf(u, v), ryf(u, v), rzf(u, v)
        cx, cy, cz = curl_fn[0](X, Y, Z), curl_fn[1](X, Y, Z), curl_fn[2](X, Y, Z)
        return cx * nx(u, v) + cy * ny(u, v) + cz * nz(u, v)

    surf_val, _ = integrate.dblquad(surf_integrand, u_range[0], u_range[1],
                                    lambda u: v_range[0], lambda u: v_range[1])

    # Line integral around the boundary: traverse the rectangle in (u,v) param space CCW
    # boundary segments: (u0->u1,v0), (u1,v0->v1), (u1->u0,v1), (u0,v0->v1 reversed)
    Fxf = sp.lambdify((xs, ys, zs), Fx, 'numpy')
    Fyf = sp.lambdify((xs, ys, zs), Fy, 'numpy')
    Fzf = sp.lambdify((xs, ys, zs), Fz, 'numpy')
    drdu = [sp.lambdify((us, vs), c, 'numpy') for c in r_u]
    drdv = [sp.lambdify((us, vs), c, 'numpy') for c in r_v]

    def Fdotdl_u(u, v, sign):
        X, Y, Z = rxf(u, v), ryf(u, v), rzf(u, v)
        return sign * (Fxf(X, Y, Z) * drdu[0](u, v) + Fyf(X, Y, Z) * drdu[1](u, v) + Fzf(X, Y, Z) * drdu[2](u, v))

    def Fdotdl_v(u, v, sign):
        X, Y, Z = rxf(u, v), ryf(u, v), rzf(u, v)
        return sign * (Fxf(X, Y, Z) * drdv[0](u, v) + Fyf(X, Y, Z) * drdv[1](u, v) + Fzf(X, Y, Z) * drdv[2](u, v))

    u0, u1 = u_range
    v0, v1 = v_range
    s1, _ = integrate.quad(lambda u: Fdotdl_u(u, v0, +1.0), u0, u1, limit=200)
    s2, _ = integrate.quad(lambda v: Fdotdl_v(u1, v, +1.0), v0, v1, limit=200)
    s3, _ = integrate.quad(lambda u: Fdotdl_u(u, v1, -1.0), u0, u1, limit=200)
    s4, _ = integrate.quad(lambda v: Fdotdl_v(u0, v, -1.0), v0, v1, limit=200)
    line_val = s1 + s2 + s3 + s4
    return float(surf_val), float(line_val)
    # check: F=(-y,x,0), unit disk z=0 param r(u,v)=(v cos u, v sin u, 0), u in [0,2pi], v in [0,1]:
    #        surface integral of curl=2 over area pi -> 2pi; line integral oint(-y dx + x dy)=2pi. Match.


def euler_bernoulli_beam_deflection_cantilever(w_callable, L_beam, E_young, I_moment, x_eval, P_tip=0.0, n=400):
    '''
    domain: ['Other Physics']
    subdomain: ['Continuum Mechanics', 'Beam Theory']
    function: "Cantilever beam deflection from the Euler-Bernoulli ODE EI y''''=w(x) for an ARBITRARY distributed load w(x), solved as a boundary-value problem (fixed end y=y'=0; free end M=EI y''=0, V=EI y'''=-P_tip); evaluated at x_eval. Closed form P(3Lx^2-x^3)/(6EI) recovered only for a tip point load (cross-check)"
    y_as_x: []
    :param w_callable: "Callable distributed load w(x) in N/m (downward positive); use lambda x: 0.0 for none"
    :param L_beam: "Beam length in metres"
    :param E_young: "Young's modulus in Pa"
    :param I_moment: "Second moment of area in m^4"
    :param x_eval: "Position along beam from fixed end at which to report deflection (m)"
    :param P_tip: "Downward point load applied at the free end in newtons (default 0)"
    :param n: "Number of mesh nodes for the BVP solver"
    :return: "Deflection at x_eval in metres (downward positive)"
    '''
    EI = float(E_young) * float(I_moment)
    L = float(L_beam)
    P = float(P_tip)
    # State y=[y, y', y''(=M/EI), y'''(=V/EI)]; downward load w produces deflection in +y.
    # EI y'''' = w(x)  => y4' = w/EI
    def rhs(xx, Y):
        w = float(w_callable(xx)) if not np.isscalar(xx) else float(w_callable(xx))
        wvec = np.array([w_callable(xi) for xi in np.atleast_1d(xx)], dtype=float)
        return np.vstack([Y[1], Y[2], Y[3], wvec / EI])

    def bc(Ya, Yb):
        # fixed end (x=0): y=0, y'=0 ; free end (x=L): M=EI y''=0 -> y''=0 ; V=EI y'''=-P -> y'''=-P/EI
        return np.array([Ya[0], Ya[1], Yb[2], Yb[3] + P / EI])

    xmesh = np.linspace(0.0, L, int(n))
    Yguess = np.zeros((4, xmesh.size))
    sol = integrate.solve_bvp(rhs, bc, xmesh, Yguess, max_nodes=200000, tol=1e-8)
    y_at = sol.sol(float(x_eval))[0]
    return float(y_at)
    # check: tip load P=1000,w=0,L=2,E=2e11,I=1e-6,x=2 -> y=P L^3/(3EI)=8000/(3*2e5)=0.013333 m;
    #        uniform w=const,P=0 -> y(L)=w L^4/(8EI).


def rayleigh_wave_velocity(v_s, v_p):
    '''
    domain: ['Other Physics']
    subdomain: ['Continuum Mechanics', 'Wave Propagation']
    function: "Exact Rayleigh wave velocity from the secular (characteristic) equation (2-eta)^2=4 sqrt(1-eta) sqrt(1-kappa eta) with eta=(v_R/v_s)^2, kappa=(v_s/v_p)^2; root-found over (0,1) rather than an empirical fit. Bergmann approximation kept only as cross-check"
    y_as_x: []
    :param v_s: "Shear wave velocity in m/s"
    :param v_p: "Compressional (P) wave velocity in m/s"
    :return: "Rayleigh wave velocity in m/s"
    '''
    vs = float(v_s)
    vp = float(v_p)
    kappa = (vs / vp) ** 2
    # Secular function in eta = (v_R/v_s)^2, physical root in (0,1)
    def secular(eta):
        return (2.0 - eta) ** 2 - 4.0 * np.sqrt(max(1.0 - eta, 0.0)) * np.sqrt(max(1.0 - kappa * eta, 0.0))
    # Bracket the root: secular(0)=0 is trivial; physical root near ~0.7-0.95. Scan for sign change.
    etas = np.linspace(1e-6, 1.0 - 1e-9, 2000)
    vals = np.array([secular(et) for et in etas])
    root = None
    for i in range(len(etas) - 1):
        if vals[i] == 0.0:
            root = etas[i]
            break
        if vals[i] * vals[i + 1] < 0.0:
            root = optimize.brentq(secular, etas[i], etas[i + 1], xtol=1e-14)
            break
    if root is None:
        # fall back to the rationalized cubic R(eta)=eta^3-8eta^2+(24-16kappa)eta+16(kappa-1)
        coeffs = [1.0, -8.0, 24.0 - 16.0 * kappa, 16.0 * (kappa - 1.0)]
        rts = np.roots(coeffs)
        cand = [r.real for r in rts if abs(r.imag) < 1e-8 and 0.0 < r.real < 1.0]
        root = max(cand)  # physical Rayleigh root
    return float(vs * np.sqrt(root))
    # check: Poisson solid nu=0.25, v_p=sqrt(3) v_s: v_R/v_s=0.91940; v_s=3000 -> ~2758 m/s.
    #        empirical (0.862+1.14*0.25)/1.25=0.9192 agrees to ~3 dp.


def polymer_end_to_end_dna(N_bp, b_rise=0.34e-9, l_p=50e-9):
    '''
    domain: ['Other Physics']
    subdomain: ['Biophysics', 'DNA']
    function: "Worm-like-chain RMS end-to-end distance from the tangent-correlation integral <R^2>=2 l_p int_0^L (L-s) exp(-s/l_p) ds (single reduction of the double correlation integral); closed form 2 l_p L - 2 l_p^2 (1-exp(-L/l_p)) used only as cross-check"
    y_as_x: []
    :param N_bp: "Number of base pairs"
    :param b_rise: "Rise per bp in metres (0.34 nm)"
    :param l_p: "Persistence length in metres (50 nm)"
    :return: "RMS end-to-end distance in metres"
    '''
    L = float(N_bp) * float(b_rise)
    lp = float(l_p)
    integrand = lambda s: 2.0 * lp * (L - s) * np.exp(-s / lp)
    R2, _ = integrate.quad(integrand, 0.0, L, limit=400)
    return float(np.sqrt(R2))
    # check: N_bp=1000,b=0.34e-9 (L=3.4e-7), l_p=50e-9 -> <R^2>~2.74e-14, R_rms~1.66e-7 m.
    #        closed form 2 l_p L - 2 l_p^2 (1-exp(-L/l_p)); L<<l_p -> R^2->L^2; L>>l_p -> 2 l_p L.


def bifurcation_hopf(r_param, omega_0=1.0, x0=0.1, y0=0.0, T=60.0, n_steps=4000):
    '''
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Bifurcations']
    function: "Supercritical Hopf normal form integrated as a nonlinear ODE system: dx/dt=r x - omega y -(x^2+y^2)x, dy/dt=omega x + r y -(x^2+y^2)y; returns the asymptotic limit-cycle radius (sqrt(r) for r>0, 0 for r<=0) obtained from the trajectory. Polar reduction dR/dt=r R - R^3 used as cross-check"
    y_as_x: []
    :param r_param: "Bifurcation parameter r"
    :param omega_0: "Natural angular frequency omega"
    :param x0: "Initial state x"
    :param y0: "Initial state y"
    :param T: "Total integration time"
    :param n_steps: "Number of output samples"
    :return: "Asymptotic limit-cycle radius (float)"
    '''
    r = float(r_param)
    om = float(omega_0)

    def field(t, s):
        x, y = s
        r2 = x * x + y * y
        return [r * x - om * y - r2 * x, om * x + r * y - r2 * y]

    t_eval = np.linspace(0.0, float(T), int(n_steps))
    sol = integrate.solve_ivp(field, (0.0, float(T)), [float(x0), float(y0)],
                              t_eval=t_eval, rtol=1e-9, atol=1e-12, method='RK45')
    X, Y = sol.y[0], sol.y[1]
    radii = np.sqrt(X * X + Y * Y)
    # asymptotic radius: average over the final 20% of the trajectory
    tail = radii[int(0.8 * len(radii)):]
    return float(np.mean(tail))
    # check: r=1, omega=1, (0.1,0), T=60 -> radius -> 1.0 (=sqrt(r)); period 2pi=6.283.
    #        r=-0.5 -> trajectory spirals to origin (radius -> 0).