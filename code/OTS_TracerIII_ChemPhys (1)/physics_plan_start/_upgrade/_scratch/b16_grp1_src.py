def cmb_lensing_potential(Phi_of_chi, chi_source, n_grid=500, break_points=None):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Physics', 'Lensing']
    function: "CMB lensing potential as a line-of-sight projection integral psi(n) = -2*integral_0^{chi_s} [(chi_s - chi)/(chi*chi_s)]*Phi(chi) dchi, with the lensing kernel (chi_s-chi)/(chi*chi_s)"
    y_as_x: []
    :param Phi_of_chi: "Callable Phi(chi): dimensionless gravitational potential along the line of sight as a function of comoving distance chi (same units as chi_source)"
    :param chi_source: "Comoving distance to the source screen chi_s (e.g. last-scattering), in metres or Mpc; integration upper limit"
    :param n_grid: "Number of quadrature subdivisions / limit passed to the integrator (resolution control)"
    :param break_points: "Optional sequence of chi values where Phi is singular/discontinuous (e.g. thin screens), passed to the adaptive integrator as break points; None for smooth fields"
    :return: "Lensing potential psi (dimensionless), the kernel-weighted projection of Phi"
    '''
    import numpy as np
    from scipy import integrate

    chi_s = float(chi_source)
    if chi_s <= 0:
        return 0.0

    def integrand(chi):
        # lensing kernel (chi_s - chi)/(chi*chi_s) times the 3D potential
        return -2.0 * Phi_of_chi(chi) * (chi_s - chi) / (chi * chi_s)

    # The kernel ~1/chi near chi->0 is integrable for a regular Phi; start just off 0.
    eps = chi_s * 1e-9
    pts = None
    if break_points is not None:
        pts = [p for p in break_points if eps < p < chi_s]
        if not pts:
            pts = None
    val, _ = integrate.quad(integrand, eps, chi_s, limit=int(n_grid), points=pts)
    return float(val)
    # check: thin screen at chi_l, constant Phi0 over [chi_l, chi_l+dl], chi_s far behind
    #   -> psi ~ -2*Phi0*(chi_s-chi_l)/(chi_l*chi_s)*dl  (single-screen / pass-through limit);
    #   Phi==0 -> psi==0.


def cosmo_distance_modulus(z, H0=67.4, Omega_m=0.315, Omega_L=0.685):
    '''
    domain: ['Cosmology']
    subdomain: ['Observational Cosmology']
    function: "Distance modulus from the integrated expansion history: d_L(z)=(1+z)(c/H0)*integral_0^z dz'/E(z'), E(z)=sqrt(Omega_m(1+z)^3+Omega_k(1+z)^2+Omega_L), Omega_k=1-Omega_m-Omega_L; mu=5*log10(d_L/10pc)"
    y_as_x: ['distance_modulus']
    :param z: "Source redshift"
    :param H0: "Hubble constant in km/s/Mpc"
    :param Omega_m: "Present matter density parameter"
    :param Omega_L: "Present dark-energy (Lambda) density parameter"
    :return: "Distance modulus mu = m - M in magnitudes"
    '''
    import numpy as np
    from scipy import integrate
    from scipy import constants as const

    Omega_k = 1.0 - Omega_m - Omega_L

    def inv_E(zp):
        return 1.0 / np.sqrt(Omega_m * (1.0 + zp)**3
                             + Omega_k * (1.0 + zp)**2
                             + Omega_L)

    integral, _ = integrate.quad(inv_E, 0.0, z)

    H0_SI = H0 * 1.0e3 / const.parsec / 1.0e6      # km/s/Mpc -> 1/s
    D_H = const.c / H0_SI                            # Hubble distance, metres
    if abs(Omega_k) < 1e-8:
        d_C = D_H * integral                         # comoving distance, flat
    elif Omega_k > 0:
        sk = np.sqrt(Omega_k)
        d_C = D_H / sk * np.sinh(sk * integral)
    else:
        sk = np.sqrt(-Omega_k)
        d_C = D_H / sk * np.sin(sk * integral)
    d_L = (1.0 + z) * d_C                             # luminosity distance, metres

    pc = const.parsec
    mu = 5.0 * np.log10(d_L / (10.0 * pc))
    return float(mu)
    # check: z=0.1, H0=70, Om=0.3, OL=0.7 -> d_L ~ 475 Mpc, mu ~ 38.3;
    #   low-z: d_L -> c*z/H0, mu -> distance_modulus(c*z/H0 in Mpc); z=1 -> mu ~ 44.1.


def nfw_enclosed_mass(rho_s, r_s, r, n_pts=400):
    '''
    domain: ['Cosmology']
    subdomain: ['Structure Formation', 'Dark Matter']
    function: "NFW enclosed mass by quadrature of the density profile: M(r)=integral_0^r 4*pi*r'^2*rho_NFW(r') dr', rho_NFW(r)=rho_s/((r/r_s)(1+r/r_s)^2)"
    y_as_x: ['nfw_rotation_curve']
    :param rho_s: "Scale density in kg/m^3"
    :param r_s: "Scale radius in metres"
    :param r: "Radius in metres"
    :param n_pts: "Integrator subdivision limit (resolution control)"
    :return: "Enclosed mass in kg"
    '''
    import numpy as np
    from scipy import integrate

    def integrand(rp):
        x = rp / r_s
        rho = rho_s / (x * (1.0 + x)**2)
        return 4.0 * np.pi * rp**2 * rho

    # integrand ~ 4*pi*rho_s*rp/r_s near 0 (finite); start slightly off 0 for safety
    eps = r_s * 1e-12
    M, _ = integrate.quad(integrand, eps, r, limit=int(n_pts))
    return float(M)
    # check: r=r_s -> M = 4*pi*rho_s*r_s^3*(ln2 - 1/2) (closed-form NFW);
    #   rho_s=1e-21, r_s=3e19 -> ~ matches 4*pi*rho_s*r_s^3*(ln2-0.5).
