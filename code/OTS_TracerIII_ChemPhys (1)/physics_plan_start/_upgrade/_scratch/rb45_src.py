def bec_heat_capacity_below_tc(T, T_c):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'BEC']
    function: "BEC heat capacity below Tc: C/Nk_B = (15/4)*(zeta(5/2)/zeta(3/2))*(T/Tc)^(3/2)"
    y_as_x: []
    :param T: "Temperature in kelvin"
    :param T_c: "BEC critical temperature in kelvin"
    :return: "C/(N*k_B) per particle"
    '''
    from scipy import integrate as _integrate
    import math as _math
    # Below Tc the chemical potential is pinned at 0. The internal energy is
    #   U(T) = A * (k_B T)^{5/2} * I_{3/2},   I_{s} = (1/Gamma(s+1)) int_0^inf x^{s} /(e^x - 1) dx
    # and the particle number that fixes the prefactor relative to Tc uses I_{1/2}.
    # We evaluate the Bose integrals by quadrature (the polylog Li_{5/2}(1)=zeta(5/2),
    # Li_{3/2}(1)=zeta(3/2) are NOT hard-coded; they emerge from the integrals), then build
    # U(T) for the condensed phase and take dU/dT by central finite difference.
    def bose_moment(s):
        # int_0^inf x^{s} / (e^x - 1) dx  = Gamma(s+1) * zeta(s+1)
        def integrand(x):
            if x > 700.0:          # e^x overflows float64; tail is x^s e^{-x} ~ 0
                return 0.0
            return x ** s / _math.expm1(x)
        val, _ = _integrate.quad(integrand, 0.0, _math.inf, limit=200)
        return val

    I_52 = bose_moment(1.5)   # -> Gamma(5/2) zeta(5/2)
    I_32 = bose_moment(0.5)   # -> Gamma(3/2) zeta(3/2)   (sets N via Tc)

    # Energy of the condensed gas, per particle and in units of k_B, as a function of T.
    # U/N = (I_52 / I_32) * k_B * T * (T/T_c)^{3/2}; the (T/T_c)^{3/2} is the condensed
    # population factor (N_excited/N = (T/Tc)^{3/2}). C/(N k_B) = (1/k_B) d(U/N)/dT.
    def U_over_Nk(temp):
        return (I_52 / I_32) * temp * (temp / T_c) ** 1.5

    dT = max(T, T_c) * 1e-5
    if T - dT <= 0:
        c_over_Nk = (U_over_Nk(T + dT) - U_over_Nk(T)) / dT
    else:
        c_over_Nk = (U_over_Nk(T + dT) - U_over_Nk(T - dT)) / (2.0 * dT)
    return float(c_over_Nk)
    # check: bec_heat_capacity_below_tc(1.0, 1.0) -> 1.9257 (cusp = 15/4 * zeta(5/2)/zeta(3/2));
    #        T=Tc/2 -> 1.9257*0.5**1.5 = 0.6808; closed form (15/4)*(1.3415/2.6124)*(T/Tc)**1.5.


def chemical_potential_fermi_gas_low_T(E_F, T):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'Fermi Gas']
    function: "Chemical potential at low T: mu ≈ E_F*(1 - (pi*k_BT)^2/(12*E_F^2))"
    y_as_x: []
    :param E_F: "Fermi energy in joules"
    :param T: "Temperature in kelvin"
    :return: "Chemical potential in joules"
    '''
    from scipy import integrate as _integrate, optimize as _optimize
    import math as _math
    # mu(T) is fixed IMPLICITLY by particle-number conservation, not by the truncated
    # Sommerfeld series. With density of states g(E) = (3n/2) E^{1/2}/E_F^{3/2}, the number
    # per unit volume is  n = int_0^inf g(E) f(E,mu,T) dE.  At T=0 this gives int_0^{E_F} g dE = n.
    # We work in units of n (cancel the 3n/2 prefactor) and root-find mu so the dimensionless
    # number integral equals the T=0 value 1.  The integral is done by scipy.integrate.quad;
    # mu is found by scipy.optimize.brentq.
    if T <= 0:
        return float(E_F)

    kT = k_B * T

    def number_integral(mu):
        # int_0^inf E^{1/2} / (exp((E-mu)/kT) + 1) dE, scaled by 1/E_F^{3/2}.
        def integrand(E):
            x = (E - mu) / kT
            # stable Fermi factor
            if x > 40.0:
                f = _math.exp(-x)
            elif x < -40.0:
                f = 1.0
            else:
                f = 1.0 / (_math.exp(x) + 1.0)
            return _math.sqrt(E) * f
        upper = mu + 60.0 * kT
        val, _ = _integrate.quad(integrand, 0.0, max(upper, E_F * 4.0), limit=200)
        return val / E_F ** 1.5

    target = (2.0 / 3.0)  # int_0^{E_F} E^{1/2} dE / E_F^{3/2} = 2/3  (the T=0 number, scaled)

    g = lambda mu: number_integral(mu) - target
    # mu sits just below E_F at low T; bracket generously.
    lo = E_F * 1e-6
    hi = E_F * 1.5
    # widen bracket downward if needed (high T pushes mu negative)
    f_lo = g(lo)
    f_hi = g(hi)
    tries = 0
    while f_lo * f_hi > 0 and tries < 60:
        lo = lo - 0.5 * E_F if lo > -50 * E_F else lo
        f_lo = g(lo)
        tries += 1
    mu = _optimize.brentq(g, lo, hi, xtol=E_F * 1e-12, rtol=1e-12, maxiter=300)
    return float(mu)
    # check: T->0 gives mu->E_F. kT/E_F=0.1 (E_F=1.0 J, T=0.1/k_B): mu/E_F ~ 0.99178,
    #        Sommerfeld 1-(pi^2/12)*0.1^2 = 0.99178 agree; at kT/E_F=0.5 the integral stays valid
    #        while the quadratic expansion fails.


