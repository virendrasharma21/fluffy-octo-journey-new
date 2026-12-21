def kubo_formula_conductivity(current_acf, t_array, T, V, omega=0.0):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Non-equilibrium', 'Linear Response']
    function: "Kubo formula (DC conductivity): sigma = (V/(k_B*T))*integral_0^inf <J(0)*J(t)> dt"
    y_as_x: []
    :param current_acf: "Current-current autocorrelation function array <J(0).J(t)> sampled on t_array"
    :param t_array: "Time grid (s) on which current_acf is sampled, monotonically increasing"
    :param T: "Temperature in kelvin"
    :param V: "Volume in m^3"
    :param omega: "Frequency (0 for DC) in rad/s"
    :return: "Conductivity in S/m (DC for omega=0, real part of AC for omega>0)"
    '''
    acf = np.asarray(current_acf, dtype=float)
    t = np.asarray(t_array, dtype=float)
    # Real (time-)integral of the Green-Kubo correlation function, properly
    # consuming the time grid: integrate <J(0).J(t)> cos(omega t) dt by Simpson.
    integrand = acf * np.cos(omega * t)
    time_integral = float(integrate.simpson(integrand, x=t))
    return V / (k_B * T) * time_integral
    # check: C0=2.0, tau=3e-13, T=300, V=1e-27; acf=C0*exp(-t/tau) on [0,10*tau].
    #   DC integral -> C0*tau, so sigma = V*C0*tau/(k_B*T) ~ 2.9e-25 S/m.
    #   omega>0 -> Lorentzian C0*tau/(1+(omega*tau)^2) (cosine-transform of exp).


def sm_boltzmann_h_theorem(f_dist, v_min, v_max, isotropic_3d=False):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Kinetic Theory']
    function: "H-theorem: H = integral f*ln(f) dv. dH/dt <= 0 (entropy increases to equilibrium)."
    y_as_x: ['gibbs_entropy']
    :param f_dist: "Velocity distribution f(v) (callable). 1D speed/velocity density unless isotropic_3d."
    :param v_min: "Lower integration bound (m/s)"
    :param v_max: "Upper integration bound (m/s)"
    :param isotropic_3d: "If True, weight by 4*pi*v^2 for a 3D isotropic speed distribution"
    :return: "Boltzmann H functional = integral f ln(f) dv (decreases toward equilibrium)"
    """
    import math as _math

    def _integrand(v):
        fv = f_dist(v)
        if fv <= 0.0:
            return 0.0
        w = 4.0 * _math.pi * v * v if isotropic_3d else 1.0
        return w * fv * _math.log(fv)

    H, _err = integrate.quad(_integrand, v_min, v_max, limit=200)
    return float(H)
    # check: 1D Maxwellian f(v)=sqrt(m/2pi kT) exp(-m v^2/2kT) over [-inf,inf]:
    #   H = -(1/2) ln(2 pi e kT/m) (analytic). A hotter (broader) T gives lower H.


def sm_fluctuation_dissipation_classical(C_autocorr, T, t_max=np.inf):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Non-equilibrium']
    function: "FDT: chi = (1/kT)*integral <A(0)A(t)> dt"
    y_as_x: ['fluctuation_dissipation_energy']
    :param C_autocorr: "Autocorrelation function C(t)=<A(0)A(t)> (callable)"
    :param T: "Temperature in kelvin"
    :param t_max: "Upper time bound (s); np.inf for the full half-line integral"
    :return: "Static susceptibility chi = (1/kT) integral_0^t_max C(t) dt"
    """
    upper = t_max
    if not np.isfinite(upper):
        # Scale-robust half-line integral: locate the correlation's decay scale so
        # Gauss-Kronrod nodes resolve a (possibly tiny) tau rather than mis-sampling
        # a sharp exponential over a quasi-infinite interval.
        c0 = abs(C_autocorr(0.0))
        if c0 > 0.0:
            t_hi = 1.0
            while abs(C_autocorr(t_hi)) > c0 * 1e-3 and t_hi < 1e30:
                t_hi *= 2.0
            lo, hi = 0.0, t_hi
            for _ in range(60):  # bisection for the ~1/e decay point
                mid = 0.5 * (lo + hi)
                if abs(C_autocorr(mid)) > c0 / np.e:
                    lo = mid
                else:
                    hi = mid
            upper = 50.0 * hi  # integrate to many decay scales -> full half-line
        else:
            upper = 1.0
    integral_val, _err = integrate.quad(lambda t: C_autocorr(t), 0.0, upper, limit=400)
    return float(integral_val / (k_B * T))
    # check: C(t)=k_B*T*exp(-t/tau), tau=1e-3 -> integral=k_B*T*tau -> chi=tau=1e-3.


def sm_partition_harmonic(T, omega, n_max=2000):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Ensembles']
    function: "Z_QHO = 1/(2*sinh(hbar*omega/(2kT)))"
    y_as_x: ['canonical_partition_function_discrete']
    :param T: "Temperature K"
    :param omega: "Frequency rad/s"
    :param n_max: "Minimum number of vibrational levels summed (auto-extended until the geometric tail is negligible)"
    :return: "QHO partition function Z = sum_n exp(-beta*hbar*omega*(n+1/2))"
    """
    import math as _math

    beta = 1.0 / (k_B * T)
    x = beta * hbar * omega  # level spacing in units of k_B*T; ratio r = exp(-x)
    # Geometric tail r^N drops below tol at N ~ ln(tol)/ln(r) = -ln(tol)/x.
    # Auto-extend the truncation at high T (small x) so the sum actually converges
    # to the equipartition value rather than being cut off mid-series.
    n_needed = int(_math.ceil(36.0 / x)) + 1 if x > 0 else n_max
    n_top = max(n_max, n_needed)
    n = np.arange(0, n_top + 1)
    energies = hbar * omega * (n + 0.5)
    Z = float(np.sum(np.exp(-beta * energies)))
    return Z
    # check: T=300, omega=1e13 -> sum equals closed form 1/(2 sinh(hbar*omega/(2 k_B T)))
    #   to <1e-10; high-T limit Z -> k_B T/(hbar omega) (equipartition).


def sm_photon_number_density(T):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics']
    function: "n_photon = 2*zeta(3)*(kT/(hbar*c))^3/pi^2"
    y_as_x: ['cmb_photon_number_density']
    :param T: "Temperature K"
    :return: "Photon density m^-3"
    """
    import math as _math
    # n = (1/(pi^2 c^3)) integral_0^inf omega^2/(exp(hbar w/kT)-1) dw.
    # Substitute x = hbar w / kT: n = (kT/(hbar c))^3 / pi^2 * int_0^inf x^2/(e^x-1) dx.
    # Upper limit 100 captures the full Bose moment (e^-100 negligible) and avoids
    # the expm1 overflow of a literal +inf bound; integrand peaks near x~1.6.
    dimensionless, _err = integrate.quad(
        lambda x: x * x / np.expm1(x), 0.0, 100.0, limit=200
    )
    prefactor = (k_B * T / (hbar * c)) ** 3 / _math.pi ** 2
    return float(prefactor * dimensionless)
    # check: T=2.725 (CMB) -> ~4.1e8 photons/m^3. Dimensionless integral
    #   int_0^inf x^2/(e^x-1) dx = 2*zeta(3) = 2.40411 (Bose-Einstein moment).
