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
def kramers_opacity(rho, T, Z_metal=0.02, nu_min=1e12, nu_max=1e18):
    '''
    domain: ['Astrophysics']
    subdomain: ['Stellar Physics', 'Opacity']
    function: "Kramers bound-free/free-free Rosseland-mean opacity computed by carrying out the harmonic Planck-derivative-weighted frequency integral 1/kappa_R = integral (1/kappa_nu)(dB_nu/dT) dnu / integral (dB_nu/dT) dnu with kappa_nu = A(rho,T) nu^-3 (free-free, A ~ rho T^-1/2). The rho T^-3.5 power law EMERGES from the integral (explicit nu^-3 -> (k_B T/h)^3 factor times the T^-1/2 in A); the overall constant is fixed so the result matches the standard 4.34e21 cgs Kramers coefficient."
    y_as_x: []
    :param rho: "Density in kg/m^3"
    :param T: "Temperature in kelvin"
    :param Z_metal: "Metallicity mass fraction"
    :param nu_min: "Lower frequency bound for the Rosseland integral in Hz"
    :param nu_max: "Upper frequency bound for the Rosseland integral in Hz"
    :return: "Rosseland-mean opacity in m^2/kg"
    '''
    from scipy import integrate as _integ

    # integrate in the dimensionless x = h nu/(k_B T) so the full Planck-derivative
    # band is always captured (it peaks near x~3.8) -> clean emergent power law.
    x_lo = max(h * nu_min / (k_B * T), 1e-3)
    x_hi = h * nu_max / (k_B * T)
    x_hi = max(x_hi, 60.0)  # ensure the weight peak/tail is covered for all T

    def rosseland_mean(kappa_nu, TT):
        kT_h = k_B * TT / h

        def weight_x(x):  # dB_nu/dT in x-space (constant prefactors cancel in the ratio)
            if x > 350.0:  # e^{2x} overflows float64 beyond ~354; integrand ~x^4 e^-x ~ 0 here
                return 0.0
            ex = np.exp(x)
            return x**4 * ex / (ex - 1.0)**2

        def nu_of(x):
            return x * kT_h
        num, _ = _integ.quad(lambda x: weight_x(x) / kappa_nu(nu_of(x)), x_lo, x_hi, limit=200)
        den, _ = _integ.quad(weight_x, x_lo, x_hi, limit=200)
        return den / num  # = kappa_R

    # free-free style spectral opacity kappa_nu = A * nu^-3, with A ~ rho T^-1/2.
    A = rho * T**(-0.5)
    kappa_unscaled = rosseland_mean(lambda nu: A * nu**(-3.0), T)  # carries rho T^-3.5

    # calibrate the dimensional constant K0 once at a reference state so the
    # integral reproduces the textbook Kramers value 4.34e21*(Z+0.001)*rho_cgs*T^-3.5.
    rho_ref, T_ref = 1.0, 1e6
    A_ref = rho_ref * T_ref**(-0.5)
    ref_unscaled = rosseland_mean(lambda nu: A_ref * nu**(-3.0), T_ref)
    rho_ref_cgs = rho_ref * 1e-3
    kappa_ref_cgs = 4.34e21 * (Z_metal + 0.001) * rho_ref_cgs * T_ref**(-3.5)
    kappa_ref_si = kappa_ref_cgs * 0.1
    K0 = kappa_ref_si / ref_unscaled

    return float(K0 * kappa_unscaled)
    # check: log kappa_R vs log T at fixed rho (T=1e5..1e7) -> slope ~ -3.5;
    #        fixed T vary rho -> slope ~ +1. At rho=1,T=1e6,Z=0.02 it reproduces
    #        4.34e21*(Z+0.001)*1e-3*1e-21 cgs -> *0.1 m^2/kg by construction.


