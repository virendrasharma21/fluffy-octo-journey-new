def fast_magnetosonic_speed(v_A, c_s, theta_kB=0, mode='fast'):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['MHD Waves']
    function: "Fast/slow magnetosonic phase speed from the MHD biquadratic dispersion relation as a function of the angle theta_kB between k and B: v^2 = (1/2)[(v_A^2+c_s^2) +/- sqrt((v_A^2+c_s^2)^2 - 4 v_A^2 c_s^2 cos^2(theta))], fast=+, slow=-. Recovers sqrt(v_A^2+c_s^2) at theta=90 deg and (max,min)(v_A,c_s) at theta=0."
    y_as_x: []
    :param v_A: "Alfven velocity in m/s"
    :param c_s: "Sound speed in m/s"
    :param theta_kB: "Angle between k and B in radians (90 deg = perpendicular propagation)"
    :param mode: "'fast' for the + root (fast magnetosonic), 'slow' for the - root (slow magnetosonic)"
    :return: "Magnetosonic phase speed in m/s"
    '''
    s = v_A**2 + c_s**2
    disc = s**2 - 4.0 * v_A**2 * c_s**2 * np.cos(theta_kB)**2
    disc = max(disc, 0.0)  # guard tiny negative round-off
    root = np.sqrt(disc)
    if mode == 'fast':
        v2 = 0.5 * (s + root)
    elif mode == 'slow':
        v2 = 0.5 * (s - root)
    else:
        raise ValueError("mode must be 'fast' or 'slow'")
    return float(np.sqrt(max(v2, 0.0)))
    # check: v_A=1e5, c_s=5e4, theta=pi/2 -> fast=sqrt(v_A^2+c_s^2)=1.1180e5, slow=0;
    #        theta=0 -> fast=max(v_A,c_s)=1e5, slow=min=5e4 (parallel decoupling)


def grad_shafranov_flux(psi_func, R0, Z0, p_prime_func, FFprime_func, mu0=mu_0, h=1e-4):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fusion MHD', 'Equilibrium']
    function: "Grad-Shafranov elliptic operator residual computed from the flux function psi(R,Z) by finite differences: residual = Delta*psi + mu0 R^2 p'(psi) + F F'(psi), where Delta*psi = d2psi/dR2 - (1/R) dpsi/dR + d2psi/dZ2 = R d/dR((1/R) dpsi/dR) + d2psi/dZ2. Zero residual <=> equilibrium."
    y_as_x: []
    :param psi_func: "Callable psi(R,Z) returning the poloidal flux (Wb) at major radius R, height Z"
    :param R0: "Major radius R of the evaluation point in metres"
    :param Z0: "Height Z of the evaluation point in metres"
    :param p_prime_func: "Callable p'(psi) = dp/dpsi (pressure source profile)"
    :param FFprime_func: "Callable F F'(psi) = F dF/dpsi (toroidal-field source profile)"
    :param mu0: "Vacuum permeability in H/m (default mu_0)"
    :param h: "Finite-difference step in metres for the R and Z derivatives"
    :return: "Grad-Shafranov residual (0 at equilibrium); SI mixed units"
    '''
    # Central finite differences of psi about (R0, Z0).
    dpsi_dR = (psi_func(R0 + h, Z0) - psi_func(R0 - h, Z0)) / (2.0 * h)
    d2psi_dR2 = (psi_func(R0 + h, Z0) - 2.0 * psi_func(R0, Z0) + psi_func(R0 - h, Z0)) / h**2
    d2psi_dZ2 = (psi_func(R0, Z0 + h) - 2.0 * psi_func(R0, Z0) + psi_func(R0, Z0 - h)) / h**2
    # Delta* psi = R d/dR((1/R) dpsi/dR) + d2psi/dZ2 = d2psi/dR2 - (1/R) dpsi/dR + d2psi/dZ2
    delta_star = d2psi_dR2 - dpsi_dR / R0 + d2psi_dZ2
    psi0 = psi_func(R0, Z0)
    rhs = -mu0 * R0**2 * p_prime_func(psi0) - FFprime_func(psi0)
    return float(delta_star - rhs)
    # check: psi(R,Z)=R^2*Z (source-free) -> Delta*psi = 2Z - (1/R)*2RZ + 0 = 0, residual~0;
    #        Solov'ev psi=(R^2 Z^2) with constant p',FF' reproduces RHS within FD tolerance


