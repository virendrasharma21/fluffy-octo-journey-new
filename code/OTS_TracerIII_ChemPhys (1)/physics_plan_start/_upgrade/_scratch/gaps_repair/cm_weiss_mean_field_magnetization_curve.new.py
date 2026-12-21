def cm_weiss_mean_field_magnetization_curve(T, J, g_factor, T_c, B_ext=0.0, M_s=1.0):
    '''
    domain: ['Condensed Matter Physics', 'Statistical Mechanics']
    subdomain: ['Magnetism', 'Ferromagnetism', 'Mean-Field Theory']
    function: "Spontaneous magnetization of a Weiss/Brillouin mean-field ferromagnet obtained by SOLVING the transcendental self-consistency equation m = B_J( g J mu_B (B_ext + lambda M)/(k_B T) ) rather than quoting a closed form. In reduced variables m = M/M_s and with the molecular field fixed by the Curie temperature (lambda set so that T_c = g^2 mu_B^2 J(J+1) n lambda/(3 k_B), i.e. the linear-response slope reproduces T_c), the zero-field condition becomes m = B_J( a (T_c/T) m + h ), a = 3 J/(J+1), h = g J mu_B B_ext/(k_B T). This is a nonlinear fixed-point problem solved at the given temperature with scipy.optimize.brentq (bracketed root of m - B_J(...) = 0). Below T_c the equation has two roots, the unstable m=0 and the stable physical order parameter m*; the STABLE branch is isolated by Picard iteration started from m=1 (the graphical Weiss construction, which descends monotonically onto m* and can never collapse onto the unstable m=0 fixed point) and then sharpened by a bracketed brentq on a narrow interval straddling m*. This gives the order parameter of the second-order transition: m>0 for T<T_c, m->1 as T->0, and m=0 for T>=T_c at B_ext=0. The critical exponent beta=1/2 emerges only from this numeric solve; near T_c, m ~ sqrt(3(1-T/T_c))."
    y_as_x: ['brillouin_function', 'mean_field_tc', 'mean_field_critical_exponents']
    :param T: "Temperature in kelvin (>0)"
    :param J: "Total angular momentum quantum number of the local moment"
    :param g_factor: "Lande g-factor of the moment"
    :param T_c: "Curie temperature in kelvin (sets the molecular-field strength via the linear slope)"
    :param B_ext: "External magnetic field in tesla (default 0 -> spontaneous magnetization)"
    :param M_s: "Saturation magnetization scale; the returned M is M_s*m (default 1.0 -> returns reduced m)"
    :return: "dict: m (reduced magnetization M/M_s in [0,1]), M (= M_s*m), x (self-consistent Brillouin argument)"
    '''
    import numpy as _np
    from scipy.optimize import brentq

    J = float(J)
    T = float(T)
    a = 3.0 * J / (J + 1.0)                       # linear-slope normalization fixing T_c
    h = g_factor * J * mu_B * B_ext / (k_B * T)   # reduced external-field argument

    def BJ(x):                                    # Brillouin function B_J(x)
        if abs(x) < 1e-9:
            return (J + 1.0) * x / (3.0 * J)
        c1 = (2.0 * J + 1.0) / (2.0 * J)
        c2 = 1.0 / (2.0 * J)
        return c1 / _np.tanh(c1 * x) - c2 / _np.tanh(c2 * x)

    def g_map(m):                                 # self-consistency map m -> B_J(a (T_c/T) m + h)
        return BJ(a * (T_c / T) * m + h)

    def self_consistency(m):                      # root of this in m is the equilibrium order parameter
        return m - g_map(m)

    if B_ext == 0.0 and T >= T_c:
        m_sol = 0.0                               # paramagnet: only the trivial m=0 root at/above T_c
    else:
        # Locate the STABLE physical root by Picard iteration from the saturated end m=1.
        # B_J is monotone increasing and saturating, so iterating m <- B_J(...) from m=1
        # descends monotonically onto the upper (stable) fixed point m* and never lands on the
        # unstable m=0 root -- this is exactly the graphical solution of the Weiss equation.
        m = 1.0
        for _ in range(5000):
            m_new = g_map(m)
            if abs(m_new - m) < 1e-15:
                m = m_new
                break
            m = m_new
        m_sol = min(max(m, 0.0), 1.0)

        # Sharpen with a bracketed brentq on a NARROW interval straddling m* (never reaching down
        # toward the spurious m=0 tangent, which is what makes a naive [eps, 1] bracket fail near T_c).
        if 1e-9 < m_sol < 1.0 - 1e-9:
            d = max(1e-3 * m_sol, 1e-9)
            lo = m_sol - d
            hi = min(m_sol + d, 1.0 - 1e-15)
            for _ in range(60):
                if self_consistency(lo) * self_consistency(hi) < 0.0:
                    break
                d *= 2.0
                lo = max(m_sol - d, 0.5 * m_sol)  # stay above 0.5*m* so we keep only the physical root
                hi = min(m_sol + d, 1.0 - 1e-15)
                if lo <= 0.5 * m_sol and hi >= 1.0 - 1e-15:
                    break
            if self_consistency(lo) * self_consistency(hi) < 0.0:
                m_sol = brentq(self_consistency, lo, hi, xtol=1e-15, rtol=1e-14, maxiter=300)

    x_sol = a * (T_c / T) * m_sol + h
    return {"m": float(m_sol), "M": float(M_s * m_sol), "x": float(x_sol)}
    # check: T->0 -> m->1 (M=M_s); T=T_c (B=0) -> m=0 (continuous, second order); just below T_c
    #        m ~ sqrt(3*(1-T/T_c)) so ln m vs ln(1-T/T_c) has slope beta=1/2 (mean-field).
    #        Spin-1/2 (a=1): self-consistency reduces to m = tanh((T_c/T) m); e.g. T=0.6 T_c -> m=0.90733.
