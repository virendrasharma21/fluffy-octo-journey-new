def magnetic_helicity_conservation(B_field, bounds, eta_mag, n_grid=20):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fundamentals', 'Topology']
    function: "Helicity evolution: dH/dt = -2*eta*integral J·B dV (conserved in ideal MHD)"
    y_as_x: ['magnetic_helicity']
    :param B_field: "Callable B(x,y,z) -> (Bx,By,Bz) magnetic field in tesla"
    :param bounds: "((xlo,xhi),(ylo,yhi),(zlo,zhi)) integration box in metres"
    :param eta_mag: "Magnetic diffusivity in m^2/s"
    :param n_grid: "Samples per axis for the numerical curl and volume integral"
    :return: "Helicity dissipation rate dH/dt in Wb^2/s"
    '''
    import numpy as np
    (xlo, xhi), (ylo, yhi), (zlo, zhi) = bounds
    xs = np.linspace(xlo, xhi, n_grid)
    ys = np.linspace(ylo, yhi, n_grid)
    zs = np.linspace(zlo, zhi, n_grid)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing='ij')
    Bx = np.empty_like(X); By = np.empty_like(X); Bz = np.empty_like(X)
    it = np.nditer(X, flags=['multi_index'])
    for _ in it:
        i = it.multi_index
        bx, by, bz = B_field(X[i], Y[i], Z[i])
        Bx[i] = bx; By[i] = by; Bz[i] = bz
    dx = xs[1] - xs[0]; dy = ys[1] - ys[0]; dz = zs[1] - zs[0]
    # numerical curl B (axis order matches meshgrid indexing='ij': axis0=x, axis1=y, axis2=z)
    dBz_dy = np.gradient(Bz, dy, axis=1); dBy_dz = np.gradient(By, dz, axis=2)
    dBx_dz = np.gradient(Bx, dz, axis=2); dBz_dx = np.gradient(Bz, dx, axis=0)
    dBy_dx = np.gradient(By, dx, axis=0); dBx_dy = np.gradient(Bx, dy, axis=1)
    curlx = dBz_dy - dBy_dz
    curly = dBx_dz - dBz_dx
    curlz = dBy_dx - dBx_dy
    Jx = curlx / mu_0; Jy = curly / mu_0; Jz = curlz / mu_0  # J = curl B / mu0
    integrand = Jx * Bx + Jy * By + Jz * Bz  # J . B
    trapz = getattr(np, 'trapezoid', None) or np.trapz  # numpy>=2 renamed trapz->trapezoid
    inner = trapz(trapz(trapz(integrand, zs, axis=2), ys, axis=1), xs, axis=0)
    return -2.0 * eta_mag * inner
    # check: linear force-free B=B0(0,sin(kx),cos(kx)) has curl B = k B (J||B),
    # so int(J.B)dV = k B0^2 V/mu0 and dH/dt = -(2 eta/mu0) k B0^2 V.
    # B0=1e-9, k=1e-18, eta=1, box L=1e9 each axis -> V=1e27, value=-(2/mu0)*1e-18*1e-18*1e27
    #   = -(2e-9/mu0) ~ -1.59e3.  Potential field (curl B=0) -> ~0.


def jeans_instability_magnetized(c_s, v_A, k_wave, theta_kB, G_const, rho):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['MHD Instabilities', 'Star Formation']
    function: "Magnetized Jeans: omega^2 = (c_s^2+v_A^2)*k^2 - 4*pi*G*rho. Magnetic support increases Jeans mass."
    y_as_x: ['jeans_mass']
    :param c_s: "Sound speed in m/s"
    :param v_A: "Alfven velocity in m/s"
    :param k_wave: "Wavenumber in m^-1"
    :param theta_kB: "Angle between k and B in radians"
    :param G_const: "Gravitational constant"
    :param rho: "Density in kg/m^3"
    :return: "Tuple of all omega^2 roots (negative root => gravitational instability)"
    '''
    import numpy as np
    k2 = k_wave**2
    cos2 = np.cos(theta_kB)**2
    fourpiGrho = 4.0 * np.pi * G_const * rho
    # quartic in X=omega^2: X^2 - X*k^2*(c_s^2 + v_A^2 - 4piGrho/k^2) + k^2 cos^2 v_A^2 (c_s^2 k^2 - 4piGrho) = 0
    a = 1.0
    b = -k2 * (c_s**2 + v_A**2 - fourpiGrho / k2)
    cc = cos2 * v_A**2 * k2 * (c_s**2 * k2 - fourpiGrho)
    roots = np.roots([a, b, cc])  # roots are the omega^2 values (X)
    roots = sorted(roots, key=lambda z: np.real(z))
    return tuple(float(np.real(r)) for r in roots)
    # check: v_A=0, theta arbitrary -> X^2 - X(c_s^2 k^2 - 4piGrho)=0 -> roots {0, c_s^2 k^2 - 4piGrho};
    #   classic Jeans k_J=sqrt(4piGrho)/c_s. theta=0 (k||B): one root = c_s^2 k^2 - 4piGrho (Alfven decoupled).


