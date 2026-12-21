def coronal_heating_rate_estimate(B_field_func=None, v_field_func=None, x_bounds=(-0.5, 0.5),
                                  y_bounds=(-0.5, 0.5), eta_func=None, normal=(0.0, 0.0, 1.0),
                                  B_surface=None, L_loop=None, n_e=None):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Astrophysical MHD', 'Solar Physics']
    function: "Coronal heating flux: F_H = (1/mu_0) * integral_A (E x B).n dA with E = -v x B (Poynting flux of the photospheric-driven field into the corona). Area integral of the normal Poynting component; cross-checked against the 10^4-10^5 W/m^2 active-region requirement."
    y_as_x: []
    :param B_field_func: "Callable (x,y)->[Bx,By,Bz] in tesla over the loop cross-section; default braided field B_h=B_z=1e-2 T"
    :param v_field_func: "Callable (x,y)->[vx,vy,vz] in m/s (footpoint shuffling); default horizontal v=1e3 m/s"
    :param x_bounds: "(xmin,xmax) of the cross-section in metres"
    :param y_bounds: "(ymin,ymax) of the cross-section in metres"
    :param eta_func: "Optional callable (x,y)->magnetic diffusivity (unused placeholder for Ohmic mode)"
    :param normal: "Unit normal of the cross-section (loop axis), default +z"
    :param B_surface: "Deprecated scalar surface field in tesla (ignored if B_field_func given)"
    :param L_loop: "Deprecated loop length in metres (context only)"
    :param n_e: "Deprecated electron density in m^-3 (context only)"
    :return: "Area-averaged heating (Poynting) flux into the corona in W/m^2"
    '''
    from scipy import integrate as _integ
    nrm = np.asarray(normal, dtype=float)
    nrm = nrm / np.linalg.norm(nrm)
    if B_field_func is None:
        # Braided flux tube: horizontal (B_h, x) + axial (B_z) field, both = Bp.
        Bp = 1e-2 if B_surface is None else float(B_surface)
        B_field_func = lambda x, y: np.array([Bp, 0.0, Bp])
    if v_field_func is None:
        # Horizontal footpoint shuffle (-x) -> upward DC Poynting flux S_z>0.
        v_field_func = lambda x, y: np.array([-1e3, 0.0, 0.0])

    def poynting_n(y, x):
        B = np.asarray(B_field_func(x, y), dtype=float)
        v = np.asarray(v_field_func(x, y), dtype=float)
        E = -np.cross(v, B)              # ideal-MHD electric field
        S = np.cross(E, B) / mu_0        # Poynting vector W/m^2
        return float(np.dot(S, nrm))

    total, _ = _integ.dblquad(poynting_n, x_bounds[0], x_bounds[1],
                              lambda _x: y_bounds[0], lambda _x: y_bounds[1])
    area = (x_bounds[1] - x_bounds[0]) * (y_bounds[1] - y_bounds[0])
    return total / area
    # check: braided B_h=B_z=1e-2 T, horizontal shuffle v=1e3 m/s, n=+z -> DC Poynting
    #        S_z = (v B_h B_z)/mu_0 = (1e3*1e-4)/1.2566e-6 ~ 7.96e4 W/m^2, within the 1e4-1e5 band.


def cross_helicity_mhd(v_field, B_field, bounds, rho=None):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fundamentals', 'Ideal MHD']
    function: "Cross helicity: H_c = integral_V v(x).B(x) d^3x with the full 3-vector dot product. Conserved in ideal MHD; sign measures Alfvenic alignment of v and B."
    y_as_x: []
    :param v_field: "Callable (x,y,z)->[vx,vy,vz] velocity field in m/s"
    :param B_field: "Callable (x,y,z)->[Bx,By,Bz] magnetic field in tesla"
    :param bounds: "((xmin,xmax),(ymin,ymax),(zmin,zmax)) integration box in metres"
    :param rho: "Density in kg/m^3 (context only; not used in H_c)"
    :return: "Cross helicity H_c = integral v.B dV in m^4/s * T (i.e. (m/s)*T*m^3)"
    '''
    from scipy import integrate as _integ
    (xa, xb), (ya, yb), (za, zb) = bounds

    def integrand(z, y, x):
        v = np.asarray(v_field(x, y, z), dtype=float)
        B = np.asarray(B_field(x, y, z), dtype=float)
        return float(np.dot(v, B))

    val, _ = _integ.tplquad(integrand, xa, xb,
                            lambda _x: ya, lambda _x: yb,
                            lambda _x, _y: za, lambda _x, _y: zb)
    return val
    # check: aligned uniform v=(v0,0,0), B=(B0,0,0) over volume V -> H_c=v0*B0*V;
    #        orthogonal v perp B -> H_c=0; Alfven wave v=-B/sqrt(mu_0 rho) -> H_c<0 (max negative alignment).


