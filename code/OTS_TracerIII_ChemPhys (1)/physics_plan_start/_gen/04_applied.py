def spitzer_conductivity(T_eV, Z_eff=1, ln_Lambda=17):
    '''
    domain: ['Applied Physics']
    subdomain: ['Plasma Physics', 'Transport']
    function: "Spitzer (perpendicular) electrical conductivity of a fully ionized plasma, the reciprocal of the Spitzer resistivity: sigma = 1 / (1.03e-4 * Z_eff * ln_Lambda / T_eV^(3/2)) = T_eV^(3/2) / (1.03e-4 * Z_eff * ln_Lambda) in S/m (siemens per metre)"
    y_as_x: []
    :param T_eV: "Electron temperature in eV"
    :param Z_eff: "Effective ion charge (dimensionless)"
    :param ln_Lambda: "Coulomb logarithm (dimensionless, typically 10-20)"
    :return: "Electrical conductivity in S/m"
    '''
    return T_eV**1.5 / (1.03e-4 * Z_eff * ln_Lambda)
# check: T_eV=1000 (1 keV H), Z_eff=1, ln_Lambda=17 -> 1.81e7 S/m, correct order for a keV plasma (~2e7 S/m); reciprocal of spitzer_resistivity (5.54e-8 ohm m)


def classical_diffusion_collisional(T_K, B, nu_coll, mass=m_e):
    '''
    domain: ['Applied Physics']
    subdomain: ['Plasma Physics', 'Transport']
    function: "Classical (collisional) cross-field particle diffusion coefficient in a magnetized plasma: D_perp = rho_L^2 * nu_coll = k_B*T*m*nu_coll / (e_charge^2 * B^2), where rho_L = sqrt(k_B*T/m)/omega_c is the thermal Larmor radius and omega_c = e_charge*B/m is the gyrofrequency. Returns the perpendicular diffusivity in m^2/s"
    y_as_x: []
    :param T_K: "Species temperature in kelvin"
    :param B: "Magnetic field strength in tesla"
    :param nu_coll: "Collision frequency in s^-1 (Hz)"
    :param mass: "Particle mass in kg (default electron mass m_e)"
    :return: "Cross-field (perpendicular) diffusion coefficient in m^2/s"
    '''
    return k_B * T_K * mass * nu_coll / (e_charge**2 * B**2)
# check: T_K=1.16e7 (~1 keV), B=1 T, nu_coll=1e6 Hz, electrons -> 5.68e-3 m^2/s; equals rho_e^2*nu with rho_e=7.54e-5 m, and scales as 1/B^2 (cross-field) as required


def plasma_dispersion_function(zeta):
    '''
    domain: ['Applied Physics']
    subdomain: ['Plasma Physics', 'Kinetic Theory']
    function: "Real part of the Fried-Conte plasma dispersion function Z(zeta) = i*sqrt(pi)*exp(-zeta^2)*(1 + erf(i*zeta)) = i*sqrt(pi)*wofz(zeta), evaluated via the Faddeeva function scipy.special.wofz. The real part Re[Z] is returned (the dispersive component entering plasma dielectric / kinetic dispersion relations); the imaginary part (Landau damping term) equals sqrt(pi)*exp(-zeta^2) for real zeta"
    y_as_x: []
    :param zeta: "Dimensionless argument zeta = (omega - k*v_drift)/(k*v_thermal) (real scalar)"
    :return: "Re[Z(zeta)], the real part of the plasma dispersion function (dimensionless)"
    '''
    return (1j * np.sqrt(np.pi) * special.wofz(zeta)).real
# check: Re[Z(0)]=0.0 (Z(0)=i*sqrt(pi)=1.7724j); Re[Z(1)]=-1.0762 and Im part 0.6520, matching standard Fried-Conte tables


def led_internal_quantum_efficiency(R_radiative, R_nonradiative):
    '''
    domain: ['Applied Physics']
    subdomain: ['Semiconductor Devices', 'Optoelectronics']
    function: "LED internal quantum efficiency (IQE): eta_int = R_radiative / (R_radiative + R_nonradiative), the fraction of electron-hole recombination events that emit a photon. Equivalently eta_int = (1/tau_rad) / (1/tau_rad + 1/tau_nonrad) when expressed via radiative and nonradiative lifetimes"
    y_as_x: []
    :param R_radiative: "Radiative recombination rate in m^-3 s^-1 (or any consistent rate unit)"
    :param R_nonradiative: "Nonradiative recombination rate in m^-3 s^-1 (same unit as R_radiative)"
    :return: "Internal quantum efficiency (dimensionless, 0 to 1)"
    '''
    return R_radiative / (R_radiative + R_nonradiative)
# check: R_radiative=8e26, R_nonradiative=2e26 -> 0.80; bounded in [0,1] and dimensionless (units cancel)


def led_external_quantum_efficiency(eta_internal, eta_extraction):
    '''
    domain: ['Applied Physics']
    subdomain: ['Semiconductor Devices', 'Optoelectronics']
    function: "LED external quantum efficiency (EQE): eta_ext = eta_internal * eta_extraction, the product of the internal quantum efficiency and the light-extraction (optical out-coupling) efficiency. Equals the ratio of photons emitted into free space to electrons injected"
    y_as_x: []
    :param eta_internal: "Internal quantum efficiency (dimensionless, 0 to 1)"
    :param eta_extraction: "Light-extraction efficiency (dimensionless, 0 to 1)"
    :return: "External quantum efficiency (dimensionless, 0 to 1)"
    '''
    return eta_internal * eta_extraction
# check: eta_internal=0.80, eta_extraction=0.30 -> 0.24; product of two [0,1] factors stays in [0,1], dimensionless
