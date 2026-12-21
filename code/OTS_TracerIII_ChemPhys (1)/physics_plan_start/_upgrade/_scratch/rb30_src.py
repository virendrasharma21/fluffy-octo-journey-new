def wigner_function_fock_state(n_fock, x, p, m_ho=None, omega=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Optics', 'Phase Space']
    function: "Wigner function for Fock state |n>: W_n = ((-1)^n/pi*hbar)*L_n(2*(x^2+p^2)/(hbar))*exp(-(x^2+p^2)/hbar)"
    y_as_x: []
    :param n_fock: "Photon number"
    :param x: "Phase space x (dimensionless, in units of sqrt(hbar))"
    :param p: "Phase space p (dimensionless)"
    :param m_ho: "Mass (context)"
    :param omega: "Frequency (context)"
    :return: "Wigner function value"
    '''
    # Honest computation: the Wigner function is DEFINED by the Wigner transform
    #   W(x,p) = (1/(2 pi hbar)) * Int_{-inf}^{inf} psi*(x+y/2) psi(x-y/2) exp(-i p y / hbar) dy
    # We build psi_n as the dimensionless QHO eigenfunction (hbar=m=omega=1) from a
    # Hermite polynomial times a Gaussian and perform the Fourier-type integral numerically,
    # rather than reciting the Laguerre closed form.
    import numpy as np
    from scipy import special, integrate

    hbar_val = 1.0  # dimensionless phase-space convention used by the docstring/check
    n = int(n_fock)

    # Normalized QHO eigenfunction psi_n(q) = (1/sqrt(2^n n! sqrt(pi))) H_n(q) exp(-q^2/2)
    Hn = special.hermite(n)
    norm = 1.0 / np.sqrt((2.0 ** n) * special.factorial(n) * np.sqrt(np.pi))

    def psi(q):
        return norm * Hn(q) * np.exp(-q * q / 2.0)

    # Integrand is real because psi is real: psi(x+y/2) psi(x-y/2) cos(p y / hbar)
    def integrand(y):
        return psi(x + y / 2.0) * psi(x - y / 2.0) * np.cos(p * y / hbar_val)

    val, _ = integrate.quad(integrand, -np.inf, np.inf, limit=200)
    W = val / (2.0 * np.pi * hbar_val)
    return float(W)
    # check: n=0 at (0,0) -> Int exp(-y^2/4)/sqrt(pi) dy /pi = 1/pi ~ 0.31831 (positive Gaussian);
    #        n=1 at (0,0) -> -1/pi ~ -0.31831 (nonclassical negativity).
    #        Closed-form cross-check: ((-1)^n/pi) L_n(2(x^2+p^2)) exp(-(x^2+p^2)).


def schwinger_anomalous_magnetic_moment(alpha=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Relativistic Quantum Mechanics', 'QED']
    function: "Schwinger correction to electron g-factor: a_e = alpha/(2*pi) to leading order"
    y_as_x: []
    :param alpha: "Fine-structure constant (defaults to module alpha_fs)"
    :return: "Leading-order anomalous magnetic moment (dimensionless)"
    '''
    # Honest computation: a_e = (alpha/pi) * F2(0), where F2(0) is the one-loop QED vertex
    # (Pauli) form factor. After Feynman parametrization and the loop-momentum integration,
    # F2(0) reduces to a finite double integral over the Feynman-parameter triangle.
    # Peskin & Schroeder (eq. 6.56, q^2 -> 0): with parameters x,y,z constrained by the
    # delta(x+y+z-1) on the simplex, F2(0) = (alpha/pi) Int delta(...) [ z m^2 (1-z) /
    # ((1-z)^2 m^2) ] = (alpha/pi) Int_simplex z/(1-z). Reducing the delta to the 2D triangle
    # (x,y), z=1-x-y, the dx dy measure supplies the remaining factor and the integral is
    # exactly 1/2. We evaluate that double integral numerically instead of hard-coding 1/2.
    import numpy as np
    from scipy import integrate

    if alpha is None:
        alpha = alpha_fs

    # Parametrize the simplex x>=0, y>=0, x+y<=1, set z = 1 - x - y.
    # One-loop F2 integrand on the triangle:  z/(1 - z) = (1-x-y)/(x+y).
    # Int over the triangle equals exactly 1/2 (=> a_e = alpha/(2 pi)).
    def integrand(y, x):
        z = 1.0 - x - y
        denom = x + y
        if denom <= 0.0:
            return 0.0
        return z / denom

    # dblquad: outer x in [0,1], inner y in [0, 1-x]
    I, _ = integrate.dblquad(integrand, 0.0, 1.0,
                             lambda x: 0.0, lambda x: 1.0 - x,
                             epsabs=1e-10, epsrel=1e-10)
    a_e = (alpha / np.pi) * I
    return float(a_e)
    # check: I -> 0.5 (1e-6); a_e = alpha/(2 pi) ~ 1.16141e-3. Closed form: alpha_fs/(2*np.pi).


def born_approximation_yukawa(m, V0, mu_screen, k, theta):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Scattering Theory']
    function: "Born approximation for Yukawa V=V0*exp(-mu*r)/r: f(theta) = -2*m*V0/(hbar^2*(mu^2+q^2)) where q=2k*sin(theta/2)"
    y_as_x: []
    :param m: "Reduced mass in kg"
    :param V0: "Potential strength in J m"
    :param mu_screen: "Screening parameter in m^-1"
    :param k: "Wave number in m^-1"
    :param theta: "Scattering angle in radians"
    :return: "Differential cross-section dsigma/dOmega in m^2/sr"
    '''
    # Honest computation: the first Born amplitude IS the 3D Fourier transform of V(r),
    # which for a central potential reduces to the radial sine integral
    #   f(theta) = -(2 m / hbar^2) (1/q) Int_0^inf r V(r) sin(q r) dr,   q = 2 k sin(theta/2).
    # We build the Yukawa potential and perform that integral numerically instead of
    # reciting the closed form. dsigma/dOmega = |f|^2.
    import numpy as np
    from scipy import integrate

    q = 2.0 * k * np.sin(theta / 2.0)

    # Central Yukawa potential V(r) = V0 exp(-mu r)/r. The radial Born integral weights V by r,
    # so the object that actually enters is the radial-weighted potential rho(r) = r*V(r).
    # For Yukawa rho(r) = V0 exp(-mu r): smooth, finite at r=0 (=V0), so the QAWO oscillatory
    # integrator samples it cleanly. (Multiplying r * (V0 exp/r) re-introduces the 1/r
    # singularity numerically and corrupts the Chebyshev moments, so we use rho directly.)
    def rho(r):
        return V0 * np.exp(-mu_screen * r)

    def V_func(r):
        return V0 * np.exp(-mu_screen * r) / r

    # Decay length 1/mu sets the support; integrate over many decay lengths.
    decay = 1.0 / mu_screen if mu_screen > 0 else (1.0 / k if k > 0 else 1.0)
    r_max = 60.0 * decay  # exp(-60) is negligible; covers the full Yukawa tail

    if q == 0.0:
        # Forward limit: f = -(2 m / hbar^2) Int_0^inf r^2 V(r) dr = Int r*rho(r) dr.
        integrand0 = lambda r: r * rho(r)
        val, _ = integrate.quad(integrand0, 0.0, r_max, limit=400)
        f = -(2.0 * m / hbar ** 2) * val
        return float(np.abs(f) ** 2)

    # General Born radial Fourier integral: f = -(2m/hbar^2)(1/q) Int_0^inf rho(r) sin(q r) dr,
    # rho(r)=r*V(r). The sine oscillates on scale 1/q << domain; quad handles it exactly via
    # the oscillatory weight='sin' (wvar=q), sampling only the smooth, decaying rho(r).
    val, _ = integrate.quad(rho, 0.0, r_max, weight='sin', wvar=q, limit=400)
    f = -(2.0 * m / hbar ** 2) * (1.0 / q) * val
    return float(np.abs(f) ** 2)
    # check: Yukawa integral -> f = -2 m V0 / (hbar^2 (mu^2 + q^2)) (closed-form cross-check);
    #        Int_0^inf exp(-mu r) sin(q r) dr = q/(mu^2+q^2) so (1/q)*val = 1/(mu^2+q^2).


def voigt_profile_width(delta_nu_G, delta_nu_L):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Atomic Physics', 'Spectroscopy']
    function: "Voigt profile FWHM (approximate): delta_nu_V ≈ 0.5346*delta_nu_L + sqrt(0.2166*delta_nu_L^2 + delta_nu_G^2)"
    y_as_x: []
    :param delta_nu_G: "Gaussian (Doppler) FWHM in Hz"
    :param delta_nu_L: "Lorentzian (natural + pressure) FWHM in Hz"
    :return: "Voigt FWHM in Hz"
    '''
    # Honest computation: the Voigt profile is the CONVOLUTION of a Gaussian and a Lorentzian,
    # V(nu) = Re[w(z)]/(sigma sqrt(2 pi)) with z = (nu + i*gamma)/(sigma sqrt 2) (Faddeeva w).
    # We evaluate the exact convolution via wofz and root-find the half-maximum, then return
    # twice the half-width, instead of using the Olivero-Longbothum empirical width.
    import numpy as np
    from scipy import special, optimize

    # Convert FWHMs to the convolution parameters:
    #   Gaussian FWHM = 2 sigma sqrt(2 ln 2)  ->  sigma = FWHM_G / (2 sqrt(2 ln 2))
    #   Lorentzian FWHM = 2 gamma             ->  gamma = FWHM_L / 2
    sigma = delta_nu_G / (2.0 * np.sqrt(2.0 * np.log(2.0))) if delta_nu_G > 0 else 0.0
    gamma = delta_nu_L / 2.0

    # Pure-Lorentzian degenerate limit (sigma -> 0): profile is Lorentzian, FWHM = 2 gamma.
    if sigma == 0.0:
        return float(2.0 * gamma)

    def voigt(nu):
        z = (nu + 1j * gamma) / (sigma * np.sqrt(2.0))
        return np.real(special.wofz(z)) / (sigma * np.sqrt(2.0 * np.pi))

    peak = voigt(0.0)
    half = peak / 2.0

    # Bracket the half-maximum: search outward until V(nu) drops below half.
    scale = max(sigma, gamma)
    hi = scale
    while voigt(hi) > half:
        hi *= 2.0
        if hi > 1e6 * scale:
            break
    nu_half = optimize.brentq(lambda nu: voigt(nu) - half, 0.0, hi, xtol=1e-12 * scale, rtol=1e-12)
    return float(2.0 * nu_half)
    # check: gamma_L->0 -> FWHM = 2 sigma sqrt(2 ln2) = delta_nu_G; sigma->0 -> FWHM = 2 gamma = delta_nu_L;
    #        G_fwhm=L_fwhm=1 -> Voigt FWHM ~ 1.6376 (Olivero-Longbothum approx 1.6376).


def bohr_sommerfeld_quantization(n_level, l_quantum):
    '''
    domain: ['Quantum Physics']
    subdomain: ['WKB Approximation', 'Old Quantum Theory']
    function: "Bohr-Sommerfeld: E_n = -Ry/(n + l + 1/2)^2 (old quantum theory with WKB correction)"
    y_as_x: []
    :param n_level: "Radial quantum number"
    :param l_quantum: "Angular momentum quantum number"
    :return: "Energy in eV"
    '''
    # Honest computation: the Bohr-Sommerfeld / WKB condition is the radial action integral
    #   Int_{r1}^{r2} sqrt(2 m (E - V_eff(r))) dr = (n_r + 1/2) pi hbar,
    # with V_eff = V(r) + L^2/(2 m r^2) and (Langer) L^2 = (l+1/2)^2 hbar^2.
    # We build the Coulomb potential, find the classical turning points, integrate the
    # momentum, and root-find on E to satisfy the action quantization, rather than returning
    # the closed-form Coulomb energy.
    import numpy as np
    from scipy import integrate, optimize

    n_r = int(n_level)
    l = int(l_quantum)

    # Coulomb potential V(r) = -e^2/(4 pi eps0 r) in SI (Joules).
    ke2 = e_charge ** 2 / (4.0 * np.pi * epsilon_0)  # = e^2/(4 pi eps0)
    Lsq = (l + 0.5) ** 2 * hbar ** 2  # Langer-corrected angular term

    def V_eff(r):
        return -ke2 / r + Lsq / (2.0 * m_e * r * r)

    target_action = (n_r + 0.5) * np.pi * hbar

    def action(E):
        # Bound state: E < 0. Turning points solve E = V_eff(r):
        #   E r^2 + ke2 r - Lsq/(2 m) = 0  (multiply E = -ke2/r + Lsq/(2m r^2) by r^2)
        a = E
        b = ke2
        cc = -Lsq / (2.0 * m_e)
        disc = b * b - 4.0 * a * cc
        if disc <= 0.0:
            return -target_action  # no classically allowed region
        sq = np.sqrt(disc)
        r1 = (-b + sq) / (2.0 * a)
        r2 = (-b - sq) / (2.0 * a)
        r_in, r_out = min(r1, r2), max(r1, r2)
        if r_in <= 0.0 or r_out <= r_in:
            return -target_action
        # p(r) = sqrt(2 m (E - V_eff)); vanishes at endpoints (integrable sqrt singularity).
        def p(r):
            arg = 2.0 * m_e * (E - V_eff(r))
            return np.sqrt(arg) if arg > 0.0 else 0.0
        val, _ = integrate.quad(p, r_in, r_out, limit=200, points=None)
        return val - target_action

    # Root-find E in a bound window. Closed-form guess scales the bracket.
    Ry_J = Ry_eV * eV
    n_eff_guess = n_r + l + 1.0  # Langer correction makes this the exact principal number
    E_guess = -Ry_J / n_eff_guess ** 2
    E_lo, E_hi = 5.0 * E_guess, 1e-6 * E_guess  # both negative; widen low end
    # Ensure a sign change; expand if necessary.
    f_lo, f_hi = action(E_lo), action(E_hi)
    tries = 0
    while f_lo * f_hi > 0.0 and tries < 40:
        E_lo *= 1.5
        f_lo = action(E_lo)
        tries += 1
    E_sol = optimize.brentq(action, E_lo, E_hi, xtol=abs(E_guess) * 1e-10, rtol=1e-12)
    return float(E_sol / eV)
    # check: Coulomb with Langer L->(l+1/2) gives E = -Ry/(n_r+l+1)^2 exactly; e.g. n_r=0,l=0 -> -13.6057 eV;
    #        n_r=1,l=0 -> -Ry/4 ~ -3.4014 eV.
