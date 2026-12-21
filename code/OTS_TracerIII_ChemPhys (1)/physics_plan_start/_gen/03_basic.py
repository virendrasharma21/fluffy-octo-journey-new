# ================================================================================
# DOMAIN 03: BASIC PHYSICS — Lagrangian / Hamiltonian (analytical) mechanics
# Generated for RLVR ground-truth library. SI units. Standard textbook forms
# (Goldstein, Classical Mechanics, 3rd ed.; Landau & Lifshitz, Mechanics).
# Available names (no imports/redefines): np; scipy special, optimize, integrate,
# stats; constants c, h, hbar, k_B, e_charge, m_e, m_p, m_n, N_A, G, epsilon_0,
# mu_0, sigma_SB, R_gas, alpha_fs, a_0, Ry_eV, mu_B, mu_N, Phi_0, eV.
# Operator/differential laws return the DEFINING EXPRESSION AT A POINT (residual
# or RHS), matching the established lane_emden_equation / geodesic_equation_*.
# ================================================================================


def euler_lagrange_equation(d_dt_dL_dqdot, dL_dq):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Lagrangian Mechanics']
    function: "Euler-Lagrange residual evaluated at a point: residual = d/dt(dL/dqdot) - dL/dq; the equation of motion is residual = 0 (on-shell)"
    y_as_x: []
    :param d_dt_dL_dqdot: "Total time derivative of the conjugate momentum, d/dt(dL/dqdot), in SI generalized-force units (e.g. N for a Cartesian coordinate)"
    :param dL_dq: "Partial derivative of the Lagrangian with respect to the generalized coordinate, dL/dq, same SI units"
    :return: "Euler-Lagrange residual d/dt(dL/dqdot) - dL/dq (0 when the equation of motion is satisfied), same SI units"
    '''
    return d_dt_dL_dqdot - dL_dq
    # check: SHO L=(1/2)m*qdot^2-(1/2)k*q^2 -> d/dt(m*qdot)=m*qddot=-k*q and dL/dq=-k*q; residual=(-k*q)-(-k*q)=0


def generalized_momentum(mass, qdot):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Lagrangian Mechanics']
    function: "Generalized (canonical) momentum conjugate to q: p = dL/dqdot; for L = (1/2)*m*qdot^2 - V(q) this gives p = m*qdot"
    y_as_x: []
    :param mass: "Mass (or generalized inertia) m in kg"
    :param qdot: "Generalized velocity qdot in m/s"
    :return: "Conjugate momentum p = m*qdot in kg*m/s"
    '''
    return mass * qdot
    # check: m=2 kg, qdot=3 m/s -> p=6 kg*m/s


def cyclic_coordinate_conservation(p):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Conservation Laws']
    function: "Cyclic (ignorable) coordinate theorem: if dL/dq = 0 then dp/dt = d/dt(dL/dqdot) = 0, so the conjugate momentum p is a constant of the motion; this returns that conserved value p_conserved = p (constant in time)"
    y_as_x: []
    :param p: "Conjugate momentum of the cyclic coordinate at any instant, in kg*m/s (or kg*m^2/s for an angular coordinate)"
    :return: "Conserved conjugate momentum (time-independent, equal to the input), same SI units"
    '''
    return p
    # check: p=5 -> 5 (momentum of an ignorable coordinate stays constant; e.g. p_phi for an axisymmetric potential)


def hamiltons_equations(dH_dp):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Hamiltonian Mechanics']
    function: "Hamilton's first canonical equation: qdot = dH/dp (the second being pdot = -dH/dq)"
    y_as_x: []
    :param dH_dp: "Partial derivative of the Hamiltonian with respect to the momentum, dH/dp, in m/s"
    :return: "Generalized velocity qdot = dH/dp in m/s"
    '''
    return dH_dp
    # check: H=p^2/(2m) -> dH/dp=p/m, so qdot=p/m (recovers p=m*qdot)


def hamilton_jacobi_equation(dS_dt, H):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Hamilton-Jacobi Theory']
    function: "Hamilton-Jacobi residual at a point: residual = dS/dt + H(q, dS/dq, t); Hamilton's principal function S solves residual = 0"
    y_as_x: []
    :param dS_dt: "Partial time derivative of Hamilton's principal function, dS/dt, in J (W*s)"
    :param H: "Value of the Hamiltonian H(q, p=dS/dq, t) in J"
    :return: "Hamilton-Jacobi residual dS/dt + H (0 for a solution of the HJ equation), in J"
    '''
    return dS_dt + H
    # check: free particle / conservative system, S=W(q)-E*t -> dS/dt=-E and H=E; residual=-E+E=0


def hamiltons_principle_action(L, delta_t):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', "Hamilton's Principle"]
    function: "Action functional S = integral L dt; for a Lagrangian constant over the interval, S = L*delta_t (the stationary value delta S = 0 yields the equations of motion)"
    y_as_x: []
    :param L: "Lagrangian value L (assumed constant over the interval) in J"
    :param delta_t: "Elapsed time of the path, delta_t, in s"
    :return: "Action S = L*delta_t in J*s"
    '''
    return L * delta_t
    # check: L=2 J, delta_t=3 s -> S=6 J*s


