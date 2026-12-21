def integrated_sachs_wolfe_effect(dPhi_deta_func, eta_rec, eta_0):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Anisotropies', 'Integrated Sachs-Wolfe Effect']
    function: "Line-of-sight ISW temperature anisotropy: (Delta T/T)_ISW = (2/c^2)*integral_{eta_rec}^{eta_0} (dPhi/d eta)(eta) d eta, integrating the conformal-time derivative of the gravitational potential along the photon path"
    y_as_x: []
    :param dPhi_deta_func: "Callable eta -> dPhi/d eta, the conformal-time derivative of the gravitational potential in m^2/s^3 (eta in s)"
    :param eta_rec: "Conformal time at recombination (lower limit) in s"
    :param eta_0: "Conformal time today (upper limit) in s"
    :return: "Temperature anisotropy Delta T/T (dimensionless)"
    '''
    val, _ = integrate.quad(lambda eta: dPhi_deta_func(eta), eta_rec, eta_0,
                            limit=200)
    return (2.0 / c**2) * val
    # check: static potential dPhi/deta=0 -> 0; a constant decay rate R over the
    # interval reproduces the old single-step value (2/c^2)*R*(eta_0-eta_rec);
    # a decaying potential (dPhi/deta<0) during Lambda-domination -> negative Delta T/T.


def visibility_function(z, n_e_func, H_func):
    '''
    domain: ['Cosmology']
    subdomain: ['CMB Physics']
    function: "Visibility function g(z) = |dtau/dz|*exp(-tau(z)) computed from an ionization history: dtau/dz = n_e(z)*sigma_T*c/((1+z)*H(z)) and tau(z) = integral_0^z n_e(z')*sigma_T*c/((1+z')*H(z')) dz'. Peaks sharply at decoupling."
    y_as_x: ['decoupling_redshift']
    :param z: "Redshift at which to evaluate the visibility function"
    :param n_e_func: "Callable z -> free-electron number density n_e(z) in m^-3"
    :param H_func: "Callable z -> Hubble rate H(z) in s^-1"
    :return: "Visibility function value g(z) in units of 1/redshift"
    '''
    sigma_T = const.physical_constants['Thomson cross section'][0]  # m^2

    def dtau_dz(zp):
        return n_e_func(zp) * sigma_T * c / ((1.0 + zp) * H_func(zp))

    tau_z, _ = integrate.quad(dtau_dz, 0.0, z, limit=200)
    return abs(dtau_dz(z)) * np.exp(-tau_z)
    # check: a sharp Gaussian free-electron drop near z~1090 makes g(z) peak at the
    # decoupling redshift with integral g dz ~ 1 (probability of last scattering).


def spherical_collapse_overdensity(num_points=200000):
    '''
    domain: ['Cosmology']
    subdomain: ['Structure Formation']
    function: "Linearly-extrapolated overdensity at collapse from the EdS spherical-collapse cycloid r(theta)=A(1-cos theta), t(theta)=B(theta-sin theta): integrate the nonlinear collapse (theta: 0->2pi) and the linear-theory delta_lin(t)=(3/5)(3/4)^(2/3)(theta-sin theta)^(2/3); collapse occurs at theta=2pi giving delta_c"
    y_as_x: ['press_schechter_mass_function']
    :param num_points: "Number of cycloid sample points used to march theta to collapse"
    :return: "Critical linear overdensity for collapse delta_c (dimensionless)"
    '''
    # March the parametric cycloid to the collapse point theta = 2*pi.
    # Linear-theory extrapolation of the overdensity: delta_lin(theta) =
    #   (3/5) * (3/4)^(2/3) * (theta - sin theta)^(2/3),
    # which is the leading small-theta growth of the true nonlinear delta carried
    # forward to the collapse epoch. delta_c is its value at theta = 2*pi.
    theta = np.linspace(0.0, 2.0 * np.pi, num_points)
    delta_lin = (3.0 / 5.0) * (3.0 / 4.0) ** (2.0 / 3.0) * (theta - np.sin(theta)) ** (2.0 / 3.0)
    delta_c = float(delta_lin[-1])
    return delta_c
    # check: at collapse theta=2pi, (theta-sin theta)=2pi so delta_c =
    #   (3/5)(3/4)^(2/3)(2pi)^(2/3) = (3/20)(12 pi)^(2/3) = 1.68647 (closed form).
    # at turnaround theta=pi, delta_lin = (3/5)(3/4)^(2/3) pi^(2/3) ~ 1.0624.


def harrison_zeldovich_spectrum(A_s, k, k_pivot=0.05, n_s=1.0, alpha_s=0.0):
    '''
    domain: ['Cosmology']
    subdomain: ['Structure Formation']
    function: "General primordial scalar power spectrum P(k) = A_s*(k/k_pivot)^(n_s - 1 + 0.5*alpha_s*ln(k/k_pivot)) with tilt n_s and running alpha_s; Harrison-Zeldovich scale invariance is the special case n_s=1, alpha_s=0"
    y_as_x: []
    :param A_s: "Scalar amplitude (≈ 2.1e-9)"
    :param k: "Wavenumber in Mpc^-1"
    :param k_pivot: "Pivot scale in Mpc^-1"
    :param n_s: "Scalar spectral index (Planck ≈ 0.965); n_s=1 is scale-invariant"
    :param alpha_s: "Running of the spectral index d n_s/d ln k (default 0)"
    :return: "Primordial scalar power spectrum P(k)"
    '''
    x = np.asarray(k, dtype=float) / k_pivot
    exponent = (n_s - 1.0) + 0.5 * alpha_s * np.log(x)
    return A_s * x ** exponent
    # check: n_s=1, alpha_s=0 -> P(k)=A_s for all k (Harrison-Zeldovich exact).
    # Planck n_s=0.965 at k=0.1, k_pivot=0.05 -> ratio P/A_s = 2^(-0.035) ~ 0.97603.
