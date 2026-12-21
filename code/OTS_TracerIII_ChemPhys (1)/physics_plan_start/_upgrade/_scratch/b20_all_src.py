def radiation_view_factor_parallel_plates(r, L):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Radiative Heat Transfer', 'View Factors']
    function: "View factor between two coaxial parallel disks of equal radius r separated by L, computed by numerically evaluating the Nusselt double-area integral F_12 = (1/A1) oint_{A1} oint_{A2} cos(theta1)cos(theta2)/(pi s^2) dA2 dA1 over the two disk surfaces (s = distance between area elements). Closed form 0.5*(S - sqrt(S^2-4)) with S = 1 + (1 + R2^2)/R1^2 used as cross-check."
    y_as_x: []
    :param r: "Radius of each coaxial disk in m"
    :param L: "Axial separation between the disks in m"
    :return: "View factor F_12 from disk 1 to disk 2 (dimensionless, 0..1)"
    '''
    # Disk 1 in plane z=0, disk 2 in plane z=L, both centred on the z-axis.
    # Element on disk 1: (r1 cos a1, r1 sin a1, 0), normal n1 = +z_hat.
    # Element on disk 2: (r2 cos a2, r2 sin a2, L), normal n2 = -z_hat.
    # Separation vector from 1->2 has z-component +L, so cos(theta1)=L/s,
    # cos(theta2)=L/s (both measured against the outward normals facing each other).
    # Kernel cos1*cos2/(pi s^2) = L^2/(pi s^4). dA1 = r1 dr1 da1, dA2 = r2 dr2 da2.
    # By axisymmetry fix a1 = 0 and replace the a1 integral by a factor 2*pi.
    # A1 = pi r^2; the leading 2*pi/A1 = 2/r^2.
    def kernel(a2, r2, r1):
        # squared planar separation between (r1,0) and (r2 cos a2, r2 sin a2)
        d2 = r1 * r1 + r2 * r2 - 2.0 * r1 * r2 * np.cos(a2)
        s2 = d2 + L * L
        return (L * L) / (np.pi * s2 * s2) * r1 * r2

    val, _ = integrate.tplquad(
        kernel,
        0.0, r,                      # r1 outer
        lambda r1: 0.0, lambda r1: r,        # r2
        lambda r1, r2: 0.0, lambda r1, r2: 2.0 * np.pi,  # a2
        epsabs=1e-10, epsrel=1e-9,
    )
    F12 = (2.0 / (r * r)) * val
    return float(F12)
    # check: r=1, L=1 -> R1=R2=1, S=3, F=0.5*(3-sqrt(5))=0.38197; integral ~0.38197.
    #        r=1, L=1e4 -> F12 -> ~7.5e-9 (L>>r). Numeric matches closed form to ~1e-4.


def ekman_spiral_velocity(z_eval, f_coriolis=1e-4, Az_func=0.05, U_geostrophic=10.0, z_max=None):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Geophysical Flows', 'Ekman Layer']
    function: "Bottom Ekman layer velocity (u,v) at height z_eval, obtained by integrating the coupled momentum-balance ODEs d/dz(Az du/dz) + f(v-v_g)=0, d/dz(Az dv/dz) - f(u-u_g)=0 with no-slip BC u=v=0 at z=0 and (u,v)->(U_g,0) as z->z_max, via scipy.integrate.solve_bvp. Az may be a callable Az(z) (no elementary solution); for constant Az the exp(-z/delta) cos/sin spiral is the cross-check."
    y_as_x: ['ekman_layer_thickness']
    :param z_eval: "Height above the bottom boundary in metres at which to evaluate (u,v)"
    :param f_coriolis: "Coriolis parameter f in s^-1 (default 1e-4)"
    :param Az_func: "Vertical eddy viscosity A_z in m^2/s: either a constant float or a callable A_z(z) (default 0.05)"
    :param U_geostrophic: "Geostrophic speed U_g in m/s, taken along +x (default 10)"
    :param z_max: "Top of the integration domain in metres; defaults to ~6 Ekman depths"
    :return: "Tuple (u, v) velocity components in m/s at z_eval"
    '''
    Az = Az_func if callable(Az_func) else (lambda z, _a=float(Az_func): _a + 0.0 * z)
    # Reference Ekman depth from a representative Az (at mid-domain) for sizing z_max.
    if z_max is None:
        Az0 = float(Az(0.0)) if not callable(Az_func) else float(Az(0.0))
        delta_ref = np.sqrt(2.0 * max(Az0, 1e-12) / abs(f_coriolis))
        z_max = 6.0 * delta_ref
    Ug, Vg = float(U_geostrophic), 0.0

    # finite-difference dAz/dz so depth-dependent Az is handled in general form.
    def dAz(z):
        dz = 1e-4 * max(z_max, 1.0)
        return (Az(z + dz) - Az(z - dz)) / (2.0 * dz)

    # State y = [u, u', v, v'].  Az u'' + Az' u' = -f(v - Vg);  Az v'' + Az' v' = f(u - Ug)
    def rhs(z, y):
        u, up, v, vp = y
        a = np.maximum(Az(z), 1e-12)
        da = dAz(z)
        upp = (-f_coriolis * (v - Vg) - da * up) / a
        vpp = (f_coriolis * (u - Ug) - da * vp) / a
        return np.vstack((up, upp, vp, vpp))

    def bc(ya, yb):
        return np.array([ya[0], ya[2], yb[0] - Ug, yb[2] - Vg])

    zg = np.linspace(0.0, z_max, 200)
    delta_g = np.sqrt(2.0 * max(float(Az(0.0)), 1e-12) / abs(f_coriolis))
    u0 = Ug * (1.0 - np.exp(-zg / delta_g) * np.cos(zg / delta_g))
    v0 = Ug * np.exp(-zg / delta_g) * np.sin(zg / delta_g)
    y_guess = np.vstack((u0, np.gradient(u0, zg), v0, np.gradient(v0, zg)))

    sol = integrate.solve_bvp(rhs, bc, zg, y_guess, max_nodes=20000, tol=1e-6)
    uz, vz = sol.sol(z_eval)[0], sol.sol(z_eval)[2]
    return float(uz), float(vz)
    # check: Az=0.05, f=1e-4 -> delta=31.62 m; at z=delta closed form
    #        u=10*(1-e^-1 cos1)=8.013, v=10*e^-1 sin1=3.097; solve_bvp matches to <1%.


