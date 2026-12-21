def cmb_lensing_potential(Phi_of_chi, chi_source, n_grid=500, break_points=None):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Physics', 'Lensing']
    function: "CMB lensing potential as a line-of-sight projection integral psi(n) = -2*integral_0^{chi_s} [(chi_s - chi)/(chi*chi_s)]*Phi(chi) dchi, with the lensing kernel (chi_s-chi)/(chi*chi_s)"
    y_as_x: []
    :param Phi_of_chi: "Callable Phi(chi): dimensionless gravitational potential along the line of sight as a function of comoving distance chi (same units as chi_source)"
    :param chi_source: "Comoving distance to the source screen chi_s (e.g. last-scattering), in metres or Mpc; integration upper limit"
    :param n_grid: "Number of quadrature subdivisions / limit passed to the integrator (resolution control)"
    :param break_points: "Optional sequence of chi values where Phi is singular/discontinuous (e.g. thin screens), passed to the adaptive integrator as break points; None for smooth fields"
    :return: "Lensing potential psi (dimensionless), the kernel-weighted projection of Phi"
    '''
    import numpy as np
    from scipy import integrate

    chi_s = float(chi_source)
    if chi_s <= 0:
        return 0.0

    def integrand(chi):
        # lensing kernel (chi_s - chi)/(chi*chi_s) times the 3D potential
        return -2.0 * Phi_of_chi(chi) * (chi_s - chi) / (chi * chi_s)

    # The kernel ~1/chi near chi->0 is integrable for a regular Phi; start just off 0.
    eps = chi_s * 1e-9
    pts = None
    if break_points is not None:
        pts = [p for p in break_points if eps < p < chi_s]
        if not pts:
            pts = None
    val, _ = integrate.quad(integrand, eps, chi_s, limit=int(n_grid), points=pts)
    return float(val)
    # check: thin screen at chi_l, constant Phi0 over [chi_l, chi_l+dl], chi_s far behind
    #   -> psi ~ -2*Phi0*(chi_s-chi_l)/(chi_l*chi_s)*dl  (single-screen / pass-through limit);
    #   Phi==0 -> psi==0.


def cosmo_distance_modulus(z, H0=67.4, Omega_m=0.315, Omega_L=0.685):
    '''
    domain: ['Cosmology']
    subdomain: ['Observational Cosmology']
    function: "Distance modulus from the integrated expansion history: d_L(z)=(1+z)(c/H0)*integral_0^z dz'/E(z'), E(z)=sqrt(Omega_m(1+z)^3+Omega_k(1+z)^2+Omega_L), Omega_k=1-Omega_m-Omega_L; mu=5*log10(d_L/10pc)"
    y_as_x: ['distance_modulus']
    :param z: "Source redshift"
    :param H0: "Hubble constant in km/s/Mpc"
    :param Omega_m: "Present matter density parameter"
    :param Omega_L: "Present dark-energy (Lambda) density parameter"
    :return: "Distance modulus mu = m - M in magnitudes"
    '''
    import numpy as np
    from scipy import integrate
    from scipy import constants as const

    Omega_k = 1.0 - Omega_m - Omega_L

    def inv_E(zp):
        return 1.0 / np.sqrt(Omega_m * (1.0 + zp)**3
                             + Omega_k * (1.0 + zp)**2
                             + Omega_L)

    integral, _ = integrate.quad(inv_E, 0.0, z)

    H0_SI = H0 * 1.0e3 / const.parsec / 1.0e6      # km/s/Mpc -> 1/s
    D_H = const.c / H0_SI                            # Hubble distance, metres
    if abs(Omega_k) < 1e-8:
        d_C = D_H * integral                         # comoving distance, flat
    elif Omega_k > 0:
        sk = np.sqrt(Omega_k)
        d_C = D_H / sk * np.sinh(sk * integral)
    else:
        sk = np.sqrt(-Omega_k)
        d_C = D_H / sk * np.sin(sk * integral)
    d_L = (1.0 + z) * d_C                             # luminosity distance, metres

    pc = const.parsec
    mu = 5.0 * np.log10(d_L / (10.0 * pc))
    return float(mu)
    # check: z=0.1, H0=70, Om=0.3, OL=0.7 -> d_L ~ 475 Mpc, mu ~ 38.3;
    #   low-z: d_L -> c*z/H0, mu -> distance_modulus(c*z/H0 in Mpc); z=1 -> mu ~ 44.1.


def nfw_enclosed_mass(rho_s, r_s, r, n_pts=400):
    '''
    domain: ['Cosmology']
    subdomain: ['Structure Formation', 'Dark Matter']
    function: "NFW enclosed mass by quadrature of the density profile: M(r)=integral_0^r 4*pi*r'^2*rho_NFW(r') dr', rho_NFW(r)=rho_s/((r/r_s)(1+r/r_s)^2)"
    y_as_x: ['nfw_rotation_curve']
    :param rho_s: "Scale density in kg/m^3"
    :param r_s: "Scale radius in metres"
    :param r: "Radius in metres"
    :param n_pts: "Integrator subdivision limit (resolution control)"
    :return: "Enclosed mass in kg"
    '''
    import numpy as np
    from scipy import integrate

    def integrand(rp):
        x = rp / r_s
        rho = rho_s / (x * (1.0 + x)**2)
        return 4.0 * np.pi * rp**2 * rho

    # integrand ~ 4*pi*rho_s*rp/r_s near 0 (finite); start slightly off 0 for safety
    eps = r_s * 1e-12
    M, _ = integrate.quad(integrand, eps, r, limit=int(n_pts))
    return float(M)
    # check: r=r_s -> M = 4*pi*rho_s*r_s^3*(ln2 - 1/2) (closed-form NFW);
    #   rho_s=1e-21, r_s=3e19 -> ~ matches 4*pi*rho_s*r_s^3*(ln2-0.5).
def jerk_parameter(Omega_m, Omega_Lambda, w=-1.0, z=0.0):
    '''
    domain: ['Cosmology']
    subdomain: ['Friedmann Models']
    function: "Cosmographic jerk j(z) from the expansion history: with E(z)=sqrt(Omega_m(1+z)^3+Omega_de(1+z)^{3(1+w)}+Omega_Lambda) and q(z)=(1+z)E'/E-1, j=q(2q+1)+(1+z)dq/dz; H',q' from sympy.diff. Omega_de=1-Omega_m-Omega_Lambda (flat)."
    y_as_x: ['deceleration_parameter']
    :param Omega_m: "Present matter density parameter"
    :param Omega_Lambda: "Cosmological-constant density parameter (the non-evolving piece)"
    :param w: "Constant equation-of-state of the evolving dark-energy component Omega_de=1-Omega_m-Omega_Lambda (w=-1 reproduces LCDM)"
    :param z: "Redshift at which to evaluate the jerk"
    :return: "Dimensionless jerk parameter j(z) (=1 for pure LCDM)"
    '''
    import sympy as sp

    zs = sp.Symbol('z', nonnegative=True)
    Ode = 1.0 - Omega_m - Omega_Lambda
    E2 = (Omega_m * (1 + zs)**3
          + Ode * (1 + zs)**(3 * (1 + w))
          + Omega_Lambda)
    E = sp.sqrt(E2)
    Ep = sp.diff(E, zs)                    # dE/dz via symbolic differentiation
    q = (1 + zs) * Ep / E - 1             # deceleration parameter q(z)
    dq = sp.diff(q, zs)                   # dq/dz
    j_expr = q * (2 * q + 1) + (1 + zs) * dq
    return float(j_expr.subs(zs, z))
    # check: Om=0.3, OLam=0.7, w=-1 -> j=1.0 exactly (LCDM closed form, all z);
    #   flat wCDM j(0)=1+(9/2) w(1+w) Omega_de: w=-0.9, Ode=0.7 -> 0.7165 != 1.


def slow_roll_parameter_epsilon(V_callable, phi, M_pl=None, h=1e-6, return_eta=False):
    '''
    domain: ['Cosmology']
    subdomain: ['Inflation']
    function: "Slow-roll epsilon from the inflaton potential by differentiation: epsilon=(M_pl^2/2)(V'/V)^2 with V'(phi) from a central finite difference of the supplied V(phi); M_pl=sqrt(hbar c/(8 pi G)). Optional eta=M_pl^2 V''/V via the second derivative."
    y_as_x: []
    :param V_callable: "Callable V(phi): inflaton potential as a function of the field value phi (any consistent energy units)"
    :param phi: "Field value phi at which to evaluate the slow-roll parameter (same units assumed by V_callable)"
    :param M_pl: "Reduced Planck mass; if None computed as sqrt(hbar*c/(8*pi*G)). Pass M_pl=1 for reduced-Planck units"
    :param h: "Finite-difference step (in phi units) used for the numerical derivative"
    :param return_eta: "If True return the tuple (epsilon, eta) with eta=M_pl^2 V''/V; otherwise return epsilon"
    :return: "Slow-roll parameter epsilon (dimensionless), or (epsilon, eta) if return_eta"
    '''
    import numpy as np

    if M_pl is None:
        from scipy import constants as const
        M_pl = np.sqrt(const.hbar * const.c / (8.0 * np.pi * const.G))

    # Scale the finite-difference step to the field magnitude to avoid round-off:
    # ~eps_machine^(1/3) for the first derivative, ^(1/4) for the second.
    scale = max(abs(phi), 1.0)
    h1 = h * scale
    V0 = float(V_callable(phi))
    Vp = (float(V_callable(phi + h1)) - float(V_callable(phi - h1))) / (2.0 * h1)
    epsilon = 0.5 * M_pl**2 * (Vp / V0)**2
    if return_eta:
        h2 = max(h, 1e-4) * scale            # larger step: V'' is far more round-off sensitive
        Vpp = (float(V_callable(phi + h2)) - 2.0 * V0 + float(V_callable(phi - h2))) / h2**2
        eta = M_pl**2 * Vpp / V0
        return float(epsilon), float(eta)
    return float(epsilon)
    # check: V=0.5*m^2*phi^2, M_pl=1 -> epsilon=2/phi^2; phi=15 -> 2/225=0.008889;
    #   slow-roll ends epsilon=1 at phi=sqrt(2)*M_pl; eta for this V = 2*M_pl^2/phi^2 = epsilon.
def mukhanov_sasaki_equation(k, eta_i, eta_f, z_pp_over_z_func, rtol=1e-10, atol=1e-12):
    '''
    domain: ['Cosmology']
    subdomain: ['Cosmological Perturbations', 'Mukhanov-Sasaki Equation']
    function: "Integrate the Mukhanov-Sasaki mode equation v_k'' + (k^2 - z''/z(eta))v_k = 0 from sub-horizon Bunch-Davies vacuum v->e^{-ik eta}/sqrt(2k) at eta_i to eta_f via solve_ivp, returning the mode amplitude |v_k(eta_f)|"
    y_as_x: []
    :param k: "Comoving wavenumber k (1/length or 1/conformal-time, consistent with eta and z''/z)"
    :param eta_i: "Initial (sub-horizon, |k*eta_i|>>1) conformal time where the Bunch-Davies vacuum is imposed; typically large and negative"
    :param eta_f: "Final conformal time at which to report the mode amplitude (e.g. super-horizon, |k*eta_f|<<1)"
    :param z_pp_over_z_func: "Callable eta -> z''/z, the background pump term (e.g. 2/eta^2 in de Sitter)"
    :param rtol: "Relative tolerance for the ODE integrator"
    :param atol: "Absolute tolerance for the ODE integrator"
    :return: "Mode amplitude |v_k(eta_f)| (float) from the integrated complex mode function"
    '''
    import numpy as np
    from scipy import integrate

    sqrt2k = np.sqrt(2.0 * k)
    # Bunch-Davies sub-horizon vacuum: v -> e^{-ik eta}/sqrt(2k), v' -> -ik e^{-ik eta}/sqrt(2k)
    v0 = np.exp(-1j * k * eta_i) / sqrt2k
    vp0 = -1j * k * np.exp(-1j * k * eta_i) / sqrt2k

    def rhs(eta, y):
        v, vp = y
        return [vp, -(k**2 - z_pp_over_z_func(eta)) * v]

    sol = integrate.solve_ivp(rhs, [eta_i, eta_f], [v0, vp0],
                              method='DOP853', rtol=rtol, atol=atol)
    v_f = sol.y[0, -1]
    return float(abs(v_f))
    # check: de Sitter z''/z=2/eta^2, exact v=e^{-ik eta}(1 - i/(k eta))/sqrt(2k);
    #   k=1, eta_i=-1000, eta_f=-0.01 -> |v|->1/(sqrt(2k) k|eta_f|)=70.71 (matches exact);
    #   sub-horizon k^2>>z''/z -> oscillatory |v|~1/sqrt(2k).


def scalar_field_equation_of_state(V_func, dV_func, phi0, phidot0, t_eval,
                                   H_func=None, M_pl=1.0):
    '''
    domain: ['Cosmology']
    subdomain: ['Dark Energy', 'Quintessence']
    function: "Quintessence w(t) along the integrated trajectory: solve the FRW Klein-Gordon equation phi''+3H phi'+dV/dphi=0 with H=sqrt((0.5 phi'^2+V)/(3 M_pl^2)) (8 pi G=M_pl^{-2}), then w=(0.5 phi'^2 - V)/(0.5 phi'^2 + V) at t_eval"
    y_as_x: ['cpl_dark_energy_eos']
    :param V_func: "Callable V(phi): scalar-field potential (reduced-Planck units by default)"
    :param dV_func: "Callable dV/dphi(phi); if None it is obtained by central finite difference of V_func"
    :param phi0: "Initial field value phi(0)"
    :param phidot0: "Initial field velocity phi'(0)"
    :param t_eval: "Time at which to evaluate the equation of state"
    :param H_func: "Optional callable t -> H(t); if None H is taken self-consistently from the Friedmann constraint"
    :param M_pl: "Reduced Planck mass (default 1 for reduced-Planck units; 8 pi G = M_pl^{-2})"
    :return: "Equation-of-state parameter w(t_eval) (dimensionless)"
    '''
    import numpy as np
    from scipy import integrate

    if dV_func is None:
        def dV_func(phi, _V=V_func):
            h = max(abs(phi), 1.0) * 1e-6
            return (float(_V(phi + h)) - float(_V(phi - h))) / (2.0 * h)

    def rhs(t, y):
        phi, phid = y
        if H_func is not None:
            H = float(H_func(t))
        else:
            rho = 0.5 * phid**2 + float(V_func(phi))
            H = np.sqrt(max(rho, 0.0) / (3.0 * M_pl**2))   # Friedmann constraint
        phidd = -3.0 * H * phid - float(dV_func(phi))       # Klein-Gordon in FRW
        return [phid, phidd]

    sol = integrate.solve_ivp(rhs, [0.0, t_eval], [phi0, phidot0],
                              method='RK45', rtol=1e-9, atol=1e-12,
                              max_step=max(t_eval, 1e-6) / 2000.0)
    phi_f, phid_f = sol.y[0, -1], sol.y[1, -1]
    KE = 0.5 * phid_f**2
    Vv = float(V_func(phi_f))
    return float((KE - Vv) / (KE + Vv))
    # check: V=V0 exp(-lambda phi) reaches scaling attractor w=lambda^2/3-1
    #   (lambda=1 -> -2/3, lambda=0.5 -> -11/12); slow-roll V-dominated -> w->-1;
    #   kinetic-dominated (V~0) -> w->+1.
def sunyaev_zeldovich_temperature_decrement(y_compton, x_freq, theta_e=0.0, n_order=4):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Physics', 'SZ Effect']
    function: "Thermal SZ distortion from the Kompaneets diffusion operator: Delta_T/T = y*g(x), g(x) = -[(1/x^2) d/dx(x^4 dn0/dx)]/(x dn0/dx) built by sympy differentiation of the Planck occupation n0=1/(e^x-1) (non-rel limit = x*coth(x/2)-4), plus first-order relativistic correction theta_e*Y1(x)"
    y_as_x: ['sunyaev_zeldovich_temperature_decrement']
    :param y_compton: "Compton y parameter (integral of n_e sigma_T k_B T_e/m_e c^2 dl)"
    :param x_freq: "Dimensionless frequency x = h*nu/(k_B*T_CMB)"
    :param theta_e: "Electron temperature in units of rest mass, theta_e = k_B T_e/(m_e c^2); 0 gives the non-relativistic tSZ"
    :param n_order: "Reserved order control for the relativistic expansion (>=1 includes the Y1 correction)"
    :return: "Fractional temperature change Delta_T/T_CMB"
    '''
    import sympy as sp

    xs = sp.Symbol('x', positive=True)
    n0 = 1 / (sp.exp(xs) - 1)                      # Planck occupation
    dn0 = sp.diff(n0, xs)                          # real differentiation
    g_op = sp.diff(xs**4 * dn0, xs) / xs**2        # Kompaneets diffusion operator on n0
    Y0_expr = -g_op / (xs * dn0)                   # -> x*coth(x/2) - 4 (non-rel spectral shape)
    bracket = float(Y0_expr.subs(xs, x_freq))

    if theta_e != 0.0 and n_order >= 1:
        # First relativistic (Itoh/Nozawa) correction Y1(x) in terms of X=x*coth(x/2), S^2=(x/sinh(x/2))^2
        Xc = xs * sp.cosh(xs / 2) / sp.sinh(xs / 2)
        S2 = (xs / sp.sinh(xs / 2))**2
        Y1 = (-10 + sp.Rational(47, 2) * Xc - sp.Rational(42, 5) * Xc**2
              + sp.Rational(7, 10) * Xc**3
              + S2 * (-sp.Rational(21, 5) + sp.Rational(7, 5) * Xc))
        bracket += theta_e * float(Y1.subs(xs, x_freq))

    return float(y_compton * bracket)
    # check: theta_e=0, x=2 -> y*(2*coth(1)-4) = y*(-1.3739) (closed-form cross-check);
    #   non-rel null at x0=3.830 (bracket=0); theta_e=0.02 pushes the crossover up to ~3.94 (Itoh).


