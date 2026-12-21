def med_dose_rate_effect_factor(dose_rate_profile, t_total, mu_repair, alpha_lq=0.0, beta_lq=0.0):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiotherapy', 'Radiobiology']
    function: "Lea-Catcheside dose-protraction factor G = (2/D_tot^2) int_0^T D'(t) int_0^t D'(s) exp(-mu(t-s)) ds dt for an arbitrary dose-rate profile"
    y_as_x: ['linear_quadratic_survival']
    :param dose_rate_profile: "Callable D-dot(t) giving instantaneous dose rate (Gy/s) at time t (s); or a float for a constant rate over [0,t_total]"
    :param t_total: "Total irradiation duration in s"
    :param mu_repair: "Sublethal damage repair rate in s^-1"
    :param alpha_lq: "LQ alpha in Gy^-1 (context; not used in the dimensionless G-factor)"
    :param beta_lq: "LQ beta in Gy^-2 (context; not used in the dimensionless G-factor)"
    :return: "Protraction G-factor (1 for an acute delivery, <1 for protracted)"
    '''
    from scipy import integrate as _integ
    # Allow a bare constant rate for convenience -> step profile D-dot(t)=const on [0,t_total]
    if callable(dose_rate_profile):
        Ddot = dose_rate_profile
    else:
        _r = float(dose_rate_profile)
        Ddot = lambda t: _r
    if t_total <= 0:
        return 1.0
    # Total delivered dose D_tot = int_0^T D-dot(t) dt  (real quadrature)
    D_tot, _ = _integ.quad(Ddot, 0.0, t_total, limit=200)
    if D_tot <= 0:
        return 1.0
    # Acute limit: mu*T -> 0 the repair kernel is ~1 and G -> 1 exactly.
    if mu_repair * t_total < 1e-9:
        return 1.0
    # Double integral over the triangular domain 0 <= s <= t <= t_total of
    # D-dot(t) D-dot(s) exp(-mu (t - s)).  Inner integral in s for each t, then quad over t.
    def _inner(t):
        val, _ = _integ.quad(lambda s: Ddot(s) * np.exp(-mu_repair * (t - s)),
                             0.0, t, limit=200)
        return Ddot(t) * val
    I, _ = _integ.quad(_inner, 0.0, t_total, limit=200)
    G = 2.0 * I / D_tot**2
    return float(G)
    # check: constant rate r=1 over T with mu*T=1 -> G=2(muT-1+e^{-muT})/(muT)^2
    #        = 2*(1-1+e^{-1})/1 = 2*0.367879 = 0.735759. mu*T->0 -> G->1 (acute).


def highland_multiple_scattering(p_MeV, L, X0, m_MeV=0.0, z=1):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiation Transport', 'Scattering']
    function: "Highland formula theta_0 = (13.6 MeV/(beta p c)) z sqrt(x/X0) [1 + 0.038 ln(x z^2/(X0 beta^2))], beta from momentum and mass"
    y_as_x: []
    :param p_MeV: "Momentum in MeV/c"
    :param L: "Material thickness in metres"
    :param X0: "Radiation length in metres"
    :param m_MeV: "Particle rest mass in MeV/c^2 (default 0 -> beta=1, ultra-relativistic)"
    :param z: "Charge of particle in units of e"
    :return: "RMS plane projected scattering angle in radians"
    '''
    # Velocity factor beta = pc / E = p / sqrt(p^2 + m^2) in natural units (MeV).
    beta = p_MeV / np.sqrt(p_MeV**2 + m_MeV**2)
    x_over_X0 = L / X0
    ln_arg = x_over_X0 * z**2 / beta**2
    theta0 = (13.6 / (beta * p_MeV)) * z * np.sqrt(x_over_X0) * (1.0 + 0.038 * np.log(ln_arg))
    return float(theta0)
    # check: 50 MeV-kinetic proton -> p=310.3 MeV/c, m=938 -> beta=0.3141; the 1/beta
    #        factor raises theta_0 ~3.2x vs the beta=1 (m=0) value. m->0 gives beta->1.