def mhd_braginskii_viscosity_parallel(n_i, T_i_eV, m_i=None, Z=1, ln_Lambda=17.0):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Resistive MHD', 'Transport']
    function: "Braginskii parallel viscosity: eta_0 = 0.96*n_i*T_i*tau_i where tau_i ∝ T^(3/2)/n"
    y_as_x: ['spitzer_resistivity']
    :param n_i: "Ion density in m^-3"
    :param T_i_eV: "Ion temperature in eV"
    :param m_i: "Ion mass in kg (defaults to proton mass)"
    :param Z: "Ion charge number"
    :param ln_Lambda: "Coulomb logarithm"
    :return: "Parallel (unmagnetized) dynamic viscosity eta_0 in Pa s"
    '''
    import numpy as np
    if m_i is None:
        m_i = m_p
    T_J = T_i_eV * eV  # ion thermal energy k_B T_i in joules
    # Spitzer/Braginskii ion-ion collision time (full SI collisional kinetic coefficient):
    tau_i = (12.0 * np.pi**1.5 * epsilon_0**2 * np.sqrt(m_i) * T_J**1.5) / \
            (np.sqrt(2.0) * n_i * Z**4 * e_charge**4 * ln_Lambda)
    eta_0 = 0.96 * n_i * T_J * tau_i  # n_i * k_B T_i = n_i * T_J  (T_J already in joules)
    return eta_0
    # check: n_i=1e19, T_i_eV=1000, m_i=m_p, Z=1, lnL=17 -> tau_i ~ 2.74e-3 s, eta_0 ~ 4.2 Pa s
    #   (order-of-magnitude tokamak coefficient). eta_0 scales as n^0 T^{5/2} via tau_i ∝ T^{3/2}/n.


def mhd_spindown_fn(B, P, R=1e4, alpha=None, force_free=False):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Astrophysical MHD']
    function: "L = B^2*R^6*Om^4/(6mu0c^3)"
    y_as_x: ['pulsar_spindown_luminosity']
    :param B: "Surface B T"
    :param P: "Period s"
    :param R: "NS radius m"
    :param alpha: "Inclination of dipole to spin axis (rad); default pi/2 (orthogonal)"
    :param force_free: "If True use the force-free magnetosphere law (Spitkovsky)"
    :return: "Luminosity W"
    '''
    import numpy as np
    from scipy import integrate
    if alpha is None:
        alpha = np.pi / 2.0
    Om = 2.0 * np.pi / P
    # magnetic moment chosen so the radiation-zone Poynting integral reproduces the
    # standard vacuum-dipole closed form when written in terms of surface field B:
    m0 = np.sqrt(2.0 * np.pi) * B * R**3 / mu_0
    if force_free:
        # Spitkovsky force-free spindown: L = (mu0 m^2 Om^4)/(4 pi c^3) (1 + sin^2 alpha)
        return mu_0 * m0**2 * Om**4 / (4.0 * np.pi * c**3) * (1.0 + np.sin(alpha)**2)
    m_perp = m0 * np.sin(alpha)
    # Integrate the time-averaged far-zone Poynting flux of the rotating magnetic dipole
    # over the sphere: dP/dOmega = mu0 Om^4 m_perp^2 sin^2(theta)/(32 pi^2 c^3).
    def dP_dtheta(theta):
        return (mu_0 * Om**4 * m_perp**2 * np.sin(theta)**2 / (32.0 * np.pi**2 * c**3)) \
               * 2.0 * np.pi * np.sin(theta)
    L, _ = integrate.quad(dP_dtheta, 0.0, np.pi)
    return L
    # check: B=1e8, P=0.033, R=1e4, alpha=pi/2 -> integral L ~ 6.47e28 W, exactly matching
    #   the closed form B^2 R^6 Om^4/(6 mu0 c^3). curl-free spin axis (alpha=0) -> L=0.


