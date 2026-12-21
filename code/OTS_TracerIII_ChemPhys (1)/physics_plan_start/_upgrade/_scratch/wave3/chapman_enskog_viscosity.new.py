def chapman_enskog_viscosity(T, m_particle, sigma_collision, epsilon_well=None,
                             potential='LJ', Omega_star=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Kinetic Theory', 'Transport']
    function: "Chapman-Enskog dilute-gas viscosity mu = (5/16) sqrt(pi m k_B T)/(pi sigma^2 Omega^(2,2)*(T*)). The reduced collision integral Omega^(2,2)* is not assumed: for a Lennard-Jones potential it is computed from first principles by the classical scattering integral -- the deflection angle chi(b,E) (integral over the trajectory with the closest-approach turning point found as a root), the reduced transport cross-section Q^(2)*(E*) = 3 integral (1-cos^2 chi) b* db*, and the energy average Omega^(2,2)*(T*) = [3! T*^4]^-1 integral exp(-E*/T*) E*^3 Q^(2)* dE* (Gauss-Legendre over impact parameter and reduced energy, scipy.integrate.quad for the singular angle integral; normalized so a rigid sphere of diameter sigma gives Omega*=1). The hard-sphere closed form Omega*=1 is the cross-check."
    y_as_x: []
    :param T: "Temperature in kelvin"
    :param m_particle: "Particle mass in kg"
    :param sigma_collision: "Collision diameter (LJ sigma) in metres"
    :param epsilon_well: "LJ well depth in joules; if None the hard-sphere limit (Omega*=1) is used"
    :param potential: "'LJ' (compute Omega^(2,2)* by scattering integral) or 'HS'/'hard_sphere'"
    :param Omega_star: "Optional explicit reduced collision integral; overrides computation when given"
    :return: "Viscosity in Pa s"
    '''
    def _phi(rs):                                  # reduced LJ potential / epsilon
        inv6 = (1.0 / rs)**6
        return 4.0 * (inv6 * inv6 - inv6)

    def _dphi(rs):                                 # d phi*/d r*
        return 4.0 * (-12.0 * rs**(-13) + 6.0 * rs**(-7))

    def _turning_point(bstar, Kstar):              # largest root of 1 - (b*/r*)^2 - phi/K* = 0
        def W(rs):
            return 1.0 - (bstar / rs)**2 - _phi(rs) / Kstar
        r_hi = max(bstar, 1.2) + 3.0
        i = 0
        while W(r_hi) <= 0 and i < 80:
            r_hi *= 1.3; i += 1
        r_lo = 0.4; i = 0
        while W(r_lo) > 0 and i < 80:
            r_lo *= 0.85; i += 1
        if W(r_lo) > 0:
            return None
        return optimize.brentq(W, r_lo, r_hi, xtol=1e-13, rtol=1e-13)

    def _chi(bstar, Kstar):                        # classical deflection angle
        if bstar <= 0.0:
            return np.pi
        rm = _turning_point(bstar, Kstar)
        if rm is None:
            return 0.0
        # r* = rm/t, t in (0,1]; the (1-t)^{-1/2} turning-point singularity is absorbed by weight='alg'
        def gsmooth(t):
            if t >= 1.0:
                dWdt1 = (2.0 * bstar**2 / rm**3 - _dphi(rm) / Kstar) * (-rm)
                return (bstar / rm) * np.sqrt(1.0 / (-dWdt1))
            rs = rm / t
            W = 1.0 - (bstar / rs)**2 - _phi(rs) / Kstar
            if W <= 0:
                return 0.0
            return (bstar / rm) * np.sqrt((1.0 - t) / W)
        val, _ = integrate.quad(gsmooth, 0.0, 1.0, weight='alg', wvar=(0.0, -0.5), limit=100)
        return np.pi - 2.0 * val

    # Gauss-Legendre nodes (fixed-order: robust for the oscillatory glory/rainbow integrands)
    xb, wb = np.polynomial.legendre.leggauss(64)   # impact-parameter quadrature
    xk, wk = np.polynomial.legendre.leggauss(32)    # reduced-energy quadrature

    def _Q2star(Kstar):                            # reduced transport cross-section (=1 for HS)
        bmax = 6.0 if Kstar > 0.3 else 9.0
        b = 0.5 * bmax * (xb + 1.0)
        s = 0.0
        for bi, wi in zip(b, 0.5 * bmax * wb):
            ch = _chi(bi, Kstar)
            s += wi * (1.0 - np.cos(ch)**2) * bi
        return 3.0 * s

    def _Omega22(Tstar):                           # reduced collision integral (=1 for HS)
        Kmax = 25.0 * Tstar
        K = 0.5 * Kmax * (xk + 1.0)
        s = 0.0
        for Ki, wi in zip(K, 0.5 * Kmax * wk):
            s += wi * np.exp(-Ki / Tstar) * Ki**3 * _Q2star(Ki)
        return s / (6.0 * Tstar**4)                # 3! * T*^4 normalization

    if Omega_star is not None:
        Omega = float(Omega_star)
    elif potential in ('HS', 'hard_sphere', 'hard-sphere') or epsilon_well is None:
        Omega = 1.0                                # rigid-sphere limit
    else:
        Tstar = k_B * T / epsilon_well
        Omega = _Omega22(Tstar)

    return (5.0 / 16.0) * np.sqrt(np.pi * m_particle * k_B * T) / (np.pi * sigma_collision**2 * Omega)
    # check: N2 hard sphere T=300, m=4.65e-26, sigma=3.7e-10, Omega*=1 -> mu ~ 1.79e-5 Pa s;
    #        LJ argon T*=1 -> Omega^(2,2)* ~ 1.598 (tabulated Neufeld value 1.587, <1% classical-vs-fit gap).
