def biot_savart_induced_velocity(filament_points, Gamma_circ, x_eval):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Vortex Dynamics']
    function: "Velocity induced at a point by a vortex filament, computed as the Biot-Savart LINE INTEGRAL v(x) = (Gamma/4pi) integral_filament (dl' x (x - x'))/|x - x'|^3 along the whole filament. The filament is given as a polyline; each straight segment contributes the exact integrated kernel (Gamma/4pi)(r1 x r2)/|r1 x r2|^2 * (rhat1 - rhat2).(P2-P1). Straight-line (Gamma/2 pi h) and ring (Gamma/2R) results are cross-checks."
    y_as_x: []
    :param filament_points: "(N,3) array of points (m) tracing the vortex line in order (segments between consecutive points)"
    :param Gamma_circ: "Circulation Gamma in m^2/s (sign follows segment orientation P_i -> P_{i+1})"
    :param x_eval: "Length-3 position (m) at which the induced velocity is evaluated"
    :return: "Induced velocity 3-vector [vx, vy, vz] in m/s"
    '''
    P = np.asarray(filament_points, dtype=float).reshape(-1, 3)
    X = np.asarray(x_eval, dtype=float).reshape(3)
    v = np.zeros(3)
    eps = 1e-12
    for i in range(len(P) - 1):
        P1, P2 = P[i], P[i + 1]
        r1 = X - P1
        r2 = X - P2
        n1 = np.linalg.norm(r1)
        n2 = np.linalg.norm(r2)
        cross = np.cross(r1, r2)
        cmag2 = np.dot(cross, cross)
        if cmag2 < eps or n1 < eps or n2 < eps:
            continue  # evaluation point on the segment line: zero / singular contribution
        L = P2 - P1
        # exact integral of dl x r / |r|^3 over the straight segment:
        coeff = np.dot(L, r1 / n1 - r2 / n2) / cmag2
        v += cross * coeff
    v *= Gamma_circ / (4.0 * np.pi)
    return v.astype(float)
    # check: long straight line along z through origin, h=1 in x: v_y = Gamma/(2 pi h)
    #        (2D point vortex). Circular ring radius R=1 at z=0, eval at centre:
    #        v_z = Gamma/(2R) = 0.5 for Gamma=1.


def kelvin_circulation_rate(velocity_field, accel_field, loop_points, closed=True):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Vortex Dynamics']
    function: "Rate of change of circulation DGamma/Dt = oint_C (Dv/Dt).dl, computed by line-integrating the supplied material acceleration around a closed material loop (numpy.trapezoid over the loop using dl between consecutive points). For an inviscid barotropic flow with conservative body forces the acceleration is a gradient (-grad p/rho - grad Phi) and the closed-loop integral vanishes (Kelvin's theorem, here a DERIVED result); a non-conservative term makes it nonzero."
    y_as_x: ['kelvin_circulation_theorem']
    :param velocity_field: "Callable v(x)->length-3 velocity (m/s); accepted for interface completeness / loop advection"
    :param accel_field: "Callable a(x)->length-3 material acceleration Dv/Dt (m/s^2) at a point x"
    :param loop_points: "(N,3) array tracing the closed material loop in order (m); last point need not repeat the first"
    :param closed: "If True the loop is closed by appending the first point (default True)"
    :return: "DGamma/Dt = oint a.dl in m^2/s^2"
    '''
    P = np.asarray(loop_points, dtype=float).reshape(-1, 3)
    if closed:
        P = np.vstack([P, P[0]])
    # integral of a(x).dl along the polyline via midpoint of each segment . segment vector
    total = 0.0
    for i in range(len(P) - 1):
        P1, P2 = P[i], P[i + 1]
        mid = 0.5 * (P1 + P2)
        dl = P2 - P1
        a_mid = np.asarray(accel_field(mid), dtype=float).reshape(3)
        total += float(np.dot(a_mid, dl))
    return float(total)
    # check: conservative accel a = -grad(phi), phi = x^2+y^2+z^2 -> a=-2(x,y,z),
    #        oint a.dl = 0 around any closed loop (to numerical tol). Non-conservative
    #        a = (-y, x, 0) (solid-body rotation-like) around unit circle -> 2*pi*R^2 != 0.


def fluid_circulation(v, curve, t_range, n=4000):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Fundamentals']
    function: "Circulation Gamma = oint_C v.dl of a velocity FIELD around a parametrized curve, computed as the line integral integral_{t0}^{t1} v(curve(t)).curve'(t) dt (curve' by central finite difference, integral by scipy.integrate.quad on each component). Equals the vorticity flux through C by Stokes; for a point vortex it returns the enclosed circulation independent of radius."
    y_as_x: ['kutta_joukowski_lift', 'kelvin_circulation_theorem']
    :param v: "Callable v(x,y)->(vx,vy) velocity field (2D) in m/s"
    :param curve: "Callable curve(t)->(x,y) tracing the closed path; t over t_range"
    :param t_range: "Tuple (t0,t1) parameter interval covering the closed curve once"
    :param n: "Subdivisions used by the adaptive quadrature limit (default 4000)"
    :return: "Circulation Gamma in m^2/s"
    '''
    t0, t1 = float(t_range[0]), float(t_range[1])
    span = t1 - t0
    dt = 1e-7 * (abs(span) + 1.0)

    def integrand(t):
        x, y = curve(t)
        xf, yf = curve(t + dt)
        xb, yb = curve(t - dt)
        dxdt = (xf - xb) / (2.0 * dt)
        dydt = (yf - yb) / (2.0 * dt)
        vx, vy = v(x, y)
        return vx * dxdt + vy * dydt

    val, _ = integrate.quad(integrand, t0, t1, limit=int(n))
    return float(val)
    # check: point vortex v=(-Gamma0 y/(2pi r^2), Gamma0 x/(2pi r^2)) around circle
    #        radius R -> Gamma = Gamma0 (independent of R). Curl-free flow around a
    #        non-enclosing loop -> 0.


def fluid_divergence(u, v, w, point, h=1e-5):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Fundamentals']
    function: "Divergence div(V) = du/dx + dv/dy + dw/dz of a velocity FIELD at a point, computed from the callable components by central finite differencing each component along its own coordinate. Zero divergence is the incompressibility constraint (continuity); a nonzero value measures local volumetric source/sink."
    y_as_x: ['navier_stokes_pressure_gradient']
    :param u: "Callable u(x,y,z)->float, x-velocity in m/s"
    :param v: "Callable v(x,y,z)->float, y-velocity in m/s"
    :param w: "Callable w(x,y,z)->float, z-velocity in m/s"
    :param point: "Length-3 evaluation point (x,y,z) in m"
    :param h: "Finite-difference step in m (default 1e-5)"
    :return: "Divergence div(V) at the point in s^-1"
    '''
    x, y, z = (float(point[0]), float(point[1]), float(point[2]))
    dudx = (u(x + h, y, z) - u(x - h, y, z)) / (2.0 * h)
    dvdy = (v(x, y + h, z) - v(x, y - h, z)) / (2.0 * h)
    dwdz = (w(x, y, z + h) - w(x, y, z - h)) / (2.0 * h)
    return float(dudx + dvdy + dwdz)
    # check: u=x, v=-y, w=0 -> div=0 (incompressible). u=x, v=y, w=z -> div=3.
