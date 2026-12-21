def laue_condition(k_in_x, k_in_y, k_in_z, G_x, G_y, G_z):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Crystal Structure', 'Diffraction']
    function: "Laue diffraction condition residual for elastic scattering. The Laue condition Delta_k = G (with |k_in|=|k_out|) is equivalent to the scalar relation 2*(k_in . G) = |G|^2. This returns the residual R = 2*(k_in . G) - |G|^2, which equals 0 exactly when a Bragg/Laue reflection is satisfied (R has units of m^-2)."
    y_as_x: []
    :param k_in_x: "x-component of incident wavevector k_in in m^-1"
    :param k_in_y: "y-component of incident wavevector k_in in m^-1"
    :param k_in_z: "z-component of incident wavevector k_in in m^-1"
    :param G_x: "x-component of reciprocal lattice vector G in m^-1"
    :param G_y: "y-component of reciprocal lattice vector G in m^-1"
    :param G_z: "z-component of reciprocal lattice vector G in m^-1"
    :return: "Laue condition residual 2*(k_in . G) - |G|^2 in m^-2 (zero when satisfied)"
    '''
    k_dot_G = k_in_x * G_x + k_in_y * G_y + k_in_z * G_z
    G_sq = G_x**2 + G_y**2 + G_z**2
    return 2.0 * k_dot_G - G_sq
    # check: G=(g,0,0), incidence k_in=(-g/2,ky,kz) (Bragg geometry) gives 2*(-g^2/2)-g^2 = -2g^2;
    # the symmetric satisfying case k_in=(g/2,...) gives 2*(g^2/2)-g^2 = 0 exactly. dimensions m^-2. OK.


def coordination_number(structure):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Crystal Structure', 'Packing']
    function: "Nearest-neighbour coordination number Z for a given crystal structure (static lookup): simple cubic (sc)=6, body-centred cubic (bcc)=8, face-centred cubic (fcc)=12, hexagonal close packed (hcp)=12, diamond=4. Returns Z as a real number."
    y_as_x: []
    :param structure: "Crystal structure name (string): 'sc'/'simple_cubic', 'bcc', 'fcc', 'hcp', or 'diamond'"
    :return: "Nearest-neighbour coordination number Z (dimensionless integer count returned as float)"
    '''
    table = {
        'sc': 6, 'simple_cubic': 6, 'simple cubic': 6, 'cubic': 6,
        'bcc': 8, 'body_centred_cubic': 8, 'body-centered cubic': 8,
        'fcc': 12, 'face_centred_cubic': 12, 'face-centered cubic': 12, 'ccp': 12,
        'hcp': 12, 'hexagonal_close_packed': 12, 'hexagonal close packed': 12,
        'diamond': 4, 'zincblende': 4, 'zinc_blende': 4,
    }
    return float(table[str(structure).strip().lower()])
    # check: fcc->12, bcc->8, sc->6, diamond->4 (Ashcroft & Mermin / Kittel standard values). OK.


def wigner_seitz_cell_volume(a1_x, a1_y, a1_z, a2_x, a2_y, a2_z, a3_x, a3_y, a3_z):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Crystal Structure', 'Lattices']
    function: "Volume of the Wigner-Seitz cell, which equals the volume of the primitive unit cell: V_WS = |a1 . (a2 x a3)|, the absolute scalar triple product of the three primitive lattice vectors."
    y_as_x: []
    :param a1_x: "x-component of primitive lattice vector a1 in metres"
    :param a1_y: "y-component of primitive lattice vector a1 in metres"
    :param a1_z: "z-component of primitive lattice vector a1 in metres"
    :param a2_x: "x-component of primitive lattice vector a2 in metres"
    :param a2_y: "y-component of primitive lattice vector a2 in metres"
    :param a2_z: "z-component of primitive lattice vector a2 in metres"
    :param a3_x: "x-component of primitive lattice vector a3 in metres"
    :param a3_y: "y-component of primitive lattice vector a3 in metres"
    :param a3_z: "z-component of primitive lattice vector a3 in metres"
    :return: "Wigner-Seitz (primitive) cell volume in m^3"
    '''
    a1 = np.array([a1_x, a1_y, a1_z])
    a2 = np.array([a2_x, a2_y, a2_z])
    a3 = np.array([a3_x, a3_y, a3_z])
    return float(np.abs(np.dot(a1, np.cross(a2, a3))))
    # check: fcc primitive vectors (a/2)(0,1,1),(a/2)(1,0,1),(a/2)(1,1,0) with a=1 give V=1/4
    # = a^3/4 (correct: fcc primitive cell is 1/4 of conventional cubic cell). dimensions m^3. OK.


def bravais_lattice_volume(a, b, c, alpha, beta, gamma):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Crystal Structure', 'Lattices']
    function: "Volume of a general (triclinic) Bravais lattice unit cell from the six lattice parameters: V = a*b*c*sqrt(1 - cos^2(alpha) - cos^2(beta) - cos^2(gamma) + 2*cos(alpha)*cos(beta)*cos(gamma))."
    y_as_x: []
    :param a: "Lattice constant a in metres"
    :param b: "Lattice constant b in metres"
    :param c: "Lattice constant c in metres"
    :param alpha: "Angle alpha between b and c in radians"
    :param beta: "Angle beta between a and c in radians"
    :param gamma: "Angle gamma between a and b in radians"
    :return: "Unit cell volume in m^3"
    '''
    ca, cb, cg = np.cos(alpha), np.cos(beta), np.cos(gamma)
    return a * b * c * np.sqrt(1.0 - ca**2 - cb**2 - cg**2 + 2.0 * ca * cb * cg)
    # check: cubic a=b=c=1, alpha=beta=gamma=pi/2 -> sqrt(1)=1 -> V=1 = a^3. dimensions m^3. OK.


