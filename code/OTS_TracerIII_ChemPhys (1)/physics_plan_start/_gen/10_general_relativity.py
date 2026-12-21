# ================================================================================
# DOMAIN 10: GENERAL RELATIVITY — tensor-object component implementations
# Generated for RLVR ground-truth library. SI units (geometric factors via G, c).
# Tensor objects are realized as a single, explicitly-documented representative
# component or scalar (same pattern as geodesic_equation_schwarzschild).
# Metric signature convention: (-,+,+,+). Boyer-Lindquist for Kerr.
# Available (no imports/redefines): np; scipy special, optimize, integrate, stats;
# constants c, h, hbar, k_B, e_charge, m_e, m_p, m_n, N_A, G, epsilon_0, mu_0,
# sigma_SB, R_gas, alpha_fs, a_0, Ry_eV, mu_B, mu_N, Phi_0, eV.
# ================================================================================


def einstein_field_equation(G_comp, g_comp, Lambda=0.0):
    '''
    domain: ['General Relativity']
    subdomain: ['Einstein Field Equations', 'Stress-Energy']
    function: "Single component of the Einstein field equations solved for stress-energy: G_munu + Lambda*g_munu = (8*pi*G/c^4)*T_munu  =>  T_comp = (c^4/(8*pi*G))*(G_comp + Lambda*g_comp). Returns the same munu component as the supplied G_comp/g_comp."
    y_as_x: []
    :param G_comp: "Einstein tensor component G_munu in 1/m^2 (mixed-free lower-index curvature component)"
    :param g_comp: "Metric tensor component g_munu (dimensionless in (-,+,+,+) signature)"
    :param Lambda: "Cosmological constant in 1/m^2 (default 0)"
    :return: "Stress-energy tensor component T_munu in SI (J/m^3 = Pa)"
    '''
    return (c**4 / (8.0 * np.pi * G)) * (G_comp + Lambda * g_comp)
    # check: vacuum G_comp=0, Lambda=0 -> 0; dimensions [c^4/G]=[J/m^3]; G_comp small -> tiny positive


def kerr_metric(r, theta, M, a):
    '''
    domain: ['General Relativity']
    subdomain: ['Kerr Black Hole', 'Boyer-Lindquist Metric']
    function: "Boyer-Lindquist g_tt component of the Kerr metric (signature -+++): rs=2GM/c^2, Sigma=r^2+a^2*cos(theta)^2, g_tt = -(1 - rs*r/Sigma) (dimensionless). a=J/(M c) carries length units."
    y_as_x: []
    :param r: "Boyer-Lindquist radial coordinate in metres"
    :param theta: "Polar angle in radians (theta=pi/2 is the equatorial plane)"
    :param M: "Black-hole mass in kg"
    :param a: "Spin length parameter a=J/(M c) in metres (0 <= a <= rs/2 for sub-extremal)"
    :return: "Metric component g_tt (dimensionless)"
    '''
    rs = 2.0 * G * M / c**2
    Sigma = r**2 + a**2 * np.cos(theta)**2
    return -(1.0 - rs * r / Sigma)
    # check: a=0 -> -(1 - rs/r) (Schwarzschild g_tt); large r -> -1; a=0,r=rs -> 0 (horizon)


def geodesic_equation(Gamma_mu, u):
    '''
    domain: ['General Relativity']
    subdomain: ['Geodesics', 'Equation of Motion']
    function: "mu-component of the geodesic acceleration: d2x^mu/dtau2 = -Gamma^mu_{ab} u^a u^b. Full double contraction of the (4,4) Christoffel slice Gamma^mu_{ab} with the four-velocity u (indices a,b = t,x,y,z = 0..3)."
    y_as_x: []
    :param Gamma_mu: "Christoffel slice Gamma^mu_{ab} for fixed upper index mu, shape (4,4), units 1/m"
    :param u: "Four-velocity u^a, length-4 array (dx^a/dtau); units depend on coordinates"
    :return: "mu-component of four-acceleration d2x^mu/dtau2 = -Gamma^mu_{ab} u^a u^b"
    '''
    Gamma_mu = np.asarray(Gamma_mu, dtype=float)
    u = np.asarray(u, dtype=float)
    return -np.einsum('ab,a,b->', Gamma_mu, u, u)
    # check: Gamma all zero (flat) -> 0; Gamma=diag(g0,g1,g2,g3), u=(u0..u3) -> -sum(g_i*u_i^2)


