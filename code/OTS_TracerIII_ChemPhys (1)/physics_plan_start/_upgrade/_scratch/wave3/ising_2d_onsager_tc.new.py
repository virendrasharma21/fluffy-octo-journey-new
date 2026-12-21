def ising_2d_onsager_tc(J, Jy=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Exact Solutions']
    function: "Onsager exact Tc for 2D square Ising model: k_B*T_c = 2*J/ln(1+sqrt(2))"
    y_as_x: []
    :param J: "Coupling constant (x-direction if anisotropic) in joules"
    :param Jy: "Optional y-direction coupling in joules; if None the lattice is isotropic (Jy=J)"
    :return: "Critical temperature in kelvin"
    '''
    # The 2D Ising critical temperature is the solution of the Onsager self-duality
    # condition, NOT a memorised constant.  For the square lattice with couplings
    # J (x) and Jy (y), with K = J/(k_B T), criticality is fixed by
    #     sinh(2*Kx) * sinh(2*Ky) = 1.
    # We solve this transcendental equation for T_c by root finding (Brent's method).
    Jx = J
    if Jy is None:
        Jy = J

    def duality(T):
        # K_i = J_i/(k_B T); the condition is sinh(2 Kx) sinh(2 Ky) - 1 = 0.
        Kx = Jx / (k_B * T)
        Ky = Jy / (k_B * T)
        # Guard the small-T limit where sinh overflows: the product is then huge & positive.
        if 2.0 * Kx > 350.0 or 2.0 * Ky > 350.0:
            return 1.0e300
        return np.sinh(2.0 * Kx) * np.sinh(2.0 * Ky) - 1.0

    # Bracket the root. sinh(2K) sinh(2K') diverges as T->0 (duality>0) and ->0 as
    # T->inf (duality->-1), so a sign change exists on (T_lo, T_hi). Scale the bracket
    # by the natural energy scale sqrt(Jx*Jy)/k_B.
    T_scale = np.sqrt(abs(Jx * Jy)) / k_B
    T_lo = 1e-6 * T_scale
    T_hi = 1e3 * T_scale
    while duality(T_lo) <= 0.0:        # ensure positive at the low end
        T_lo *= 0.1
    while duality(T_hi) >= 0.0:        # ensure negative at the high end
        T_hi *= 10.0
    T_c = optimize.brentq(duality, T_lo, T_hi, xtol=1e-15, rtol=1e-14)

    # check: isotropic Onsager closed form k_B*T_c = 2*J/ln(1+sqrt(2)).
    # For J=k_B (2J/k_B=2): T_c = 2/ln(1+sqrt(2)) ~= 2.2692 K. Anisotropic Kx=Ky
    # reproduces this; e.g. Jy=J recovers the isotropic root.
    return float(T_c)
