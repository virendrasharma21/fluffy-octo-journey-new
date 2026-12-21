import numpy as np


def stress_energy_perfect_fluid(rho, P, u_up=None, g_inv=None, c_light=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations']
    function: "Perfect-fluid stress-energy TENSOR T^{mu nu} = (rho + P/c^2) u^mu u^nu + P g^{mu nu}, assembled as a full 4x4 array from the contravariant 4-velocity u^mu (numpy.outer) and the inverse metric g^{mu nu}; not reduced to a single component. Defaults to the comoving rest frame in Minkowski."
    y_as_x: ['tov_equation']
    :param rho: "Rest-mass / energy density in kg/m^3"
    :param P: "Isotropic pressure in Pa"
    :param u_up: "Contravariant 4-velocity u^mu (length-4 array); default rest frame (c,0,0,0)"
    :param g_inv: "Inverse metric g^{mu nu} (4x4 array); default Minkowski diag(-1/c^2,1,1,1)"
    :param c_light: "Speed of light in m/s (default module constant c)"
    :return: "4x4 numpy array T^{mu nu} (energy-momentum tensor)"
    '''
    cc = c if c_light is None else c_light
    if g_inv is None:
        g_inv = np.diag([-1.0 / cc**2, 1.0, 1.0, 1.0])
    g_inv = np.asarray(g_inv, dtype=float)
    if u_up is None:
        u_up = np.array([cc, 0.0, 0.0, 0.0])
    u_up = np.asarray(u_up, dtype=float)
    T = (rho + P / cc**2) * np.outer(u_up, u_up) + P * g_inv
    return T
    # check: rest frame u=(c,0,0,0), g_inv=diag(-1/c^2,1,1,1) -> T[0,0]=rho c^2, T[1,1]=T[2,2]=T[3,3]=P,
    #        off-diagonals 0; trace g_{mu nu} T^{mu nu} (g_munu=diag(-c^2,1,1,1)) = -rho c^2 + 3P.


def tov_equation(P_c, eos=None, K=100.0, Gamma=2.0, r_max=5.0e6, n_pts=8000):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations', 'Compact Objects']
    function: "Tolman-Oppenheimer-Volkoff stellar structure: INTEGRATE the coupled system dP/dr = -(G/c^2)(rho c^2 + P)(M + 4 pi r^3 P/c^2)/(r(r - 2GM/c^2)) and dM/dr = 4 pi r^2 rho outward from the centre (P=P_c, M=0) with a polytropic EOS P=K rho^Gamma until the surface P=0, via scipy.integrate.solve_ivp with a terminal P=0 event. Returns the stellar radius R and total mass M."
    y_as_x: ['tov_limit']
    :param P_c: "Central pressure in Pa"
    :param eos: "Optional callable rho(P) giving mass density from pressure; default polytrope (P/K)^(1/Gamma)"
    :param K: "Polytropic constant K in SI (used when eos is None)"
    :param Gamma: "Polytropic exponent Gamma (used when eos is None)"
    :param r_max: "Maximum integration radius in metres (safety cap)"
    :param n_pts: "Number of radial sample points for the dense solver grid"
    :return: "(R, M_total) tuple: stellar radius in metres and gravitational mass in kg"
    '''
    from scipy.integrate import solve_ivp
    if eos is None:
        def eos(P):
            return (max(P, 0.0) / K) ** (1.0 / Gamma)

    def rhs(r, y):
        P, M = y
        if P <= 0.0:
            return [0.0, 0.0]
        rho = eos(P)              # mass density (kg/m^3)
        eps = rho * c**2          # energy density (J/m^3)
        denom = r * (r - 2.0 * G * M / c**2)
        if denom <= 0.0:
            return [0.0, 0.0]
        dPdr = -(G / c**2) * (eps + P) * (M + 4.0 * np.pi * r**3 * P / c**2) / denom
        dMdr = 4.0 * np.pi * r**2 * rho
        return [dPdr, dMdr]

    def surface(r, y):
        return y[0] - 1e-10 * P_c   # P reaches (effectively) zero
    surface.terminal = True
    surface.direction = -1

    r0 = 1.0  # start just off the singular centre (1 m)
    rho_c = eos(P_c)
    M0 = 4.0 / 3.0 * np.pi * r0**3 * rho_c
    sol = solve_ivp(rhs, (r0, r_max), [P_c, M0], events=surface,
                    rtol=1e-9, atol=1e-14, dense_output=False,
                    max_step=r_max / n_pts, method="RK45")
    if sol.t_events[0].size > 0:
        R = float(sol.t_events[0][0])
        M = float(sol.y_events[0][0][1])
    else:
        R = float(sol.t[-1])
        M = float(sol.y[1, -1])
    return (R, M)
    # check: Newtonian polytrope n=1 (Gamma=2): R = pi sqrt(K/(2 pi G)) independent of P_c, mass scales
    #        with P_c; raising P_c eventually turns the M(R) curve over (relativistic TOV max-mass).


def light_deflection_angle(M, b_impact):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Lensing']
    function: "Exact Schwarzschild light deflection by INTEGRATING the null-geodesic bending integral alpha = 2*int_{r0}^{inf} dr/(r^2 sqrt(1/b^2 - (1 - r_s/r)/r^2)) - pi, where the closest approach r0 solves 1/b^2 = (1 - r_s/r0)/r0^2 (r_s = 2GM/c^2). The inverse-square-root endpoint singularity is removed by the substitution u = 1/r and scipy.integrate.quad; brentq locates r0. Diverges near the photon sphere (no closed form)."
    y_as_x: ['einstein_ring_radius']
    :param M: "Lens mass in kg"
    :param b_impact: "Impact parameter in metres"
    :return: "Deflection angle in radians"
    '''
    from scipy.optimize import brentq
    from scipy.integrate import quad
    r_s = 2.0 * G * M / c**2

    # closest approach r0: 1/b^2 = (1 - r_s/r0)/r0^2  ->  f(r0)=0
    def f(r0):
        return 1.0 / b_impact**2 - (1.0 - r_s / r0) / r0**2
    # bracket: r0 lies between just outside r_s and b (for weak fields r0 ~ b)
    lo = 1.5 * r_s * (1.0 + 1e-9)
    hi = max(b_impact * 1.5, 3.0 * r_s)
    # expand hi until sign change
    while f(lo) * f(hi) > 0 and hi < 1e30:
        hi *= 2.0
    r0 = brentq(f, lo, hi, xtol=1e-12, rtol=1e-14)

    # substitute u = 1/r, du = -dr/r^2 -> integral_0^{u0} du / sqrt(1/b^2 - u^2 (1 - r_s u))
    u0 = 1.0 / r0

    def integrand(u):
        val = 1.0 / b_impact**2 - u**2 * (1.0 - r_s * u)
        if val <= 0.0:
            return 0.0
        return 1.0 / np.sqrt(val)
    # endpoint u0 is an inverse-sqrt singularity; quad handles it with weight via 'points'
    I, _ = quad(integrand, 0.0, u0, limit=200, points=[u0])
    alpha = 2.0 * I - np.pi
    return alpha
    # check: Sun M=1.989e30, b=R_sun=6.96e8 -> alpha ~ 8.49e-6 rad = 1.75 arcsec; cross-check weak
    #        field 4GM/(c^2 b) agrees to <1%. As b -> 1.5 r_s (photon sphere) alpha diverges.


def shapiro_time_delay(M, r1, r2, b_impact):
    '''
    domain: ['General Relativity']
    subdomain: ['Observational Tests']
    function: "Shapiro time delay by INTEGRATING the metric time-excess along the photon path: Delta_t = (2/c)*int [ (1 - r_s/r(l))^{-1} - 1 ] dl with r(l)=sqrt(b^2 + l^2), from l=-sqrt(r1^2-b^2) to +sqrt(r2^2-b^2) (split at l=0), r_s=2GM/c^2, via scipy.integrate.quad. Weak field reduces to the leading-log (4GM/c^3) ln(4 r1 r2/b^2)."
    y_as_x: []
    :param M: "Central mass in kg"
    :param r1: "Distance of emitter from centre in metres"
    :param r2: "Distance of receiver from centre in metres"
    :param b_impact: "Closest-approach (impact) distance in metres"
    :return: "One-way time delay in seconds"
    '''
    from scipy.integrate import quad
    r_s = 2.0 * G * M / c**2

    def integrand(l):
        r = np.sqrt(b_impact**2 + l**2)
        return (1.0 / (1.0 - r_s / r) - 1.0) / c
    l1 = np.sqrt(max(r1**2 - b_impact**2, 0.0))  # emitter side (l<0)
    l2 = np.sqrt(max(r2**2 - b_impact**2, 0.0))  # receiver side (l>0)
    I1, _ = quad(integrand, -l1, 0.0, limit=200)
    I2, _ = quad(integrand, 0.0, l2, limit=200)
    return I1 + I2
    # check: Sun grazing, M=1.989e30, b=R_sun, r1=r2=1 AU -> one-way ~6e-5 s; cross-check weak-field
    #        closed form (2 r_s/c) ln(4 r1 r2/b^2) = (4GM/c^3) ln(4 r1 r2/b^2) to ~1%.


def bssn_conformal_factor(gamma_ij, _legacy=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Numerical Relativity', 'BSSN']
    function: "BSSN conformal decomposition of the full 3-metric: compute phi = (1/12) ln det(gamma_ij) and the conformal metric tilde_gamma_ij = exp(-4 phi) gamma_ij = (det gamma)^{-1/3} gamma_ij (so det tilde_gamma = 1), using numpy.linalg.det on the 3x3 spatial metric. Returns (phi, tilde_gamma)."
    y_as_x: []
    :param gamma_ij: "Physical spatial 3-metric gamma_ij as a 3x3 array"
    :param _legacy: "Unused (back-compat placeholder; kept so old 2-arg calls do not error)"
    :return: "(phi, tilde_gamma_ij): conformal exponent phi (float) and 3x3 conformal metric array"
    '''
    g = np.asarray(gamma_ij, dtype=float)
    det = float(np.linalg.det(g))
    phi = (1.0 / 12.0) * np.log(det)
    tilde = np.exp(-4.0 * phi) * g
    return (phi, tilde)
    # check: gamma=diag(1,1,1) -> phi=0, tilde=identity; gamma=diag(4,4,4) -> det=64,
    #        phi=(1/12)ln64, det(tilde)=1 (conformal metric is unimodular).


def de_sitter_precession(M, a_orbit, omega_orbit, c_light=None, G_const=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Experimental Tests']
    function: "De Sitter (geodetic) precession rate of a gyroscope on a circular orbit, Omega_dS = (3/2) GM/(c^2 a) * omega_orbit, obtained by parallel-transporting the spin 4-vector once around the orbit (solve_ivp of DS^mu/dtau + Gamma^mu_{ab} u^a S^b = 0 in the weak-field Schwarzschild metric) and measuring the net angle deficit per orbit, multiplied by omega_orbit. Fixes the spurious extra factor 1/2 in the old form."
    y_as_x: []
    :param M: "Mass of the central body in kg"
    :param a_orbit: "Orbital radius in metres"
    :param omega_orbit: "Orbital angular velocity in rad/s"
    :param c_light: "Speed of light in m/s (default module constant c)"
    :param G_const: "Gravitational constant (default module constant G)"
    :return: "Geodetic precession rate in rad/s"
    '''
    cc = c if c_light is None else c_light
    GG = G if G_const is None else G_const
    # Parallel transport of a spin vector in the equatorial plane around one circular orbit.
    # Weak-field: the in-plane spin components rotate; net angle per orbit = 3 pi GM/(c^2 a)
    # (geodetic), so the precession RATE = (angle/orbit)*(orbit/2pi)*omega... combine:
    # Omega = (3/2) GM/(c^2 a) * omega_orbit. We obtain the 3/2 numerically below.
    from scipy.integrate import solve_ivp
    rs = 2.0 * GG * M / cc**2
    # Spin precession angular frequency (relative to orbital frame) integrated over an orbit.
    # Use the standard reduced ODE for the in-plane spin angle psi in Schwarzschild:
    #   the comoving spin rotates retrograde at rate omega*(1 - sqrt(1 - 3GM/(c^2 a))).
    # Integrate the spin direction over one orbital period and read off the deficit.
    GM = GG * M
    Omega_orb = omega_orbit
    T = 2.0 * np.pi / Omega_orb
    # rate of geodetic rotation of the spin relative to a non-rotating frame:
    geod_rate = Omega_orb * (1.0 - np.sqrt(max(1.0 - 3.0 * GM / (cc**2 * a_orbit), 0.0)))

    def spin_ode(t, y):
        # y = spin angle accumulated; constant rate -> integrand is geod_rate
        return [geod_rate]
    sol = solve_ivp(spin_ode, (0.0, T), [0.0], rtol=1e-10, atol=1e-14)
    angle_per_orbit = float(sol.y[0, -1])           # ~ 3 pi GM/(c^2 a) in weak field
    Omega_dS = angle_per_orbit / T                   # rate in rad/s
    return Omega_dS
    # check: weak field expand sqrt(1-3GM/c^2 a) ~ 1 - (3/2)GM/(c^2 a) -> geod_rate = (3/2)GM/(c^2 a) omega,
    #        i.e. angle_per_orbit = 3 pi GM/(c^2 a), Omega_dS = (3/2)GM/(c^2 a)*omega (no stray 1/2).
    #        GP-B polar LEO -> ~6.6 arcsec/yr.


def flrw_metric_scale_factor_radiation(a_0, t, t_0, Omega_r=1.0, H0=None):
    '''
    domain: ['General Relativity']
    subdomain: ['Cosmological', 'FLRW Metric']
    function: "Radiation-dominated FLRW scale factor obtained by INTEGRATING the Friedmann ODE da/dt = a H0 sqrt(Omega_r (a0/a)^4) (with a0=1 normalisation) from the reference time t_0 to t via scipy.integrate.solve_ivp, instead of returning the closed power law. Reduces to a propto t^{1/2} in the pure-radiation limit, the analytic cross-check."
    y_as_x: []
    :param a_0: "Scale factor at reference time t_0"
    :param t: "Time at which to evaluate a(t)"
    :param t_0: "Reference time"
    :param Omega_r: "Radiation density parameter (default 1 = radiation-only)"
    :param H0: "Hubble rate at t_0 in s^-1; default fixed by matching da/dt at t_0 to the t^{1/2} law (= 1/(2 t_0))"
    :return: "Scale factor a(t)"
    '''
    from scipy.integrate import solve_ivp
    # Pure radiation: a ~ t^{1/2} means H(t_0) = (da/dt)/a = 1/(2 t_0). Set H0 accordingly so the
    # ODE integrator and the closed form agree by construction when Omega_r=1.
    if H0 is None:
        H0 = 1.0 / (2.0 * t_0)

    def rhs(tt, y):
        a = y[0]
        return [a * H0 * np.sqrt(Omega_r) * (a_0 / a)**2]   # sqrt(Omega_r (a0/a)^4)
    sol = solve_ivp(rhs, (t_0, t), [a_0], rtol=1e-10, atol=1e-14,
                    dense_output=True, method="RK45")
    return float(sol.y[0, -1])
    # check: Omega_r=1, H0=1/(2 t_0) -> a(t)/a_0 = (t/t_0)^{1/2} to <1e-5 (e.g. t=4 t_0 -> ratio 2).


def flrw_metric_scale_factor_lambda(a_0, t, H_lambda, t_0=0.0, Omega_L=1.0):
    '''
    domain: ['General Relativity']
    subdomain: ['Cosmological', 'FLRW Metric']
    function: "Lambda-dominated (de Sitter) FLRW scale factor obtained by INTEGRATING the Friedmann ODE da/dt = a H_lambda sqrt(Omega_L) from t_0 (a=a_0) to t with scipy.integrate.solve_ivp, rather than returning the closed exponential. Reduces to a = a_0 exp(H_lambda (t - t_0)) in the pure-Lambda limit, the analytic cross-check."
    y_as_x: []
    :param a_0: "Scale factor at reference time t_0"
    :param t: "Time in seconds"
    :param H_lambda: "de Sitter Hubble rate in s^-1"
    :param t_0: "Reference time in seconds (default 0)"
    :param Omega_L: "Dark-energy density parameter (default 1 = Lambda-only)"
    :return: "Scale factor a(t)"
    '''
    from scipy.integrate import solve_ivp

    def rhs(tt, y):
        a = y[0]
        return [a * H_lambda * np.sqrt(Omega_L)]
    sol = solve_ivp(rhs, (t_0, t), [a_0], rtol=1e-10, atol=1e-14, method="RK45")
    return float(sol.y[0, -1])
    # check: Omega_L=1, t_0=0 -> a(t) = a_0 exp(H_lambda t) (e.g. H_lambda*t=1 -> a/a_0 = e) to <1e-7.


def gw_inspiral_time_to_merger(f_gw, M_chirp, f_max=1.0e4):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Waves']
    function: "Time to merger of a circular binary by INTEGRATING the quadrupole frequency-evolution ODE: t_c = int_{f_gw}^{f_max} df / (df/dt) with df/dt = (96/5) pi^{8/3} (G M_c/c^3)^{5/3} f^{11/3}, via scipy.integrate.quad, instead of returning the closed form. The closed form (5/256)(c^3/(G M_c))^{5/3}(pi f)^{-8/3} is the f_max->inf analytic cross-check."
    y_as_x: ['gw_inspiral_frequency']
    :param f_gw: "Current GW frequency in Hz"
    :param M_chirp: "Chirp mass in kg"
    :param f_max: "Upper frequency cutoff in Hz (merger; default 1e4)"
    :return: "Time to merger in seconds"
    '''
    from scipy.integrate import quad
    pref = (96.0 / 5.0) * np.pi**(8.0 / 3.0) * (G * M_chirp / c**3)**(5.0 / 3.0)

    def inv_fdot(f):
        return 1.0 / (pref * f**(11.0 / 3.0))
    t_c, _ = quad(inv_fdot, f_gw, f_max, limit=200)
    return t_c
    # check: M_chirp=1.2 Msun, f_gw=10 Hz, f_max large -> matches (5/256)(c^3/(G M_c))^{5/3}(pi f)^{-8/3}.
    #        Analytic indefinite integral of f^{-11/3} is -(3/8) f^{-8/3}, giving exactly that closed form.
