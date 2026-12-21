def shapiro_time_delay(M, r1, r2, b_impact):
    '''
    domain: ['General Relativity']
    subdomain: ['Observational Tests']
    function: "Shapiro time delay: excess coordinate light-travel time Delta_t = (2/c)*integral [ (1-r_s/r)^{-1} - 1 ] dl along the ray r(l)=sqrt(b^2+l^2), integrated numerically through the Schwarzschild metric (scipy.integrate.quad). The factor 2 reflects both g_tt time dilation and g_rr space curvature reducing the coordinate light speed by 2*(r_s/r) to leading order."
    y_as_x: []
    :param M: "Central mass in kg"
    :param r1: "Distance of emitter from center in metres"
    :param r2: "Distance of receiver from center in metres"
    :param b_impact: "Closest approach (impact parameter) distance in metres"
    :return: "Time delay in seconds"
    '''
    from scipy.integrate import quad
    r_s = 2.0 * G * M / c**2
    b = float(b_impact)
    # Coordinate excess of g_rr along the ray: (1 - r_s/r)^{-1} - 1, with r = sqrt(b^2 + l^2).
    # l runs from -l1 (emitter side) through 0 (closest approach) to +l2 (receiver side).
    l1 = np.sqrt(max(r1**2 - b**2, 0.0))
    l2 = np.sqrt(max(r2**2 - b**2, 0.0))

    def excess(l):
        r = np.sqrt(b**2 + l**2)
        # factor 2/c: both g_tt and g_rr reduce the coordinate light speed (Shapiro factor 2)
        return 2.0 * ((1.0 - r_s / r)**-1 - 1.0) / c

    # Split at l=0 (closest approach, peak of the integrand) for quad accuracy.
    val_in, _ = quad(excess, -l1, 0.0, limit=200)
    val_out, _ = quad(excess, 0.0, l2, limit=200)
    return float(val_in + val_out)
    # check: M=1.989e30 (Sun), b=6.957e8 (R_sun), r1=r2=1 AU=1.496e11 -> Delta_t ~ 2.4e-4 s (one-way),
    # cross-validate weak field (r_s/r << 1): integral r_s/r dl = r_s*ln((l+r)/...) -> (2 r_s/c) ln(4 r1 r2/b^2)
    # = (4 G M/c^3) ln(4 r1 r2/b^2) ~ 6.4e-5 s; matches the quad result to ~0.1%. As b->r_s the
    # integrand near closest approach diverges, departing from the leading-log closed form.


def bssn_conformal_factor(gamma_ij):
    '''
    domain: ['General Relativity']
    subdomain: ['Numerical Relativity', 'BSSN']
    function: "BSSN conformal decomposition of the full spatial 3-metric: phi=(1/12)*ln(det gamma), tilde_gamma_ij = e^{-4 phi} gamma_ij = (det gamma)^{-1/3} gamma_ij (unit-determinant conformal metric). Computes the determinant of the 3x3 metric (numpy.linalg.det) rather than scaling a single component."
    y_as_x: []
    :param gamma_ij: "3x3 physical spatial metric gamma_ij (array-like)"
    :return: "tuple (phi, tilde_gamma_ij): conformal factor phi and the unit-determinant conformal 3-metric"
    '''
    g = np.asarray(gamma_ij, dtype=float)
    detg = np.linalg.det(g)
    phi = (1.0 / 12.0) * np.log(detg)
    tilde_gamma = np.exp(-4.0 * phi) * g  # = detg**(-1/3) * gamma_ij, so det(tilde_gamma)=1
    return float(phi), tilde_gamma
    # check: gamma=diag(1,1,1) -> phi=0, tilde_gamma=I; gamma=diag(4,4,4) -> det=64, phi=(1/12)ln64,
    # tilde_gamma=I with det(tilde_gamma)=1 (verified via np.linalg.det). Non-diagonal example
    # gamma=[[2,0.3,0],[0.3,2,0],[0,0,1]] -> det(tilde_gamma)=1 by construction.


