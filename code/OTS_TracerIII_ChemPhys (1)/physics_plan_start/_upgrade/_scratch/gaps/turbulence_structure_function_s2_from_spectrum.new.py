def turbulence_structure_function_s2_from_spectrum(r, nu, a_spec=1.0, b_spec=1.0):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Turbulence', 'Statistical Theory']
    function: "Second-order (trace) velocity structure function D_ii(r), turbulent kinetic energy K and dissipation rate epsilon of homogeneous isotropic turbulence, obtained by QUADRATURE over the 3D energy spectrum E(k) = a k^4 exp(-b k^2) (a smooth Saffman-type model with a Kolmogorov-like inertial bump and dissipative cutoff). Uses the exact isotropic-turbulence integral relations: K = integral_0^inf E(k) dk; epsilon = 2 nu integral_0^inf k^2 E(k) dk; and the trace structure function D_ii(r) = 4 integral_0^inf E(k) [1 - sin(kr)/(kr)] dk (Monin-Yaglom / Pope). All three integrals are evaluated with scipy.integrate.quad over wavenumber with the correct kernels - the inertial-range scaling is carried THROUGH the integral, not assumed. Returns the triple (D_ii(r), K, epsilon)."
    y_as_x: []
    :param r: "Separation distance r in metres (>0)"
    :param nu: "Kinematic viscosity nu in m^2/s"
    :param a_spec: "Spectrum amplitude a in E(k)=a k^4 exp(-b k^2) (default 1.0)"
    :param b_spec: "Spectrum cutoff scale b (sets dissipation wavenumber ~1/sqrt(b)) (default 1.0)"
    :return: "Tuple (D_ii_r, K, epsilon): trace structure function, kinetic energy, dissipation rate (floats)"
    '''
    a, b = float(a_spec), float(b_spec)
    r = float(r)

    def E(k):
        return a * k ** 4 * np.exp(-b * k ** 2)

    # Turbulent kinetic energy K = integral E(k) dk.
    K, _ = integrate.quad(lambda k: E(k), 0.0, np.inf, limit=200)

    # Dissipation epsilon = 2 nu integral k^2 E(k) dk.
    enstrophy_int, _ = integrate.quad(lambda k: k ** 2 * E(k), 0.0, np.inf, limit=200)
    epsilon = 2.0 * float(nu) * enstrophy_int

    # Trace second-order structure function D_ii(r) = 4 integral E(k)[1 - sin(kr)/(kr)] dk.
    def kernel(k):
        kr = k * r
        if kr < 1e-8:
            sinc = 1.0 - kr * kr / 6.0          # series, avoids 0/0
        else:
            sinc = np.sin(kr) / kr
        return E(k) * (1.0 - sinc)
    # Oscillatory integrand: integrate with quad's weighted oscillation handling via subdivision.
    D_ii, _ = integrate.quad(kernel, 0.0, np.inf, limit=400)
    D_ii *= 4.0
    return (float(D_ii), float(K), float(epsilon))
    # check: E(k)=a k^4 exp(-b k^2) has CLOSED-FORM moments (Gaussian integrals):
    #   K              = a * (3/8)  * sqrt(pi) * b^(-5/2)
    #   integral k^2 E = a * (15/16)* sqrt(pi) * b^(-7/2)  => epsilon = 2 nu * that
    #   small-r limit:  D_ii(r) -> r^2 * epsilon / (3 nu)         (since 1-sinc ~ (kr)^2/6)
    #   large-r limit:  D_ii(r) -> 4 K                            (since sin(kr)/(kr) -> 0)
    # e.g. a=b=1: K=0.3*... -> K=(3/8)sqrt(pi)=0.6647; epsilon=2 nu*(15/16)sqrt(pi)=nu*3.324.
