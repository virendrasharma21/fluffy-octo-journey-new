# Photonics & Laser Physics — nonlinear optics, fiber dispersion, thin films,
# photonic crystals, metamaterials/transformation optics, ultrafast spectral phase.
# SI units throughout. Environment (numpy/scipy/constants) provided by master.


def cross_phase_modulation(gamma, P, L):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Nonlinear Optics', 'Kerr Effect']
    function: "XPM nonlinear phase shift phi_XPM = 2 * gamma * P * L (factor 2 vs SPM for a co-propagating beam of equal power)"
    y_as_x: []
    :param gamma: "nonlinear waveguide parameter (1/(W m))"
    :param P: "optical power of the co-propagating (pump) beam (W)"
    :param L: "propagation length (m)"
    :return: "cross-phase-modulation phase shift phi_XPM (rad)"
    '''
    phi_XPM = 2.0 * gamma * P * L
    return phi_XPM
    # check: gamma=1, P=2, L=3 -> 2*1*2*3 = 12 rad, i.e. 2x the SPM phase gamma*P*L=6.


def difference_frequency_generation(omega1, omega2, delta_k=0.0, L=0.0):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Nonlinear Optics', 'Three-Wave Mixing']
    function: "DFG output omega3 = omega1 - omega2 weighted by phase-matching efficiency sinc^2(delta_k L/2); returns omega3 * sinc^2"
    y_as_x: []
    :param omega1: "pump angular frequency (rad/s)"
    :param omega2: "signal angular frequency to be subtracted (rad/s)"
    :param delta_k: "wavevector mismatch delta_k = k1 - k2 - k3 (1/m), default 0"
    :param L: "interaction (crystal) length (m), default 0"
    :return: "generated idler frequency scaled by efficiency: (omega1-omega2) * sinc^2(delta_k L/2) (rad/s); eff=1 when delta_k=0"
    '''
    omega3 = omega1 - omega2
    # np.sinc(x) = sin(pi x)/(pi x); we need sin(arg)/arg with arg = delta_k*L/2.
    arg = delta_k * L / 2.0
    eff = np.sinc(arg / np.pi) ** 2
    return omega3 * eff
    # check: delta_k=0 -> sinc=1 -> omega1-omega2. e.g. (5,2) -> 3.0 rad/s.


def fiber_dispersion_slope(lam, lam0, S0):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Fiber Optics', 'Chromatic Dispersion']
    function: "dispersion slope near zero-dispersion wavelength S(lambda) = S0/4 * (1 + 3*lambda0^4/lambda^4)"
    y_as_x: []
    :param lam: "operating wavelength lambda (m)"
    :param lam0: "zero-dispersion wavelength lambda0 (m)"
    :param S0: "dispersion slope at lambda0 (s/m^3)"
    :return: "dispersion slope S(lambda) = dD/dlambda (s/m^3)"
    '''
    S = (S0 / 4.0) * (1.0 + 3.0 * lam0**4 / lam**4)
    return S
    # check: lam=lam0 -> S0/4*(1+3) = S0. e.g. lam=lam0=1.55e-6, S0=0.09 -> 0.09.


def transfer_matrix_multilayer(n0, n, ns, d, lam, theta=0.0):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Thin-Film Optics', 'Transfer Matrix Method']
    function: "single-layer characteristic phase delta = 2*pi*n*d*cos(theta)/lambda; reflectance R=|r|^2 from the 2x2 characteristic matrix (at delta=pi/2 reduces to r=(n0*ns - n^2)/(n0*ns + n^2))"
    y_as_x: []
    :param n0: "refractive index of incident medium (dimensionless)"
    :param n: "refractive index of the dielectric layer (dimensionless)"
    :param ns: "refractive index of the substrate (dimensionless)"
    :param d: "physical thickness of the layer (m)"
    :param lam: "vacuum wavelength (m)"
    :param theta: "angle of incidence inside the layer (rad), default 0 (normal incidence)"
    :return: "power reflectance R of the single-layer-on-substrate stack (dimensionless, representative scalar)"
    '''
    ct = np.cos(theta)
    delta = 2.0 * np.pi * n * d * ct / lam
    # Characteristic matrix of the layer (TE, normal-incidence admittances eta = n).
    eta = n
    M11 = np.cos(delta)
    M12 = 1j * np.sin(delta) / eta
    M21 = 1j * eta * np.sin(delta)
    M22 = np.cos(delta)
    # Combine with substrate admittance to get input optical admittance Y = C/B.
    B = M11 * 1.0 + M12 * ns
    C = M21 * 1.0 + M22 * ns
    r = (n0 * B - C) / (n0 * B + C)
    R = float(np.abs(r) ** 2)
    return R
    # check: quarter-wave (d=lam/(4n)) AR coating n=sqrt(n0*ns) -> R~0.
    #        e.g. n0=1, ns=2.25 (glass~1.5^2), n=sqrt(2.25)=1.5, lam=550e-9, d=lam/(4*1.5) -> R~0.


