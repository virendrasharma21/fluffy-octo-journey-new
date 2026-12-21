def other_exterior_derivative_1form(f, point=(2.0, 3.0), h=1e-5):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Differential Forms']
    function: "Exterior derivative of 0-form: df = (df/dx)dx + (df/dy)dy"
    y_as_x: []
    :param f: "Scalar field f(x,y) -> float (callable); legacy: pass df/dx float with df_dy as point"
    :param point: "Point (x,y) at which to evaluate the partials, or legacy df/dy float"
    :param h: "Finite-difference step"
    :return: "Components (df/dx, df/dy) of the 1-form df at the point"
    '''
    import numpy as np
    # Backward compatibility: old signature (df_dx, df_dy) passed two floats.
    if not callable(f):
        return float(f), float(point)
    x0, y0 = float(point[0]), float(point[1])
    # Real calculus: central finite differences of the supplied scalar field.
    # The exterior derivative of a 0-form IS the differentiation of the field.
    dfdx = (f(x0 + h, y0) - f(x0 - h, y0)) / (2.0 * h)
    dfdy = (f(x0, y0 + h) - f(x0, y0 - h)) / (2.0 * h)
    return float(dfdx), float(dfdy)
    # check: f(x,y)=x^2*y at (2,3) -> df=(2xy, x^2)=(12,4).
    #        Closed-form cross-check: d/dx(x^2 y)=2xy=12, d/dy(x^2 y)=x^2=4.


def other_green_function_heat_1d(x, x0, t, D_diff):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Green Functions']
    function: "Heat kernel: G = (1/sqrt(4*pi*D*t))*exp(-(x-x0)^2/(4*D*t))"
    y_as_x: ['fokker_planck_drift_diffusion']
    :param x: "Position in metres"
    :param x0: "Source position in metres"
    :param t: "Time in seconds"
    :param D_diff: "Diffusion coefficient in m^2/s"
    :return: "Green's function value in m^-1"
    '''
    import numpy as np
    from scipy import integrate
    # Real calculus: the heat kernel is the impulse solution of d_t u = D d_xx u.
    # Obtain it by INVERSE FOURIER transform of the propagator exp(-D k^2 t):
    #   G(x,t) = (1/2pi) integral_{-inf}^{inf} exp(i k (x-x0) - D k^2 t) dk.
    # The imaginary part integrates to zero (even/odd symmetry); keep the real part.
    dx = float(x) - float(x0)
    Dt = float(D_diff) * float(t)
    # Gaussian-weighted oscillatory integrand; integrate the real part cos(k dx)exp(-D k^2 t).
    integrand = lambda k: np.cos(k * dx) * np.exp(-Dt * k * k)
    # Decay scale of the integrand in k is ~1/sqrt(Dt); integrate well beyond it.
    k_max = 40.0 / np.sqrt(Dt) if Dt > 0 else 1e6
    val, _ = integrate.quad(integrand, 0.0, k_max, limit=200)
    G = (1.0 / np.pi) * val  # factor 2 from folding (-inf,inf)->2*(0,inf), /2pi -> 1/pi.
    return float(G)
    # check: x0=0, D=1, t=0.25 (4Dt=1), x=0 -> 1/sqrt(pi) ~ 0.56419.
    #        Closed-form cross-check: (4 pi D t)^(-1/2) exp(-(x-x0)^2/(4Dt)).
    #        integral over all x of G = 1 (probability conservation) for any t.