def riemann_curvature_tensor(K, g_ac, g_bd, g_ad, g_bc):
    '''
    domain: ['General Relativity']
    subdomain: ['Curvature', 'Maximally Symmetric Spaces']
    function: "R_{abcd} component for a maximally symmetric space of sectional curvature K: R_{abcd} = K*(g_ac*g_bd - g_ad*g_bc). Supply the four needed lower-index metric components."
    y_as_x: []
    :param K: "Sectional (Gaussian) curvature in 1/m^2 (K>0 sphere, K=0 flat, K<0 hyperbolic)"
    :param g_ac: "Metric component g_{ac} (dimensionless or length^2 per coordinate convention)"
    :param g_bd: "Metric component g_{bd}"
    :param g_ad: "Metric component g_{ad}"
    :param g_bc: "Metric component g_{bc}"
    :return: "Riemann tensor component R_{abcd} in 1/m^2 (scaled by the metric units supplied)"
    '''
    return K * (g_ac * g_bd - g_ad * g_bc)
    # check: flat K=0 -> 0; sphere R_{1212}=K*g11*g22 with (a,b,c,d)=(1,2,1,2): g_ac=g11,g_bd=g22,g_ad=g12=0,g_bc=g21=0


def ricci_tensor(a, addot):
    '''
    domain: ['General Relativity']
    subdomain: ['FLRW Cosmology', 'Curvature']
    function: "Time-time Ricci component R_00 for the FLRW metric: R_00 = -3*addot/a (comoving form). With explicit c: R_00 = -3*addot/(a*c^2); here the c=1 geometric form R_00 = -3*addot/a is returned."
    y_as_x: []
    :param a: "Scale factor a(t) (dimensionless)"
    :param addot: "Second time derivative of the scale factor d2a/dt2 in 1/s^2"
    :return: "Ricci tensor component R_00 (units 1/s^2 in this c=1 comoving form)"
    '''
    return -3.0 * addot / a
    # check: de Sitter accelerating addot>0 -> R_00<0; addot=0 (coasting) -> 0; a=1,addot=1 -> -3


def dominant_energy_condition(rho, p):
    '''
    domain: ['General Relativity']
    subdomain: ['Energy Conditions', 'Perfect Fluid']
    function: "Dominant energy condition for a perfect fluid: returns True iff rho>=0 AND rho*c^2>=|p| (energy density non-negative and dominates the pressure magnitude)."
    y_as_x: []
    :param rho: "Rest-mass / energy mass-density rho in kg/m^3"
    :param p: "Isotropic pressure p in Pa (J/m^3)"
    :return: "Boolean: True if the dominant energy condition is satisfied"
    '''
    return bool(rho >= 0.0 and rho * c**2 >= abs(p))
    # check: rho=1,p=1e10 -> rho*c^2~8.99e16 >= 1e10 -> True; negative rho -> False; rho=1,p=1e17 -> False


def kerr_isco_retrograde(a_star):
    '''
    domain: ['General Relativity']
    subdomain: ['Kerr Black Hole', 'ISCO']
    function: "Bardeen-Press-Teukolsky retrograde (counter-rotating) ISCO radius: Z1=1+(1-a*^2)^(1/3)*((1+a*)^(1/3)+(1-a*)^(1/3)), Z2=sqrt(3*a*^2+Z1^2), r_isco/M = 3 + Z2 + sqrt((3-Z1)*(3+Z1+2*Z2)) (retrograde uses the PLUS sign). a*=a/M=Jc/(GM^2)."
    y_as_x: []
    :param a_star: "Dimensionless Kerr spin a* = a/M = Jc/(G M^2), range 0..1"
    :return: "Retrograde ISCO radius in units of the gravitational radius GM/c^2 (i.e. r_isco/M)"
    '''
    Z1 = 1.0 + (1.0 - a_star**2)**(1.0 / 3.0) * (
        (1.0 + a_star)**(1.0 / 3.0) + (1.0 - a_star)**(1.0 / 3.0))
    Z2 = np.sqrt(3.0 * a_star**2 + Z1**2)
    return 3.0 + Z2 + np.sqrt((3.0 - Z1) * (3.0 + Z1 + 2.0 * Z2))
    # check: a_star=0 -> 6.0 (Schwarzschild ISCO); a_star=1 retrograde -> 9.0; monotonically increasing in a*