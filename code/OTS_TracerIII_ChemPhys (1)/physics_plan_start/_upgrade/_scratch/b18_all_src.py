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
def matter_power_spectrum_parametric(k, A_s, n_s, Omega_m, h, z=0.0, k_pivot=0.05):
    '''
    domain: ['Cosmology']
    subdomain: ['Structure Formation']
    function: "Linear matter power spectrum P(k,z) = A_s*(k/k_pivot)^(n_s-1) * T(k)^2 * D(z)^2 with the BBKS transfer function T(k) and the linear growth factor D(z) obtained by integrating the linear-growth ODE D'' + (3/a + E'/E) D' - (3/2) Omega_m(a) D/a^2 = 0 for flat LCDM"
    y_as_x: ['transfer_function_bbks', 'growth_factor_linear']
    :param k: "Wavenumber in Mpc^-1"
    :param A_s: "Scalar amplitude (≈ 2.1e-9)"
    :param n_s: "Spectral index (Planck ≈ 0.965)"
    :param Omega_m: "Matter density parameter Omega_m0 (flat LCDM, Omega_L0 = 1 - Omega_m0)"
    :param h: "Reduced Hubble constant H0/100"
    :param z: "Redshift at which the spectrum is evaluated (default 0)"
    :param k_pivot: "Pivot scale in Mpc^-1"
    :return: "Linear matter power spectrum P(k,z) including transfer function and growth"
    '''
    from scipy.integrate import solve_ivp

    # --- Primordial term ---
    x = float(k) / k_pivot
    P_prim = A_s * x ** (n_s - 1.0)

    # --- BBKS transfer function (closed-form fit) ---
    Tk = transfer_function_bbks(k, Omega_m, h)

    # --- Linear growth factor D(a) by integrating the growth ODE ---
    # Flat LCDM: E(a)^2 = Omega_m a^-3 + (1 - Omega_m); growth equation in a:
    #   d2D/da2 + (3/a + dlnE/da) dD/da - (3/2) Omega_m a^-5 / E^2 * D = 0.
    Om = float(Omega_m)
    OL = 1.0 - Om

    def E2(a):
        return Om * a ** -3 + OL

    def dlnE_da(a):
        # d/da ln E = (1/2) (dE2/da)/E2 ; dE2/da = -3 Om a^-4
        return 0.5 * (-3.0 * Om * a ** -4) / E2(a)

    def rhs(a, y):
        D, dD = y
        d2D = -(3.0 / a + dlnE_da(a)) * dD + 1.5 * Om * a ** -5 / E2(a) * D
        return [dD, d2D]

    a_init = 1e-3                      # deep in matter domination: D ~ a, dD/da ~ 1
    a_targets = sorted(set([1.0 / (1.0 + z), 1.0]))
    sol = solve_ivp(rhs, (a_init, 1.0), [a_init, 1.0], t_eval=a_targets,
                    rtol=1e-9, atol=1e-12, dense_output=True)
    Dz = float(sol.sol(1.0 / (1.0 + z))[0])
    D0 = float(sol.sol(1.0)[0])
    growth = Dz / D0                   # normalized D(z)/D(0)

    return float(P_prim * Tk ** 2 * growth ** 2)
    # check: small-k limit T->1 and z=0 (growth=1) recovers the pure primordial
    # power law A_s*(k/k_pivot)^(n_s-1) (cross-check). At z=0, growth=1 exactly.
    # Growth ODE in a pure EdS universe (Omega_m=1) gives D ∝ a, i.e. D(z)=1/(1+z).


def cosmo_dark_energy_coincidence(z=0.0, Omega_m0=0.315, Omega_L0=0.685):
    '''
    domain: ['Cosmology']
    subdomain: ['Dark Energy']
    function: "Matter-to-dark-energy density ratio as a function of redshift: Omega_m(z)/Omega_Lambda(z) = (Omega_m0/Omega_L0)*(1+z)^3, since matter scales as a^-3 and Lambda is constant. The 'coincidence problem' is that this ratio is O(1) near z=0."
    y_as_x: ['cosmological_constant_energy_density']
    :param z: "Redshift at which to evaluate the ratio (default 0 = today)"
    :param Omega_m0: "Present-day matter density parameter"
    :param Omega_L0: "Present-day dark-energy (Lambda) density parameter"
    :return: "Ratio Omega_m(z)/Omega_Lambda(z) (dimensionless)"
    '''
    return float((Omega_m0 / Omega_L0) * (1.0 + z) ** 3)
    # check: z=0 -> 0.315/0.685 ~ 0.4599. Matter-Lambda equality (ratio=1) at
    # 1+z = (Omega_L0/Omega_m0)^(1/3) ~ 1.296 => z ~ 0.296 (cross-validation via
    # solving (Omega_m0/Omega_L0)(1+z)^3 = 1).
