def cm_weiss_mean_field_magnetization_curve(T, J, g_factor, T_c, B_ext=0.0, M_s=1.0):
    '''
    domain: ['Condensed Matter Physics', 'Statistical Mechanics']
    subdomain: ['Magnetism', 'Ferromagnetism', 'Mean-Field Theory']
    function: "Spontaneous magnetization of a Weiss/Brillouin mean-field ferromagnet obtained by SOLVING the transcendental self-consistency equation m = B_J( g J mu_B (B_ext + lambda M)/(k_B T) ) rather than quoting a closed form. In reduced variables m = M/M_s and with the molecular field fixed by the Curie temperature (lambda set so that T_c = g^2 mu_B^2 J(J+1) n lambda/(3 k_B), i.e. the linear-response slope reproduces T_c), the zero-field condition becomes m = B_J( a (T_c/T) m + h ), a = 3 J/(J+1), h = g J mu_B B_ext/(k_B T). This is a nonlinear fixed-point problem solved at the given temperature with scipy.optimize.brentq (bracketed root of m - B_J(...) = 0), giving the order parameter of the second-order transition: m>0 for T<T_c, m->1 as T->0, and m=0 for T>=T_c at B_ext=0. The critical exponent beta=1/2 emerges only from this numeric solve."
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
    a = 3.0 * J / (J + 1.0)                       # linear-slope normalization fixing T_c
    h = g_factor * J * mu_B * B_ext / (k_B * T)   # reduced external-field argument

    def BJ(x):                                    # Brillouin function B_J(x) (use oracle's if present)
        if abs(x) < 1e-9:
            return (J + 1.0) * x / (3.0 * J)
        c1 = (2.0 * J + 1.0) / (2.0 * J)
        c2 = 1.0 / (2.0 * J)
        return c1 / _np.tanh(c1 * x) - c2 / _np.tanh(c2 * x)

    def self_consistency(m):                      # root of this in m gives the equilibrium order parameter
        x = a * (T_c / T) * m + h
        return m - BJ(x)

    if B_ext == 0.0 and T >= T_c:
        m_sol = 0.0                               # paramagnet: only the m=0 root above T_c
    else:
        # The nontrivial root lies in (0,1]; bracket just above 0 to avoid the trivial m=0 fixed point.
        lo, hi = 1e-7, 1.0 - 1e-12
        flo, fhi = self_consistency(lo), self_consistency(hi)
        if flo * fhi > 0.0:
            # No sign change in (0,1) (e.g. tiny field just below T_c): fall back to fixed-point iteration.
            m_sol = 1e-3
            for _ in range(500):
                m_new = BJ(a * (T_c / T) * m_sol + h)
                if abs(m_new - m_sol) < 1e-14:
                    break
                m_sol = m_new
        else:
            m_sol = brentq(self_consistency, lo, hi, xtol=1e-14, rtol=1e-14, maxiter=300)

    x_sol = a * (T_c / T) * m_sol + h
    return {"m": float(m_sol), "M": float(M_s * m_sol), "x": float(x_sol)}
    # check: T->0 -> m->1 (M=M_s); T=T_c (B=0) -> m=0 (continuous, second order); just below T_c
    #        m ~ sqrt(3*(T_c-T)/T_c)*... so ln m vs ln(1-T/T_c) has slope beta=1/2 (mean-field).
    #        Linearizing at B=0 reproduces T_c = mean_field slope (a*(J+1)/(3J)=1 at T=T_c).
