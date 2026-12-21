import importlib.util, ast, re, sys, warnings
sys.stdout.reconfigure(encoding='utf-8'); warnings.filterwarnings("ignore")
path = 'data/File/physics_functions_01-06-2026.py'

NEW = '''

# ================================================================================
# DEPENDENCY-COMPLETION EQUATIONS (resolve referenced-but-missing y_as_x targets)
# Appended 01-06-2026 after 16-domain expert audit. Standard textbook forms.
# ================================================================================

def angular_momentum_particle(mass, velocity, radius):
    \'\'\'
    domain: ['Basic Physics']
    subdomain: ['Newtonian Mechanics', 'Rotational']
    function: "Angular momentum of a particle in circular/tangential motion: L = m*v*r"
    y_as_x: ['precession_rate_gyroscope']
    :param mass: "Particle mass in kg"
    :param velocity: "Tangential speed in m/s"
    :param radius: "Radius (lever arm) in metres"
    :return: "Angular momentum L in kg m^2/s"
    \'\'\'
    return mass * velocity * radius


def torque_from_force(force, lever_arm, angle=np.pi/2):
    \'\'\'
    domain: ['Basic Physics']
    subdomain: ['Newtonian Mechanics', 'Rotational']
    function: "Torque magnitude: tau = r*F*sin(theta) for force F at lever arm r and angle theta"
    y_as_x: ['angular_momentum_particle']
    :param force: "Applied force magnitude in newtons"
    :param lever_arm: "Lever-arm distance r in metres"
    :param angle: "Angle between r and F in radians (default pi/2)"
    :return: "Torque magnitude in N m"
    \'\'\'
    return lever_arm * force * np.sin(angle)


def lorentz_force_magnitude(charge, E_field, velocity, B_field, angle=np.pi/2):
    \'\'\'
    domain: ['Basic Physics']
    subdomain: ['Electromagnetics', 'Charged Particles']
    function: "Lorentz force scalar magnitude (E and magnetic force taken collinear): F = |q|*(E + v*B*sin(theta))"
    y_as_x: ['cyclotron_frequency']
    :param charge: "Particle charge in coulombs"
    :param E_field: "Electric field magnitude in V/m"
    :param velocity: "Speed in m/s"
    :param B_field: "Magnetic flux density in tesla"
    :param angle: "Angle between v and B in radians (default pi/2)"
    :return: "Force magnitude in newtons (electric + magnetic contributions)"
    \'\'\'
    return np.abs(charge) * (E_field + velocity * B_field * np.sin(angle))


def diffraction_peak_intensity(structure_factor, multiplicity=1, lorentz_polarization=1.0):
    \'\'\'
    domain: ['Condensed Matter Physics']
    subdomain: ['Crystal Structure', 'Diffraction']
    function: "Powder diffraction peak intensity: I_hkl proportional to |F_hkl|^2 * multiplicity * Lorentz-polarization factor"
    y_as_x: []
    :param structure_factor: "Structure factor F_hkl (may be complex)"
    :param multiplicity: "Multiplicity of the {hkl} family (default 1)"
    :param lorentz_polarization: "Combined Lorentz-polarization factor (default 1.0)"
    :return: "Relative peak intensity (arbitrary units)"
    \'\'\'
    return np.abs(structure_factor)**2 * multiplicity * lorentz_polarization


def mean_free_path_electron(fermi_velocity, relaxation_time):
    \'\'\'
    domain: ['Condensed Matter Physics']
    subdomain: ['Transport Phenomena']
    function: "Electron mean free path: l = v_F * tau (Fermi velocity times relaxation time)"
    y_as_x: ['drude_dc_conductivity']
    :param fermi_velocity: "Fermi velocity v_F in m/s"
    :param relaxation_time: "Momentum relaxation time tau in s"
    :return: "Mean free path in metres"
    \'\'\'
    return fermi_velocity * relaxation_time


def alpha_decay_lifetime_gamow(Z_daughter, Q_alpha_MeV, R_nucleus_fm):
    \'\'\'
    domain: ['High Energy & Particle Physics']
    subdomain: ['Radioactive Decay', 'Alpha Decay']
    function: "Alpha-decay mean lifetime from the Gamow factor with outer-turning-point integral: tau = 1/(f*exp(-2G))"
    y_as_x: []
    :param Z_daughter: "Atomic number of the daughter nucleus"
    :param Q_alpha_MeV: "Alpha decay Q-value (kinetic energy) in MeV"
    :param R_nucleus_fm: "Nuclear contact radius in femtometres"
    :return: "Mean lifetime in seconds (order-of-magnitude Gamow estimate)"
    \'\'\'
    Z_alpha = 2.0
    m_alpha = 6.6446573357e-27          # kg
    E = Q_alpha_MeV * 1e6 * e_charge     # J
    R = R_nucleus_fm * 1e-15             # m
    v = np.sqrt(2 * E / m_alpha)
    ke2 = e_charge**2 / (4 * np.pi * epsilon_0)   # J m
    V_C = Z_daughter * Z_alpha * ke2 / R          # Coulomb barrier at contact
    x = np.clip(E / V_C, 0.0, 1.0)
    # Gamow factor with finite turning point: G = (Z_d Z_a ke2/(hbar v)) * [arccos(sqrt x) - sqrt(x(1-x))]
    G = (Z_daughter * Z_alpha * ke2 / (hbar * v)) * (np.arccos(np.sqrt(x)) - np.sqrt(x * (1 - x)))
    f_assault = v / (2 * R)
    return 1.0 / (f_assault * np.exp(-2 * G))


def fusion_cross_section_parameterized(E_keV, S_factor_keV_barn, Z1, Z2, reduced_mass_amu):
    \'\'\'
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Reactions', 'Thermonuclear Reactions']
    function: "Astrophysical S-factor parameterization: sigma(E) = (S(E)/E)*exp(-2*pi*eta), eta = Z1*Z2*e^2/(4*pi*eps0*hbar*v)"
    y_as_x: ['gamow_peak_energy']
    :param E_keV: "Center-of-mass energy in keV"
    :param S_factor_keV_barn: "Astrophysical S-factor in keV barn"
    :param Z1: "Charge number of projectile"
    :param Z2: "Charge number of target"
    :param reduced_mass_amu: "Reduced mass in atomic mass units"
    :return: "Fusion cross-section in barn"
    \'\'\'
    amu = 1.66053906660e-27
    E = E_keV * 1e3 * e_charge
    mu = reduced_mass_amu * amu
    v = np.sqrt(2 * E / mu)
    eta = Z1 * Z2 * e_charge**2 / (4 * np.pi * epsilon_0 * hbar * v)
    return (S_factor_keV_barn / E_keV) * np.exp(-2 * np.pi * eta)


def alfven_wave_dispersion(k_parallel, B_field, mass_density):
    \'\'\'
    domain: ['Applied Physics']
    subdomain: ['Plasma Physics', 'Waves']
    function: "Shear Alfven wave dispersion: omega = k_parallel * v_A, with v_A = B/sqrt(mu_0*rho)"
    y_as_x: []
    :param k_parallel: "Wavevector component along B in 1/m"
    :param B_field: "Magnetic flux density in tesla"
    :param mass_density: "Mass density in kg/m^3"
    :return: "Angular frequency in rad/s"
    \'\'\'
    v_A = B_field / np.sqrt(mu_0 * mass_density)
    return k_parallel * v_A


def ising_model_monte_carlo(J_coupling, temperature, lattice_size=16, n_sweeps=200, seed=0):
    \'\'\'
    domain: ['Computational Physics']
    subdomain: ['Monte Carlo Methods', 'Lattice Models']
    function: "2D Ising Metropolis Monte Carlo: returns mean |magnetization| per spin after equilibration sweeps"
    y_as_x: []
    :param J_coupling: "Exchange coupling J in joules"
    :param temperature: "Temperature in kelvin"
    :param lattice_size: "Linear lattice size L (LxL spins, default 16)"
    :param n_sweeps: "Number of Metropolis sweeps (default 200)"
    :param seed: "RNG seed for reproducibility (default 0)"
    :return: "Mean absolute magnetization per spin (0 to 1)"
    \'\'\'
    rng = np.random.default_rng(seed)
    L = int(lattice_size)
    spins = rng.choice([-1, 1], size=(L, L))
    beta = 1.0 / (k_B * temperature)
    mags = []
    for sweep in range(int(n_sweeps)):
        for _ in range(L * L):
            i = rng.integers(L); j = rng.integers(L)
            nb = spins[(i+1) % L, j] + spins[(i-1) % L, j] + spins[i, (j+1) % L] + spins[i, (j-1) % L]
            dE = 2 * J_coupling * spins[i, j] * nb
            if dE <= 0 or rng.random() < np.exp(-beta * dE):
                spins[i, j] = -spins[i, j]
        if sweep > int(n_sweeps) // 2:
            mags.append(abs(spins.mean()))
    return float(np.mean(mags)) if mags else abs(spins.mean())


def molecular_dynamics_step(position, velocity, force, mass, dt):
    \'\'\'
    domain: ['Computational Physics']
    subdomain: ['Molecular Dynamics', 'Time Integration']
    function: "Velocity-Verlet position update for one MD step: x(t+dt) = x + v*dt + 0.5*(F/m)*dt^2"
    y_as_x: []
    :param position: "Current position in metres"
    :param velocity: "Current velocity in m/s"
    :param force: "Current force in newtons"
    :param mass: "Particle mass in kg"
    :param dt: "Time step in seconds"
    :return: "Updated position in metres"
    \'\'\'
    return position + velocity * dt + 0.5 * (force / mass) * dt**2


def soft_matter_colloidal_glass_transition(volume_fraction, phi_g=0.58):
    \'\'\'
    domain: ['Soft Matter Physics']
    subdomain: ['Colloids', 'Glassy Dynamics']
    function: "Colloidal glass transition: relative viscosity divergence eta/eta_0 = (1 - phi/phi_g)^(-2), phi_g ~ 0.58 (hard spheres)"
    y_as_x: []
    :param volume_fraction: "Colloid volume fraction phi (dimensionless, < phi_g)"
    :param phi_g: "Glass-transition volume fraction (default 0.58 for hard spheres)"
    :return: "Relative viscosity (diverges as phi -> phi_g)"
    \'\'\'
    if volume_fraction >= phi_g:
        return np.inf
    return (1.0 - volume_fraction / phi_g)**(-2.0)


def geodesic_equation_schwarzschild(r, M, t_dot, r_dot):
    \'\'\'
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Geodesics']
    function: "Time component of the Schwarzschild geodesic equation: d2t/dtau2 = -2*Gamma^t_tr*(dt/dtau)*(dr/dtau), Gamma^t_tr = (GM/(c^2 r^2))/(1-2GM/(c^2 r))"
    y_as_x: []
    :param r: "Schwarzschild radial coordinate in metres"
    :param M: "Central mass in kg"
    :param t_dot: "dt/dtau (coordinate time per proper time, dimensionless)"
    :param r_dot: "dr/dtau in m/s"
    :return: "Coordinate-time acceleration d2t/dtau2 in 1/s"
    \'\'\'
    rs = 2 * G * M / c**2
    f = 1 - rs / r
    Gamma_t_tr = (G * M / (c**2 * r**2)) / f
    return -2 * Gamma_t_tr * t_dot * r_dot


def age_of_universe_approx(H0):
    \'\'\'
    domain: ['Cosmology']
    subdomain: ['Friedmann Models']
    function: "Approximate age (Einstein-de Sitter, matter-dominated flat universe): t0 = (2/3)/H0"
    y_as_x: []
    :param H0: "Hubble constant in s^-1"
    :return: "Approximate age of the universe in seconds"
    \'\'\'
    return (2.0 / 3.0) / H0


def lane_emden_equation(theta, dtheta_dxi, xi, n_index):
    \'\'\'
    domain: ['Astrophysics']
    subdomain: ['Stellar Structure', 'Polytropes']
    function: "Lane-Emden ODE (second derivative form): d2theta/dxi2 = -theta^n - (2/xi)*dtheta/dxi"
    y_as_x: []
    :param theta: "Dimensionless temperature/density variable theta(xi)"
    :param dtheta_dxi: "First derivative dtheta/dxi"
    :param xi: "Dimensionless radius xi (> 0)"
    :param n_index: "Polytropic index n"
    :return: "Second derivative d2theta/dxi2"
    \'\'\'
    theta_clamped = max(theta, 0.0)
    return -theta_clamped**n_index - (2.0 / xi) * dtheta_dxi


def spherical_harmonics_real(l_quantum, m_quantum, theta, phi):
    \'\'\'
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Special Functions']
    function: "Real spherical harmonic Y_lm: sqrt(2)*(-1)^m*Re[Y_l^m] (m>0), Y_l^0 (m=0), sqrt(2)*(-1)^m*Im[Y_l^|m|] (m<0)"
    y_as_x: []
    :param l_quantum: "Degree l (non-negative integer)"
    :param m_quantum: "Order m (integer, -l <= m <= l)"
    :param theta: "Polar angle (colatitude) in radians"
    :param phi: "Azimuthal angle in radians"
    :return: "Real spherical harmonic value (dimensionless)"
    \'\'\'
    Y = special.sph_harm_y(l_quantum, abs(m_quantum), theta, phi)
    if m_quantum > 0:
        return np.sqrt(2) * (-1)**m_quantum * np.real(Y)
    if m_quantum < 0:
        return np.sqrt(2) * (-1)**m_quantum * np.imag(Y)
    return float(np.real(Y))


def fugacity_coefficient(fugacity, pressure):
    \'\'\'
    domain: ['Statistical Mechanics']
    subdomain: ['Classical Gases', 'Real Gases']
    function: "Fugacity coefficient: phi = f/P (ratio of fugacity to pressure; phi -> 1 for an ideal gas)"
    y_as_x: []
    :param fugacity: "Fugacity f in pascals"
    :param pressure: "Pressure P in pascals"
    :return: "Fugacity coefficient (dimensionless)"
    \'\'\'
    return fugacity / pressure


def solar_cell_iv(voltage, photocurrent, saturation_current, temperature=300.0, ideality=1.0):
    \'\'\'
    domain: ['Applied Physics']
    subdomain: ['Semiconductor Devices', 'Photovoltaics']
    function: "Illuminated solar-cell I-V (single-diode): I = I_ph - I_0*(exp(q*V/(n*k_B*T)) - 1)"
    y_as_x: ['solar_cell_fill_factor']
    :param voltage: "Terminal voltage V in volts"
    :param photocurrent: "Light-generated current I_ph in amperes"
    :param saturation_current: "Diode reverse saturation current I_0 in amperes"
    :param temperature: "Cell temperature in kelvin (default 300)"
    :param ideality: "Diode ideality factor n (default 1.0)"
    :return: "Output current I in amperes"
    \'\'\'
    V_T = k_B * temperature / e_charge
    return photocurrent - saturation_current * (np.exp(voltage / (ideality * V_T)) - 1)
'''