def other_laplace_transform_step(f_or_s, s=None, t_max=200.0):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics']
    function: "L[H(t)] = 1/s"
    y_as_x: []
    :param f_or_s: "Time function f(t)->float (callable); legacy: pass the Laplace variable s directly"
    :param s: "Laplace variable (Re(s)>0); omit when first arg is the legacy s"
    :param t_max: "Upper integration cutoff for the semi-infinite integral"
    :return: "Transform F(s) = integral_0^inf f(t) e^{-s t} dt"
    '''
    import numpy as np
    from scipy import integrate
    # Backward compatibility: old call other_laplace_transform_step(s) had f=H(t)=1.
    if s is None:
        s_val = float(f_or_s)
        f = lambda t: 1.0  # Heaviside step on t>=0
    else:
        s_val = float(s)
        f = f_or_s if callable(f_or_s) else (lambda t, _c=float(f_or_s): _c)
    # Real calculus: the Laplace transform is the integral, not a memorized table entry.
    integrand = lambda t: f(t) * np.exp(-s_val * t)
    # Decompose with e^{-s t} as the natural decay weight; integrate over [0, t_max].
    val, _ = integrate.quad(integrand, 0.0, t_max, limit=200)
    return float(val)
    # check: f=H(t) -> F(s)=1/s; at s=2 expect 0.5 (closed-form cross-check 1/s).
    #        f=exp(-t) -> F(s)=1/(s+1); at s=1 expect 0.5.
    #        f=t -> F(s)=1/s^2; at s=2 expect 0.25.


def other_stokes_theorem_integral(F=None, surface_param=None, u_range=(0.0, 1.0),
                                  v_range=(0.0, 6.283185307179586)):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics']
    function: "Stokes: integral_S (curl F)·dA = oint_C F·dl"
    y_as_x: []
    :param F: "Vector field F(x,y,z)->(Fx,Fy,Fz) callable; default F=(-y,x,0)"
    :param surface_param: "Surface r(u,v)->(x,y,z); default unit disk in z=0 (u=radius, v=angle)"
    :param u_range: "(u_min,u_max) parameter range (default radius 0..1)"
    :param v_range: "(v_min,v_max) parameter range (default angle 0..2pi)"
    :return: "Tuple (surface_integral of (curl F)·n dA, line_integral oint F·dl)"
    '''
    import numpy as np
    from scipy import integrate
    # Defaults realise the canonical example: F=(-y,x,0) over the unit disk in z=0.
    if F is None:
        F = lambda x, y, z: (-y, x, 0.0)
    if surface_param is None:
        # u = radius in [0,1], v = angle in [0,2pi]; disk in the z=0 plane.
        surface_param = lambda u, v: (u * np.cos(v), u * np.sin(v), 0.0)

    h = 1e-6

    def curl(p):
        x, y, z = p
        # Numerical curl of the supplied field (real differentiation, no hardcoding).
        def comp(i, args):
            return F(*args)[i]
        dFz_dy = (comp(2, (x, y + h, z)) - comp(2, (x, y - h, z))) / (2 * h)
        dFy_dz = (comp(1, (x, y, z + h)) - comp(1, (x, y, z - h))) / (2 * h)
        dFx_dz = (comp(0, (x, y, z + h)) - comp(0, (x, y, z - h))) / (2 * h)
        dFz_dx = (comp(2, (x + h, y, z)) - comp(2, (x - h, y, z))) / (2 * h)
        dFy_dx = (comp(1, (x + h, y, z)) - comp(1, (x - h, y, z))) / (2 * h)
        dFx_dy = (comp(0, (x, y + h, z)) - comp(0, (x, y - h, z))) / (2 * h)
        return (dFz_dy - dFy_dz, dFx_dz - dFz_dx, dFy_dx - dFx_dy)

    def r_at(u, v):
        return np.array(surface_param(u, v), dtype=float)

    def surf_integrand(v, u):
        # SURFACE INTEGRAL: (curl F)·(r_u x r_v) du dv  (n dA = r_u x r_v du dv).
        ru = (r_at(u + h, v) - r_at(u - h, v)) / (2 * h)
        rv = (r_at(u, v + h) - r_at(u, v - h)) / (2 * h)
        n = np.cross(ru, rv)
        p = tuple(r_at(u, v))
        cF = np.array(curl(p), dtype=float)
        return float(np.dot(cF, n))

    surf, _ = integrate.dblquad(surf_integrand, u_range[0], u_range[1],
                                lambda _u: v_range[0], lambda _u: v_range[1])

    # LINE INTEGRAL around the boundary u=u_max, v in v_range: oint F·dl.
    u_b = u_range[1]

    def line_integrand(v):
        rb = r_at(u_b, v)
        drv = (r_at(u_b, v + h) - r_at(u_b, v - h)) / (2 * h)  # dl = r_v dv
        Fv = np.array(F(*tuple(rb)), dtype=float)
        return float(np.dot(Fv, drv))

    line, _ = integrate.quad(line_integrand, v_range[0], v_range[1], limit=200)
    return float(surf), float(line)
    # check: F=(-y,x,0), unit disk z=0: curl F=2 z-hat, surface int=2*area=2*pi=6.2832;
    #        line int oint(-y dx + x dy)=2*pi. Both ~6.2832, equal per Stokes' theorem.


def euler_bernoulli_beam_deflection_cantilever(w_callable, L_beam, E_young, I_moment,
                                               x_eval, P_tip=0.0, n=400):
    '''
    domain: ['Other Physics']
    subdomain: ['Continuum Mechanics', 'Beam Theory']
    function: "Cantilever beam deflection under point load at free end: y(x) = P*(3*L*x^2 - x^3)/(6*E*I)"
    y_as_x: []
    :param w_callable: "Distributed load w(x)->N/m (callable); legacy: pass tip point load P (float)"
    :param L_beam: "Beam length in metres"
    :param E_young: "Young's modulus in Pa"
    :param I_moment: "Second moment of area in m^4"
    :param x_eval: "Position along beam from fixed end in metres"
    :param P_tip: "Point load at the free end in newtons"
    :param n: "Number of mesh points for the boundary-value solver"
    :return: "Deflection in metres at x_eval"
    '''
    import numpy as np
    from scipy import integrate

    EI = float(E_young) * float(I_moment)
    L = float(L_beam)

    # Backward compatibility: old signature passed P (tip point load) as first arg, w=0.
    if callable(w_callable):
        w = w_callable
    else:
        P_tip = float(w_callable)  # first positional arg WAS the tip load P
        w = lambda x: 0.0

    # Real calculus: solve the Euler-Bernoulli BVP  EI y'''' = w(x)  on [0, L].
    # State y = [y, y', y'', y''']; system:
    #   y0' = y1, y1' = y2, y2' = y3, y3' = w(x)/EI.
    def odes(x, Y):
        wx = np.array([w(xi) for xi in np.atleast_1d(x)], dtype=float)
        return np.vstack([Y[1], Y[2], Y[3], wx / EI])

    # Cantilever BCs: fixed end x=0 -> y(0)=0, y'(0)=0.
    # Free end x=L: moment M=EI y''(L)=0; shear V=EI y'''(L) = -P_tip (downward tip load).
    def bc(Ya, Yb):
        return np.array([Ya[0], Ya[1], Yb[2], EI * Yb[3] + float(P_tip)])

    mesh = np.linspace(0.0, L, int(n))
    Y0 = np.zeros((4, mesh.size))
    sol = integrate.solve_bvp(odes, bc, mesh, Y0, max_nodes=100000, tol=1e-8)
    if not sol.success:
        raise RuntimeError(f"solve_bvp failed: {sol.message}")
    return float(sol.sol(float(x_eval))[0])
    # check: tip load P_tip=1000, w=0, L=2, E=2e11, I=1e-6, x_eval=2 ->
    #        y = P L^3/(3 EI) = 1000*8/(3*2e5) = 0.013333 m (closed form).
    #        Uniform load w=const, P_tip=0: y(L)=w L^4/(8 EI) (second closed-form cross-check).