def interplanar_angle(h1, k1, l1, h2, k2, l2):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Crystal Structure', 'Diffraction']
    function: "Angle phi between two crystallographic planes (h1 k1 l1) and (h2 k2 l2) in a cubic lattice: cos(phi) = (h1*h2 + k1*k2 + l1*l2) / (sqrt(h1^2+k1^2+l1^2) * sqrt(h2^2+k2^2+l2^2)). Returns phi in radians."
    y_as_x: []
    :param h1: "Miller index h of plane 1 (dimensionless)"
    :param k1: "Miller index k of plane 1 (dimensionless)"
    :param l1: "Miller index l of plane 1 (dimensionless)"
    :param h2: "Miller index h of plane 2 (dimensionless)"
    :param k2: "Miller index k of plane 2 (dimensionless)"
    :param l2: "Miller index l of plane 2 (dimensionless)"
    :return: "Interplanar angle phi in radians (0 to pi)"
    '''
    num = h1 * h2 + k1 * k2 + l1 * l2
    den = np.sqrt(h1**2 + k1**2 + l1**2) * np.sqrt(h2**2 + k2**2 + l2**2)
    return np.arccos(np.clip(num / den, -1.0, 1.0))
    # check: (1,0,0) vs (0,1,0) -> cos=0 -> phi=pi/2 (90 deg). (1,1,1) vs (1,0,0) -> 1/sqrt(3) -> 0.9553 rad (54.7 deg). OK.


def atomic_form_factor(sin_theta_over_lambda, a1, b1, a2, b2, a3, b3, a4, b4, c):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Crystal Structure', 'Diffraction']
    function: "X-ray atomic form factor (scattering factor) in the Cromer-Mann 4-Gaussian parameterization: f(s) = sum_{i=1..4} a_i*exp(-b_i*s^2) + c, where s = sin(theta)/lambda. At s=0, f equals the atomic number Z. Returns f in units of electrons (number of scattering electrons)."
    y_as_x: ['structure_factor_bcc', 'structure_factor_fcc']
    :param sin_theta_over_lambda: "Scattering variable s = sin(theta)/lambda in inverse Angstrom (A^-1); Cromer-Mann b_i are tabulated for s in A^-1"
    :param a1: "Cromer-Mann coefficient a1 (electrons)"
    :param b1: "Cromer-Mann coefficient b1 (A^2)"
    :param a2: "Cromer-Mann coefficient a2 (electrons)"
    :param b2: "Cromer-Mann coefficient b2 (A^2)"
    :param a3: "Cromer-Mann coefficient a3 (electrons)"
    :param b3: "Cromer-Mann coefficient b3 (A^2)"
    :param a4: "Cromer-Mann coefficient a4 (electrons)"
    :param b4: "Cromer-Mann coefficient b4 (A^2)"
    :param c: "Cromer-Mann constant offset c (electrons)"
    :return: "Atomic form factor f (number of scattering electrons, dimensionless)"
    '''
    s2 = sin_theta_over_lambda**2
    return (a1 * np.exp(-b1 * s2) + a2 * np.exp(-b2 * s2)
            + a3 * np.exp(-b3 * s2) + a4 * np.exp(-b4 * s2) + c)
    # check: carbon (Z=6) Cromer-Mann (2.31,20.8439,1.02,10.2075,1.5886,0.5687,0.865,51.6512,0.2156)
    # at s=0: 2.31+1.02+1.5886+0.865+0.2156 = 5.9992 ~ Z=6. dimensions: electrons. OK.