with open(path, 'a', encoding='utf-8') as fh:
    fh.write(NEW)

# validate
src = open(path, encoding='utf-8').read()
tree = ast.parse(src)
funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
names = {f.name for f in funcs}
print("total functions now:", len(funcs))

# structural check on new ones
new_names = ['angular_momentum_particle','torque_from_force','lorentz_force_magnitude','diffraction_peak_intensity',
'mean_free_path_electron','alpha_decay_lifetime_gamow','fusion_cross_section_parameterized','alfven_wave_dispersion',
'ising_model_monte_carlo','molecular_dynamics_step','soft_matter_colloidal_glass_transition','geodesic_equation_schwarzschild',
'age_of_universe_approx','lane_emden_equation','spherical_harmonics_real','fugacity_coefficient','solar_cell_iv']
byname = {f.name: f for f in funcs}
sissues = 0
for nm in new_names:
    f = byname.get(nm)
    if not f: print("  MISSING NEW FN:", nm); sissues += 1; continue
    doc = ast.get_docstring(f) or ""
    for fld in ['domain:','subdomain:','function:','y_as_x:',':return:']:
        if fld not in doc: print(f"  {nm} missing {fld}"); sissues += 1
    for a in [a.arg for a in f.args.args]:
        if f':param {a}:' not in doc: print(f"  {nm} missing :param {a}"); sissues += 1