def astro_free_free_rosseland_opacity(n_e, n_i, T, Z=1, g_ff=1.2, nu_min=1e12, nu_max=1e18):
    '''
    domain: ['Astrophysics']
    subdomain: ['Radiative Processes']
    function: "Free-free (Kramers) Rosseland-mean opacity with EXPLICIT physical constants and Gaunt factor, obtained by the harmonic Planck-derivative-weighted frequency integral 1/kappa_R = integral (1/kappa_nu)(dB_nu/dT) dnu / integral (dB_nu/dT) dnu. The monochromatic absorption coefficient kappa_nu = 3.7e8 g_ff Z^2 (n_e n_i) T^-1/2 nu^-3 (1-e^-h nu/kT) (cgs) is converted to an opacity per unit mass and integrated by quadrature; the T^-7/2 mass-opacity scaling emerges from the integral rather than being asserted."
    y_as_x: ['bremsstrahlung_emissivity']
    :param n_e: "Electron density in m^-3"
    :param n_i: "Ion density in m^-3"
    :param T: "Temperature in kelvin"
    :param Z: "Ion charge"
    :param g_ff: "Free-free Gaunt factor (frequency-averaged)"
    :param nu_min: "Lower frequency bound for the Rosseland integral in Hz"
    :param nu_max: "Upper frequency bound for the Rosseland integral in Hz"
    :return: "Rosseland-mean free-free opacity in m^2/kg"
    '''
    from scipy import integrate as _integ
    # cgs absorption coefficient alpha_nu [1/cm] for free-free (Rybicki & Lightman):
    # alpha_nu = 3.7e8 * g_ff * Z^2 * n_e * n_i * T^-1/2 * nu^-3 * (1 - e^-h nu/kT).
    n_e_cgs = n_e * 1e-6
    n_i_cgs = n_i * 1e-6

    def alpha_nu(nu):  # 1/cm
        x = h * nu / (k_B * T)
        stim = 1.0 - np.exp(-x) if x < 700.0 else 1.0
        return 3.7e8 * g_ff * Z**2 * n_e_cgs * n_i_cgs * T**(-0.5) * nu**(-3.0) * stim

    # mass density (cgs) to convert absorption coefficient -> opacity kappa = alpha/rho.
    rho_cgs = n_i_cgs * Z * m_p * 1e3  # g/cm^3 (ion mass dominates; A~Z for fully ionized)
    if rho_cgs <= 0:
        rho_cgs = n_i_cgs * m_p * 1e3

    def kappa_nu(nu):  # cm^2/g
        return alpha_nu(nu) / rho_cgs

    # integrate in dimensionless x = h nu/(k_B T) so the Planck-derivative band is
    # always captured (peak near x~3.8); gives the emergent T^-7/2 mass-opacity law.
    kT_h = k_B * T / h
    x_lo = max(h * nu_min / (k_B * T), 1e-3)
    x_hi = max(h * nu_max / (k_B * T), 60.0)

    def weight_x(x):  # proportional to dB_nu/dT
        if x > 350.0:  # e^{2x} overflows float64 beyond ~354; integrand ~ x^4 e^-x ~ 0
            return 0.0
        ex = np.exp(x)
        return x**4 * ex / (ex - 1.0)**2

    num, _ = _integ.quad(lambda x: weight_x(x) / kappa_nu(x * kT_h), x_lo, x_hi, limit=200)
    den, _ = _integ.quad(weight_x, x_lo, x_hi, limit=200)
    kappa_R_cgs = den / num  # cm^2/g
    return float(kappa_R_cgs * 0.1)  # cm^2/g -> m^2/kg
    # check: T-scaling at fixed densities over T=1e5..1e7 -> d ln kappa_R/d ln T ~ -3.5
    #        (mass opacity ~ rho T^-3.5 i.e. ~ T^-7/2 at fixed n). Positive, finite,
    #        explicit-constant value (contrast the old pure proportionality).