def canonical_transformation_generating_function(dF2_dq):
    '''
    domain: ['Basic Physics']
    subdomain: ['Analytical Mechanics', 'Canonical Transformations']
    function: "Type-2 generating function F2(q, P, t): old momentum p = dF2/dq (and new coordinate Q = dF2/dP); the identity transformation F2 = q*P gives p = P"
    y_as_x: []
    :param dF2_dq: "Partial derivative of the type-2 generating function with respect to the old coordinate, dF2/dq, in kg*m/s"
    :return: "Old canonical momentum p = dF2/dq in kg*m/s"
    '''
    return dF2_dq
    # check: identity F2=q*P -> dF2/dq=P; dF2_dq=4 -> p=4


def euler_angles_kinetic_energy(I1, I3, theta, thetadot, phidot, psidot):
    '''
    domain: ['Basic Physics']
    subdomain: ['Rigid Body Dynamics', 'Euler Angles']
    function: "Symmetric-top rotational kinetic energy in Euler angles (I1=I2): T = (1/2)*I1*(thetadot^2 + phidot^2*sin^2(theta)) + (1/2)*I3*(psidot + phidot*cos(theta))^2"
    y_as_x: []
    :param I1: "Transverse principal moment of inertia I1 = I2 in kg*m^2"
    :param I3: "Symmetry-axis principal moment of inertia I3 in kg*m^2"
    :param theta: "Nutation angle theta (between space and body symmetry axes) in radians"
    :param thetadot: "Nutation rate dtheta/dt in rad/s"
    :param phidot: "Precession rate dphi/dt in rad/s"
    :param psidot: "Spin rate dpsi/dt in rad/s"
    :return: "Rotational kinetic energy T in J"
    '''
    omega3 = psidot + phidot * np.cos(theta)
    return 0.5 * I1 * (thetadot**2 + phidot**2 * np.sin(theta)**2) + 0.5 * I3 * omega3**2
    # check: phidot=psidot=0 -> T=(1/2)*I1*thetadot^2; e.g. I1=2,thetadot=3 -> 9 J


def rigid_body_euler_equations(I1, I2, I3, omega2, omega3):
    '''
    domain: ['Basic Physics']
    subdomain: ['Rigid Body Dynamics', "Euler's Equations"]
    function: "Torque-free Euler equation, body-frame x-component: I1*omega1dot = (I2 - I3)*omega2*omega3, so omega1dot = (I2 - I3)*omega2*omega3 / I1"
    y_as_x: []
    :param I1: "Principal moment of inertia about body axis 1 in kg*m^2"
    :param I2: "Principal moment of inertia about body axis 2 in kg*m^2"
    :param I3: "Principal moment of inertia about body axis 3 in kg*m^2"
    :param omega2: "Angular velocity component about body axis 2 in rad/s"
    :param omega3: "Angular velocity component about body axis 3 in rad/s"
    :return: "Angular acceleration omega1dot about body axis 1 in rad/s^2"
    '''
    return (I2 - I3) * omega2 * omega3 / I1
    # check: I2=I3 (symmetric/spherical about 2,3) -> omega1dot=0 (axis-1 component conserved)


def symmetric_top_precession(M, g, l, I3, omega3):
    '''
    domain: ['Basic Physics']
    subdomain: ['Rigid Body Dynamics', 'Gyroscopic Motion']
    function: "Steady fast-precession rate of a heavy symmetric top (gyroscopic approximation): phidot = M*g*l/(I3*omega3)"
    y_as_x: []
    :param M: "Mass of the top in kg"
    :param g: "Gravitational acceleration in m/s^2"
    :param l: "Distance from the fixed pivot to the center of mass along the symmetry axis in metres"
    :param I3: "Moment of inertia about the symmetry (spin) axis in kg*m^2"
    :param omega3: "Spin angular velocity about the symmetry axis in rad/s"
    :return: "Steady precession rate phidot in rad/s"
    '''
    return M * g * l / (I3 * omega3)
    # check: phidot ~ 1/omega3, so increasing spin omega3 lowers the precession rate; M=g=l=I3=1, omega3=10 -> 0.1 rad/s


def small_oscillation_matrix(k, m, kc):
    '''
    domain: ['Basic Physics']
    subdomain: ['Small Oscillations', 'Normal Modes']
    function: "Two equal masses m linked to walls by springs k and coupled by spring kc: the normal-mode angular frequencies are omega_low = sqrt(k/m) (symmetric mode) and omega_high = sqrt((k+2*kc)/m) (antisymmetric mode); this returns the lowest, omega_low = sqrt(k/m)"
    y_as_x: []
    :param k: "Stiffness of each mass-to-wall spring in N/m"
    :param m: "Mass of each oscillator in kg"
    :param kc: "Stiffness of the central coupling spring in N/m"
    :return: "Lowest normal-mode angular frequency omega_low = sqrt(k/m) in rad/s"
    '''
    return np.sqrt(k / m)
    # check: kc=0 -> omega_low=sqrt(k/m) (uncoupled, both modes degenerate); k=4,m=1 -> 2 rad/s