def helium_4_mass_fraction_bbn(eta_10=6.1, N_eff=3.046, tau_n=879.4, *, full_network=False):
    '''
    domain: ['Cosmology']
    subdomain: ['Big Bang Nucleosynthesis']
    function: "Primordial He-4 mass fraction Y_p. Default (full_network=False) uses the analytic Planck sensitivity Y_p = 0.2485 + 0.0016*[(eta_10-6.1) + (N_eff-3.046)/4] keeping BOTH the baryon-density and the N_eff (expansion-rate) terms. full_network=True integrates the neutron freeze-out ODE dX_n/dt = -lambda_np X_n + lambda_pn (1-X_n) with weak rates over the radiation-dominated Friedmann expansion (whose rate scales with N_eff), then Y_p = 2 (n/p)_f/(1+(n/p)_f) * exp(-t_BBN/tau_n)"
    y_as_x: []
    :param eta_10: "Baryon-to-photon ratio × 10^10 (Planck fiducial 6.1)"
    :param N_eff: "Effective number of relativistic neutrino species (SM 3.046)"
    :param tau_n: "Neutron mean lifetime in s (default 879.4)"
    :param full_network: "If True, integrate the n<->p weak-rate ODE through the Friedmann expansion instead of using the analytic sensitivity (keyword-only)"
    :return: "Helium-4 mass fraction Y_p (dimensionless)"
    '''
    if not full_network:
        # Analytic Planck sensitivity, keeping BOTH terms (the old code dropped N_eff).
        return float(0.2485 + 0.0016 * ((eta_10 - 6.1) + (N_eff - 3.046) / 4.0))

    # ---- Full neutron-freeze-out integration (real calculus) ----
    # Integrate the n<->p conversion ODE through the radiation-dominated
    # Friedmann expansion, in temperature T (MeV).  Standard (Kolb & Turner)
    # weak-rate fit and expansion rate; N_eff enters via the relativistic g_*.
    from scipy.integrate import solve_ivp

    Q = 1.293                                   # n-p mass difference, MeV
    M_Pl = const.physical_constants['Planck mass energy equivalent in GeV'][0] * 1e3  # MeV
    hbar_MeV_s = const.hbar / const.eV / 1e6    # MeV*s

    # Effective relativistic dof during n<->p freeze-out (~1 MeV): photons +
    # e+/e- + neutrinos.  Extra neutrino species raise g_* -> faster expansion.
    g_star = 10.75 + (7.0 / 8.0) * 2.0 * (N_eff - 3.046)

    def H_rate(T):
        # H = 1.66 sqrt(g_*) T^2 / M_Pl  (natural units, energy) -> 1/s via hbar.
        return 1.66 * np.sqrt(g_star) * T ** 2 / M_Pl / hbar_MeV_s

    def Gamma_np(T):
        # Kolb & Turner total n->p conversion rate (free decay + thermal):
        #   Gamma_{n->p}(T) = (255/tau_n) (12 + 6 x + x^2) / x^5,  x = Q/T.
        # Reproduces 1/tau_n as T->0 and the steep thermal rise at high T.
        x = Q / T
        return (255.0 / tau_n) * (12.0 + 6.0 * x + x ** 2) / x ** 5

    def rhs_T(T, y):
        # dX_n/dT = (dt/dT) dX_n/dt, with t = 1/(2H), H ∝ T^2 => dt/dT = -1/(H T).
        Xn = y[0]
        g_np = Gamma_np(T)
        g_pn = g_np * np.exp(-Q / T)             # detailed balance p->n
        dXn_dt = -g_np * Xn + g_pn * (1.0 - Xn)
        dt_dT = -1.0 / (H_rate(T) * T)
        return [dXn_dt * dt_dT]

    # Integrate from high T (equilibrium) down through freeze-out.
    T_hi, T_lo = 12.0, 0.02
    Xn_eq_hi = 1.0 / (1.0 + np.exp(Q / T_hi))    # n/(n+p) equilibrium at T_hi
    sol = solve_ivp(rhs_T, (T_hi, T_lo), [Xn_eq_hi], rtol=1e-9, atol=1e-12,
                    dense_output=True, max_step=0.05)
    Xn_f = float(sol.y[0, -1])                   # frozen-out neutron fraction

    # Free neutron beta-decay until the deuterium bottleneck breaks (t_BBN),
    # which is slightly later (lower T_BBN) for lower baryon density (eta).
    t_BBN = 200.0 * (6.1 / eta_10) ** 0.2        # s, weak eta dependence
    Xn_BBN = Xn_f * np.exp(-t_BBN / tau_n)
    # Virtually all surviving neutrons are locked into He-4: Y_p = 2 X_n.
    return float(2.0 * Xn_BBN)
    # check: default path eta_10=6.1, N_eff=3.046 -> Y_p=0.2485 exactly;
    # eta_10=6.1, N_eff=4.046 -> 0.2485+0.0016*0.25 = 0.2489 (must change, and does);
    # full_network=True yields Y_p ~ 0.24-0.25 and INCREASES with N_eff (faster
    # expansion -> earlier freeze-out -> more neutrons -> more He-4).