def mhd_current_from_curl(B_func, r0=(0.0, 0.0, 0.0), h=1e-6):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fundamentals']
    function: "Ampere's law J = curl(B)/mu0 computed as the genuine vector curl of the magnetic field B(x,y,z) by central finite differences: J_x=(dBz/dy-dBy/dz)/mu0, J_y=(dBx/dz-dBz/dx)/mu0, J_z=(dBy/dx-dBx/dy)/mu0."
    y_as_x: []
    :param B_func: "Callable B(x,y,z) returning np.array([Bx,By,Bz]) in tesla"
    :param r0: "Tuple (x,y,z) evaluation point in metres"
    :param h: "Finite-difference step in metres"
    :return: "Current density vector J = curl(B)/mu0 as np.array([Jx,Jy,Jz]) in A/m^2"
    '''
    x0, y0, z0 = r0

    def B(x, y, z):
        return np.asarray(B_func(x, y, z), dtype=float)

    dBdx = (B(x0 + h, y0, z0) - B(x0 - h, y0, z0)) / (2.0 * h)
    dBdy = (B(x0, y0 + h, z0) - B(x0, y0 - h, z0)) / (2.0 * h)
    dBdz = (B(x0, y0, z0 + h) - B(x0, y0, z0 - h)) / (2.0 * h)
    curl = np.array([
        dBdy[2] - dBdz[1],   # dBz/dy - dBy/dz
        dBdz[0] - dBdx[2],   # dBx/dz - dBz/dx
        dBdx[1] - dBdy[0],   # dBy/dx - dBx/dy
    ])
    return curl / mu_0
    # check: B=(0,B0*x,0), B0=1e-3 -> J_z=dBy/dx/mu0=1e-3/mu0~795.8 A/m^2;
    #        force-free B=(sin z,cos z,0): curl(B)=B so J=B/mu0


def mri_growth_rate(Omega_rot, k_z, v_A, q_shear=1.5):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['MHD Instabilities', 'Accretion']
    function: "Magnetorotational instability growth rate s(k_z) from the local Boussinesq dispersion relation omega^4 - omega^2[kappa^2 + 2 X] + X[X - 2 q Omega^2] = 0, with X=(k_z v_A)^2 and epicyclic kappa^2 = 2(2-q)Omega^2. The unstable branch has omega^2<0; s = sqrt(-omega^2), 0 if stable. Maximised over k_z it recovers s_max=(q/2)Omega."
    y_as_x: []
    :param Omega_rot: "Angular rotation rate in rad/s"
    :param k_z: "Vertical wavenumber in m^-1"
    :param v_A: "Alfven velocity in m/s"
    :param q_shear: "Shear parameter q = -dlnOmega/dlnr (3/2 for Keplerian)"
    :return: "MRI growth rate s(k_z) in s^-1 (0 if stable)"
    '''
    X = (k_z * v_A)**2
    kappa2 = 2.0 * (2.0 - q_shear) * Omega_rot**2
    b = kappa2 + 2.0 * X
    cc = X * (X - 2.0 * q_shear * Omega_rot**2)
    disc = b**2 - 4.0 * cc
    if disc < 0.0:
        return 0.0
    omega2_minus = 0.5 * (b - np.sqrt(disc))  # smaller root; unstable when negative
    if omega2_minus < 0.0:
        return float(np.sqrt(-omega2_minus))
    return 0.0
    # check: Omega=1e-7, q=1.5, k_z v_A = sqrt(15/16)*Omega -> s=0.75*Omega=7.5e-8 (derived maximum);
    #        k_z v_A=0 -> s=0; k_z v_A >> sqrt(2q) Omega -> stable -> s=0


