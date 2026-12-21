# Fluid Dynamics ground-truth library (RLVR). SI units; scalar in -> one real out.
# Environment (numpy as np; scipy constants/special/optimize/integrate/stats and named
# physical constants) is provided by the master harness and must NOT be re-imported here.


def brinkman_equation_porous(mu, K, u, mu_eff, d2u_dx2):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Porous Media Flow', 'Darcy-Brinkman']
    function: "Darcy-Brinkman momentum balance pressure gradient dp/dx = -(mu/K)*u + mu_eff*d2u_dx2 (Darcy drag plus Brinkman viscous correction)"
    y_as_x: []
    :param mu: "Dynamic (fluid) viscosity in Pa*s"
    :param K: "Permeability of the porous medium in m^2"
    :param u: "Local seepage (Darcy) velocity in m/s"
    :param mu_eff: "Effective (Brinkman) viscosity in Pa*s"
    :param d2u_dx2: "Second spatial derivative of velocity d2u/dx2 in 1/(m*s)"
    :return: "Pressure gradient dp/dx in Pa/m"
    '''
    return -(mu / K) * u + mu_eff * d2u_dx2
# check: mu=1e-3, K=1e-10, u=0.5, mu_eff=1e-3, d2u_dx2=0 -> -5.0e6 Pa/m = Darcy limit -(mu/K)*u


def lighthill_acoustic_analogy(rho0, U, D, c0, K=3e-5):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Aeroacoustics', 'Lighthill Analogy']
    function: "Lighthill eighth-power law: acoustic power radiated by free turbulence P = K * rho0 * U^8 * D^2 / c0^5"
    y_as_x: []
    :param rho0: "Ambient (mean) fluid density in kg/m^3"
    :param U: "Characteristic turbulent / jet velocity in m/s"
    :param D: "Characteristic length scale (e.g. jet diameter) in m"
    :param c0: "Ambient speed of sound in m/s"
    :param K: "Empirical proportionality constant (dimensionless, ~3e-5)"
    :return: "Radiated acoustic power P in W"
    '''
    return K * rho0 * U**8 * D**2 / c0**5
# check: doubling U multiplies P by 2^8 = 256 (rho0=1.2, U=100, D=0.1, c0=340 -> 7.92e-4 W)


def jet_noise_scaling(rho0, U, c0, A, K=1e-4):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Aeroacoustics', 'Jet Noise']
    function: "Jet acoustic power via acoustic efficiency eta = K*M^5 with M = U/c0, applied to mechanical power 0.5*rho0*A*U^3: P_acoustic = K*(U/c0)^5 * (0.5*rho0*A*U^3)"
    y_as_x: []
    :param rho0: "Ambient (jet) fluid density in kg/m^3"
    :param U: "Jet exit velocity in m/s"
    :param c0: "Ambient speed of sound in m/s"
    :param A: "Jet exit (nozzle) cross-sectional area in m^2"
    :param K: "Empirical acoustic-efficiency constant (dimensionless, ~1e-4)"
    :return: "Radiated acoustic power P_acoustic in W"
    '''
    M = U / c0
    return K * M**5 * (0.5 * rho0 * A * U**3)
# check: overall U^8 dependence (M^5 * U^3) -> doubling U multiplies P by 256 (rho0=1.2, U=300, c0=340, A=0.01 -> 8.66 W)


def sonic_boom_overpressure(p_inf, M, L, h, K_R=0.53):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Aeroacoustics', 'Sonic Boom']
    function: "Whitham/Carlson N-wave peak overpressure dp = K_R * p_inf * (M^2-1)^(1/8) * L^(3/4) / h^(3/4)"
    y_as_x: []
    :param p_inf: "Ambient atmospheric pressure in Pa"
    :param M: "Aircraft flight Mach number (dimensionless, >1)"
    :param L: "Aircraft characteristic length in m"
    :param h: "Flight altitude above ground in m"
    :param K_R: "Carlson reflection/shape factor (dimensionless, ~0.53)"
    :return: "Peak sonic-boom overpressure dp in Pa"
    '''
    return K_R * p_inf * (M**2 - 1.0)**(1.0 / 8.0) * L**(3.0 / 4.0) / h**(3.0 / 4.0)
# check: M=1 -> (M^2-1)^(1/8)=0 -> dp=0; M=2, p_inf=2.26e4 Pa, L=60 m, h=18000 m -> ~191 Pa (Concorde-scale boom)