def mhd_grad_shafranov_simplified(psi, R0, Z0, p_prime, FFprime, mu0_val=None):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fusion MHD']
    function: "GS: R*d(1/R*dpsi/dR)/dR+d2psi/dZ2 = -mu0*R^2*p'(psi)-FF'(psi). Evaluates the Grad-Shafranov elliptic operator Delta* psi on a supplied flux function psi(R,Z) by symbolic differentiation and returns the residual LHS - RHS."
    y_as_x: ['grad_shafranov_flux']
    :param psi: "Flux function psi(R,Z): sympy expression in symbols R,Z, OR a Python callable psi(R,Z)->float (finite-difference fallback)"
    :param R0: "Major radius R at the evaluation point in metres"
    :param Z0: "Vertical coordinate Z at the evaluation point in metres"
    :param p_prime: "dp/dpsi at the point (Pa/Wb)"
    :param FFprime: "F*dF/dpsi = FF' at the point (T^2 m^2 / Wb)"
    :param mu0_val: "Permeability (auto -> mu_0)"
    :return: "GS residual Delta* psi - RHS in Wb/m^2 (zero on an exact equilibrium)"
    '''
    if mu0_val is None:
        mu0_val = mu_0
    R, Z = sp.symbols('R Z', positive=True)
    rhs = -mu0_val * R0**2 * p_prime - FFprime
    if callable(psi) and not isinstance(psi, sp.Basic):
        # finite-difference evaluation of the elliptic operator
        hR = max(abs(R0), 1.0) * 1e-4
        hZ = max(abs(Z0), 1.0) * 1e-4
        dpsi_dR = (psi(R0 + hR, Z0) - psi(R0 - hR, Z0)) / (2 * hR)
        d2psi_dR2 = (psi(R0 + hR, Z0) - 2 * psi(R0, Z0) + psi(R0 - hR, Z0)) / hR**2
        d2psi_dZ2 = (psi(R0, Z0 + hZ) - 2 * psi(R0, Z0) + psi(R0, Z0 - hZ)) / hZ**2
        lhs = R0 * (d2psi_dR2 / R0 - dpsi_dR / R0**2) + d2psi_dZ2
        return float(lhs - rhs)
    psi_expr = sp.sympify(psi)
    # Delta* psi = R d/dR( (1/R) dpsi/dR ) + d2psi/dZ2
    star = R * sp.diff((1 / R) * sp.diff(psi_expr, R), R) + sp.diff(psi_expr, Z, 2)
    lhs = float(star.subs({R: R0, Z: Z0}))
    return float(lhs - rhs)
    # check: Solovev psi = (R**2 - R0**2)**2 / 8 + Z**2 * R0**2 / 2 type form gives constant Delta* psi;
    #        for psi = c*R**2 -> Delta* psi = 0 (R d/dR(2c) ... ) so residual = -rhs, matching algebra.


def mhd_jxb_force(J, B, B_field=None, x=None, dx=1e-3):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fundamentals']
    function: "Lorentz force density f = J x B (full vector cross product). In ideal MHD J = curl(B)/mu_0, so f = (curl B)/mu_0 x B; optionally computes curl B from a field by finite differences."
    y_as_x: ['magnetic_pressure', 'magnetic_tension_force']
    :param J: "Current density 3-vector [Jx,Jy,Jz] in A/m^2 (ignored if B_field given)"
    :param B: "Magnetic field 3-vector [Bx,By,Bz] in tesla"
    :param B_field: "Optional callable (x,y,z)->[Bx,By,Bz]; if given, J = curl(B)/mu_0 evaluated at x"
    :param x: "Evaluation point [x,y,z] in metres (required when B_field is given)"
    :param dx: "Finite-difference step in metres for curl(B)"
    :return: "Lorentz force density 3-vector in N/m^3"
    '''
    if B_field is not None:
        if x is None:
            raise ValueError("x (evaluation point) required when B_field is provided")
        x = np.asarray(x, dtype=float)

        def comp(i, j):
            xp = x.copy(); xp[j] += dx
            xm = x.copy(); xm[j] -= dx
            return (np.asarray(B_field(*xp))[i] - np.asarray(B_field(*xm))[i]) / (2 * dx)

        curlB = np.array([
            comp(2, 1) - comp(1, 2),   # dBz/dy - dBy/dz
            comp(0, 2) - comp(2, 0),   # dBx/dz - dBz/dx
            comp(1, 0) - comp(0, 1),   # dBy/dx - dBx/dy
        ])
        J_vec = curlB / mu_0
        B_vec = np.asarray(B_field(*x), dtype=float)
    else:
        J_vec = np.asarray(J, dtype=float)
        B_vec = np.asarray(B, dtype=float)
    return np.cross(J_vec, B_vec)
    # check: J=[0,0,Jz], B=[Bx,0,0] -> f=[0, Jz*Bx, 0] (perpendicular);
    #        J parallel B (J=[0,0,Jz], B=[0,0,Bz]) -> f=[0,0,0] (force-free).


