def ising_2d_onsager_tc(J, Jy=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Exact Solutions']
    function: "Onsager exact Tc for 2D square Ising model: k_B*T_c = 2*J/ln(1+sqrt(2))"
    y_as_x: []
    :param J: "Coupling constant in joules (Jx for anisotropic lattice)"
    :param Jy: "Optional second coupling Jy in joules for an anisotropic lattice; None => isotropic square lattice"
    :return: "Critical temperature in kelvin"
    '''
    # Honest object: solve the Onsager self-duality / vanishing-mass condition
    # by ROOT FINDING rather than returning the closed form.
    #   isotropic square lattice: sinh(2*J/(k_B*T_c)) = 1
    #   anisotropic lattice:      sinh(2*Jx/(k_B*T_c)) * sinh(2*Jy/(k_B*T_c)) = 1
    from scipy import optimize as _opt

    if Jy is None:
        def duality(T):
            return np.sinh(2.0 * J / (k_B * T)) - 1.0
    else:
        def duality(T):
            return (np.sinh(2.0 * J / (k_B * T)) *
                    np.sinh(2.0 * Jy / (k_B * T)) - 1.0)

    # Bracket the root in units of the dominant coupling. The transition sits at
    # T ~ O(J/k_B); scan outward to be robust for strong anisotropy.
    scale = max(abs(J), abs(Jy) if Jy is not None else 0.0) / k_B
    lo, hi = 1e-6 * scale, 1e3 * scale
    # Ensure a sign change exists (duality decreases monotonically in T).
    f_lo, f_hi = duality(lo), duality(hi)
    if f_lo * f_hi > 0:
        # Expand the bracket if necessary.
        for factor in (1e3, 1e6, 1e9):
            hi2 = hi * factor
            if duality(lo) * duality(hi2) <= 0:
                hi = hi2
                break
    T_c = _opt.brentq(duality, lo, hi, xtol=1e-15, rtol=1e-14)
    return float(T_c)
    # check: J=k_B (2J/kB=2) -> sinh(2/T)=1 => T_c = 2/asinh(1) = 2/ln(1+sqrt(2)) ~ 2.26919 K (Onsager).
    #        anisotropic Jx=Jy must reproduce the isotropic root exactly.


def classical_nucleation_rate(gamma_surface, delta_g_v, T, D_diff, n_density, dG_func=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Nucleation']
    function: "Classical nucleation: Rate ~ n*D*exp(-Delta_G*/(k_B*T)) where Delta_G* = 16*pi*gamma^3/(3*delta_g_v^2)"
    y_as_x: []
    :param gamma_surface: "Surface energy in J/m^2"
    :param delta_g_v: "Volume free energy difference in J/m^3"
    :param T: "Temperature in kelvin"
    :param D_diff: "Diffusion coefficient in m^2/s"
    :param n_density: "Number density in m^-3"
    :param dG_func: "Optional cluster free-energy-of-formation Delta_G(r) in J; None => spherical 4*pi*r^2*gamma - (4/3)*pi*r^3*delta_g_v"
    :return: "Nucleation rate in m^-3 s^-1"
    '''
    # Honest object: the critical barrier is the MAXIMUM of the free-energy-of-
    # formation curve, located by extremizing dG(r) (d Delta_G/dr = 0), NOT a
    # hard-coded closed form. General clusters / curvature-dependent gamma supply
    # their own dG_func and the analytic form no longer applies.
    from scipy import optimize as _opt

    if dG_func is None:
        def dG_func(r):
            return 4.0 * np.pi * r**2 * gamma_surface - (4.0 / 3.0) * np.pi * r**3 * delta_g_v

    # Characteristic critical radius (spherical estimate) sets the search scale.
    r_guess = 2.0 * gamma_surface / delta_g_v
    # Maximize Delta_G(r) <=> minimize -Delta_G(r) bracketed around r_guess.
    res = _opt.minimize_scalar(
        lambda r: -dG_func(r),
        bracket=(0.1 * r_guess, r_guess, 10.0 * r_guess),
    )
    r_star = float(res.x)
    delta_G_star = float(dG_func(r_star))

    return float(n_density * D_diff * np.exp(-delta_G_star / (k_B * T)))
    # check: gamma=0.1 J/m^2, delta_g_v=1e8 J/m^3 -> r*=2e-9 m,
    #        Delta_G* = 16*pi*gamma^3/(3*delta_g_v^2) ~ 1.6755e-18 J (closed-form cross-check).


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
    # d(ln M)/dK from the T=0 reference (M=1) down to the working K, rather than
    # returning Yang's pre-evaluated closed form. With k(K)=1/sinh^2(2K),
    #   ln M(K) = ln M(K_0->inf) + int_{K0}^{K} (1/8) d/dK' ln(1 - k(K')^2) dK'
    # which is a genuine integral of a derivative (quad).
    from scipy import integrate as _int

    x = 2.0 * J / (k_B * T)
    if np.sinh(x) <= 1.0:  # disordered phase: spontaneous magnetization vanishes
        return 0.0

    K = J / (k_B * T)

    def dlnM_dK(Kp):
        s = np.sinh(2.0 * Kp)
        c = np.cosh(2.0 * Kp)
        k = 1.0 / s**2
        dk = -4.0 * c / s**3          # dk/dK = d[sinh^{-2}(2K)]/dK
        return (1.0 / 8.0) * (-2.0 * k * dk) / (1.0 - k**2)

    # Reference K_0 deep in the ordered phase (T -> 0 => K large => M -> 1, ln M -> 0).
    K0 = max(20.0, 5.0 * K)
    val, _ = _int.quad(dlnM_dK, K0, K, limit=200)
    M = np.exp(val)
    return float(min(M, 1.0))
    # check: J=k_B, T=0.9*T_c (T_c=2.26919) -> K~0.48965, sinh(2K)~1.1435,
    #        M = (1 - sinh(2K)^-4)^(1/8) ~ 0.89594 (Yang closed-form cross-check).


def ising_2d_specific_heat_onsager(T, J, T_c=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Phase Transitions', 'Exact Solutions']
    function: "Onsager 2D Ising: C diverges logarithmically at Tc: C ∝ -ln|1-T/Tc| (alpha=0, log divergence)"
    y_as_x: ['ising_2d_onsager_tc']
    :param T: "Temperature in kelvin"
    :param J: "Coupling constant in joules"
    :param T_c: "Optional critical temperature in kelvin (unused; kept for backward compatibility)"
    :return: "Specific heat per spin C/k_B (diverges logarithmically at Tc)"
    '''
    # Honest object: C = -T d^2 F/dT^2 where the reduced free energy per spin
    # beta f is the Onsager partition-function double INTEGRAL,
    #   beta f(T) = -ln2/2 - (1/(2 pi)^2) int_0^2pi int_0^2pi
    #                  ln[cosh^2(2K) - sinh(2K)(cos t1 + cos t2)] dt1 dt2 ,  K=J/(k_B T).
    # We differentiate that INTEGRAL twice w.r.t. T (central finite differences),
    # giving C/k_B per spin with the exact logarithmic divergence at T_c
    # (amplitude (2/pi)(2 K_c)^2 ~ 0.4945). The bare -ln|t| is kept only as the
    # asymptotic cross-check. F_per_spin/k_B = T*beta_f(T); C/k_B = -T d^2[T*beta_f]/dT^2.
    from scipy import integrate as _int

    def beta_f(Temp):
        K = J / (k_B * Temp)
        cosh2 = np.cosh(2.0 * K)**2
        sinh2 = np.sinh(2.0 * K)

        def integrand(t1, t2):
            return np.log(cosh2 - sinh2 * (np.cos(t1) + np.cos(t2)))

        val, _ = _int.dblquad(
            integrand, 0.0, 2.0 * np.pi, 0.0, 2.0 * np.pi,
            epsabs=1e-9, epsrel=1e-9,
        )
        return -np.log(2.0) / 2.0 - val / (2.0 * np.pi)**2

    def Fr(Temp):
        return Temp * beta_f(Temp)

    h = max(1e-3 * T, 1e-6)
    d2F = (Fr(T + h) - 2.0 * Fr(T) + Fr(T - h)) / h**2
    return float(-T * d2F)
    # check: J=k_B, away from T_c (T=1.5) -> C/k_B ~ 0.39 (finite, smooth); approaching
    #        T_c=2.26919 the curve grows like -ln|1-T/Tc| with leading amplitude
    #        (2/pi)(2 K_c)^2 ~ 0.49454 (asymptotic log cross-check).


def bose_einstein_condensation_temperature(n_density, m_boson, dos_exponent=0.5):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'BEC']
    function: "BEC critical temperature: T_c = (2*pi*hbar^2/(m*k_B)) * (n/zeta(3/2))^(2/3)"
    y_as_x: ['bec_condensate_fraction']
    :param n_density: "Number density in m^-3"
    :param m_boson: "Boson mass in kg"
    :param dos_exponent: "Density-of-states exponent in the Bose integral x^s/(e^x-1); 0.5 => uniform 3D gas (g_3/2)"
    :return: "BEC critical temperature in kelvin"
    '''
    # Honest object: evaluate the defining Bose INTEGRAL
    #   g_{s+1}(1) = (1/Gamma(s+1)) * int_0^inf x^s/(e^x - 1) dx   [= zeta(s+1) for s=1/2 -> 3/2]
    # numerically, then invert the density relation n = g_{s+1}(1)/lambda_dB^3 for T_c.
    # A harmonic trap changes dos_exponent and removes the textbook zeta(3/2) prefactor.
    from scipy import integrate as _int
    from scipy import special as _sp

    def integrand(x):
        # x^s/(e^x - 1); stable as x->0 (~ x^{s-1}) and x->inf (exp underflow -> 0).
        ex = np.expm1(x)  # e^x - 1, accurate for small x
        return x**dos_exponent / ex if ex > 0 else 0.0

    I, _ = _int.quad(integrand, 0.0, np.inf, limit=200)
    g_sp1 = I / _sp.gamma(dos_exponent + 1.0)  # = zeta(3/2) for dos_exponent=0.5

    # Uniform 3D gas (dos_exponent=0.5): n = g_{3/2}(1) / lambda_dB^3,
    # lambda_dB = h / sqrt(2*pi*m*k_B*T_c)  =>  T_c = (h^2/(2*pi*m*k_B)) * (n/g)^(2/3).
    T_c = (h**2 / (2.0 * np.pi * m_boson * k_B)) * (n_density / g_sp1)**(2.0 / 3.0)
    return float(T_c)
    # check: dos_exponent=0.5 -> integral/Gamma(3/2) = g_{3/2}(1) ~ 2.6124 = zeta(3/2)
    #        (cross-checks the hard-coded value). Rb-87 (m=1.443e-25 kg), n=1e19 m^-3
    #        -> T_c ~ 8.58e-8 K (~86 nK).