def taylor_sedov_blast_wave(E, t, rho, xi0=1.033):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Compressible Flow', 'Blast Waves']
    function: "Taylor-Sedov point-explosion shock radius R(t) = xi0 * (E * t^2 / rho)^(1/5) (gamma=1.4 self-similar solution, xi0 ~ 1.033)"
    y_as_x: []
    :param E: "Energy released by the point explosion in J"
    :param t: "Time since detonation in s"
    :param rho: "Ambient (undisturbed) gas density in kg/m^3"
    :param xi0: "Dimensionless similarity constant (~1.033 for gamma=1.4)"
    :return: "Shock-front radius R in m"
    '''
    return xi0 * (E * t**2 / rho)**(1.0 / 5.0)
# check: R ~ t^(2/5); E=1e13 J, t=1e-3 s, rho=1.2 -> 25.0 m (tens of metres)


def fanno_flow_friction(M, gamma=1.4):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Compressible Flow', 'Fanno Flow']
    function: "Fanno (adiabatic, frictional, constant-area) function 4*f*L*/D = (1-M^2)/(gamma*M^2) + ((gamma+1)/(2*gamma))*ln( (gamma+1)*M^2 / (2 + (gamma-1)*M^2) )"
    y_as_x: []
    :param M: "Local Mach number (dimensionless)"
    :param gamma: "Ratio of specific heats (dimensionless, default 1.4)"
    :return: "Fanno friction parameter 4*f*L*/D (dimensionless)"
    '''
    return (1.0 - M**2) / (gamma * M**2) + ((gamma + 1.0) / (2.0 * gamma)) * np.log((gamma + 1.0) * M**2 / (2.0 + (gamma - 1.0) * M**2))
# check: M=1 -> 0; M=0.5 -> 1.069 (>0, subsonic); M=2 -> 0.305 (standard Fanno table value)


def rayleigh_flow_heat_addition(M, gamma=1.4):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Compressible Flow', 'Rayleigh Flow']
    function: "Rayleigh (frictionless, constant-area, heat-addition) stagnation-temperature ratio T0/T0* = ((gamma+1)*M^2 * (2 + (gamma-1)*M^2)) / (1 + gamma*M^2)^2"
    y_as_x: []
    :param M: "Local Mach number (dimensionless)"
    :param gamma: "Ratio of specific heats (dimensionless, default 1.4)"
    :return: "Stagnation-temperature ratio T0/T0* (dimensionless)"
    '''
    return ((gamma + 1.0) * M**2 * (2.0 + (gamma - 1.0) * M**2)) / (1.0 + gamma * M**2)**2
# check: M=1 -> 1 (sonic reference); M=0.5 -> 0.6914 (standard Rayleigh table value)


def turbulent_prandtl_number(eddy_viscosity, eddy_thermal_diffusivity):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Turbulence', 'Turbulent Transport']
    function: "Turbulent Prandtl number Pr_t = nu_t/alpha_t = eddy_viscosity / eddy_thermal_diffusivity (ratio of turbulent momentum to turbulent heat diffusivity)"
    y_as_x: []
    :param eddy_viscosity: "Turbulent (eddy) momentum diffusivity nu_t in m^2/s"
    :param eddy_thermal_diffusivity: "Turbulent (eddy) thermal diffusivity alpha_t in m^2/s"
    :return: "Turbulent Prandtl number Pr_t (dimensionless)"
    '''
    return eddy_viscosity / eddy_thermal_diffusivity
# check: nu_t = alpha_t -> 1; typical wall turbulence ~0.85 (nu_t=0.85, alpha_t=1.0 -> 0.85)


def eddy_diffusivity(mixing_length, du_dy):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Turbulence', 'Mixing Length']
    function: "Prandtl mixing-length eddy (momentum) diffusivity eps_m = l^2 * |du/dy|"
    y_as_x: []
    :param mixing_length: "Prandtl mixing length l in m"
    :param du_dy: "Mean velocity gradient du/dy in 1/s"
    :return: "Eddy (momentum) diffusivity eps_m in m^2/s"
    '''
    return mixing_length**2 * np.abs(du_dy)
# check: l=0.01 m, du_dy=100 1/s -> 0.01^2 * 100 = 0.01 m^2/s


def damkohler_number(L, U, tau_chem):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Reacting Flow', 'Combustion']
    function: "First Damkohler number Da = flow (residence) time / chemical time = (L/U) / tau_chem"
    y_as_x: []
    :param L: "Characteristic flow length scale in m"
    :param U: "Characteristic flow velocity in m/s"
    :param tau_chem: "Chemical reaction time scale in s"
    :return: "Damkohler number Da (dimensionless)"
    '''
    return (L / U) / tau_chem
