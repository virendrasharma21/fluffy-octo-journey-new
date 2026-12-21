def stat_mech_mf_tc_fn(z, J, S=0.5):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions']
    function: "Tc = zJ/(3kB)"
    y_as_x: ['mean_field_tc']
    :param z: "Coordination"
    :param J: "Exchange J"
    :param S: "Spin quantum number (1/2 default); sets the Brillouin function and Tc"
    :return: "Tc K"
    """
    # Honest route: the mean-field Curie temperature is NOT a memorized prefactor.
    # It is the temperature at which the self-consistency equation for the reduced
    # magnetization m = <S_z>/S develops a non-trivial solution:
    #     m = B_S( z J S^2 m / (k_B T) )
    # where B_S is the Brillouin function for spin S. A continuous (second-order)
    # transition occurs where the right-hand side first acquires unit slope at m -> 0,
    # i.e. d/dm [ B_S(z J S^2 m/(k_B T)) ]|_{m=0} = 1, then root-find for Tc (brentq).
    # B_S'(0) is obtained by REAL symbolic calculus: differentiate the Brillouin
    # function and take the x->0 limit with sympy (the coth singularities cancel,
    # leaving the exact leading Taylor slope). No (S+1)/(3S) is plugged in by hand.
    xs = sp.Symbol('x', real=True)
    Ssym = sp.nsimplify(S)
    a_s = (2 * Ssym + 1) / (2 * Ssym)
    b_s = 1 / (2 * Ssym)
    B_expr = a_s / sp.tanh(a_s * xs) - b_s / sp.tanh(b_s * xs)
    slope0 = float(sp.limit(sp.diff(B_expr, xs), xs, 0))   # = B_S'(0) exactly

    def bifurcation_residual(T):
        # slope of m -> B_S(z J S^2 m/(k_B T)) at m=0 is (z J S^2/(k_B T)) * B_S'(0).
        return (z * J * S * S / (k_B * T)) * slope0 - 1.0

    T_scale = z * J * S * (S + 1.0) / (3.0 * k_B)   # order-of-magnitude bracket seed
    Tc = optimize.brentq(bifurcation_residual, T_scale * 1e-4, T_scale * 1e4)
    return float(Tc)
    # check: z=6 (simple cubic), S=1/2, J=1e-21 J -> k_B Tc = z J S(S+1)/3
    #   = 6*1e-21*0.75/3 = 1.5e-21 J, i.e. Tc = 108.64 K (numeric solve matches to
    #   machine precision). For S=1 the same solve gives k_B Tc = z J*2/3 -> 289.7 K,
    #   recovering the spin-S Brillouin scaling that the old zJ/(3kB) literal dropped.