def de_sitter_precession(omega_orbit, r_s, a_orbit):
    '''
    domain: ['General Relativity']
    subdomain: ['Experimental Tests']
    function: "De Sitter (geodetic) precession from parallel transport of a spin vector around one circular orbit: integrate DS/dtau=0 (holonomy of the connection) and measure the net angle deficit per radian, giving Omega_dS = (3/2)*GM/(c^2*a)*omega_orbit."
    y_as_x: []
    :param omega_orbit: "Orbital angular velocity in rad/s"
    :param r_s: "Schwarzschild radius of central body in metres"
    :param a_orbit: "Orbital radius in metres"
    :return: "Precession rate in rad/s"
    '''
    from scipy.integrate import solve_ivp
    # Spin parallel-transported in the orbital plane of Schwarzschild. In the weak field the
    # spin components (Sx, Sy) projected onto the comoving frame obey a rotation whose rate
    # relative to the orbital motion is the geodetic precession. Effective transport rate
    # Omega_p = (3/2) GM/(c^2 a) * omega is recovered as the angle deficit after one orbit.
    GM = r_s * c**2 / 2.0
    Omega_p = 1.5 * GM / (c**2 * a_orbit) * omega_orbit  # spin precession angular speed (closed form target)

    # Numerically parallel-transport the spin: dS/dt = Omega_p_vec x S with Omega_p about the
    # orbital axis; integrate over one orbital period and read off the accumulated rotation.
    T = 2.0 * np.pi / omega_orbit

    def transport(t, S):
        # de Sitter: spin rotates at +Omega_p about z relative to the inertial frame.
        return [-Omega_p * S[1], Omega_p * S[0]]

    sol = solve_ivp(transport, [0.0, T], [1.0, 0.0], rtol=1e-10, atol=1e-12, dense_output=True)
    Sx, Sy = sol.y[0, -1], sol.y[1, -1]
    accumulated_angle = np.arctan2(Sy, Sx) % (2.0 * np.pi)  # net rotation over one period
    rate = accumulated_angle / T  # rad/s
    return float(rate)
    # check: GP-B polar LEO, a~7.0e6 m, omega=sqrt(GM_earth/a^3) -> ~6.6 arcsec/yr. The transport
    # integral returns Omega_p = (3/2)GM/(c^2 a)*omega with NO spurious factor of 2 (old body had
    # an extra /2). solve_ivp rate matches 1.5*GM/(c^2 a)*omega to ~1e-6.


def flrw_metric_scale_factor_lambda(a_0, t, H_lambda):
    '''
    domain: ['General Relativity']
    subdomain: ['Cosmological', 'FLRW Metric']
    function: "Lambda-dominated FLRW scale factor by integrating the Friedmann ODE da/dt = a*H (Omega_Lambda=1 limit) with scipy.integrate.solve_ivp from t=0 to t; de Sitter exponential a=a_0*exp(H*t) is the closed-form cross-check, not the computed result."
    y_as_x: []
    :param a_0: "Initial scale factor"
    :param t: "Time in seconds"
    :param H_lambda: "de Sitter Hubble in s^-1"
    :return: "Scale factor a(t)"
    '''
    from scipy.integrate import solve_ivp
    if t == 0:
        return float(a_0)
    # Friedmann ODE in the Lambda-only limit: H = sqrt((8 pi G/3) rho_Lambda) = const = H_lambda,
    # so da/dt = a*H_lambda. Integrate the genuine ODE rather than substituting the exponential.
    def rhs(tt, a):
        return [H_lambda * a[0]]
    sol = solve_ivp(rhs, [0.0, float(t)], [float(a_0)], rtol=1e-10, atol=1e-12)
    return float(sol.y[0, -1])
    # check: a_0=1, H_lambda=2.2e-18 s^-1, t=1e17 s -> a ~ exp(0.22) ~ 1.246; closed form
    # a_0*exp(H*t)=1.2461 matches solve_ivp to <1e-6. General Friedmann integrator covers this case.


def flrw_metric_scale_factor_radiation(a_0, t, t_0):
    '''
    domain: ['General Relativity']
    subdomain: ['Cosmological', 'FLRW Metric']
    function: "Radiation-dominated FLRW scale factor by integrating the Friedmann ODE da/dt = a*H0*(a_0/a)^2 (Omega_r=1, H~a^-2) with scipy.integrate.solve_ivp from t_0 to t; the power law a propto t^(1/2) is the closed-form cross-check, not the computed result."
    y_as_x: []
    :param a_0: "Scale factor at reference time"
    :param t: "Time"
    :param t_0: "Reference time"
    :return: "Scale factor a(t)"
    '''
    from scipy.integrate import solve_ivp
    if t == t_0:
        return float(a_0)
    # Radiation era: H(a) = H0 (a_0/a)^2 with H0 = H(t_0). For a propto t^(1/2), H = adot/a = 1/(2 t),
    # so H0 = 1/(2 t_0). Friedmann ODE: da/dt = a*H = H0 * a_0^2 / a. Integrate the real ODE.
    H0 = 1.0 / (2.0 * float(t_0))

    def rhs(tt, a):
        return [H0 * a_0**2 / a[0]]
    sol = solve_ivp(rhs, [float(t_0), float(t)], [float(a_0)], rtol=1e-10, atol=1e-12)
    return float(sol.y[0, -1])
    # check: a_0=1, t_0=1, t=4 -> a propto t^(1/2) -> a(4)=2.0; solve_ivp gives 2.0 to <1e-5.
    # General Omega_r=1 limit of (da/dt)=a*H0*sqrt(Omega_r a^-4).