# check: L=1 m, U=10 m/s, tau_chem=0.01 s -> (0.1)/0.01 = 10


def turbulent_flame_speed(S_L, u_prime, C=1.0, n=1.0):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Reacting Flow', 'Turbulent Combustion']
    function: "Damkohler turbulent flame speed S_T = S_L*(1 + C*(u_prime/S_L)^n) (for C=n=1 reduces to S_T = S_L + C*u_prime)"
    y_as_x: []
    :param S_L: "Laminar flame speed in m/s"
    :param u_prime: "Turbulence intensity (rms velocity fluctuation) in m/s"
    :param C: "Empirical model constant (dimensionless, default 1.0)"
    :param n: "Empirical model exponent (dimensionless, default 1.0)"
    :return: "Turbulent flame speed S_T in m/s"
    '''
    return S_L * (1.0 + C * (u_prime / S_L)**n)
# check: u_prime=0 -> S_T = S_L; S_L=0.4, u_prime=2.0, C=n=1 -> 0.4 + 2.0 = 2.4 m/s


def drag_divergence_mach_number(t_c, C_l, kappa_A=0.87):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Compressible Flow', 'Transonic Aerodynamics']
    function: "Korn equation drag-divergence Mach number M_dd = kappa_A - t_c - C_l/10 (kappa_A ~ 0.87 conventional, ~0.95 supercritical airfoil technology factor)"
    y_as_x: []
    :param t_c: "Airfoil thickness-to-chord ratio (dimensionless)"
    :param C_l: "Section lift coefficient (dimensionless)"
    :param kappa_A: "Korn technology factor (dimensionless, ~0.87 conventional)"
    :return: "Drag-divergence Mach number M_dd (dimensionless)"
    '''
    return kappa_A - t_c - C_l / 10.0
# check: t_c=0.1, C_l=0.5, kappa_A=0.87 -> 0.87 - 0.1 - 0.05 = 0.72


def radiation_view_factor_parallel_plates(r, L):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Radiative Heat Transfer', 'View Factors']
    function: "View factor between two coaxial parallel disks of equal radius r separated by L: F_12 = 0.5*(S - sqrt(S^2 - 4)), with S = 1 + (1 + R2^2)/R1^2 and R1 = R2 = r/L"
    y_as_x: []
    :param r: "Radius of each coaxial disk in m"
    :param L: "Axial separation between the disks in m"
    :return: "View factor F_12 from disk 1 to disk 2 (dimensionless, 0..1)"
    '''
    R1 = r / L
    R2 = r / L
    S = 1.0 + (1.0 + R2**2) / R1**2
    return 0.5 * (S - np.sqrt(S**2 - 4.0))
# check: L->0 (r/L->inf) -> F_12 -> 1 (r=1, L=1e-4 -> 0.99990); L>>r -> F_12 -> 0 (r=1, L=1e4 -> 7.5e-9); r=L -> 0.382


def stokes_kirchhoff_attenuation(omega, rho, c, mu, mu_bulk=0.0, kappa=0.0, gamma=1.4, c_p=1005.0):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Acoustics', 'Sound Absorption']
    function: "Stokes-Kirchhoff classical (viscous + thermal) sound absorption coefficient alpha = (omega^2/(2*rho*c^3)) * ((4/3)*mu + mu_bulk + kappa*(gamma-1)/c_p)"
    y_as_x: []
    :param omega: "Angular frequency in rad/s"
    :param rho: "Ambient fluid density in kg/m^3"
    :param c: "Speed of sound in m/s"
    :param mu: "Dynamic (shear) viscosity in Pa*s"
    :param mu_bulk: "Bulk (volume) viscosity in Pa*s (default 0; named mu_bulk to avoid shadowing the Bohr magneton mu_B)"
    :param kappa: "Thermal conductivity in W/(m*K) (default 0)"
    :param gamma: "Ratio of specific heats (dimensionless, default 1.4)"
    :param c_p: "Specific heat at constant pressure in J/(kg*K) (default 1005)"
    :return: "Sound amplitude absorption coefficient alpha in 1/m (Np/m)"
    '''
    return (omega**2 / (2.0 * rho * c**3)) * ((4.0 / 3.0) * mu + mu_bulk + kappa * (gamma - 1.0) / c_p)
# check: scales as omega^2 (doubling f -> x4). Air at 1 kHz (omega=2*pi*1000, rho=1.204, c=343, mu=1.81e-5, kappa=0.0257, gamma=1.4, c_p=1005) -> ~1.4e-5 1/m, matching the ANSI/Bass classical value 1.84e-5*f^2 within the bulk-viscosity convention.