def parker_instability_growth(k_horizontal, k_vertical, B, rho, g_eff, c_s, H_scale):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['MHD Instabilities']
    function: "Parker (magnetic buoyancy) instability: unstable when beta > 1 and k*H > 1 (roughly)"
    y_as_x: []
    :param k_horizontal: "Horizontal wavenumber in m^-1"
    :param k_vertical: "Vertical wavenumber in m^-1"
    :param B: "Magnetic field in tesla"
    :param rho: "Density in kg/m^3"
    :param g_eff: "Gravity in m/s^2"
    :param c_s: "Sound speed in m/s"
    :param H_scale: "Pressure scale height in metres"
    :return: "Maximum growth rate in s^-1 (0 if stable)"
    '''
    import numpy as np
    v_A = B / np.sqrt(mu_0 * rho)
    kx2 = k_horizontal**2
    kz2 = k_vertical**2
    k2 = kx2 + kz2 if (kx2 + kz2) > 0 else 1.0
    # Reduced linearized stratified-MHD (Parker/Newcomb) undular-mode dispersion on the
    # slow/buoyant branch, field along x, gravity along -z:
    #   omega^2 = v_A^2 kx^2  -  N_mag^2 (kx^2/k^2)
    # Magnetic tension v_A^2 kx^2 is stabilizing; the magnetic-buoyancy frequency
    #   N_mag^2 = (g/H_scale) * v_A^2/(c_s^2 + v_A^2)
    # is the destabilizing drive (the field supplies the magnetic-pressure fraction of
    # support, which buoyantly escapes). The undular geometry projects it onto kx^2/k^2.
    beta_mag = v_A**2 / (c_s**2 + v_A**2)
    N_mag2 = (g_eff / H_scale) * beta_mag
    omega2 = v_A**2 * kx2 - N_mag2 * (kx2 / k2)
    # solve the (here trivial-in-omega^2) branch via polynomial roots for generality
    roots = np.roots([1.0, -omega2])  # omega^2 = omega2
    min_X = min(float(np.real(r)) for r in roots)
    if min_X < -1e-300:
        return float(np.sqrt(-min_X))  # gamma = Im(omega) = sqrt(-omega^2)
    return 0.0
    # check: solar-photosphere-like g=274, c_s=8e3, H=1.5e5, B s.t. v_A~8e3 (beta~1),
    #   long horizontal wavelength kx=1.1e-6 -> unstable, gamma ~ 2.9e-2 s^-1 (~sqrt(g/H) scale).
    #   B->inf at fixed kx: v_A^2 kx^2 -> inf dominates -> gamma=0 (tension-stabilized).
    #   short wavelength kx > kx_crit=sqrt(N_mag2/k2 ... ) -> stable.
