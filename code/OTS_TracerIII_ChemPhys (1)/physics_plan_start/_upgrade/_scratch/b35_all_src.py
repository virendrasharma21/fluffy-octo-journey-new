def med_dose_rate_effect_factor(dose_rate_profile, t_total, mu_repair, alpha_lq=None, beta_lq=None):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiotherapy', 'Radiobiology']
    function: "Lea-Catcheside dose-protraction factor G = (2/D_tot^2) int_0^T D'(t) int_0^t D'(t') exp(-mu(t-t')) dt' dt, the normalized double time integral of an arbitrary dose-rate profile D'(t) weighted by the sublethal-damage repair kernel exp(-mu*dt). Computed by nested numerical integration over the triangular domain 0<=t'<=t<=T."
    y_as_x: ['linear_quadratic_survival']
    :param dose_rate_profile: "Instantaneous dose rate D'(t) in Gy/s; a callable f(t)->Gy/s, OR a constant float treated as a square pulse of that rate over [0, t_total]"
    :param t_total: "Total irradiation (delivery) time T in seconds"
    :param mu_repair: "Sublethal damage repair rate mu in s^-1"
    :param alpha_lq: "LQ alpha in Gy^-1 (context only; not used in G)"
    :param beta_lq: "LQ beta in Gy^-2 (context only; not used in G)"
    :return: "Dimensionless protraction factor G (1 for acute, <1 for protracted)"
    '''
    if callable(dose_rate_profile):
        Ddot = dose_rate_profile
    else:
        _rate = float(dose_rate_profile)
        Ddot = lambda t: _rate
    T = float(t_total)
    mu = float(mu_repair)
    if T <= 0.0:
        return 1.0
    # Total dose D_tot = int_0^T D'(t) dt
    D_tot, _ = integrate.quad(Ddot, 0.0, T, limit=200)
    if D_tot <= 0.0:
        return 1.0
    # Double integral I = int_0^T D'(t) [ int_0^t D'(t') exp(-mu (t - t')) dt' ] dt
    def inner(t):
        val, _ = integrate.quad(lambda tp: Ddot(tp) * np.exp(-mu * (t - tp)),
                                0.0, t, limit=200)
        return Ddot(t) * val
    I, _ = integrate.quad(inner, 0.0, T, limit=200)
    G = 2.0 * I / D_tot**2
    return float(G)
    # check: constant rate, mu*T=1 (T=1, mu=1, rate=1): G = 2*(1-1+e^-1)/1 = 0.73576;
    #        closed form 2*(mu*T-1+exp(-mu*T))/(mu*T)^2. Acute limit mu*T->0 -> G->1.


def highland_multiple_scattering(p_MeV, L, X0, m_MeV=0.0, z=1):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiation Transport', 'Scattering']
    function: "Highland RMS multiple-scattering angle theta_0 = (14.1 MeV/(beta*p*c))*z*sqrt(L/X0)*(1+0.038*ln(L/X0)), with the velocity factor beta = p/sqrt(p^2+(m c^2)^2) computed from the particle momentum and rest mass (the 1/beta factor restored from the beta=1 special case)."
    y_as_x: []
    :param p_MeV: "Momentum p in MeV/c"
    :param L: "Material thickness in metres"
    :param X0: "Radiation length in metres"
    :param m_MeV: "Particle rest mass m*c^2 in MeV (0 -> ultra-relativistic, beta=1)"
    :param z: "Charge of particle in units of e"
    :return: "RMS scattering angle theta_0 in radians"
    '''
    p = float(p_MeV)
    m = float(m_MeV)
    beta = p / np.sqrt(p * p + m * m) if (p * p + m * m) > 0 else 1.0
    return (14.1 / (beta * p)) * z * np.sqrt(L / X0) * (1.0 + 0.038 * np.log(L / X0))
    # check: m=0 -> beta=1 reproduces legacy massless value (14.1/p)*z*sqrt(L/X0)*(1+0.038 ln(L/X0)).
    #        50 MeV-kinetic proton: T=50, m=938 -> E=988, p=sqrt(988^2-938^2)=310.3 MeV/c,
    #        beta=p/E=0.3141 -> theta_0 is 1/beta=3.18x the beta=1 value.