def neoclassical_tearing_mode_width(Delta_prime, beta_p, eps_aspect, L_q, L_p, w_c,
                                    r_s, a_bs=6.35, a_pol=1.0):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fusion MHD', 'Instabilities']
    function: "Saturated neoclassical tearing mode island width from the modified Rutherford equation. Solves dw/dt=0, i.e. f(w)=Delta_prime*r_s + a_bs*beta_p*sqrt(eps)*(L_q/L_p)/w - a_pol*w_c^2/w = 0, by root-finding (scipy.optimize.brentq). Returns 0 when no positive root exists (no NTM without net bootstrap drive)."
    y_as_x: []
    :param Delta_prime: "Tearing stability index Delta' in m^-1 (stabilizing when < 0)"
    :param beta_p: "Poloidal beta"
    :param eps_aspect: "Inverse aspect ratio epsilon = r_s/R"
    :param L_q: "Safety-factor gradient scale length in metres"
    :param L_p: "Pressure gradient scale length in metres"
    :param w_c: "Polarization/transport critical width in metres"
    :param r_s: "Rational surface radius in metres"
    :param a_bs: "Bootstrap-drive coefficient (default 6.35)"
    :param a_pol: "Polarization-term coefficient (default 1.0)"
    :return: "Saturated island width w_sat in metres (0 if stable)"
    '''
    drive = a_bs * beta_p * np.sqrt(eps_aspect) * (L_q / L_p) - a_pol * w_c**2

    def f(w):
        return Delta_prime * r_s + drive / w

    # f(w) = Delta'*r_s + drive/w. For Delta'<0 a positive root exists only if drive>0.
    w_lo, w_hi = 1e-9, 10.0 * r_s + 1.0
    if f(w_lo) * f(w_hi) >= 0.0:
        # Analytic root w = -drive/(Delta'*r_s); valid only if positive.
        if Delta_prime != 0.0:
            w_an = -drive / (Delta_prime * r_s)
            if w_an > 0.0:
                return float(w_an)
        return 0.0
    from scipy import optimize as _opt
    return float(_opt.brentq(f, w_lo, w_hi))
    # check: Delta'<0, positive net bootstrap drive, small w_c -> finite w_sat>0 = drive/(|Delta'| r_s);
    #        bootstrap set to zero (a_bs=0) -> drive<0 -> no positive root -> w_sat=0


def coronal_heating_rate_estimate(B_field, v_field, cross_section, eta_field=None):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Astrophysical MHD', 'Solar Physics']
    function: "Area-averaged Poynting heating flux into the corona, F_H = (1/A) integral_A (S . n) dA with S = (E x B)/mu0 and E = -v x B, evaluated by 2D quadrature over a loop cross-section. This is the real field integral that replaces the fixed 1e4 W/m^2 active-region requirement (used only as an order-of-magnitude check)."
    y_as_x: []
    :param B_field: "Callable B(x,y,z) returning np.array([Bx,By,Bz]) in tesla"
    :param v_field: "Callable v(x,y,z) returning np.array([vx,vy,vz]) plasma velocity in m/s"
    :param cross_section: "Dict with 'center' (x,y,z), 'normal' unit vector along the loop axis, two in-plane basis vectors 'e1','e2', and half-extents 'a','b' (metres) of the rectangular cross-section"
    :param eta_field: "Optional callable eta(x,y,z) magnetic diffusivity (m^2/s); unused for the Poynting flux, reserved for Ohmic Q=eta|J|^2"
    :return: "Area-averaged normal Poynting flux into the corona in W/m^2"
    '''
    cen = np.asarray(cross_section['center'], dtype=float)
    n_hat = np.asarray(cross_section['normal'], dtype=float)
    n_hat = n_hat / np.linalg.norm(n_hat)
    e1 = np.asarray(cross_section['e1'], dtype=float)
    e2 = np.asarray(cross_section['e2'], dtype=float)
    a = float(cross_section['a'])
    b = float(cross_section['b'])

    def Sn(s, t):
        # Point on the cross-section parameterised by (s,t) in [-a,a]x[-b,b].
        r = cen + s * e1 + t * e2
        B = np.asarray(B_field(*r), dtype=float)
        v = np.asarray(v_field(*r), dtype=float)
        E = -np.cross(v, B)
        S = np.cross(E, B) / mu_0
        return float(np.dot(S, n_hat))

    from scipy import integrate as _int
    total, _ = _int.dblquad(lambda t, s: Sn(s, t), -a, a, lambda s: -b, lambda s: b)
    area = (2.0 * a) * (2.0 * b)
    return float(abs(total) / area)
    # check: B=(B_perp,0,B_g) with B_perp=B_g=1e-2, v=(v_perp,0,0), v_perp=1e3 -> |S_z|=v_perp*B_perp*B_g/mu0
    #        ~ (1e-2*1e-2/1.2566e-6)*1e3 ~ 7.96e4 W/m^2, order of the 1e4-1e5 active-region requirement