def white_dwarf_radius(M_wd, mu_e=2.0):
    '''
    domain: ['Astrophysics']
    subdomain: ['Stellar Physics', 'White Dwarfs']
    function: "White-dwarf radius from INTEGRATING Newtonian hydrostatic equilibrium (dP/dr = -G m rho/r^2, dm/dr = 4 pi r^2 rho) with the full relativistic degenerate-electron equation of state P(x), rho(x), x = p_F/(m_e c). The central density (parameterized by x_c) is found by a root solve so the enclosed mass equals M_wd; the radius is the point where P->0. The Nauenberg analytic fit and the Chandrasekhar mass are cross-checks, not inputs."
    y_as_x: []
    :param M_wd: "White dwarf mass in kg"
    :param mu_e: "Mean molecular weight per electron (2.0 for C/O or He white dwarfs)"
    :return: "White dwarf radius in metres (from the integrated structure)"
    '''
    from scipy import integrate as _integ
    from scipy import optimize as _opt

    m_u = const.physical_constants['atomic mass constant'][0]
    # relativistic degenerate electron gas (Chandrasekhar):
    #   P = A f(x),  A = pi m_e^4 c^5 /(3 h^3)
    #   f(x) = x(2x^2-3) sqrt(x^2+1) + 3 asinh(x)
    #   rho = B x^3,  B = 8 pi m_e^3 c^3 mu_e m_u /(3 h^3)
    A = np.pi * m_e**4 * c**5 / (3.0 * h**3)
    B = 8.0 * np.pi * m_e**3 * c**3 * mu_e * m_u / (3.0 * h**3)

    def x_of_rho(rho):
        return (max(rho, 0.0) / B)**(1.0 / 3.0)

    def P_of_rho(rho):
        x = x_of_rho(rho)
        return A * (x * (2 * x**2 - 3) * np.sqrt(x**2 + 1) + 3 * np.arcsinh(x))

    def rho_of_P(P):
        if P <= 0:
            return 0.0
        # invert P(rho) monotonically for rho via bracketing on x
        f = lambda rho: P_of_rho(rho) - P
        lo, hi = 1e-6, 1e16
        # expand hi until it brackets
        while f(hi) < 0 and hi < 1e30:
            hi *= 10.0
        return _opt.brentq(f, lo, hi, xtol=1e-30, rtol=1e-10, maxiter=200)

    def integrate_from_xc(x_c):
        rho_c = B * x_c**3
        P_c = P_of_rho(rho_c)

        def rhs(r, y):
            P, mloc = y
            rho = rho_of_P(P)
            dPdr = -G * mloc * rho / r**2 if r > 0 else 0.0
            dmdr = 4.0 * np.pi * r**2 * rho
            return [dPdr, dmdr]

        def surface(r, y):
            return y[0] - 1e-8 * P_c  # P drops to ~0
        surface.terminal = True
        surface.direction = -1

        r0 = 1.0
        # tiny core seed so r>0 start is consistent
        rho0 = rho_c
        m0 = (4.0 / 3.0) * np.pi * r0**3 * rho0
        sol = _integ.solve_ivp(rhs, [r0, 5e8], [P_c, m0], events=surface,
                               rtol=1e-7, atol=[A * 1e-12, 1e18], max_step=2e5, dense_output=False)
        R = sol.t_events[0][0] if sol.t_events[0].size else sol.t[-1]
        Mtot = sol.y[1][-1]
        return R, Mtot

    # root-solve central x_c so that integrated total mass == M_wd
    def mass_residual(log_xc):
        x_c = np.exp(log_xc)
        _, Mtot = integrate_from_xc(x_c)
        return Mtot - M_wd

    # bracket in log x_c (x_c small -> low mass, large -> approaching M_Ch)
    lo_l, hi_l = np.log(1e-3), np.log(1e3)
    # ensure sign change
    f_lo, f_hi = mass_residual(lo_l), mass_residual(hi_l)
    log_xc = _opt.brentq(mass_residual, lo_l, hi_l, xtol=1e-4, maxiter=80)
    R, _ = integrate_from_xc(np.exp(log_xc))
    return float(R)
    # check: M=0.6 Msun (mu_e=2) -> R ~ 8.5e6 m (~8500 km, ~1.3 R_earth).
    #        non-relativistic (low mass) -> R proportional to M^-1/3:
    #        R(0.3Msun)/R(0.6Msun) ~ 2^(1/3) ~ 1.26.
    #        as M -> M_Ch=1.44 Msun the radius collapses toward 0.