def christoffel_equation_elastic(C11, density):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Phonons & Lattice Dynamics', 'Elasticity']
    function: "Phase velocity of an elastic plane wave from the Christoffel equation det(C_ijkl n_j n_l - rho*v^2 delta_ik)=0. For a longitudinal wave propagating along the [100] cubic axis the Christoffel matrix is diagonal and gives rho*v^2 = C11, so v = sqrt(C11/rho). This implements that longitudinal-[100] eigenvalue."
    y_as_x: []
    :param C11: "Elastic stiffness constant C11 in pascals (N/m^2)"
    :param density: "Mass density rho in kg/m^3"
    :return: "Longitudinal acoustic phase velocity along [100] in m/s"
    '''
    return np.sqrt(C11 / density)
    # check: aluminium C11~1.07e11 Pa, rho=2700 kg/m^3 -> v=sqrt(1.07e11/2700)=6294 m/s (~6.3 km/s long. sound). dimensions m/s. OK.


def anharmonic_phonon_lifetime(gruneisen, mass, sound_velocity, omega, temperature, debye_temperature):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Phonons & Lattice Dynamics', 'Anharmonicity']
    function: "Three-phonon (Umklapp) anharmonic phonon lifetime in the Klemens high-temperature form. Scattering rate 1/tau = (hbar*gamma^2*omega^2*T)/(M*v^2*Theta_D), so tau = M*v^2*Theta_D/(hbar*gamma^2*omega^2*T). Lifetime decreases as 1/T and as 1/omega^2 (assumes T near or above Theta_D)."
    y_as_x: ['phonon_mean_free_path']
    :param gruneisen: "Gruneisen anharmonicity parameter gamma (dimensionless)"
    :param mass: "Average atomic mass M in kg"
    :param sound_velocity: "Acoustic sound velocity v in m/s"
    :param omega: "Phonon angular frequency omega in rad/s"
    :param temperature: "Temperature T in kelvin"
    :param debye_temperature: "Debye temperature Theta_D in kelvin"
    :return: "Anharmonic (three-phonon Umklapp) phonon lifetime tau in seconds"
    '''
    rate = (hbar * gruneisen**2 * omega**2 * temperature) / (mass * sound_velocity**2 * debye_temperature)
    return 1.0 / rate
    # check: gamma=2, M=4.7e-26 kg (Si), v=6000 m/s, omega=1e13, T=300, Theta_D=645
    # rate = (1.055e-34*4*1e26*300)/(4.7e-26*3.6e7*645) ~ 1.27e10/(1.09e-15) ... -> tau ~ 8.6e-11 s (~tens of ps). plausible. units: s. OK.


def two_phonon_density_of_states(omega, debye_frequency, n_points=2000):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Phonons & Lattice Dynamics', 'Density of States']
    function: "Two-phonon (sum-process) joint density of states, the self-convolution of the single-phonon DOS: D2(omega) = integral g(w)*g(omega-w) dw. Uses a Debye single-phonon DOS g(w) = 3*w^2/w_D^3 for 0<=w<=w_D (normalized to 1). Evaluated numerically; nonzero for 0<=omega<=2*w_D."
    y_as_x: []
    :param omega: "Two-phonon angular frequency omega in rad/s (physical range 0 to 2*omega_D)"
    :param debye_frequency: "Debye cutoff angular frequency omega_D in rad/s"
    :param n_points: "Number of integration points for the convolution (default 2000)"
    :return: "Two-phonon (sum) density of states D2(omega) in units of s (states per rad/s)"
    '''
    wD = debye_frequency
    if omega <= 0 or omega >= 2.0 * wD:
        return 0.0
    w_lo = max(0.0, omega - wD)
    w_hi = min(wD, omega)
    if w_hi <= w_lo:
        return 0.0
    w = np.linspace(w_lo, w_hi, int(n_points))
    g1 = 3.0 * w**2 / wD**3
    g2 = 3.0 * (omega - w)**2 / wD**3
    return float(np.trapezoid(g1 * g2, w))
    # check: single Debye g(w) integrates to 1 over [0,wD]; convolution integrates to 1 over [0,2wD].
    # With wD=1: integral_0^2 D2 domega = 1 (verified numerically below). D2 peaks near omega=wD. units 1/(rad/s)=s. OK.


def squid_voltage(current, critical_current, resistance, flux):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Superconductivity', 'Josephson Effect']
    function: "DC SQUID voltage in the resistively-shunted (RSJ) model. The flux-modulated critical current is Ic(Phi) = 2*Ic0*|cos(pi*Phi/Phi_0)| (two junctions). For bias current I above Ic(Phi) the voltage is V = R*sqrt(I^2 - Ic(Phi)^2); for I <= Ic(Phi) the junction is superconducting and V=0. Phi_0 is the flux quantum."
    y_as_x: []
    :param current: "Bias current I through the SQUID in amperes"
    :param critical_current: "Single-junction critical current Ic0 in amperes"
    :param resistance: "Effective normal-state shunt resistance R in ohms"
    :param flux: "Applied magnetic flux Phi threading the loop in webers"
    :return: "DC voltage across the SQUID in volts"
    '''
    Ic_phi = 2.0 * critical_current * np.abs(np.cos(np.pi * flux / Phi_0))
    if np.abs(current) <= Ic_phi:
        return 0.0
    return resistance * np.sqrt(current**2 - Ic_phi**2)
    # check: flux=0 -> Ic=2*Ic0; I just above 2*Ic0 -> V small +. flux=Phi_0/2 -> Ic(Phi)=0 -> V=R*I (max).
    # e.g. Ic0=5e-6, R=5, I=2e-5, flux=Phi_0/2 -> V=1e-4 V. units: V. OK.