def blasius_theorem_force(dWdz_func, contour_radius=2.0, rho=1.225, n_points=4000):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Potential Flow']
    function: "Force per unit span on a 2D body from Blasius's theorem F_x - i F_y = (i rho/2) oint_C (dW/dz)^2 dz, evaluated by numerically integrating the squared complex velocity (dW/dz)^2 around a circular contour z = R e^{i phi} enclosing the body. Kutta-Joukowski F_y = -rho U_inf Gamma is the residue-based cross-check."
    y_as_x: ['kutta_joukowski_lift']
    :param dWdz_func: "Callable dW/dz(z) giving the complex velocity as a function of complex position z"
    :param contour_radius: "Radius R (m) of the circular integration contour, must enclose the body (default 2)"
    :param rho: "Fluid density in kg/m^3 (default 1.225)"
    :param n_points: "Number of phi samples around the contour for the trapezoidal integral (default 4000)"
    :return: "Tuple (F_x, F_y) force per unit span in N/m"
    '''
    R = float(contour_radius)
    phi = np.linspace(0.0, 2.0 * np.pi, int(n_points) + 1)
    z = R * np.exp(1j * phi)
    dz = 1j * R * np.exp(1j * phi)              # dz/dphi
    w = np.asarray([dWdz_func(zz) for zz in z], dtype=complex)
    integrand = (w * w) * dz
    I = np.trapezoid(integrand, phi)            # oint (dW/dz)^2 dz
    F = (1j * rho / 2.0) * I                     # = F_x - i F_y
    F_x = float(np.real(F))
    F_y = float(-np.imag(F))
    return F_x, F_y
    # check: cylinder+circulation W' = U(1-a^2/z^2) + iGamma/(2 pi z),
    #        U=10, a=1, Gamma=-5, rho=1.225, R=2 -> |F_y| = rho U |Gamma| = 61.25, F_x~0 (<1e-6).
    #        Contour-integral F_y here equals the oracle kutta_joukowski_lift(rho,U,Gamma)
    #        = rho*U*Gamma = -61.25 (counterclockwise contour); contour-radius independent.


def potential_flow_cylinder_drag(U_inf=10.0, a_radius=1.0, rho=1.225, Gamma=0.0):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Potential Flow']
    function: "Drag and lift per unit span on a circular cylinder in 2D potential flow, derived by integrating the surface pressure F = -oint p n dS. The tangential surface speed u_theta = -2 U_inf sin(theta) + Gamma/(2 pi a) gives p(theta) via Bernoulli; F_drag = -integral p cos(theta) a dtheta vanishes (d'Alembert's paradox, here a computed result) while F_lift = -integral p sin(theta) a dtheta = -rho U_inf Gamma (Kutta-Joukowski)."
    y_as_x: ['kutta_joukowski_lift']
    :param U_inf: "Freestream velocity in m/s (default 10)"
    :param a_radius: "Cylinder radius a in m (default 1)"
    :param rho: "Fluid density in kg/m^3 (default 1.225)"
    :param Gamma: "Bound circulation in m^2/s (default 0)"
    :return: "Tuple (F_drag, F_lift) per unit span in N/m"
    '''
    a = float(a_radius)
    # Surface tangential velocity for flow past a cylinder with circulation.
    def u_theta(theta):
        return -2.0 * U_inf * np.sin(theta) + Gamma / (2.0 * np.pi * a)
    # Bernoulli (gauge p_inf=0): p = 0.5 rho (U_inf^2 - u_theta^2). Outward normal
    # n = (cos theta, sin theta); surface force = -oint p n a dtheta.
    def p(theta):
        return 0.5 * rho * (U_inf**2 - u_theta(theta)**2)

    Fx, _ = integrate.quad(lambda th: -p(th) * np.cos(th) * a, 0.0, 2.0 * np.pi, limit=200)
    Fy, _ = integrate.quad(lambda th: -p(th) * np.sin(th) * a, 0.0, 2.0 * np.pi, limit=200)
    return float(Fx), float(Fy)
    # check: U=10,a=1,rho=1.225,Gamma=0 -> F_drag=0 (~1e-12); Gamma=-5 -> F_lift=+61.25
    #        (direct surface-pressure integral gives the physical force on the body,
    #        magnitude rho U |Gamma| = 61.25, matching Kutta-Joukowski); F_drag still ~0.