def cross_helicity_mhd(v_field, B_field, bounds):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fundamentals', 'Ideal MHD']
    function: "Cross helicity H_c = integral_V v(x).B(x) d^3x computed by 3D volume quadrature (scipy.integrate.tplquad) of the full 3-vector dot product v.B. Conserved in ideal MHD."
    y_as_x: []
    :param v_field: "Callable v(x,y,z) returning np.array([vx,vy,vz]) velocity field in m/s"
    :param B_field: "Callable B(x,y,z) returning np.array([Bx,By,Bz]) magnetic field in tesla"
    :param bounds: "Tuple ((x0,x1),(y0,y1),(z0,z1)) defining the integration box in metres"
    :return: "Cross helicity H_c in m^4/s * T (i.e. v.B integrated over volume)"
    '''
    (x0, x1), (y0, y1), (z0, z1) = bounds

    def integrand(z, y, x):
        v = np.asarray(v_field(x, y, z), dtype=float)
        B = np.asarray(B_field(x, y, z), dtype=float)
        return float(np.dot(v, B))

    from scipy import integrate as _int
    val, _ = _int.tplquad(integrand, x0, x1,
                          lambda x: y0, lambda x: y1,
                          lambda x, y: z0, lambda x, y: z1)
    return float(val)
    # check: uniform aligned v=(v0,0,0), B=(B0,0,0) over box volume V -> H_c=v0*B0*V;
    #        orthogonal v perp B -> H_c=0


def mhd_grad_shafranov_simplified(psi, R0, Z0, p_prime, FFprime, mu0=mu_0):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fusion MHD']
    function: "Grad-Shafranov elliptic operator and residual evaluated symbolically (sympy) on a supplied flux function psi(R,Z): Delta*psi = R d/dR((1/R) dpsi/dR) + d2psi/dZ2 = -mu0 R^2 p'(psi) - F F'(psi). Returns residual = Delta*psi - (-mu0 R^2 p' - FFprime) at (R0,Z0)."
    y_as_x: ['grad_shafranov_flux']
    :param psi: "Callable psi(R_sym, Z_sym) returning a sympy expression in the two sympy symbols (the flux function)"
    :param R0: "Major radius R of the evaluation point in metres"
    :param Z0: "Height Z of the evaluation point in metres"
    :param p_prime: "Pressure source term p'(psi) = dp/dpsi at the evaluation point (constant value)"
    :param FFprime: "Toroidal-field source term F F'(psi) at the evaluation point (constant value)"
    :param mu0: "Vacuum permeability in H/m (default mu_0)"
    :return: "Grad-Shafranov residual at (R0,Z0) as a float (0 at equilibrium)"
    '''
    R, Z = sp.symbols('R Z', positive=True)
    psi_expr = psi(R, Z)
    # Delta* psi = R d/dR((1/R) dpsi/dR) + d2psi/dZ2
    delta_star = R * sp.diff((1 / R) * sp.diff(psi_expr, R), R) + sp.diff(psi_expr, Z, 2)
    rhs = -mu0 * R**2 * p_prime - FFprime
    residual = sp.simplify(delta_star - rhs)
    return float(residual.subs({R: R0, Z: Z0}))
    # check: psi=R^2*Z, p'=0, FF'=0 -> Delta*psi = R*d/dR((1/R)*2RZ)+0 = R*d/dR(2Z)=0, residual=0;
    #        psi=R^2 -> Delta*psi = R*d/dR((1/R)*2R) = R*d/dR(2)=0


def mhd_jxb_force(J, B, B_field=None, r0=None, h=1e-6):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fundamentals']
    function: "Lorentz force density f = J x B as a genuine 3-vector cross product (preserving direction, the sin(theta) factor, and the force-free J||B case f=0). If a magnetic-field callable B_field is supplied, J is first computed as the real curl J = curl(B)/mu0 at r0 by finite differences and crossed with B(r0)."
    y_as_x: ['magnetic_pressure', 'magnetic_tension_force']
    :param J: "Current density vector np.array([Jx,Jy,Jz]) in A/m^2 (used when B_field is None)"
    :param B: "Magnetic field vector np.array([Bx,By,Bz]) in tesla"
    :param B_field: "Optional callable B(x,y,z)->np.array([Bx,By,Bz]); if given, J=curl(B)/mu0 at r0 is used"
    :param r0: "Optional tuple (x,y,z) at which to evaluate curl(B) when B_field is given (metres)"
    :param h: "Finite-difference step in metres for curl(B)"
    :return: "Lorentz force density vector f = J x B as np.array([fx,fy,fz]) in N/m^3"
    '''
    if B_field is not None:
        x0, y0, z0 = r0

        def Bf(x, y, z):
            return np.asarray(B_field(x, y, z), dtype=float)

        dBdx = (Bf(x0 + h, y0, z0) - Bf(x0 - h, y0, z0)) / (2.0 * h)
        dBdy = (Bf(x0, y0 + h, z0) - Bf(x0, y0 - h, z0)) / (2.0 * h)
        dBdz = (Bf(x0, y0, z0 + h) - Bf(x0, y0, z0 - h)) / (2.0 * h)
        curlB = np.array([
            dBdy[2] - dBdz[1],
            dBdz[0] - dBdx[2],
            dBdx[1] - dBdy[0],
        ])
        J_vec = curlB / mu_0
        B_vec = Bf(x0, y0, z0)
    else:
        J_vec = np.asarray(J, dtype=float)
        B_vec = np.asarray(B, dtype=float)
    return np.cross(J_vec, B_vec)
    # check: J=[0,0,Jz], B=[Bx,0,0] -> f=[0, Jz*Bx, 0] (perpendicular);
    #        J=[0,0,Jz] || B=[0,0,Bz] -> f=[0,0,0] (force-free);
    #        force-free field B=(sin z,cos z,0) -> J=B/mu0 -> f = J x B = 0