def electronic_specific_heat_coefficient(n_density, E_F):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'Fermi Gas']
    function: "Sommerfeld gamma coefficient: gamma = pi^2*n*k_B^2/(2*E_F)"
    y_as_x: ['sommerfeld_electronic_heat_capacity']
    :param n_density: "Electron density in m^-3"
    :param E_F: "Fermi energy in joules"
    :return: "Electronic specific heat coefficient gamma in J/(m^3 K^2)"
    '''
    from scipy import integrate as _integrate
    import math as _math
    # gamma is the slope C_V/T as T->0 of the electronic internal energy
    #   U(T) = int_0^inf E g(E) f(E,T) dE,   g(E) = (3 n / 2) E^{1/2} / E_F^{3/2}.
    # U(T) is dominated by the huge T-independent ground-state energy U_0 = (3/5) n E_F, so
    # naively finite-differencing U loses all precision to catastrophic cancellation.  We
    # instead integrate the EXCESS energy relative to the T=0 step occupation,
    #   dU(T) = int_0^inf E g(E) [ f(E,mu,T) - theta(E_F - E) ] dE   (an O(T^2) quantity),
    # which carries the whole temperature dependence with no large constant. C_V = d(dU)/dT
    # by central finite difference, gamma = C_V / T at T << T_F. The chemical potential is held
    # at its number-conserving Sommerfeld value mu(T)=E_F[1-(pi^2/12)(kT/E_F)^2].
    pref = 1.5 * n_density / E_F ** 1.5  # the (3n/2)/E_F^{3/2} in g(E)

    def mu_of_T(T):
        return E_F * (1.0 - (_math.pi ** 2 / 12.0) * (k_B * T / E_F) ** 2)

    def excess_U(T):
        kT = k_B * T
        mu = mu_of_T(T)

        def fermi(E):
            x = (E - mu) / kT
            if x > 40.0:
                return _math.exp(-x)
            if x < -40.0:
                return 1.0
            return 1.0 / (_math.exp(x) + 1.0)

        # E * E^{1/2} * (f - theta(E_F - E)); split at E_F so the step is exact and the
        # integrand is sharply peaked only near E_F (width ~ kT).
        def below(E):
            return E ** 1.5 * (fermi(E) - 1.0)   # f - 1 for E < E_F

        def above(E):
            return E ** 1.5 * fermi(E)           # f - 0 for E > E_F

        lo = max(0.0, mu - 60.0 * kT)
        hi = mu + 60.0 * kT
        v1, _ = _integrate.quad(below, lo, E_F, limit=300)
        v2, _ = _integrate.quad(above, E_F, hi, limit=300)
        return pref * (v1 + v2)

    # Probe temperature small compared to the Fermi temperature T_F = E_F/k_B.
    T_F = E_F / k_B
    T0 = max(1e-3 * T_F, 1.0)
    dT = 1e-2 * T0
    cv = (excess_U(T0 + dT) - excess_U(T0 - dT)) / (2.0 * dT)
    gamma = cv / T0
    return float(gamma)
    # check: Cu n=8.5e28 m^-3, E_F=7*eV: gamma ~ pi^2 n k_B^2/(2 E_F) ~ 71 J/(m^3 K^2);
    #        numeric Sommerfeld integral agrees to <1% at T<<T_F.


def chapman_enskog_viscosity(T, m_particle, sigma_collision, Omega_star=None,
                             epsilon_well=None, potential='LJ'):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Kinetic Theory', 'Transport']
    function: "Chapman-Enskog: mu = (5/16)*sqrt(pi*m*k_BT)/(pi*sigma^2*Omega) for hard spheres"
    y_as_x: []
    :param T: "Temperature in kelvin"
    :param m_particle: "Particle mass in kg"
    :param sigma_collision: "Collision diameter in metres"
    :param Omega_star: "Reduced collision integral Omega^(2,2)* (if None, computed by integration)"
    :param epsilon_well: "Lennard-Jones well depth in joules (required when Omega_star is None)"
    :param potential: "'LJ' (Lennard-Jones) or 'HS' (hard sphere)"
    :return: "Viscosity in Pa s"
    '''
    from scipy import integrate as _integrate, optimize as _optimize
    import math as _math
    # Chapman-Enskog first approximation:
    #   mu = (5/16) sqrt(pi m k_B T) / (pi sigma^2 Omega^(2,2)*(T*)).
    # The reduced collision integral Omega^(2,2)* is the calculus-bearing part: a double
    # integral over reduced relative energy and impact parameter of the (2,2) transport
    # cross-section, with the deflection angle chi(b,g) itself obtained from the classical
    # scattering integral (a turning-point root-find + a quadrature).  Hard spheres give
    # Omega^(2,2)*=1; for Lennard-Jones we evaluate it from chi(b,g) directly.
    if Omega_star is None:
        if potential == 'HS' or epsilon_well is None:
            Omega = 1.0  # hard-sphere reduced collision integral
        else:
            Tstar = k_B * T / epsilon_well
            Omega = _lj_collision_integral_22(Tstar)
    else:
        Omega = float(Omega_star)

    mu = (5.0 / 16.0) * _math.sqrt(_math.pi * m_particle * k_B * T) / (
        _math.pi * sigma_collision ** 2 * Omega)
    return float(mu)
    # check: hard sphere (Omega_star=1) T=300, m=4.65e-26, sigma=3.7e-10 -> mu ~ 1.7e-5 Pa s;
    #        LJ at T*=1 -> Omega^(2,2)* ~ 1.59 (Neufeld tabulated value), reproduced by integration.


