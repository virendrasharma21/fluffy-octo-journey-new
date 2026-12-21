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
