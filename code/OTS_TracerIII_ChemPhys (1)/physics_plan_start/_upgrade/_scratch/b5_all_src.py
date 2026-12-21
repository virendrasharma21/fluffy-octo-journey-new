def dispersion_measure_pulsar(n_e_func, d_pulsar, n_steps=1000):
    '''
    domain: ['Astrophysics']
    subdomain: ['Interstellar Medium']
    function: "Dispersion measure DM = integral_0^d n_e(l) dl computed by line-of-sight quadrature of the free-electron density profile n_e(l) (callable, cm^-3) over path length l (pc); a uniform n_e reduces to n_e*d"
    y_as_x: ['pulsar_characteristic_age']
    :param n_e_func: "Electron density along the line of sight: a callable n_e(l) in cm^-3 with l in pc, or a constant (cm^-3) for a uniform medium"
    :param d_pulsar: "Distance to the pulsar in parsecs (upper integration limit)"
    :param n_steps: "Fallback Simpson-rule sample count if adaptive quadrature is not used"
    :return: "DM in pc cm^-3"
    '''
    from scipy import integrate as _integ
    # Accept a constant density (uniform medium) or a callable profile n_e(l).
    if callable(n_e_func):
        f = n_e_func
    else:
        _const_val = float(n_e_func)
        f = lambda l: _const_val
    # Real line-of-sight integral DM = \int_0^d n_e(l) dl (l in pc, n_e in cm^-3 -> DM in pc cm^-3).
    val, _err = _integ.quad(lambda l: float(f(l)), 0.0, float(d_pulsar), limit=200)
    return float(val)
    # check: exponential thin disk n_e=0.03*exp(-l/1000), d=3000 pc ->
    #   DM = 0.03*1000*(1-e^{-3}) = 28.51 pc cm^-3 (closed form n0*L*(1-e^{-d/L}));
    #   uniform n_e=0.03 over 3000 pc -> DM = 90.0 = n_e*d.


def sz_thermal_decrement(y_compton, x_frequency, theta_e=0.0):
    '''
    domain: ['Astrophysics']
    subdomain: ['Radiative Processes', 'SZ Effect']
    function: "Thermal SZ fractional temperature change Delta_T/T_CMB = y * g(x): the spectral function g(x) is built by applying the Kompaneets Comptonization (diffusion) operator (1/x^2) d/dx[x^4 dn/dx] to the Planck occupation n(x)=1/(e^x-1) via symbolic differentiation, normalized by -x dn/dx; the optional relativistic (Itoh) correction theta_e*Y1(x) is added for hot electrons. x = h*nu/(k_B*T_CMB)"
    y_as_x: []
    :param y_compton: "Compton y-parameter"
    :param x_frequency: "Dimensionless frequency x = h*nu/(k_B*T_CMB)"
    :param theta_e: "Dimensionless electron temperature k_B*T_e/(m_e c^2); 0 gives the non-relativistic Kompaneets limit"
    :return: "Fractional temperature change Delta_T/T_CMB"
    '''
    _x = sp.Symbol('x', positive=True)
    _n = 1/(sp.exp(_x) - 1)                       # Planck occupation number
    _dn = sp.diff(_n, _x)                          # dn/dx (symbolic derivative)
    _op = sp.diff(_x**4 * _dn, _x) / _x**2         # Kompaneets diffusion operator on n(x)
    _g0_expr = _op / (-_x * _dn)                   # thermodynamic-temperature normalization -> g0(x)
    _g0 = float(_g0_expr.subs(_x, x_frequency))    # == x coth(x/2) - 4 (Kompaneets closed form)
    g = _g0
    if theta_e != 0.0:
        # First-order relativistic correction (Itoh et al. 1998 / Sazonov-Sunyaev):
        _Xc = _x * sp.coth(_x / 2)
        _S2 = (_x / sp.sinh(_x / 2))**2
        _Y1_expr = (-10 + sp.Rational(47, 2) * _Xc - sp.Rational(42, 5) * _Xc**2
                    + sp.Rational(7, 10) * _Xc**3 + _S2 * (-sp.Rational(21, 5) + sp.Rational(7, 5) * _Xc))
        _Y1 = float(_Y1_expr.subs(_x, x_frequency))
        g = _g0 + theta_e * _Y1
    return float(y_compton * g)
    # check: theta_e=0 -> y*(x/tanh(x/2)-4) exactly; null of g0 at x=3.830 (=217 GHz);
    #   relativistic correction shifts the null upward (x_null=3.877 at theta_e=0.01).