def photonic_crystal_bloch_dispersion(n1, n2, d1, d2, lam):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Photonic Crystals', 'Bloch Dispersion']
    function: "1D two-layer Bragg-stack dispersion: cos(K*Lambda) = cos(k1 d1)cos(k2 d2) - 0.5*(n1/n2 + n2/n1) sin(k1 d1)sin(k2 d2), k_i = 2*pi*n_i/lambda"
    y_as_x: []
    :param n1: "refractive index of layer 1 (dimensionless)"
    :param n2: "refractive index of layer 2 (dimensionless)"
    :param d1: "thickness of layer 1 (m)"
    :param d2: "thickness of layer 2 (m)"
    :param lam: "vacuum wavelength (m)"
    :return: "Bloch phase cosine cos(K*Lambda) (dimensionless); |value|>1 indicates a photonic band gap"
    '''
    k1 = 2.0 * np.pi * n1 / lam
    k2 = 2.0 * np.pi * n2 / lam
    rhs = (np.cos(k1 * d1) * np.cos(k2 * d2)
           - 0.5 * (n1 / n2 + n2 / n1) * np.sin(k1 * d1) * np.sin(k2 * d2))
    return float(rhs)
    # check: long wavelength (k1 d1, k2 d2 -> 0): cos~1, sin~0 -> RHS ~ 1, within [-1,1] (propagating).


def perfect_lens_pendry_condition(epsilon, mu, tol=0.05):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Metamaterials', 'Transformation Optics']
    function: "Pendry perfect-lens condition: epsilon = -1 AND mu = -1 (so n = -1) within tolerance"
    y_as_x: []
    :param epsilon: "relative permittivity at the operating frequency (dimensionless)"
    :param mu: "relative permeability at the operating frequency (dimensionless)"
    :param tol: "absolute tolerance for the -1 match (dimensionless), default 0.05"
    :return: "True if both epsilon and mu are within tol of -1, else False (bool)"
    '''
    ok = (abs(epsilon - (-1.0)) <= tol) and (abs(mu - (-1.0)) <= tol)
    return bool(ok)
    # check: (-1,-1) -> True; (-1, 1) -> False.


def cloaking_shell_condition(eps_c, eps_s, eps_0, a, b):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Metamaterials', 'Plasmonic Cloaking']
    function: "quasistatic core-shell dipole cancellation residual: (eps_s-eps_0)(eps_c+2 eps_s) gamma^3 + (eps_s-eps_c)(eps_0+2 eps_s) = 0, gamma=a/b"
    y_as_x: []
    :param eps_c: "core relative permittivity (dimensionless)"
    :param eps_s: "shell relative permittivity (dimensionless)"
    :param eps_0: "surrounding-medium relative permittivity (dimensionless)"
    :param a: "core radius (m)"
    :param b: "shell outer radius (m), b >= a"
    :return: "residual of the cloaking condition (dimensionless); 0 when the dipole polarizability is cancelled"
    '''
    gamma = a / b
    residual = ((eps_s - eps_0) * (eps_c + 2.0 * eps_s) * gamma**3
                + (eps_s - eps_c) * (eps_0 + 2.0 * eps_s))
    return float(residual)
    # check: eps_s=eps_c=eps_0=eps -> first term (eps-eps)(...)=0, second (eps-eps)(...)=0 -> 0.


def metamaterial_effective_permittivity(omega, omega_p):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Metamaterials', 'Wire Medium']
    function: "wire-medium (Drude) effective permittivity eps_eff = 1 - omega_p^2 / omega^2"
    y_as_x: []
    :param omega: "operating angular frequency (rad/s)"
    :param omega_p: "effective plasma frequency of the wire medium (rad/s)"
    :return: "effective relative permittivity eps_eff (dimensionless)"
    '''
    eps_eff = 1.0 - omega_p**2 / omega**2
    return float(eps_eff)
    # check: omega<omega_p -> negative (e.g. omega=1,omega_p=2 -> 1-4=-3);
    #        omega>>omega_p -> ~1 (omega=100,omega_p=1 -> ~0.9999).


def ultrafast_spectral_phase_taylor(omega, omega0, phi0, GD=0.0, GDD=0.0, TOD=0.0):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Ultrafast Optics', 'Spectral Phase']
    function: "spectral-phase Taylor expansion phi(omega) = phi0 + GD*(omega-omega0) + 0.5*GDD*(omega-omega0)^2 + (1/6)*TOD*(omega-omega0)^3"
    y_as_x: []
    :param omega: "angular frequency at which phase is evaluated (rad/s)"
    :param omega0: "central (carrier) angular frequency (rad/s)"
    :param phi0: "absolute (carrier-envelope) phase at omega0 (rad)"
    :param GD: "group delay, d phi/d omega at omega0 (s), default 0"
    :param GDD: "group-delay dispersion, d^2 phi/d omega^2 at omega0 (s^2), default 0"
    :param TOD: "third-order dispersion, d^3 phi/d omega^3 at omega0 (s^3), default 0"
    :return: "spectral phase phi(omega) (rad)"
    '''
    dw = omega - omega0
    phi = phi0 + GD * dw + 0.5 * GDD * dw**2 + (1.0 / 6.0) * TOD * dw**3
    return float(phi)
    # check: omega=omega0 -> dw=0 -> phi0.