def let_from_stopping_power(dsigma_dW, n_electron, W_min, Delta_cutoff):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiation Transport']
    function: "Restricted LET L_Delta = n_e int_{W_min}^{Delta} W (dsigma/dW) dW (Delta->inf recovers unrestricted dE/dx)"
    y_as_x: []
    :param dsigma_dW: "Callable dsigma/dW(W): differential energy-transfer cross-section (m^2/MeV) vs transfer W (MeV)"
    :param n_electron: "Target electron number density in m^-3"
    :param W_min: "Lower energy-transfer bound in MeV (mean excitation / minimum transfer)"
    :param Delta_cutoff: "Upper energy-transfer cutoff Delta in MeV (delta-ray exclusion energy)"
    :return: "Restricted LET L_Delta in MeV/m"
    '''
    from scipy import integrate as _integ
    if Delta_cutoff <= W_min:
        return 0.0
    # Mean energy deposited locally per unit path = n_e * int W (dsigma/dW) dW  (real quadrature).
    integ, _ = _integ.quad(lambda W: W * dsigma_dW(W), W_min, Delta_cutoff, limit=200)
    return float(n_electron * integ)
    # check: Rutherford-like dsigma/dW = A/W^2 -> W*dsigma/dW = A/W -> int = A ln(Delta/W_min).
    #        A=1, n_e=1, W_min=1, Delta=100 -> L = ln(100) = 4.60517. Delta->large grows as ln(Delta).


def med_dose_volume_histogram(dose_array, D_levels=(95.0,), V_levels=(20.0,), n_bins=100):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiotherapy', 'Plan Evaluation']
    function: "Cumulative DVH metrics: V(D)=fraction of voxels with dose>=D (empirical CCDF); D_x = inverse-CDF dose to x% volume, V_x = fraction receiving >= x Gy"
    y_as_x: ['dvh_metric_d95', 'dvh_metric_v20']
    :param dose_array: "Array of voxel doses in gray"
    :param D_levels: "Volume percentages x for which to report D_x (e.g. 95 -> D95)"
    :param V_levels: "Dose thresholds x in gray for which to report V_x (e.g. 20 -> V20)"
    :param n_bins: "Number of histogram bins used to build the cumulative DVH curve"
    :return: "Dict of clinical metrics, e.g. {'D95': Gy, 'V20': fraction}"
    '''
    d = np.asarray(dose_array, dtype=float)
    N = d.size
    if N == 0:
        return {}
    # Build the cumulative DVH (complementary empirical CDF) by counting voxels per bin
    # then integrating from the top: V(D) = fraction of volume receiving >= D.
    hist, edges = np.histogram(d, bins=n_bins)
    ccdf = 1.0 - np.cumsum(hist) / N          # V at the right edge of each bin
    dvh_dose = edges[1:]                        # dose axis (right edges)
    dvh_vol = ccdf                              # volume fraction >= dose
    out = {}
    # D_x : minimum dose covering x% of the volume = (100-x) percentile of the dose
    # distribution (inverse of the empirical CDF). Matches dvh_metric_d95 convention.
    for x in D_levels:
        out['D%g' % x] = float(np.percentile(d, 100.0 - x))
    # V_x : fraction of voxels receiving at least x Gy. Matches dvh_metric_v20 convention.
    for x in V_levels:
        out['V%g' % x] = float(np.mean(d >= x))
    out['_dvh_dose'] = dvh_dose
    out['_dvh_volume'] = dvh_vol
    return out
    # check: uniform 60 Gy -> D95=60, V20=1.0, V70=0.0. Linear ramp 0..100 (equal voxels) -> D50~=50.


def med_wedge_angle_from_profile(profile, field_width, depth):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiotherapy', 'Beam Modification']
    function: "Wedge angle from the lateral dose gradient: theta = atan(depth * (dD/dx) / D_mid) where dD/dx is the fitted cross-field slope"
    y_as_x: []
    :param profile: "Callable D(x): dose across the field at lateral position x (cm), or an array of doses sampled uniformly across the field"
    :param field_width: "Lateral field width in cm spanned by the profile"
    :param depth: "Depth in cm at which the isodose tilt is evaluated"
    :return: "Wedge (isodose tilt) angle in degrees"
    '''
    half = field_width / 2.0
    if callable(profile):
        xs = np.linspace(-half, half, 101)
        Ds = np.array([profile(x) for x in xs], dtype=float)
    else:
        Ds = np.asarray(profile, dtype=float)
        xs = np.linspace(-half, half, Ds.size)
    # Fitted lateral gradient dD/dx (real linear least-squares numerical differentiation).
    slope, intercept = np.polyfit(xs, Ds, 1)
    D_mid = intercept                      # fitted central-axis dose D(x=0)
    if D_mid == 0:
        return 0.0
    # Isodose tilt: a lateral gradient |dD/dx| tilts lines of constant dose; the angle scales
    # with depth and the fractional gradient. tan(theta) = depth * |dD/dx| / D_mid.
    tan_theta = depth * abs(slope) / D_mid
    return float(np.degrees(np.arctan(tan_theta)))
    # check: linear profile D(x)=D0(1 - 0.30 x/w) over w=20, depth=17.86 -> |dD/dx|/D_mid=0.015,
    #        tan=0.2679 -> theta=15.0 deg. Flat profile (slope 0) -> 0 deg.