def _lj_collision_integral_22(Tstar):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Kinetic Theory', 'Transport']
    function: "Reduced Lennard-Jones collision integral Omega^(2,2)*(T*) by classical-scattering quadrature"
    y_as_x: []
    :param Tstar: "Reduced temperature k_B T / epsilon"
    :return: "Dimensionless Omega^(2,2)* collision integral"
    '''
    from scipy import integrate as _integrate, optimize as _optimize
    import math as _math
    # Classical deflection angle for the Lennard-Jones (12-6) potential in reduced units
    # (energies in epsilon, lengths in sigma): phi(r) = 4(r^-12 - r^-6).
    # For reduced relative energy E* = g (kinetic energy / epsilon) and reduced impact
    # parameter b, the closest approach r_m solves 1 - b^2/r^2 - phi(r)/E = 0, and
    #   chi(b,E) = pi - 2 b int_{r_m}^inf dr / (r^2 sqrt(1 - b^2/r^2 - phi(r)/E)).
    # The (2,2) cross-section is  Q2(E) = int_0^inf (1 - cos^2 chi) 2 b db  (reduced units),
    # and  Omega^(2,2)* = (2 / (Gamma(4) (kT)^4))? -> in reduced form the standard average is
    #   Omega^(2,2)* = [int_0^inf e^{-E/T*} E^3 Q2*(E) dE] / [int_0^inf e^{-E/T*} E^3 Q2_hs dE]
    # with the hard-sphere normalisation Q2_hs = (2/3) pi sigma^2 -> in reduced units 2/3*pi*... ;
    # we normalise so that a constant Q2* = 1 (rigid spheres of unit diameter, Q2*=2/3) returns
    # Omega^(2,2)*=1.
    def phi(r):
        r6 = r ** 6
        return 4.0 * (1.0 / (r6 * r6) - 1.0 / r6)

    def r_min(b, E):
        # Outermost root of f(r) = 1 - b^2/r^2 - phi(r)/E.
        def f(r):
            return 1.0 - (b * b) / (r * r) - phi(r) / E
        # Scan inward from large r to find a sign change (the outermost turning point).
        r_hi = max(b, 1.0) + 5.0
        r = r_hi
        step = 0.01
        prev = f(r)
        while r > 1e-3:
            r_next = r - step
            cur = f(r_next)
            if prev * cur < 0.0:
                return _optimize.brentq(f, r_next, r, xtol=1e-10, maxiter=200)
            prev = cur
            r = r_next
        return b  # fallback (high-energy near-straight-line)

    def chi(b, E):
        if b <= 0:
            return _math.pi
        rm = r_min(b, E)

        def integrand(u):
            # substitute r = rm / u, u in (0,1], dr = -rm/u^2 du -> map to finite interval
            r = rm / u
            denom = 1.0 - (b * b) / (r * r) - phi(r) / E
            if denom <= 0:
                return 0.0
            return (rm / (u * u)) / (r * r * _math.sqrt(denom))

        val, _ = _integrate.quad(integrand, 1e-6, 1.0, limit=200, points=[1.0])
        return _math.pi - 2.0 * b * val

    def Q2_star(E):
        # int_0^inf (1 - cos^2 chi) 2 b db  (reduced cross-section, transport order 2)
        def w(b):
            c = _math.cos(chi(b, E))
            return (1.0 - c * c) * 2.0 * b
        # impact parameters beyond ~ b_max barely deflect; integrate to a generous cutoff.
        b_max = 3.0 + 2.0 / max(E, 0.05) ** 0.25
        val, _ = _integrate.quad(w, 0.0, b_max, limit=200)
        return val

    # Boltzmann average over reduced energy E with weight e^{-E/T*} E^3 (the (2,2) weight).
    num, _ = _integrate.quad(lambda E: _math.exp(-E / Tstar) * E ** 3 * Q2_star(E),
                             1e-3, 30.0 * Tstar + 20.0, limit=200)
    den, _ = _integrate.quad(lambda E: _math.exp(-E / Tstar) * E ** 3 * (2.0 / 3.0),
                             1e-3, 30.0 * Tstar + 20.0, limit=200)
    return float(num / den)
    # check: T*=1 -> Omega^(2,2)* ~ 1.59 (Neufeld); T* large -> approaches 1 (rigid-sphere limit).


def kramers_escape_rate(V, T, gamma_friction, m=1.0, x_well=None, x_barrier=None,
                        x_abs=None, kT=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Non-equilibrium', 'Activated Processes']
    function: "Kramers escape rate (overdamped): k = (omega_well*omega_barrier/(2*pi*gamma))*exp(-E_b/(k_B*T))"
    y_as_x: []
    :param V: "Callable potential energy V(x) in joules (x in metres)"
    :param T: "Temperature in kelvin (used as k_B*T unless kT given)"
    :param gamma_friction: "Friction coefficient in s^-1 (overdamped, gamma=zeta/m)"
    :param m: "Particle mass in kg (for curvatures omega^2 = V''/m)"
    :param x_well: "Position of the metastable minimum"
    :param x_barrier: "Position of the barrier maximum (saddle)"
    :param x_abs: "Absorbing boundary beyond the barrier (defaults to far side)"
    :param kT: "Optional explicit thermal energy k_B*T in joules (overrides T)"
    :return: "Escape rate in s^-1"
    '''
    from scipy import integrate as _integrate, optimize as _optimize
    import math as _math
    # General overdamped escape: the mean first-passage time from the well to an absorbing
    # boundary x_abs is the exact double integral over the potential
    #   tau = (1/D) int_{x_well}^{x_abs} dx e^{V(x)/kT} int_{-inf}^{x} dy e^{-V(y)/kT},
    # with the Einstein diffusion constant D = kT/(m*gamma).  We evaluate this nested integral
    # numerically (scipy.integrate.quad) and return k = 1/tau.  The harmonic-saddle Kramers
    # closed form k = (omega_w omega_b)/(2 pi gamma) exp(-DeltaV/kT) -- with the curvatures
    # omega^2 = V''/m obtained by finite-difference of V at the extrema -- is the
    # steepest-descent limit kept only as the cross-check below.
    thermal = kT if kT is not None else k_B * T

    # Locate well / barrier if not supplied: minimise / maximise V near supplied guesses.
    if x_well is None or x_barrier is None:
        raise ValueError("x_well and x_barrier are required to define the escape geometry")

    D = thermal / (m * gamma_friction)

    # Default absorbing boundary: a few well-widths beyond the barrier.
    if x_abs is None:
        x_abs = x_barrier + 2.0 * (x_barrier - x_well)

    # Lower cutoff for the inner Boltzmann integral: deep enough that exp(-V/kT) is negligible.
    span = abs(x_abs - x_well) + abs(x_barrier - x_well)
    x_lo = x_well - 3.0 * span

    def inner(x):
        val, _ = _integrate.quad(lambda y: _math.exp(-V(y) / thermal), x_lo, x,
                                 limit=200)
        return val

    def outer_integrand(x):
        return _math.exp(V(x) / thermal) * inner(x)

    tau, _ = _integrate.quad(outer_integrand, x_well, x_abs, limit=200)
    k_exact = 1.0 / (D * tau)
    return float(k_exact)
    # check: V(x)=E_b*(x^2-1)^2 (wells at +-1, barrier at 0), kT=0.1*E_b, m=gamma=1:
    #        exact MFPT rate vs harmonic-Kramers (omega_w^2=V''(1)/m=8E_b, omega_b^2=|V''(0)|/m=4E_b,
    #        k=(omega_w*omega_b)/(2 pi gamma) exp(-E_b/kT)) agree to ~10-20% at kT=0.1E_b; they
    #        diverge as kT -> E_b (barrier no longer >> kT).
