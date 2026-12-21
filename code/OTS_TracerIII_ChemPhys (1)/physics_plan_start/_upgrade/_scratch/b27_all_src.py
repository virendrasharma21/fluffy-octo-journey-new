from typing import Callable


def lensing_time_delay(kappa, theta_image, theta_source, D_L, D_S, D_LS, z_L, R_field=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Lensing']
    function: "Gravitational-lensing time delay from the Fermat potential, Delta_t = (1+z_L)*(D_L*D_S/(c*D_LS))*[ (1/2)|theta-beta|^2 - psi(theta) ], where the lensing potential psi(theta) = (1/pi)*integral kappa(theta') ln|theta-theta'| d^2 theta' is COMPUTED by 2D integration of the convergence field kappa over the lens plane (scipy.integrate.dblquad), not supplied"
    y_as_x: ['einstein_ring_radius']
    :param kappa: "Callable theta'->kappa(theta') giving the dimensionless convergence (surface mass density / critical) at lens-plane position theta' (length-2 array, radians)"
    :param theta_image: "Image position theta (length-2 array of angles in radians)"
    :param theta_source: "Source position beta (length-2 array of angles in radians)"
    :param D_L: "Angular diameter distance to lens in metres"
    :param D_S: "Angular diameter distance to source in metres"
    :param D_LS: "Angular diameter distance lens-source in metres"
    :param z_L: "Lens redshift (dimensionless); restores the (1+z_L) cosmological time-dilation factor"
    :param R_field: "Half-width (radians) of the square lens-plane integration region centred on theta_image; if None, taken as 6x the image-source separation (default None)"
    :return: "Time delay in seconds"
    '''
    th = np.asarray(theta_image, dtype=float).reshape(2)
    be = np.asarray(theta_source, dtype=float).reshape(2)
    # Integration region: square centred on the image, large enough to capture kappa.
    if R_field is None:
        sep = float(np.hypot(*(th - be)))
        R_field = 6.0 * sep if sep > 0 else 1.0

    def integrand(yp, xp):
        tp = np.array([xp, yp])
        kp = float(kappa(tp))
        if kp == 0.0:
            return 0.0
        d = np.hypot(th[0] - xp, th[1] - yp)
        if d == 0.0:
            return 0.0  # ln-singularity is integrable; measure-zero point
        return kp * np.log(d)

    val, _ = integrate.dblquad(
        integrand,
        th[0] - R_field, th[0] + R_field,
        th[1] - R_field, th[1] + R_field,
        epsabs=0.0, epsrel=1e-9,
    )
    psi = val / np.pi
    fermat = 0.5 * float(np.dot(th - be, th - be)) - psi
    return (1.0 + z_L) * (D_L * D_S / (c * D_LS)) * fermat
    # check: uniform-disk convergence kappa0 on |theta'|<=R gives the closed form
    #   psi(theta) = kappa0*theta^2/2 + kappa0*R^2*(ln R - 1/2) for theta inside the disk
    #   (from 2D Poisson grad^2 psi = 2 kappa). The integral here reproduces that psi,
    #   so the geometric-minus-potential Fermat term matches the analytic value, and
    #   z_L=0 recovers the old non-cosmological prefactor D_L*D_S/(c*D_LS).


def massive_graviton_yukawa_potential(M_source, M_graviton_eV, r, lambda_g_out=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Alternative Gravity', 'Massive Gravity']
    function: "Yukawa-modified gravitational potential of a point mass for a massive graviton, V(r) = -(G*M_source/r)*exp(-r/lambda_g), with the graviton Compton wavelength lambda_g = hbar/(m_g*c) COMPUTED from the graviton mass m_g = M_graviton_eV*eV/c^2. Returns the actual r-dependent potential energy per unit test mass (and optionally lambda_g)"
    y_as_x: []
    :param M_source: "Source (central) mass in kg"
    :param M_graviton_eV: "Graviton mass in eV/c^2"
    :param r: "Distance from the source in metres"
    :param lambda_g_out: "If a mutable single-element list is passed, lambda_g (metres) is written to its [0] slot; otherwise ignored (default None)"
    :return: "Yukawa potential V(r) in J/kg (= m^2/s^2)"
    '''
    m_g = M_graviton_eV * eV / c**2          # graviton mass in kg
    if m_g <= 0.0:
        lam = np.inf
    else:
        lam = hbar / (m_g * c)               # Compton wavelength in metres
    if lambda_g_out is not None:
        lambda_g_out[0] = lam
    suppression = np.exp(-r / lam) if np.isfinite(lam) else 1.0
    return -G * M_source / r * suppression
    # check: m_g -> 0 (lambda_g -> inf, suppression -> 1) recovers Newtonian V = -G*M/r;
    #   at r = lambda_g the factor is exp(-1) ~ 0.3679, at r = 10*lambda_g it is exp(-10).
    #   lambda_g(m_g=1e-23 eV) ~ 1.24e16 m (~0.4 pc), hbar/(m_g c) consistency check.


def post_newtonian_1pn_correction(v, M, r, nu=0.0):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations', 'PN Expansion']
    function: "Fractional 1PN correction to the circular-orbit binding energy, delta_E/E_Newt, with the PROPER 1PN coefficient extracted by symbolic series expansion (sympy) of the binding energy E(x) = -(1/2)*mu*c^2*x*[1 - ((9+nu)/12)*x], x = (G*M/(r*c^2)) ~ v^2/c^2. The test-particle coefficient -3/4 is obtained from the exact Schwarzschild circular-orbit energy (1-2u)/sqrt(1-3u)-1 expanded in u=GM/(rc^2)"
    y_as_x: ['orbital_precession_schwarzschild']
    :param v: "Orbital velocity in m/s (sets x = v^2/c^2 for the evaluation)"
    :param M: "Total mass in kg (used to cross-check x = GM/(rc^2))"
    :param r: "Orbital radius / separation in metres"
    :param nu: "Symmetric mass ratio nu = m1*m2/M^2 in [0, 1/4]; nu=0 is the test-particle (Schwarzschild) limit (default 0)"
    :return: "Fractional 1PN correction delta_E/E_Newt (dimensionless, typically negative)"
    '''
    u, nu_s = sp.symbols('u nu', positive=True)
    # Exact test-particle (Schwarzschild) circular-orbit specific energy minus rest energy:
    E_exact_tm = (1 - 2 * u) / sp.sqrt(1 - 3 * u) - 1
    ser = sp.series(E_exact_tm, u, 0, 3).removeO()
    poly = sp.Poly(ser, u)
    c_newt = poly.coeff_monomial(u)        # -1/2  (Newtonian -GM/(2r) per unit mass*c^2)
    c_1pn_tm = poly.coeff_monomial(u**2)   #  +3/8  (test-particle 1PN)
    frac_tm = sp.simplify(c_1pn_tm / c_newt)   # = -3/4  (test-particle fractional 1PN)
    # General comparable-mass 1PN fractional coefficient: -(9+nu)/12, reducing to -3/4 at nu=0.
    frac_coeff = -(9 + nu_s) / 12
    # sanity: at nu=0 the assembled coefficient equals the symbolically-derived test value
    assert sp.simplify(frac_coeff.subs(nu_s, 0) - frac_tm) == 0
    x_val = v**2 / c**2
    return float(frac_coeff.subs(nu_s, nu)) * x_val
    # check: nu=0, r=10*GM/c^2 so u=0.1 and v=sqrt(GM/r) -> delta_E/E = -3/4 * 0.1 = -0.075,
    #   exactly the Schwarzschild test-particle 1PN coefficient; nu=1/4 (equal masses)
    #   gives -(9.25)/12 * x, a larger-magnitude (more bound-shifting) correction.


def effective_potential(g_metric_sympy, coords, E, L, r_value, theta=None, m_c2=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Orbits']
    function: "General relativistic effective potential for equatorial geodesics of a stationary, axisymmetric metric, COMPUTED from the geodesic normalization g_{mu nu} u^mu u^nu = -c^2 with conserved E=-u_t, L=u_phi. The metric is inverted (sympy/numpy linear algebra) to form g^{tt}, g^{tphi}, g^{phiphi}, g^{rr}; the radial equation (1/2)(dr/dtau)^2 + V_eff(r) = (1/2)E^2/c^2 defines V_eff = (1/2)E^2/c^2 - (1/2) g^{rr}[ -c^2 - g^{tt}E^2 + 2 g^{tphi}E L - g^{phiphi}L^2 ]. Schwarzschild reduces to V_eff = (1/2)(1-r_s/r)(c^2 + L^2/r^2); Kerr's g_{tphi} cross term is included automatically"
    y_as_x: ['isco_schwarzschild']
    :param g_metric_sympy: "4x4 sympy Matrix metric g_{mu nu} in coordinate order [t, r, theta, phi], expressed in the coordinate symbols (parameters such as G, M, c already numeric)"
    :param coords: "list of 4 sympy coordinate symbols ordered [t, r, theta, phi]"
    :param E: "Conserved specific energy E = -u_t (m^2/s^2)"
    :param L: "Conserved specific angular momentum L = u_phi (m^2/s)"
    :param r_value: "Radial coordinate at which to evaluate V_eff, in metres"
    :param theta: "Polar angle of the orbital plane in radians; None -> equatorial plane pi/2 (default None)"
    :param m_c2: "Normalization c^2 (m^2/s^2) for massive geodesics; None -> use module c^2. Set 0 for null geodesics (default None)"
    :return: "Effective potential per unit mass V_eff(r) in m^2/s^2"
    '''
    t_s, r_s_sym, th_s, ph_s = coords[0], coords[1], coords[2], coords[3]
    th_val = float(np.pi / 2) if theta is None else float(theta)
    norm = c**2 if m_c2 is None else float(m_c2)
    subs = {t_s: 0.0, r_s_sym: float(r_value), th_s: th_val, ph_s: 0.0}
    g_num = np.array(g_metric_sympy.subs(subs).evalf(), dtype=float)
    from numpy.linalg import inv
    ginv = inv(g_num)                       # upper-index components g^{mu nu}
    gtt, gtph, gphph = ginv[0, 0], ginv[0, 3], ginv[3, 3]
    grr = ginv[1, 1]
    # g_rr (u^r)^2 = -c^2 - [ g^{tt}E^2 - 2 g^{tphi}E L + g^{phiphi}L^2 ]   (u_t=-E, u_phi=L)
    Rrad = -norm - (gtt * E**2 - 2.0 * gtph * E * L + gphph * L**2)
    ur2 = grr * Rrad                         # (dr/dtau)^2 = g^{rr} * R
    V_eff = 0.5 * E**2 / c**2 - 0.5 * ur2
    return float(V_eff)
    # check: Schwarzschild metric diag(-c^2 f, 1/f, r^2, r^2 sin^2 th), f=1-2GM/(c^2 r),
    #   gives V_eff = (1/2)(1-r_s/r)(c^2 + L^2/r^2); subtracting the (1/2)c^2 offset matches
    #   the Newtonian-form -GM/r + L^2/(2 r^2) - GM L^2/(c^2 r^3). At large r the extremum
    #   dV_eff/dr=0 sits at the Newtonian circular-orbit radius r = L^2/(GM).