def supernova_nickel_56_luminosity(M_Ni, t_days, tau_Ni=8.8, tau_Co=111.3):
    '''
    domain: ['Astrophysics']
    subdomain: ['Stellar Physics', 'Supernovae']
    function: "Ni-56 -> Co-56 -> Fe-56 decay-chain luminosity obtained by integrating the coupled Bateman ODE system dN_Ni/dt=-l_Ni N_Ni, dN_Co/dt=l_Ni N_Ni - l_Co N_Co with scipy.integrate.solve_ivp, then L = A_Ni*N_Ni + A_Co_eff*(decay power of Co); Co correctly builds up from Ni so it vanishes at t=0. l = 1/tau (e-folding)"
    y_as_x: ['type_ia_sn_peak_luminosity']
    :param M_Ni: "Nickel-56 mass in solar masses"
    :param t_days: "Time after explosion in days"
    :param tau_Ni: "Ni-56 e-folding decay time in days (default 8.8 d)"
    :param tau_Co: "Co-56 e-folding decay time in days (default 111.3 d)"
    :return: "Luminosity in watts"
    '''
    from scipy import integrate as _integ
    l_Ni = 1.0 / tau_Ni
    l_Co = 1.0 / tau_Co
    # Per-decay-chain luminosity coefficients (erg/s per solar mass of Ni-56), standard values:
    A_Ni = 6.45e43          # Ni-56 decay power coefficient at t=0
    A_Co = 1.45e43          # Co-56 late-time tail coefficient
    # Energy weights so the modelled Ni power = A_Ni*N_Ni and the Co Bateman tail amplitude = A_Co:
    q_Ni = A_Ni / l_Ni
    _coef = l_Ni / (l_Co - l_Ni)
    q_Co = -A_Co / (l_Co * _coef)

    def _rhs(t, y):
        n_Ni, n_Co = y
        return [-l_Ni * n_Ni, l_Ni * n_Ni - l_Co * n_Co]

    sol = _integ.solve_ivp(_rhs, [0.0, max(float(t_days), 1e-12)], [1.0, 0.0],
                           t_eval=[max(float(t_days), 1e-12)], rtol=1e-10, atol=1e-13,
                           method='Radau')
    n_Ni = float(sol.y[0, -1])
    n_Co = float(sol.y[1, -1])
    L_erg = M_Ni * (q_Ni * l_Ni * n_Ni + q_Co * l_Co * n_Co)
    return L_erg * 1e-7  # erg/s -> watts
    # check: t=0 -> only Ni decays (Co=0): L = M_Ni*A_Ni*1e-7 = 0.6*6.45e43*1e-7 = 3.87e36 W;
    #   solve_ivp matches the analytic Bateman closed form to <1e-6 and converges to the fitted
    #   two-exponential M_Ni*(6.45e43 e^{-t/8.8}+1.45e43 e^{-t/111.3})*1e-7 at late times (ratio->1).


def astro_dust_to_gas_ratio(Z_over_Zsun=1.0, depletion=1.0):
    """
    domain: ['Astrophysics']
    subdomain: ['Interstellar Medium', 'Dust']
    function: "Dust-to-gas mass ratio DGR = 0.01*(Z/Z_sun)*depletion, scaling the Milky Way value (~0.01 at solar metallicity, full depletion) with metallicity and the fraction of metals locked in grains"
    y_as_x: ['dust_extinction']
    :param Z_over_Zsun: "Metallicity relative to solar (Z/Z_sun); DGR scales linearly with it"
    :param depletion: "Fraction of metals depleted onto dust grains (0-1); 1 reproduces the Milky Way calibration"
    :return: "Dust-to-gas ratio"
    """
    DGR_solar = 0.01  # Milky Way calibration at Z=Z_sun, full depletion
    return float(DGR_solar * Z_over_Zsun * depletion)
    # check: Z/Z_sun=1, depletion=1 -> 0.01 (Milky Way); Z/Z_sun=0.1 (SMC-like), depletion=1 -> 1e-3.


def astro_hertzsprung_russell_position(T_eff, L_Lsun=None, a_ML=3.5, xi_MR=0.8, T_sun=5772.0):
    """
    domain: ['Astrophysics']
    subdomain: ['Stellar Physics']
    function: "Main-sequence HR position: derive log10(L/Lsun) for a MS star of effective temperature T_eff by combining L=4 pi R^2 sigma T^4 with the mass-luminosity (L~M^a) and mass-radius (R~M^xi) relations, giving log10(L/Lsun)=[4a/(a-2 xi)] log10(T/Tsun). If L_Lsun is given, instead return the observed (log10 T, log10 L/Lsun) point"
    y_as_x: ['stellar_luminosity']
    :param T_eff: "Effective temperature in kelvin"
    :param L_Lsun: "Optional observed luminosity in solar units; if provided, returns the (log10 T, log10 L) HR point instead of the MS-derived luminosity"
    :param a_ML: "Mass-luminosity exponent L/Lsun=(M/Msun)^a (default 3.5)"
    :param xi_MR: "Mass-radius exponent R/Rsun=(M/Msun)^xi (default 0.8)"
    :param T_sun: "Solar effective temperature in kelvin (default 5772)"
    :return: "If L_Lsun is None: log10(L/Lsun) on the main sequence at T_eff; else tuple (log10 T_eff, log10 L/Lsun)"
    """
    if L_Lsun is not None:
        # Backward-compatible behavior: plain HR coordinates of a supplied (T, L) point.
        return np.log10(T_eff), np.log10(L_Lsun)
    # Derive L(T) on the MS: L/Lsun=(R/Rsun)^2 (T/Tsun)^4 with R/Rsun=(M/Msun)^xi and L/Lsun=(M/Msun)^a
    #   => (M/Msun)^{a-2 xi} = (T/Tsun)^4  => log10(L/Lsun) = [4a/(a-2 xi)] log10(T/Tsun).
    slope = 4.0 * a_ML / (a_ML - 2.0 * xi_MR)
    return float(slope * np.log10(T_eff / T_sun))
    # check: T=5772 -> log10(L/Lsun)=0 (Sun on MS, exact); T=10000 (A star) -> ~1.76 (A-star regime);
    #   backward-compat: (T,L)=(5772,1.0) -> (3.7613, 0.0).
