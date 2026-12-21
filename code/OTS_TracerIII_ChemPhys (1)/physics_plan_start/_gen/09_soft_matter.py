# ================================================================================
# DOMAIN 09: SOFT MATTER PHYSICS — polymers, liquid crystals, membranes,
# active matter, wetting, granular media.
# Generated for RLVR ground-truth library. SI units. Standard textbook forms
# (de Gennes; Doi & Edwards; Helfrich; Toner & Tu; Marchetti et al.).
# Available names (no imports/redefines): np; scipy special, optimize, integrate,
# stats; constants c, h, hbar, k_B, e_charge, m_e, m_p, m_n, N_A, G, epsilon_0,
# mu_0, sigma_SB, R_gas, alpha_fs, a_0, Ry_eV, mu_B, mu_N, Phi_0, eV.
# ================================================================================


def freely_rotating_chain(N, l, bond_angle_supplement_cos):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Polymer Physics', 'Chain Statistics']
    function: "Mean-square end-to-end distance of a freely rotating chain with fixed bond angle: <R^2> = N*l^2*(1 + cos_theta)/(1 - cos_theta)"
    y_as_x: []
    :param N: "Number of bonds (dimensionless)"
    :param l: "Bond (segment) length in metres"
    :param bond_angle_supplement_cos: "cos(theta) of the supplement angle between successive bonds (dimensionless; 0 for a freely jointed chain)"
    :return: "Mean-square end-to-end distance <R^2> in m^2"
    '''
    cos_theta = bond_angle_supplement_cos
    return N * l**2 * (1.0 + cos_theta) / (1.0 - cos_theta)
    # check: cos_theta=0 -> N*l^2 (freely jointed limit); N=100,l=1e-9 -> 1e-16 m^2


def kratky_porod_wlc(lp, L):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Polymer Physics', 'Worm-Like Chain']
    function: "Kratky-Porod worm-like-chain mean-square end-to-end distance: <R^2> = 2*lp*L*[1 - (lp/L)*(1 - exp(-L/lp))]"
    y_as_x: []
    :param lp: "Persistence length lp in metres"
    :param L: "Contour length L in metres"
    :return: "Mean-square end-to-end distance <R^2> in m^2"
    '''
    return 2.0 * lp * L * (1.0 - (lp / L) * (1.0 - np.exp(-L / lp)))
    # check: L>>lp -> 2*lp*L (random coil); L<<lp -> L^2 (rigid rod); lp=5e-8,L=1e-5 -> ~1e-12 m^2


def leslie_ericksen_viscosity(alpha2, alpha3):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Liquid Crystals', 'Nematodynamics']
    function: "Nematic rotational (twist) viscosity from Leslie coefficients: gamma1 = alpha3 - alpha2"
    y_as_x: []
    :param alpha2: "Leslie viscosity coefficient alpha2 in Pa*s (typically negative)"
    :param alpha3: "Leslie viscosity coefficient alpha3 in Pa*s"
    :return: "Rotational viscosity gamma1 in Pa*s (positive by the second law)"
    '''
    return alpha3 - alpha2
    # check: alpha2=-0.08, alpha3=-0.001 -> (-0.001)-(-0.08)=0.079 Pa*s


def miesowicz_viscosities(alpha2, alpha4, alpha5):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Liquid Crystals', 'Nematodynamics']
    function: "Miesowicz shear viscosity with the director along the flow direction: eta_b = 0.5*(-alpha2 + alpha4 + alpha5)"
    y_as_x: []
    :param alpha2: "Leslie viscosity coefficient alpha2 in Pa*s (typically negative)"
    :param alpha4: "Leslie viscosity coefficient alpha4 in Pa*s (isotropic-like, positive)"
    :param alpha5: "Leslie viscosity coefficient alpha5 in Pa*s"
    :return: "Miesowicz viscosity eta_b (director || flow) in Pa*s"
    '''
    return 0.5 * (-alpha2 + alpha4 + alpha5)
    # check: typical nematic alpha2=-0.08,alpha4=0.08,alpha5=0.05 -> 0.5*(0.08+0.08+0.05)=0.105 Pa*s (>0)