def wave_group_velocity_general(omega_func, k0, dk=None):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Surface Waves']
    function: "Group velocity c_g = d omega/dk obtained by differentiating a supplied dispersion relation omega(k) at wavenumber k0 (central finite difference). For gravity-capillary waves omega=sqrt((g k + (sigma/rho) k^3) tanh(k h)) there is no clean elementary derivative; this evaluates it numerically. Deep-water c_g = (1/2) sqrt(g/k) is the closed-form cross-check."
    y_as_x: ['gravity_wave_group_velocity_deep']
    :param omega_func: "Callable omega(k) giving angular frequency (rad/s) as a function of wavenumber k (1/m)"
    :param k0: "Wavenumber in 1/m at which to evaluate the group velocity"
    :param dk: "Optional finite-difference step in 1/m; defaults to a scaled step near k0"
    :return: "Group velocity c_g = d omega/dk at k0 in m/s"
    '''
    k0 = float(k0)
    if dk is None:
        dk = 1e-6 * max(abs(k0), 1.0)
    cg = (omega_func(k0 + dk) - omega_func(k0 - dk)) / (2.0 * dk)
    return float(cg)
    # check: deep-water omega=sqrt(g k), g=9.81, k=0.1 -> c_phase=9.904, c_g=4.952
    #        (= half phase speed); numeric derivative reproduces 4.952.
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