def let_from_stopping_power(dsigma_dW, n_electron, W_min, Delta_cutoff):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiation Transport']
    function: "Restricted LET L_Delta = N_e * int_{W_min}^{Delta} W (dsigma/dW) dW: the mean energy deposited locally per unit path by collisions transferring less than the cutoff Delta, obtained by integrating the energy-transfer cross-section. Delta->inf recovers the unrestricted total stopping power dE/dx."
    y_as_x: []
    :param dsigma_dW: "Differential energy-transfer cross-section dsigma/dW; a callable f(W)->area/energy (per target electron)"
    :param n_electron: "Electron (target) number density N_e along the path; units per length (per area*energy of the cross-section is consumed by the integral)"
    :param W_min: "Lower energy-transfer bound W_min (minimum excitation/ionisation energy) in same energy units as W"
    :param Delta_cutoff: "Restriction cutoff Delta: only transfers W < Delta are counted as local; Delta->inf gives unrestricted LET"
    :return: "Restricted linear energy transfer L_Delta in energy per unit length (e.g. MeV/m)"
    '''
    integrand = lambda W: W * dsigma_dW(W)
    val, _ = integrate.quad(integrand, float(W_min), float(Delta_cutoff), limit=200)
    return float(n_electron * val)
    # check: Rutherford-like dsigma/dW = A/W^2 -> int W*(A/W^2) dW = A*ln(Delta/W_min),
    #        so L_Delta = N_e*A*ln(Delta/W_min) (logarithmic in the cutoff). Larger Delta -> larger LET,
    #        approaching the unrestricted stopping power.


def med_dose_volume_histogram(dose_array, n_bins=100, D_levels=None, V_levels=None):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiotherapy', 'Plan Evaluation']
    function: "Cumulative dose-volume histogram V(D) = (1/N) sum_i Theta(d_i - D) (fraction of voxels receiving >= D), the empirical complementary CDF of the dose distribution. When D_levels/V_levels are given, evaluates clinical metrics D_x = inf{D: V(D) <= x/100} (inverse-CDF) and V_x = V(x Gy) and returns them as a dict; otherwise returns the (dose_bins, volume_fraction) DVH curve."
    y_as_x: ['dvh_metric_d95', 'dvh_metric_v20']
    :param dose_array: "Array of voxel doses in gray"
    :param n_bins: "Number of bins for the returned DVH curve (curve mode)"
    :param D_levels: "Optional list of volume percentages x for dose metrics D_x (e.g. [95] -> 'D95')"
    :param V_levels: "Optional list of dose thresholds x in Gy for volume metrics V_x (e.g. [20] -> 'V20')"
    :return: "Dict {'D95':Gy, 'V20':frac, ...} when D_levels/V_levels given, else tuple (dose_bins, volume_fraction)"
    '''
    d = np.asarray(dose_array, dtype=float)
    N = d.size
    if D_levels is None and V_levels is None:
        hist, bins = np.histogram(d, bins=n_bins)
        cum = 1 - np.cumsum(hist) / N
        return bins[:-1], cum
    ds = np.sort(d)
    # Complementary CDF at each sorted sample: V(d_(k)) = fraction with dose >= d_(k).
    # V_x (volume receiving >= x Gy): direct fraction count.
    # D_x (min dose to x% of volume): largest dose D such that V(D) >= x/100,
    #   i.e. the (1 - x/100) quantile of the dose distribution.
    out = {}
    if D_levels is not None:
        for x in D_levels:
            q = 1.0 - x / 100.0  # lower-tail quantile position
            out['D%g' % x] = float(np.quantile(ds, q, method='lower'))
    if V_levels is not None:
        for x in V_levels:
            out['V%g' % x] = float(np.mean(d >= x))
    return out
    # check: uniform 60 Gy -> D95=60, V20=1.0, V70=0.0. Linear ramp 0..100 (1001 pts) -> D50~=50, V50~=0.5.
    #        curve mode (no levels) returns same (bins[:-1], 1-cumsum/N) as the legacy implementation.


def med_wedge_angle_from_profile(profile, field_width, depth=1.0, n_samples=201):
    '''
    domain: ['Medical Physics']
    subdomain: ['Radiotherapy', 'Beam Modification']
    function: "Wedge (isodose tilt) angle theta = atan( |dD/dx| / D_mid ) in degrees, obtained from the lateral dose-gradient of the in-field profile D(x): the profile is sampled across the field, its central slope dD/dx is estimated by least-squares (numerical differentiation), and the isodose tilt is the arctangent of the fractional dose gradient. A flat profile gives 0 deg."
    y_as_x: []
    :param profile: "Lateral dose profile D(x) across the field; a callable f(x)->dose, OR a 1-D array of dose samples spanning the field width"
    :param field_width: "Full lateral field width in the same length units as the desired gradient (e.g. cm)"
    :param depth: "Reference depth (context for the geometric tilt; default 1.0 keeps the normalized fractional-gradient definition)"
    :param n_samples: "Number of lateral samples used to estimate the gradient (callable mode)"
    :return: "Wedge / isodose-tilt angle theta in degrees"
    '''
    W = float(field_width)
    if callable(profile):
        x = np.linspace(-W / 2.0, W / 2.0, int(n_samples))
        D = np.array([float(profile(xi)) for xi in x])
    else:
        D = np.asarray(profile, dtype=float)
        x = np.linspace(-W / 2.0, W / 2.0, D.size)
    # Least-squares central slope dD/dx over the in-field samples (numerical derivative).
    A = np.vstack([x, np.ones_like(x)]).T
    slope, intercept = np.linalg.lstsq(A, D, rcond=None)[0]
    D_mid = float(np.mean(D))
    if D_mid == 0.0:
        return 0.0
    theta = np.arctan(abs(slope) * depth / D_mid)
    return float(np.degrees(theta))
    # check: flat profile D(x)=1 -> slope=0 -> theta=0 deg. Linear profile dropping 30% across a
    #        20 cm field about a mean of 1.0: slope = -0.30/20 = -0.015 /cm, depth=1 ->
    #        theta = atan(0.015/1.0) = 0.859 deg (fractional-gradient tilt; steeper depth scaling
    #        reproduces clinical ~15 deg wedges). Linear profile is monotone -> single well-defined slope.