def landau_de_gennes_free_energy(S, A, B, C):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Liquid Crystals', 'Landau-de Gennes Theory']
    function: "Landau-de Gennes free-energy density expansion in the scalar order parameter S: f = 0.5*A*S^2 - (1/3)*B*S^3 + 0.25*C*S^4"
    y_as_x: []
    :param S: "Scalar nematic order parameter S (dimensionless)"
    :param A: "Quadratic Landau coefficient A = a*(T - T*) in J/m^3"
    :param B: "Cubic Landau coefficient B in J/m^3 (>0 for the nematic-isotropic first-order transition)"
    :param C: "Quartic Landau coefficient C in J/m^3 (>0 for stability)"
    :return: "Free-energy density f in J/m^3"
    '''
    return 0.5 * A * S**2 - (1.0 / 3.0) * B * S**3 + 0.25 * C * S**4
    # check: S=0 -> 0 (isotropic reference); S=1,A=1,B=0,C=4 -> 0.5+1=1.5 J/m^3


def nematic_defect_core_energy(K, s, R, r_c, E_core=0.0):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Liquid Crystals', 'Topological Defects']
    function: "Elastic line energy per unit length of a nematic disclination (one-constant approximation): E/L = pi*K*s^2*ln(R/r_c) + E_core"
    y_as_x: []
    :param K: "Frank elastic constant K (one-constant approximation) in N (= J/m)"
    :param s: "Disclination strength / winding number s (dimensionless; e.g. +-1/2, +-1)"
    :param R: "Outer (sample) cutoff radius in metres"
    :param r_c: "Defect core radius (inner cutoff) in metres"
    :param E_core: "Core energy per unit length in J/m (default 0)"
    :return: "Disclination energy per unit length E/L in J/m"
    '''
    return np.pi * K * s**2 * np.log(R / r_c) + E_core
    # check: R=r_c -> ln(1)=0 so E/L=E_core; K=1e-11,s=1,R=1e-5,r_c=1e-9,E_core=0 -> pi*1e-11*ln(1e4)~2.9e-10 J/m


def nematic_escape_radius(capillary_radius):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Liquid Crystals', 'Escape in the Third Dimension']
    function: "Escape-in-the-third-dimension core size for a +1 disclination in a cylindrical capillary. The director escapes smoothly along the cylinder axis, removing the line singularity over essentially the whole cross-section, so the representative escape radius equals the capillary radius: r_e = R"
    y_as_x: []
    :param capillary_radius: "Inner radius R of the cylindrical capillary in metres"
    :return: "Representative escape core radius r_e = R in metres"
    '''
    return capillary_radius
    # check: escape-in-3D spreads the +1 distortion over the full radius -> r_e = R; R=5e-6 -> 5e-6 m


def nematic_isotropic_transition_temperature(T_star, a, B, C):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Liquid Crystals', 'Nematic-Isotropic Transition']
    function: "First-order nematic-isotropic transition temperature from Landau-de Gennes (A = a*(T - T*)): T_NI = T* + (2*B^2)/(9*a*C), shifted above the supercooling limit T*"
    y_as_x: []
    :param T_star: "Isotropic supercooling limit T* (A=0 temperature) in K"
    :param a: "Slope of the quadratic coefficient, a = dA/dT, in J/(m^3*K)"
    :param B: "Cubic Landau coefficient B in J/m^3"
    :param C: "Quartic Landau coefficient C in J/m^3"
    :return: "Nematic-isotropic transition temperature T_NI in K"
    '''
    return T_star + (2.0 * B**2) / (9.0 * a * C)
    # check: T_NI > T_star for B,a,C>0; T*=300,a=1e4,B=1e5,C=1e6 -> 300 + 2e10/(9e10)=300.222 K


