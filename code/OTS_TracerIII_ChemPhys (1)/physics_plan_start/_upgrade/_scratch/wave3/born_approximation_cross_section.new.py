def born_approximation_cross_section(V_func, k, theta, m):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Scattering Theory', 'Born Approximation']
    function: "First Born approximation differential cross-section for an arbitrary central potential V(r). The Born scattering amplitude is the Fourier transform f(theta) = -(2*m/(hbar^2*q)) * integral_0^inf r*V(r)*sin(q*r) dr with momentum transfer q = 2*k*sin(theta/2); dsigma/dOmega = |f(theta)|^2. For Yukawa V(r)=V0*exp(-r/a)/r this reduces to (2*m*V0*a^2/hbar^2)^2/(1+q^2*a^2)^2."
    y_as_x: []
    :param V_func: "Central potential as a callable r (m) -> V(r) (J)"
    :param k: "Wave number in m^-1"
    :param theta: "Scattering angle in rad"
    :param m: "Reduced mass in kg"
    :return: "Differential cross-section dsigma/dOmega in m^2/sr"
    '''
    # Momentum transfer for elastic scattering off a central potential.
    q = 2.0 * k * np.sin(theta / 2.0)

    # Characteristic radius for choosing the integration window and a numeric scale:
    # near 1/k (or 1/q) the integrand has its main support for a short-ranged V.
    r_char = 1.0 / k if k > 0 else 1.0
    if q > 0:
        r_char = min(r_char, 1.0 / q)

    # Rescale the integrand by its magnitude at r_char so quad sees O(1) numbers
    # (physical potentials can be ~1e-30 J, far below quad's default epsabs).
    scale = abs(r_char * V_func(r_char))
    if not np.isfinite(scale) or scale == 0.0:
        scale = 1.0

    if q == 0.0:
        # Forward limit: sin(q r)/q -> r, so f = -(2 m / hbar^2) * int_0^inf r^2 V(r) dr.
        def integrand0(r):
            return (r * r * V_func(r)) / scale

        upper = 40.0 * r_char
        prev = np.inf
        raw = 0.0
        for _ in range(100):
            raw, _err = integrate.quad(integrand0, 0.0, upper, limit=600,
                                       epsabs=1e-13, epsrel=1e-11)
            if abs(raw - prev) <= 1e-9 * abs(raw):
                break
            prev = raw
            upper *= 2.0
        integral = raw * scale
        f_amp = -(2.0 * m / hbar**2) * integral
    else:
        # Oscillatory radial integral; window must span several oscillation periods
        # 2*pi/q AND the decay scale of V. Extend geometrically until it converges.
        period = 2.0 * np.pi / q
        upper = max(40.0 * r_char, 20.0 * period)

        def integrand(r):
            return (r * V_func(r) * np.sin(q * r)) / scale

        prev = np.inf
        raw = 0.0
        for _ in range(100):
            raw, _err = integrate.quad(integrand, 0.0, upper, limit=600,
                                       epsabs=1e-13, epsrel=1e-11)
            if abs(raw - prev) <= 1e-9 * abs(raw):
                break
            prev = raw
            upper *= 2.0
        integral = raw * scale
        f_amp = -(2.0 * m / (hbar**2 * q)) * integral

    return float(abs(f_amp) ** 2)
    # check: Yukawa V0=1e-30 J*m, a=1e-10 m, m=m_e, k=1e10 1/m, theta=pi/3 ->
    # q=2*k*sin(theta/2)=1e10, q*a=1.0, analytic dsigma/dOmega=(2*m_e*V0*a^2/hbar^2)^2/(1+1)^2
    # = (1.638e-12)^2/4 = 6.71e-25 m^2/sr.
    # Forward (theta=0) reduces to old prefactor (2*m*V0*a^2/hbar^2)^2 = 2.68e-24 m^2/sr.