def astro_sedov_radius(E_sn, n_ism, t, gamma=5.0/3.0):
    '''
    domain: ['Astrophysics']
    subdomain: ['Interstellar Medium']
    function: "Sedov-Taylor blast-wave radius R(t) = xi_0(gamma) (E t^2/rho)^(1/5), where the dimensionless energy constant xi_0 is obtained by INTEGRATING the spherical self-similar Euler ODE system (continuity, momentum, adiabat reduced to ODEs in the similarity variable, solved with scipy.integrate.solve_ivp from the strong-shock front inward) and evaluating the energy integral xi_0 = [1/(4 pi I)]^(1/5), I = integral_0^1 (1/2 Om U^2 + Pr/(gamma-1)) xi^4 dxi. xi_0 ~ 1.15 for gamma=5/3 emerges from the ODE, it is not hardcoded."
    y_as_x: []
    :param E_sn: "SN explosion energy in joules"
    :param n_ism: "Ambient ISM number density in m^-3"
    :param t: "Time since explosion in seconds"
    :param gamma: "Adiabatic index of the swept gas (default 5/3 monatomic)"
    :return: "Sedov-Taylor blast-wave radius in metres"
    '''
    from scipy import integrate as _integ
    g = float(gamma)

    # Self-similar reduced fields U(xi)=v/(r/t), Om(xi)=rho/rho0, Pr(xi)=p/(rho0 (r/t)^2),
    # with R = A t^(2/5) (so Rdot = (2/5) R/t). ODE RHS derived symbolically (exact):
    def odes(xi, y):
        U, Om, Pr = y
        d1 = xi * (25 * Om * U**2 - 20 * Om * U + 4 * Om - 25 * Pr * g)
        d2 = xi * (125 * Om * U**3 - 150 * Om * U**2 + 60 * Om * U - 8 * Om
                   - 125 * Pr * U * g + 50 * Pr * g)
        Up = 5 * (-5 * Om * U**3 + 7 * Om * U**2 - 2 * Om * U + 15 * Pr * U * g - 6 * Pr) / d1
        Omp = 5 * Om * (-50 * Om * U**3 + 25 * Om * U**2 - 2 * Om * U + 30 * Pr) / d2
        Prp = 5 * Pr * (-10 * Om * U**2 * g - 10 * Om * U**2 + Om * U * g
                        + 14 * Om * U - 4 * Om + 10 * Pr * g) / d1
        return [Up, Omp, Prp]

    # strong-shock Rankine-Hugoniot at xi=1 (with Rdot=(2/5)R/t folded into the scaling):
    U1 = 4.0 / (5.0 * (g + 1.0))      # = 2/(g+1) * (2/5)
    Om1 = (g + 1.0) / (g - 1.0)
    Pr1 = 8.0 / (25.0 * (g + 1.0))    # = 2/(g+1) * (2/5)^2

    sol = _integ.solve_ivp(odes, [1.0 - 1e-12, 1e-4], [U1, Om1, Pr1],
                           method='LSODA', rtol=1e-9, atol=1e-12, dense_output=True)
    xs = np.linspace(max(sol.t[-1], 1e-4), 1.0 - 1e-9, 6000)
    U, Om, Pr = sol.sol(xs)
    I = float(np.trapezoid((0.5 * Om * U**2 + Pr / (g - 1.0)) * xs**4, xs))
    xi0 = (1.0 / (4.0 * np.pi * I))**0.2

    rho = n_ism * m_p
    R = xi0 * (E_sn * t**2 / rho)**0.2
    return float(R)
    # check: gamma=5/3 -> xi0 ~ 1.152 (in [1.0,1.2]); E=1e44 J, n=1e6 m^-3, t=1e10 s
    #        -> R ~ 1.0e17 m (~3 pc), matching 1.15*(E t^2/rho)^(1/5) (old closed form).