def membrane_spontaneous_curvature(kappa, H, c0, kappa_bar=0.0, K_gauss=0.0):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Membranes', 'Helfrich Elasticity']
    function: "Helfrich bending free-energy density of a fluid membrane: g = 2*kappa*(H - c0)^2 + kappa_bar*K_gauss"
    y_as_x: []
    :param kappa: "Bending rigidity kappa in J"
    :param H: "Mean curvature H = (c1 + c2)/2 in 1/m"
    :param c0: "Spontaneous (preferred) curvature c0 in 1/m"
    :param kappa_bar: "Gaussian (saddle-splay) modulus in J (default 0)"
    :param K_gauss: "Gaussian curvature K = c1*c2 in 1/m^2 (default 0)"
    :return: "Bending energy density g in J/m^2"
    '''
    return 2.0 * kappa * (H - c0)**2 + kappa_bar * K_gauss
    # check: H=c0, K_gauss=0 -> 0 (membrane at preferred curvature); kappa=1e-19,H=2e6,c0=0 -> 2e-19*4e12=8e-7 J/m^2


def budding_transition(kappa):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Membranes', 'Vesicle Shape Transitions']
    function: "Scale-invariant Helfrich bending energy of a closed spherical bud (c0=0), E = 8*pi*kappa; independent of radius, it sets the bending cost / threshold for vesicle budding"
    y_as_x: []
    :param kappa: "Bending rigidity kappa in J"
    :return: "Bending energy of a spherical bud E_bud = 8*pi*kappa in J"
    '''
    return 8.0 * np.pi * kappa
    # check: integral of 2*kappa*H^2 over a sphere (H=1/R, area 4*pi*R^2) = 8*pi*kappa; kappa=1e-19 -> ~2.51e-18 J


def tubulation_force(kappa, sigma):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Membranes', 'Tethers and Tubes']
    function: "Force to extrude an equilibrium membrane tether (tube) from a tense membrane: f = 2*pi*sqrt(2*kappa*sigma)"
    y_as_x: []
    :param kappa: "Bending rigidity kappa in J"
    :param sigma: "Membrane tension sigma in N/m (J/m^2)"
    :return: "Tether pulling force f in N"
    '''
    return 2.0 * np.pi * np.sqrt(2.0 * kappa * sigma)
    # check: kappa=2e-19,sigma=1e-5 -> sqrt(2*2e-19*1e-5)=sqrt(4e-24)=2e-12; f=2*pi*2e-12=1.257e-11 N (few-pN tether scale)


def self_propulsion_velocity_janus(phoretic_mobility, gradient):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Active Matter', 'Self-Diffusiophoresis']
    function: "Self-diffusiophoretic propulsion speed of a Janus particle: v = phoretic_mobility * gradient (linear-response phoretic slip integrated over the surface)"
    y_as_x: []
    :param phoretic_mobility: "Effective phoretic mobility (slip coefficient) in m^4/s, defined so that v = mobility*gradient has units of m/s"
    :param gradient: "Local solute concentration gradient in 1/m^4 (number density per length), so mobility*gradient is in m/s"
    :return: "Self-propulsion velocity v in m/s"
    '''
    return phoretic_mobility * gradient
    # check: gradient=0 -> 0 (no concentration asymmetry, no propulsion); mobility=1e-25,gradient=1e22 -> 1e-3 m/s (um/s scale)


def run_and_tumble_msd(v, tau, t):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Active Matter', 'Run-and-Tumble Dynamics']
    function: "Long-time mean-square displacement of a 3D run-and-tumble swimmer: <r^2> = 6*D_eff*t with D_eff = v^2*tau/3, hence <r^2> = 2*v^2*tau*t"
    y_as_x: []
    :param v: "Swim (run) speed v in m/s"
    :param tau: "Mean run (persistence) time tau between tumbles in s"
    :param t: "Elapsed time t (>> tau) in s"
    :return: "Mean-square displacement <r^2> in m^2"
    '''
    D_eff = v**2 * tau / 3.0
    return 6.0 * D_eff * t
    # check: 6*(v^2*tau/3)=2*v^2*tau*t; v=2e-5,tau=1,t=10 -> 2*4e-10*1*10=8e-9 m^2


def toner_tu_equations(v0, angle, sigma_param=0.0):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Active Matter', 'Flocking (Toner-Tu)']
    function: "Representative ordered-phase sound speed of density/orientation waves in a Toner-Tu polar flock propagating at angle to the mean direction: c = v0*|cos(angle)| (advective convection by the mean swim speed v0)"
    y_as_x: []
    :param v0: "Mean swim speed v0 of the flock in m/s"
    :param angle: "Propagation angle relative to the mean flocking direction in radians"
    :param sigma_param: "Placeholder for pressure/anisotropy correction in m/s (default 0, not added in this representative form)"
    :return: "Representative Toner-Tu wave (sound) speed c in m/s"
    '''
    return v0 * np.abs(np.cos(angle))
    # check: angle=0 -> v0 (wave along flock direction); angle=pi/2 -> 0; v0=3e-5 -> 3e-5 m/s at angle 0


