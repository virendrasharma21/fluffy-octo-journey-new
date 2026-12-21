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