print("structural issues in new fns:", sissues)

# dangling recount
dangle = set()
for f in funcs:
    doc = ast.get_docstring(f) or ""
    m = re.search(r"y_as_x:\s*(\[[^\]]*\])", doc)
    if m:
        for a, b in re.findall(r"'([^']*)'|\"([^\"]*)\"", m.group(1)):
            t = a or b
            if t not in names: dangle.add(t)
print("dangling y_as_x remaining:", len(dangle), sorted(dangle))

# import + numeric checks
spec = importlib.util.spec_from_file_location("phys", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
print("\nNUMERIC CHECKS (new fns):")
print("  angular_momentum_particle(2,3,4)=24:", m.angular_momentum_particle(2,3,4))
print("  torque_from_force(10,2)=20:", m.torque_from_force(10,2))
print("  age_of_universe_approx(2.18e-18)~14.5Gyr(s):", m.age_of_universe_approx(2.18e-18), "(~4.59e17)")
# Ra-226 alpha: Z_d=86, Q=4.871 MeV, R~ (1.2*(226)^(1/3))fm ~ 7.3 fm; expt half-life 1600 yr ~ 5e10 s
tau = m.alpha_decay_lifetime_gamow(86, 4.871, 1.2*226**(1/3)+1.2*4**(1/3))
print(f"  alpha_decay_lifetime_gamow(Ra-226)~{tau:.2e} s  (expt half-life ~5e10 s; Gamow order-of-mag)")
print("  solar_cell_iv(0.5,3,1e-9)=", m.solar_cell_iv(0.5,3.0,1e-9))
print("  ising_model_monte_carlo(J=k_B,T=1) low-T high |m|:", round(m.ising_model_monte_carlo(1.380649e-23,1.0,12,150,1),3))
print("  ising_model_monte_carlo(J=k_B,T=10) high-T low |m|:", round(m.ising_model_monte_carlo(1.380649e-23,10.0,12,150,1),3))
print("  spherical_harmonics_real(0,0,0.7,0.3)=0.282:", round(float(m.spherical_harmonics_real(0,0,0.7,0.3)),4))
print("  alfven_wave_dispersion(1,1,1e-6)=", m.alfven_wave_dispersion(1.0,1.0,1e-6))