def rayleigh_taylor_mhd_growth(rho_profile=None, B_profile=None, k_wave=1.0, g_eff=1.0,
                               z_bounds=(-5.0, 5.0), n_grid=400, mu_0_val=None,
                               g_eff_legacy=None, rho_heavy=None, rho_light=None, B_parallel=None):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['MHD Instabilities']
    function: "MHD Rayleigh-Taylor growth rate from the continuously stratified Sturm-Liouville eigenproblem: gamma^2 [(rho xi')' - k^2 rho xi] + [(M xi')' - k^2 M xi + k^2 g rho' xi] = 0 with M=(k.B)^2/mu_0, xi(boundaries)=0. Discretized to a generalized eigenproblem A xi = gamma^2 B_mat xi; returns the largest (most unstable) gamma^2. Sharp-interface limit recovers gamma^2 = g k (rho_h-rho_l)/(rho_h+rho_l) - (k.B)^2/(mu_0(rho_h+rho_l))."
    y_as_x: []
    :param rho_profile: "Callable rho(z)->kg/m^3 density stratification"
    :param B_profile: "Callable B(z)->tesla, the field component along k (B_parallel(z))"
    :param k_wave: "Wavenumber magnitude in m^-1"
    :param g_eff: "Effective gravity in m/s^2 (gravity points in -z; heavy fluid on top is unstable)"
    :param z_bounds: "(zmin,zmax) vertical domain in metres"
    :param n_grid: "Number of interior grid points for finite differences"
    :param mu_0_val: "Permeability (auto -> mu_0)"
    :param g_eff_legacy: "(legacy positional) effective gravity; if set, builds a sharp tanh step from the scalars below"
    :param rho_heavy: "(legacy) heavy-fluid density kg/m^3 -> tanh profile"
    :param rho_light: "(legacy) light-fluid density kg/m^3 -> tanh profile"
    :param B_parallel: "(legacy) uniform field along k in tesla -> constant B profile"
    :return: "Largest growth rate squared gamma^2 in s^-2 (positive = unstable)"
    '''
    import scipy.linalg as _la
    if mu_0_val is None:
        mu_0_val = mu_0
    # Legacy / convenience: build smooth tanh profiles from the old scalar signature.
    if rho_profile is None:
        if rho_heavy is None or rho_light is None:
            raise ValueError("Provide rho_profile(z) or (rho_heavy, rho_light)")
        g_use = g_eff_legacy if g_eff_legacy is not None else g_eff
        g_eff = g_use
        zmid = 0.5 * (z_bounds[0] + z_bounds[1])
        # Sharp transition (<< 1/k) but resolved by the grid; n_grid sharpens it toward
        # the zero-width sharp-interface (Atwood) limit. ~3 grid cells wide.
        h_grid = (z_bounds[1] - z_bounds[0]) / (int(n_grid) + 1)
        width = max(0.004 * (z_bounds[1] - z_bounds[0]), 3.0 * h_grid)
        rho_l, rho_h = float(rho_light), float(rho_heavy)
        # heavy on top (z>mid): rho increases with z -> unstable
        rho_profile = lambda z, _zm=zmid, _w=width: 0.5 * (rho_h + rho_l) + 0.5 * (rho_h - rho_l) * np.tanh((z - _zm) / _w)
        if B_profile is None:
            Bp = 0.0 if B_parallel is None else float(B_parallel)
            B_profile = lambda z, _b=Bp: _b
    if B_profile is None:
        B_profile = lambda z: 0.0

    k = float(k_wave)
    g = float(g_eff)
    za, zb = z_bounds
    N = int(n_grid)
    z = np.linspace(za, zb, N + 2)        # include boundary nodes
    h = z[1] - z[0]
    zin = z[1:-1]                          # interior (Dirichlet xi=0 at ends)
    rho = np.array([float(rho_profile(zz)) for zz in z])
    M = np.array([(k * float(B_profile(zz)))**2 / mu_0_val for zz in z])
    drho = np.gradient(rho, z)            # rho'(z)

    n = N
    A = np.zeros((n, n))      # operator acting -> -[ (M xi')' - k^2 M xi + k^2 g rho' xi ]
    Bm = np.zeros((n, n))     # operator -> [ (rho xi')' - k^2 rho xi ]
    for idx in range(n):
        i = idx + 1           # index into full z array
        # face-centered coefficients for the self-adjoint (p xi')' operator
        rho_ip = 0.5 * (rho[i] + rho[i + 1])
        rho_im = 0.5 * (rho[i] + rho[i - 1])
        M_ip = 0.5 * (M[i] + M[i + 1])
        M_im = 0.5 * (M[i] + M[i - 1])
        # B_mat = (rho xi')' - k^2 rho xi
        Bm[idx, idx] += -(rho_ip + rho_im) / h**2 - k**2 * rho[i]
        if idx + 1 < n:
            Bm[idx, idx + 1] += rho_ip / h**2
        if idx - 1 >= 0:
            Bm[idx, idx - 1] += rho_im / h**2
        # L_M = (M xi')' - k^2 M xi + k^2 g rho' xi ; A = -L_M
        Aself = -((M_ip + M_im) / h**2 + k**2 * M[i]) + k**2 * g * drho[i]
        A[idx, idx] += -(Aself)
        if idx + 1 < n:
            A[idx, idx + 1] += -(M_ip / h**2)
        if idx - 1 >= 0:
            A[idx, idx - 1] += -(M_im / h**2)
    # Generalized eigenproblem A xi = gamma^2 B_mat xi
    eigvals = _la.eig(A, Bm, right=False)
    ev = eigvals[np.isfinite(eigvals)]
    ev = ev[np.abs(ev.imag) < 1e-6 * (1.0 + np.abs(ev.real))].real
    return float(np.max(ev))
    # check: sharp step rho_h=2, rho_l=1, B=0, k=1, g=1 -> gamma^2 -> g k (1/3) = 0.333 (Atwood);
    #        adding (k B)^2/mu_0 = g k (rho_h-rho_l) drives gamma^2 -> 0 (magnetic stabilization threshold).
