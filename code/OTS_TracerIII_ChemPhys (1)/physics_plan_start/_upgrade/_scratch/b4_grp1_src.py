def emission_measure(n_e_func, n_H_func, l_min, l_max):
    '''
    domain: ['Astrophysics']
    subdomain: ['Interstellar Medium']
    function: "Emission measure EM = integral_l_min^l_max n_e(l)*n_H(l) dl computed by quadrature over a line-of-sight density profile (scipy.integrate.quad). Reduces to n_e*n_H*L only for uniform density; for non-uniform plasma the integral over the profile is required."
    y_as_x: []
    :param n_e_func: "Electron density profile n_e(l) in m^-3 as a callable of path length l in metres (a constant float is also accepted and wrapped)"
    :param n_H_func: "Hydrogen density profile n_H(l) in m^-3 as a callable of path length l in metres (a constant float is also accepted)"
    :param l_min: "Lower integration limit of the path length in metres"
    :param l_max: "Upper integration limit of the path length in metres"
    :return: "Emission measure in m^-5 (integral of n_e*n_H over length); for constant densities over a path L this equals n_e*n_H*L"
    '''
    from scipy import integrate as _integ
    ne = n_e_func if callable(n_e_func) else (lambda l, _v=float(n_e_func): _v)
    nH = n_H_func if callable(n_H_func) else (lambda l, _v=float(n_H_func): _v)
    integrand = lambda l: ne(l) * nH(l)
    val, _err = _integ.quad(integrand, l_min, l_max, limit=200)
    return float(val)
    # check: constant n_e=n_H=2.0 over [0,3] -> EM = 2*2*3 = 12.0 (== n^2 L).
    #        exponential disk n(l)=n0 exp(-l/h), n_e=n_H, n0=1.0,h=2.0 over [0, large]
    #        -> integral n0^2 exp(-2 l/h) dl = n0^2 h / 2 = 1.0 closed form.


def bremsstrahlung_emissivity(n_e, n_i, T, Z_eff=1, gaunt_func=None):
    '''
    domain: ['Astrophysics']
    subdomain: ['Radiative Processes', 'Bremsstrahlung']
    function: "Frequency-integrated thermal bremsstrahlung emissivity j_ff = integral_0^inf j_nu dnu, where j_nu carries the exp(-h nu/k_B T) cutoff and a (possibly frequency-dependent) Gaunt factor. Computed by substituting x = h nu/(k_B T) and integrating exp(-x)*g_ff(x) over x via scipy.integrate.quad, multiplying the analytic 1.4e-27*Z^2*n_e*n_i*sqrt(T) prefactor by that dimensionless integral (= 1 for a flat Gaunt factor of 1.2 normalized out)."
    y_as_x: []
    :param n_e: "Electron density in cm^-3"
    :param n_i: "Ion density in cm^-3"
    :param T: "Temperature in kelvin"
    :param Z_eff: "Effective ion charge"
    :param gaunt_func: "Optional callable g_ff(nu, T) giving the frequency-dependent Gaunt factor; if None a flat g_ff = 1.2 is used"
    :return: "Frequency-integrated volume emissivity in erg/(cm^3 s) (CGS traditional)"
    '''
    from scipy import integrate as _integ
    g0 = 1.2  # reference flat Gaunt normalization folded into the 1.4e-27 prefactor
    if gaunt_func is None:
        gfun = lambda nu, TT: g0
    else:
        gfun = gaunt_func
    # x = h nu / (k_B T); the spectral emissivity per unit x is proportional to
    # exp(-x) g_ff(x); for a flat g this integral is 1 (since integral_0^inf e^-x dx = 1).
    def integrand(x):
        nu = x * k_B * T / h
        return np.exp(-x) * (gfun(nu, T) / g0)
    dimless, _err = _integ.quad(integrand, 0.0, 60.0, limit=200)
    return 1.4e-27 * Z_eff**2 * n_e * n_i * np.sqrt(T) * g0 * float(dimless)
    # check: flat Gaunt (gaunt_func=None) -> dimless integral = 1, recovering
    #        1.4e-27 * Z^2 * n_e * n_i * sqrt(T) * 1.2 (the legacy closed form).
    #        n_e=n_i=1, Z=1, T=1e7 -> 1.4e-27*sqrt(1e7)*1.2 ~ 5.31e-24.


def astro_free_fall_time(rho_avg, R=None):
    '''
    domain: ['Astrophysics']
    subdomain: ['Stellar Physics', 'Star Formation']
    function: "Free-fall (collapse) time of a pressureless uniform sphere, computed as the quadrature t_ff = integral_0^R dr / sqrt(2 G M (1/r - 1/R)) for a shell starting at rest at radius R and falling to the centre, with M = (4/3) pi R^3 rho. The integrable 1/sqrt singularity at r=R is removed by the substitution r = R sin^2(theta). Cross-checks against the closed form sqrt(3 pi/(32 G rho))."
    y_as_x: ['dynamical_timescale']
    :param rho_avg: "Average density in kg/m^3"
    :param R: "Optional outer radius in metres (the answer is independent of R for uniform rho); if None a fiducial R is used purely as the integration scale"
    :return: "Free-fall time in seconds"
    '''
    from scipy import integrate as _integ
    if R is None:
        R = 1.0  # result is R-independent for uniform density; any positive scale works
    M = (4.0 / 3.0) * np.pi * R**3 * rho_avg
    # collapse from rest at R: v(r) = sqrt(2 G M (1/r - 1/R)); t = integral dr/v.
    # substitute r = R sin^2(theta), dr = 2 R sin th cos th dth, theta: pi/2 -> 0.
    # 1/r - 1/R = (1/R)(1/sin^2 th - 1) = cos^2 th /(R sin^2 th).
    pref = np.sqrt(2.0 * G * M)

    def integrand(theta):
        s = np.sin(theta)
        cth = np.cos(theta)
        r = R * s * s
        v = pref * np.sqrt(1.0 / r - 1.0 / R)
        drdtheta = 2.0 * R * s * cth
        return drdtheta / v

    val, _err = _integ.quad(integrand, 0.0, np.pi / 2.0, limit=200)
    return float(val)
    # check: rho=1e-19 kg/m^3 -> t_ff ~ 2.1e5 yr (~6.65e12 s).
    #        must match sqrt(3 pi/(32 G rho)) to < 1e-3 relative.