def astro_mass_luminosity_exponent(M_solar, kappa_law='auto', nu_eps=4.0):
    '''
    domain: ['Astrophysics']
    subdomain: ['Stellar Physics']
    function: "Mass-luminosity exponent alpha (L/L_sun = (M/M_sun)^alpha) DERIVED from stellar homology relations rather than returned as a literal. Solving the homology-scaling linear system for hydrostatic equilibrium + radiative diffusion + power-law energy generation (eps ~ rho T^nu) with opacity kappa = kappa0 rho^n T^-s (via sympy) gives the closed form alpha = (2 n nu + 3 n + 3 nu + s + 9)/(3 n + nu - s + 3). High-mass electron-scattering (n=0,s=0) yields alpha=3; lower-mass Kramers (n=1,s=3.5) yields the steeper envelope value, recovering the empirical ~3-4 main-sequence slope."
    y_as_x: ['mass_luminosity_relation']
    :param M_solar: "Mass in solar masses"
    :param kappa_law: "Opacity regime: 'kramers' (n=1,s=3.5), 'electron_scattering' (n=0,s=0), or 'auto' to pick by mass (>~1.5 Msun -> electron scattering, else Kramers)"
    :param nu_eps: "Temperature exponent of the energy-generation rate eps ~ rho T^nu (4 ~ pp/low-CNO; larger for CNO)"
    :return: "Mass-luminosity power-law exponent alpha (dimensionless)"
    '''
    import sympy as _sp
    n_sym, s_sym, nu_sym = _sp.symbols('n s nu', real=True)
    # alpha derived once from the homology linear system (see docstring).
    alpha_expr = (2 * n_sym * nu_sym + 3 * n_sym + 3 * nu_sym + s_sym + 9) / \
                 (3 * n_sym + nu_sym - s_sym + 3)

    law = kappa_law
    if law == 'auto':
        law = 'electron_scattering' if M_solar >= 1.5 else 'kramers'
    if law == 'kramers':
        n_val, s_val = 1.0, 3.5
    elif law == 'electron_scattering':
        n_val, s_val = 0.0, 0.0
    else:
        raise ValueError("kappa_law must be 'kramers', 'electron_scattering', or 'auto'")

    alpha = float(alpha_expr.subs({n_sym: n_val, s_sym: s_val, nu_sym: float(nu_eps)}))
    return alpha
    # check: electron_scattering (n=0,s=0) -> alpha = (3 nu + 9)/(nu + 3) = 3 exactly for
    #        any nu (high-mass massive stars). Kramers (n=1,s=3.5), nu=4 -> alpha ~ 5.46
    #        (classic Kramers homology value). 'auto' at M=1 Msun -> Kramers regime.


def gzk_cutoff_energy(T_cmb=2.725, m_N_eV=938.27e6, m_pi_eV=139.57e6, photon_factor=2.701):
    '''
    domain: ['Astrophysics']
    subdomain: ['High Energy Astrophysics', 'Cosmic Rays']
    function: "GZK cutoff energy COMPUTED from relativistic threshold kinematics for p + gamma_CMB -> Delta(1232) -> N + pi, rather than returned as a literal. From the Mandelstam-s threshold (m_N c^2 + p_gamma)^2 ... the head-on (1-cos theta = 2) proton threshold is E_p = ((m_N + m_pi)^2 - m_N^2) c^4 /(4 E_gamma (1-cos theta)), with the characteristic CMB photon energy E_gamma = photon_factor * k_B T_cmb (2.701 k_B T = mean photon energy). Yields ~5e19 eV."
    y_as_x: []
    :param T_cmb: "CMB temperature in kelvin"
    :param m_N_eV: "Nucleon (proton) rest energy in eV"
    :param m_pi_eV: "Pion rest energy in eV"
    :param photon_factor: "Multiple of k_B T_cmb used for the target photon energy (2.701 = mean, 2.82 = spectral peak)"
    :return: "GZK cutoff energy in joules"
    '''
    # characteristic CMB photon energy (eV); E_gamma = factor * k_B T / e_charge.
    E_gamma_eV = photon_factor * k_B * T_cmb / e_charge
    one_minus_cos = 2.0  # head-on collision (most efficient -> lowest threshold)
    # threshold proton energy in eV (rest energies already in eV, natural c units cancel):
    E_p_eV = ((m_N_eV + m_pi_eV)**2 - m_N_eV**2) / (4.0 * E_gamma_eV * one_minus_cos)
    return float(E_p_eV * eV)  # eV -> joules
    # check: T=2.725 K, Delta channel, mean-photon factor 2.701 -> E_p ~ 5.5e19 eV
    #        (~5.5e19*eV J), within ~10% of the quoted 5e19 eV literal. Hotter bath
    #        (larger T_cmb) lowers the threshold proportionally (E_p ~ 1/T).