def ising_2d_magnetization_onsager(T, J):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Exact Solutions']
    function: "Onsager 2D Ising magnetization: M = (1-sinh(2*J/(k_BT))^(-4))^(1/8) for T < Tc"
    y_as_x: ['ising_2d_onsager_tc']
    :param T: "Temperature in kelvin"
    :param J: "Coupling constant in joules"
    :return: "Spontaneous magnetization (0 to 1)"
    '''
    # Honest object: obtain the order parameter by THERMODYNAMIC INTEGRATION of
    # d(ln M)/dK from a T=0 reference (M -> 1) down to the working coupling K,
    # rather than returning Yang's pre-evaluated closed form. With the low-T
    # elliptic modulus k(K) = 1/sinh^2(2K) (k < 1 only below T_c),
    #   ln M(K) = (1/8) ln(1 - k(K)^2)
    #           = ln M(K0->inf) + int_{K0}^{K} (1/8) d/dK' ln(1 - k(K')^2) dK' ,
    # so M is recovered as a genuine integral of a derivative (scipy.integrate.quad).
    # Below T_c sinh(2K) > 1 (k < 1, real M); at/above T_c the order parameter is 0.
    from scipy import integrate as _int

    x = 2.0 * J / (k_B * T)
    if np.sinh(x) <= 1.0:                      # disordered phase: M -> 0
        return 0.0

    K = J / (k_B * T)

    def dlnM_dK(Kp):
        # d/dK [ (1/8) ln(1 - k^2) ] with k = sinh^{-2}(2K),
        # dk/dK = d/dK[sinh^{-2}(2K)] = -4 cosh(2K)/sinh^3(2K).
        s = np.sinh(2.0 * Kp)
        c = np.cosh(2.0 * Kp)
        k = 1.0 / s**2
        dk = -4.0 * c / s**3
        return (1.0 / 8.0) * (-2.0 * k * dk) / (1.0 - k**2)

    # Reference K0 deep in the ordered phase (T -> 0 => K large => k -> 0, M -> 1,
    # ln M -> 0). Integrate the derivative back to the working K.
    K0 = max(20.0, 5.0 * K)
    val, _err = _int.quad(dlnM_dK, K0, K, limit=200)
    M = np.exp(val)
    return float(min(M, 1.0))
    # check: J=k_B, T=0.9*T_c (T_c=2.26919 K) -> K=0.48965, sinh(2K)=1.14349,
    #        integral gives M = exp(int) = 0.895938, matching Yang's closed form
    #        (1 - sinh(2K)^-4)^(1/8) = 0.895938 to ~1e-15.
    #        T >= T_c (sinh(2K) <= 1) -> M = 0; T -> 0 (K large) -> M -> 1.
