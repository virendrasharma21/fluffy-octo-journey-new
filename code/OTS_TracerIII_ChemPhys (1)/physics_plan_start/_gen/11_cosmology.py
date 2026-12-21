# ================================================================================
# DOMAIN 11: COSMOLOGY — missing-equation completions
# Generated for RLVR ground-truth library. SI units. Standard textbook forms.
# Available names (no imports/redefines): np; scipy special, optimize, integrate,
# stats; constants c, h, hbar, k_B, e_charge, m_e, m_p, m_n, N_A, G, epsilon_0,
# mu_0, sigma_SB, R_gas, alpha_fs, a_0, Ry_eV, mu_B, mu_N, Phi_0, eV.
# ================================================================================


def friedmann_acceleration_equation(rho, p, Lambda=0.0):
    '''
    domain: ['Cosmology']
    subdomain: ['Friedmann Equations', 'Cosmic Dynamics']
    function: "Second Friedmann (acceleration) equation: addot/a = -(4*pi*G/3)*(rho + 3*p/c^2) + Lambda*c^2/3"
    y_as_x: []
    :param rho: "Total mass-energy density rho in kg/m^3"
    :param p: "Total pressure p in Pa (= J/m^3); for dust p=0, for radiation p=rho*c^2/3"
    :param Lambda: "Cosmological constant Lambda in 1/m^2 (default 0)"
    :return: "Acceleration ratio addot/a in 1/s^2 (positive = accelerating expansion)"
    '''
    return -(4.0 * np.pi * G / 3.0) * (rho + 3.0 * p / c**2) + Lambda * c**2 / 3.0
    # check: dust p=0,Lambda=0 -> -(4*pi*G/3)*rho<0 (deceleration); Lambda-dominated rho=p=0,Lambda>0 -> +Lambda*c^2/3>0; dimensions [1/s^2]


def curvature_density_parameter_omega_k(Omega_m, Omega_r, Omega_Lambda):
    '''
    domain: ['Cosmology']
    subdomain: ['Friedmann Equations', 'Density Parameters']
    function: "Curvature density parameter from the Friedmann constraint: Omega_k = 1 - (Omega_m + Omega_r + Omega_Lambda)"
    y_as_x: []
    :param Omega_m: "Matter density parameter Omega_m = rho_m/rho_crit (dimensionless)"
    :param Omega_r: "Radiation density parameter Omega_r (dimensionless)"
    :param Omega_Lambda: "Dark-energy / cosmological-constant density parameter Omega_Lambda (dimensionless)"
    :return: "Curvature density parameter Omega_k (dimensionless); 0 flat, >0 open (k<0), <0 closed (k>0)"
    '''
    return 1.0 - (Omega_m + Omega_r + Omega_Lambda)
    # check: flat sum=1 (e.g. 0.31,0.0,0.69) -> 0.0; open sum<1 (0.3,0,0.6) -> +0.1; closed sum>1 -> negative; dimensionless


def integrated_sachs_wolfe_effect(dPhi_deta, delta_eta):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Anisotropies', 'Integrated Sachs-Wolfe Effect']
    function: "Discrete ISW temperature anisotropy contribution: (Delta T/T)_ISW = (2/c^2)*dPhi_deta*delta_eta (line-of-sight piece of (2/c^2) integral dPhi/deta deta)"
    y_as_x: []
    :param dPhi_deta: "Time derivative of the gravitational potential in conformal time, dPhi/deta, in (m/s)^2 per s = m^2/s^3"
    :param delta_eta: "Conformal-time interval delta_eta along the line of sight in s"
    :return: "Temperature anisotropy Delta T/T (dimensionless)"
    '''
    return (2.0 / c**2) * dPhi_deta * delta_eta
    # check: static potential dPhi_deta=0 -> 0; decaying potential (dPhi_deta<0) -> negative Delta T/T; dimensionless


def running_of_spectral_index(eps, eta, xi2=0.0):
    '''
    domain: ['Cosmology']
    subdomain: ['Inflation', 'Primordial Power Spectrum']
    function: "Slow-roll running of the scalar spectral index: alpha_s = dn_s/dln(k) = 16*eps*eta - 24*eps^2 - 2*xi2"
    y_as_x: []
    :param eps: "First slow-roll parameter epsilon (dimensionless)"
    :param eta: "Second slow-roll parameter eta (dimensionless)"
    :param xi2: "Second-order slow-roll parameter xi^2 (dimensionless, default 0)"
    :return: "Running of the spectral index alpha_s = dn_s/dln(k) (dimensionless)"
    '''
    return 16.0 * eps * eta - 24.0 * eps**2 - 2.0 * xi2
    # check: eps=eta=0 -> 0; typical inflation eps=0.01,eta=0.01,xi2=0 -> 16e-4-24e-4=-8e-4 (small, negative); dimensionless


def mukhanov_sasaki_equation(v, vpp, k, z_pp_over_z):
    '''
    domain: ['Cosmology']
    subdomain: ['Cosmological Perturbations', 'Mukhanov-Sasaki Equation']
    function: "Mukhanov-Sasaki mode-equation residual (Fourier space): res = vpp + (k^2 - z''/z)*v, which vanishes for v_k'' + (k^2 - z''/z)*v_k = 0"
    y_as_x: []
    :param v: "Mukhanov-Sasaki variable v_k (mode amplitude, e.g. m^(3/2) in chosen units)"
    :param vpp: "Second conformal-time derivative v_k'' = d^2 v_k/deta^2 (same units / s^2)"
    :param k: "Comoving wavenumber k in 1/m (or 1/s in conformal-time units, consistent with v'')"
    :param z_pp_over_z: "Background pump term z''/z in 1/m^2 (same units as k^2)"
    :return: "Residual of the MS equation (= 0 for an exact solution); same units as vpp"
    '''
    return vpp + (k**2 - z_pp_over_z) * v
    # check: vpp = -(k^2 - z_pp_over_z)*v -> residual 0; sub-horizon k^2>>z''/z gives oscillator vpp~=-k^2*v; same units as vpp


def d_factor_decay(rho_DM, L_los):
    '''
    domain: ['Cosmology']
    subdomain: ['Dark Matter', 'Indirect Detection']
    function: "Dark-matter decay D-factor, uniform-slab estimate: D = integral rho_DM dl = rho_DM*L_los (linear in density, vs J-factor = integral rho^2 dl)"
    y_as_x: []
    :param rho_DM: "Dark-matter mass/energy density along the line of sight; GeV/cm^3 (astro convention) or kg/m^3 (SI) — units propagate to D"
    :param L_los: "Line-of-sight path length L through the slab, same length unit as rho_DM (e.g. kpc with GeV/cm^3, or m with kg/m^3)"
    :return: "Decay D-factor (column density) = rho_DM*L_los; e.g. GeV/cm^3 * kpc, or kg/m^2 in SI"
    '''
    return rho_DM * L_los
    # check: D = rho*L; rho=0.4 GeV/cm^3, L=8.5 kpc -> 3.4 (GeV/cm^3 * kpc); rho=0 -> 0; linear column density