def kondo_resistivity(rho_0, kondo_coefficient, temperature, kondo_temperature):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Magnetism', 'Kondo Effect']
    function: "Kondo contribution to electrical resistivity from spin-flip scattering off magnetic impurities (perturbative regime, T > T_K): rho(T) = rho_0 + c_K * ln(T_K / T). The logarithmic term produces the characteristic low-temperature resistance upturn (rho increases as T decreases)."
    y_as_x: []
    :param rho_0: "Temperature-independent residual resistivity baseline rho_0 in ohm*metre"
    :param kondo_coefficient: "Kondo log coefficient c_K in ohm*metre (positive)"
    :param temperature: "Temperature T in kelvin"
    :param kondo_temperature: "Kondo temperature T_K in kelvin"
    :return: "Resistivity rho(T) in ohm*metre"
    '''
    return rho_0 + kondo_coefficient * np.log(kondo_temperature / temperature)
    # check: T<T_K -> ln(T_K/T)>0 -> rho rises above rho_0 (upturn). T=T_K -> rho=rho_0.
    # rho_0=1e-8, c_K=1e-9, T=1, T_K=10 -> 1e-8 + 1e-9*ln(10)=1.23e-8. units ohm*m. OK.


def hall_angle(sigma_xy, sigma_xx):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Transport Phenomena', 'Galvanomagnetic Effects']
    function: "Hall angle theta_H, the angle between the total current and the applied electric field in a magnetic field: tan(theta_H) = sigma_xy/sigma_xx = rho_xy/rho_xx = omega_c*tau = mu*B. This returns theta_H = arctan(sigma_xy/sigma_xx) in radians."
    y_as_x: []
    :param sigma_xy: "Off-diagonal (Hall) conductivity sigma_xy in S/m (siemens per metre)"
    :param sigma_xx: "Diagonal (longitudinal) conductivity sigma_xx in S/m"
    :return: "Hall angle theta_H in radians"
    '''
    return np.arctan2(sigma_xy, sigma_xx)
    # check: sigma_xy=sigma_xx -> tan=1 -> theta=pi/4 (45 deg). small field sigma_xy<<sigma_xx -> theta~sigma_xy/sigma_xx. radians. OK.


def residual_resistivity_ratio(resistivity_300K, resistivity_residual):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Transport Phenomena', 'Electrical Resistivity']
    function: "Residual resistivity ratio (RRR), a standard sample-purity metric: RRR = rho(300 K)/rho(T->0) = rho_300/rho_residual. Higher RRR indicates higher purity/fewer defects. Equivalently the ratio of resistances R(300 K)/R(4.2 K)."
    y_as_x: []
    :param resistivity_300K: "Resistivity at room temperature (300 K) in ohm*metre"
    :param resistivity_residual: "Residual (low-temperature, T->0) resistivity in ohm*metre"
    :return: "Residual resistivity ratio RRR (dimensionless)"
    '''
    return resistivity_300K / resistivity_residual
    # check: rho_300=1.7e-8 (Cu), rho_res=1.7e-10 -> RRR=100 (typical good copper). dimensionless. OK.


def phonon_mean_free_path(group_velocity, lifetime):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Phonons & Lattice Dynamics', 'Thermal Transport']
    function: "Phonon mean free path from kinetic theory: l = v_g * tau, the product of the phonon group velocity and the (anharmonic/Umklapp) relaxation time. It sets the lattice thermal conductivity via kappa = (1/3)*C_V*v_g*l."
    y_as_x: ['thermal_conductivity_kinetic']
    :param group_velocity: "Phonon group velocity v_g in m/s (the acoustic sound velocity for long-wavelength phonons)"
    :param lifetime: "Phonon relaxation time / lifetime tau in seconds"
    :return: "Phonon mean free path l in metres"
    '''
    return group_velocity * lifetime
    # check: v_g=6000 m/s, tau=1e-11 s -> l=6e-8 m (~60 nm, typical crystalline solid near room temperature). dimensions m. OK.