def silk_damping_scale(Omega_b, Omega_m, h_hubble, z_star=1090.0):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Physics']
    function: "Silk damping multipole from the photon-diffusion integral: k_D^{-2}=integral_0^{a_*} [c/(a^2 H)] [R^2/(1+R)+16/15]/(6(1+R) n_e sigma_T a) da over the expansion history (X_e=1), then l_D=k_D*d_C(z_*) with comoving distance d_C=(c/H0) integral dz/E"
    y_as_x: []
    :param Omega_b: "Baryon density parameter Omega_b"
    :param Omega_m: "Matter density parameter Omega_m"
    :param h_hubble: "Reduced Hubble constant H0/(100 km/s/Mpc)"
    :param z_star: "Redshift of last scattering (default 1090)"
    :return: "Silk damping multipole l_D = k_D * d_C(z_*) (dimensionless)"
    '''
    import numpy as np
    from scipy import integrate
    from scipy import constants as const

    c = const.c
    G = const.G
    m_p = const.m_p
    sigma_T = const.physical_constants['Thomson cross section'][0]
    Mpc = const.parsec * 1.0e6

    H0 = h_hubble * 100.0 * 1.0e3 / Mpc                       # 1/s
    Omega_g = 2.47e-5 / h_hubble**2                           # photons today
    Omega_r = Omega_g * (1.0 + 0.2271 * 3.046)               # +neutrinos
    Omega_L = 1.0 - Omega_m - Omega_r                         # flat closure
    a_star = 1.0 / (1.0 + z_star)

    rho_crit0 = 3.0 * H0**2 / (8.0 * np.pi * G)
    rho_b0 = Omega_b * rho_crit0
    X_H = 0.76                                                # hydrogen mass fraction
    n_e0 = X_H * rho_b0 / m_p                                 # ionized H electrons today

    def H_of_a(a):
        return H0 * np.sqrt(Omega_m * a**-3 + Omega_r * a**-4 + Omega_L)

    def R_of_a(a):
        return 0.75 * Omega_b / Omega_g * a                  # 3 rho_b/(4 rho_gamma)

    def integrand(a):
        R = R_of_a(a)
        H = H_of_a(a)
        n_e = n_e0 / a**3
        deta_da = c / (a**2 * H)                              # comoving dchi/da
        bracket = R**2 / (1.0 + R) + 16.0 / 15.0
        return deta_da * (1.0 / (6.0 * (1.0 + R) * n_e * sigma_T * a)) * bracket

    kD2_inv, _ = integrate.quad(integrand, 1e-8, a_star, limit=600)
    k_D = 1.0 / np.sqrt(kD2_inv)                              # comoving 1/m

    def inv_E(z):
        return 1.0 / np.sqrt(Omega_m * (1 + z)**3 + Omega_r * (1 + z)**4 + Omega_L)

    dC_int, _ = integrate.quad(inv_E, 0.0, z_star, limit=400)
    d_C = c / H0 * dC_int                                     # comoving distance, m (flat)
    return float(k_D * d_C)
    # check: Planck (Omega_b h^2=0.0224, Omega_m h^2=0.143, h=0.674) -> k_D~0.206/Mpc,
    #   d_C~13.9 Gpc, l_D=k_D*d_C ~ 2861 (X_e=1 diffusion integral, l_D=k_D*d_A convention);
    #   l_D rises ~ (Omega_b h^2)^{1/2} (more electrons -> shorter mfp -> larger k_D).
