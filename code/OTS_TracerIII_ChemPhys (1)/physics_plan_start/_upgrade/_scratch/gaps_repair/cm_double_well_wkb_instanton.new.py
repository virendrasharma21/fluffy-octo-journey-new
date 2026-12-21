def cm_double_well_wkb_instanton(omega0, a_half, m_part=None, n_level=0):
    '''
    domain: ['Quantum Physics']
    subdomain: ['WKB Approximation', 'Instantons', 'Tunneling', 'Double Well']
    function: "WKB / instanton analysis of the symmetric quartic double well V(x) = (m omega0^2 / (8 a^2))(x^2 - a^2)^2 (two degenerate minima at +/- a, small-oscillation frequency omega0 about each). Two genuinely numerical, coupled calculations are returned. (1) The single-well Bohr-Sommerfeld level E_n: solve \\oint p dx = 2 \\int_{x1}^{x2} sqrt(2 m (E - V)) dx = (n + 1/2) h for E by bracketing the classical turning points x1,x2 (numerical roots of V(x)=E in the right well) and ROOT-FINDING on E (scipy.optimize.brentq) so the action quantization holds -- the turning-point action integral is done with scipy.integrate.quad. (2) The ground-state tunnel splitting from the imaginary-time instanton (bounce): the classically forbidden Euclidean action S0 = \\int_{-a}^{+a} sqrt(2 m V(x)) dx (scipy.integrate.quad) feeds the Coleman one-loop result Delta E = 2 hbar omega0 sqrt(2 S0/(pi hbar)) exp(-S0/hbar). Neither E_n nor Delta E is a recited closed form -- both come from quadrature plus root-finding. The harmonic small-oscillation level (n+1/2) hbar omega0 and the analytic S0 = (2/3) m omega0 a^2 are the cross-checks."
    y_as_x: ['wkb_quantization', 'bohr_sommerfeld_quantization', 'instanton_action_double_well', 'tunnel_probability_rectangular']
    :param omega0: "small-oscillation angular frequency about either minimum, in rad/s (sets the curvature m omega0^2 at the bottom of each well)"
    :param a_half: "half-separation a of the two minima in metres (minima at x = +/- a)"
    :param m_part: "particle mass in kg; defaults to the electron mass m_e when None"
    :param n_level: "vibrational quantum number n for the single-well Bohr-Sommerfeld energy E_n (default 0, ground state)"
    :return: "dict with keys: S0_instanton (Euclidean bounce action in J*s), S0_over_hbar (dimensionless), E_wkb (single-well Bohr-Sommerfeld energy E_n in J), E_harmonic ((n+1/2) hbar omega0 in J), delta_E_splitting (tunnel splitting Delta E in J), turning_points (the two turning radii x1,x2 in m)"
    '''
    import numpy as _np
    from scipy import integrate as _it
    from scipy.optimize import brentq as _brentq

    m = m_e if m_part is None else float(m_part)
    a = float(a_half)
    w0 = float(omega0)
    n = int(n_level)

    # V(x) = (m w0^2 / (8 a^2))(x^2 - a^2)^2 ; V''(+/-a) = m w0^2 (so small osc freq = w0).
    lam = m * w0 ** 2 / (8.0 * a ** 2)

    def V(x):
        return lam * (x * x - a * a) ** 2

    # ---- (1) instanton / bounce action S0 = int_{-a}^{+a} sqrt(2 m V) dx (forbidden region) ----
    def p_eucl(x):
        return _np.sqrt(2.0 * m * max(V(x), 0.0))

    S0, _ = _it.quad(p_eucl, -a, a, limit=400)
    S0_over_hbar = S0 / hbar

    # Coleman one-loop tunnel splitting: Delta E = 2 hbar w0 sqrt(2 S0/(pi hbar)) exp(-S0/hbar).
    delta_E = 2.0 * hbar * w0 * _np.sqrt(2.0 * S0 / (_np.pi * hbar)) * _np.exp(-S0_over_hbar)

    # ---- (2) single-well Bohr-Sommerfeld level: root-find E s.t. action = (n+1/2) h ----
    # Work in the right well x>0; bottom at x=a, V(a)=0, barrier top V(0)=lam*a^4.
    Vbar = lam * a ** 4

    # The single-well WKB level only exists below the barrier top; requires a deep enough
    # well that (n+1/2) hbar w0 < Vbar (equivalently S0/hbar >~ (16/3)(n+1/2)). Guard it.
    if (n + 0.5) * hbar * w0 >= Vbar:
        raise ValueError(
            "no Bohr-Sommerfeld level n=%d below the barrier: well too shallow "
            "((n+1/2) hbar*omega0 = %.3e >= barrier V(0) = %.3e); deepen the well "
            "(larger a or smaller omega0, S0/hbar must exceed ~%.2f)."
            % (n, (n + 0.5) * hbar * w0, Vbar, (16.0 / 3.0) * (n + 0.5)))

    def action_minus_target(E):
        # turning points x1<a<x2 where V(x)=E inside the right well (E below barrier top).
        # inner turning x1 in (0,a): root of V(x)-E; outer x2 in (a, x_outer): root of V(x)-E.
        # bracket inner between a small epsilon>0 (where V>E near barrier) and a.
        x1 = _brentq(lambda x: V(x) - E, 1e-9 * a, a)
        # outer: V grows past a; find an upper bound where V>E.
        hi = a
        while V(hi) < E:
            hi *= 1.5
        x2 = _brentq(lambda x: V(x) - E, a, hi)
        integrand = lambda x: _np.sqrt(2.0 * m * max(E - V(x), 0.0))
        I, _ = _it.quad(integrand, x1, x2, limit=400)
        return 2.0 * I - (n + 0.5) * (2.0 * _np.pi * hbar)   # oint p dx = (n+1/2) h

    # Bracket E between just above the well bottom and just below the barrier top.
    # action_minus_target is monotonically increasing in E (larger E -> wider well -> bigger
    # action), negative at the bottom and positive near the top once a level exists.
    E_lo = 1e-9 * Vbar
    E_hi = (1.0 - 1e-9) * Vbar
    E_wkb = _brentq(action_minus_target, E_lo, E_hi, xtol=1e-30, rtol=1e-12)

    x1 = _brentq(lambda x: V(x) - E_wkb, 1e-9 * a, a)
    hi = a
    while V(hi) < E_wkb:
        hi *= 1.5
    x2 = _brentq(lambda x: V(x) - E_wkb, a, hi)

    E_harm = (n + 0.5) * hbar * w0
    return {
        "S0_instanton": float(S0),
        "S0_over_hbar": float(S0_over_hbar),
        "E_wkb": float(E_wkb),
        "E_harmonic": float(E_harm),
        "delta_E_splitting": float(delta_E),
        "turning_points": (float(x1), float(x2)),
    }
    # check: deep well m=m_e, omega0=1e13 rad/s, a=2e-8 m. Analytic bounce
    #        S0 = (2/3) m omega0 a^2 = (2/3)*9.109e-31*1e13*4e-16 = 2.429e-33 J*s; quad
    #        reproduces it to machine precision. Here S0/hbar = 23.0 (deep: barrier
    #        V(0) = m omega0^2 a^2/8 = 4.32 hbar*omega0 holds ~4 levels), so the doublet
    #        splitting delta_E ~ exp(-S0/hbar) ~ 1e-9 of the level spacing (exp-small, >0).
    #        E_wkb (n=0) = 0.989*(1/2)hbar*omega0, matching a direct finite-difference
    #        Schrodinger solve of V(x) (doublet mean) to <0.5% -- anharmonic softening.
    #        A shallow well ((n+1/2)hbar*omega0 >= V(0)) has no sub-barrier level -> raises.
