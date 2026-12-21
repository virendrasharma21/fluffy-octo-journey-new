def tissue_phantom_ratio(D_depth, D_reference=None, mu=None, depth=None, depth_reference=None):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiotherapy', 'Dosimetry']
    function: "Tissue-phantom ratio TPR = D(depth)/D(depth_ref) at fixed source-detector distance; if doses are given returns their ratio, else uses exponential attenuation TPR = exp(-mu*(depth - depth_ref))"
    y_as_x: []
    :param D_depth: "Dose (or detector reading) at the measurement depth, in Gy; OR if D_reference is None this is treated as the dose at depth and exponential mode is used via mu/depth/depth_reference"
    :param D_reference: "Dose at the reference depth, in Gy (same units as D_depth); if None, exponential-attenuation mode is used"
    :param mu: "Linear attenuation coefficient in m^-1 (exponential mode)"
    :param depth: "Measurement depth in m (exponential mode)"
    :param depth_reference: "Reference depth in m (exponential mode)"
    :return: "Tissue-phantom ratio, dimensionless"
    '''
    return (D_depth / D_reference) if D_reference is not None else np.exp(-mu * (depth - depth_reference))
    # check: TPR(1.5,2.0)=0.75; exp mode mu=20,depth=0.20,ref=0.10 -> exp(-2)=0.1353


def mass_attenuation_coefficient(mu, rho=None, mu_pe=None, mu_compton=None, mu_pair=None):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiation Physics', 'Dosimetry']
    function: "Mass attenuation coefficient (mu/rho) = mu/rho; if rho is None, sums photoelectric + Compton + pair-production mass contributions (mu_pe + mu_compton + mu_pair)"
    y_as_x: []
    :param mu: "Linear attenuation coefficient in m^-1 (division mode); ignored when rho is None"
    :param rho: "Mass density in kg/m^3 (division mode); if None, component-sum mode is used"
    :param mu_pe: "Photoelectric mass attenuation contribution in m^2/kg (sum mode)"
    :param mu_compton: "Compton (incoherent) mass attenuation contribution in m^2/kg (sum mode)"
    :param mu_pair: "Pair-production mass attenuation contribution in m^2/kg (sum mode)"
    :return: "Mass attenuation coefficient in m^2/kg"
    '''
    return (mu / rho) if rho is not None else (mu_pe + mu_compton + mu_pair)
    # check: mu=2.06 m^-1, rho=1000 kg/m^3 -> 0.00206 m^2/kg (water ~60 keV); sum 1e-3+1e-3+0 -> 0.002


def mass_energy_absorption_coefficient(mu_en, rho):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiation Physics', 'Dosimetry']
    function: "Mass energy-absorption coefficient (mu_en/rho) = mu_en/rho, relating photon fluence to absorbed dose"
    y_as_x: []
    :param mu_en: "Linear energy-absorption coefficient in m^-1"
    :param rho: "Mass density in kg/m^3"
    :return: "Mass energy-absorption coefficient in m^2/kg"
    '''
    return mu_en / rho
    # check: mu_en=3.19 m^-1, rho=1000 kg/m^3 -> 0.00319 m^2/kg (water ~60 keV)


def spatial_pulse_length(n_cycles, c_tissue, f):
    '''
    domain: ['Medical Physics']
    subdomain: ['Imaging Physics', 'Ultrasound']
    function: "Spatial pulse length SPL = n_cycles * wavelength = n_cycles * c_tissue / f"
    y_as_x: []
    :param n_cycles: "Number of cycles in the transmitted pulse, dimensionless"
    :param c_tissue: "Speed of sound in tissue in m/s (typically 1540)"
    :param f: "Pulse (center) frequency in Hz"
    :return: "Spatial pulse length in m"
    '''
    return n_cycles * c_tissue / f
    # check: n=2, c=1540, f=5e6 -> 6.16e-4 m (=2x axial resolution)


def use_factor_shielding(beam_on_time_toward_barrier, total_beam_on_time):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiation Protection', 'Shielding']
    function: "Use (beam-direction) factor U = beam-on time directed at a barrier / total beam-on time, in the NCRP barrier-shielding workload formula"
    y_as_x: []
    :param beam_on_time_toward_barrier: "Time (or fraction) the primary beam is directed at the barrier, in s (or any consistent unit)"
    :param total_beam_on_time: "Total beam-on time, in s (same unit as numerator)"
    :return: "Use factor U, dimensionless in [0, 1]"
    '''
    return beam_on_time_toward_barrier / total_beam_on_time
    # check: 10/40 -> 0.25 (typical wall U=1/4)