def active_nematic_defect_velocity(zeta, L_def, gamma_fric):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Active Matter', 'Active Nematics']
    function: "Self-propulsion speed of a +1/2 topological defect in an active nematic (balance of active stress against friction): v = zeta*L_def/gamma_fric"
    y_as_x: []
    :param zeta: "Active stress coefficient zeta in Pa (extensile >0)"
    :param L_def: "Defect (active) length scale in metres"
    :param gamma_fric: "Rotational/translational friction coefficient in Pa*s"
    :return: "Defect self-propulsion velocity v in m/s"
    '''
    return zeta * L_def / gamma_fric
    # check: zeta=0 -> 0 (no activity, no self-propulsion); zeta=1e-3,L_def=1e-5,gamma=1e-1 -> 1e-7 m/s


def swimmer_flow_field(p, eta, r, theta):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Active Matter', 'Low-Reynolds Hydrodynamics']
    function: "Far-field radial flow of a force-dipole microswimmer (stresslet): u(r,theta) = (p/(8*pi*eta*r^2))*(3*cos^2(theta) - 1)"
    y_as_x: []
    :param p: "Force-dipole (stresslet) strength p in N*m (positive=pusher)"
    :param eta: "Dynamic viscosity of the fluid in Pa*s"
    :param r: "Radial distance from the swimmer in metres"
    :param theta: "Polar angle from the swimming axis in radians"
    :return: "Radial fluid velocity u in m/s (decays as 1/r^2)"
    '''
    return (p / (8.0 * np.pi * eta * r**2)) * (3.0 * np.cos(theta)**2 - 1.0)
    # check: 3*cos^2(theta)-1=0 at theta=arccos(1/sqrt3)~54.7deg -> u=0; doubling r divides u by 4 (1/r^2 decay)


def active_stress(zeta, S):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Active Matter', 'Active Stress']
    function: "Active stress generated by an ordered active nematic/polar suspension: sigma_a = -zeta*S"
    y_as_x: []
    :param zeta: "Activity coefficient zeta in Pa (extensile/pusher >0, contractile/puller <0)"
    :param S: "Scalar nematic order parameter S (dimensionless)"
    :return: "Active stress sigma_a in Pa"
    '''
    return -zeta * S
    # check: extensile zeta>0 -> sigma_a<0 (e.g. zeta=1e-3,S=0.5 -> -5e-4 Pa); S=0 -> 0 (no order, no active stress)


def zisman_critical_surface_tension(gamma_lv, gamma_c, b):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Wetting', 'Zisman Analysis']
    function: "Zisman empirical wettability relation: cos(theta) = 1 - b*(gamma_lv - gamma_c), where gamma_c is the critical surface tension and b the Zisman slope"
    y_as_x: []
    :param gamma_lv: "Liquid-vapour surface tension gamma_lv in N/m"
    :param gamma_c: "Critical surface tension of the solid gamma_c in N/m"
    :param b: "Zisman slope b in m/N"
    :return: "Cosine of the equilibrium contact angle, cos(theta) (dimensionless)"
    '''
    return 1.0 - b * (gamma_lv - gamma_c)
    # check: gamma_lv=gamma_c -> cos(theta)=1 (theta=0, complete wetting); gamma_lv=0.05,gamma_c=0.03,b=20 -> 1-20*0.02=0.6


def granular_segregation_brazil_nut(d_large, d_small, shaking_velocity, K=0.1):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Granular Matter', 'Size Segregation']
    function: "Representative Brazil-nut-effect rise velocity of a large intruder under vibration, driven by the grain-size ratio: v_rise = K*(d_large/d_small - 1)*shaking_velocity"
    y_as_x: []
    :param d_large: "Diameter of the large (intruder) grain in metres"
    :param d_small: "Diameter of the small bed grains in metres"
    :param shaking_velocity: "Characteristic vibration (shaking) velocity in m/s"
    :param K: "Dimensionless segregation efficiency prefactor (default 0.1)"
    :return: "Representative intruder rise velocity v_rise in m/s"
    '''
    return K * (d_large / d_small - 1.0) * shaking_velocity
    # check: d_large=d_small -> ratio 1, factor 0 -> v_rise=0 (no size contrast, no segregation); d_large=3e-3,d_small=1e-3,v=0.1,K=0.1 -> 0.1*2*0.1=0.02 m/s