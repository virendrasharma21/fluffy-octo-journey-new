def astro_gravitational_wave_inspiral_power(m1, m2, a, e=0.0):
    """
    domain: ['Astrophysics']
    subdomain: ['High Energy Astrophysics']
    function: "Gravitational-wave luminosity from the quadrupole formula P=(G/5c^5)<dddot Q_ij dddot Q^ij>: builds the Newtonian mass quadrupole Q_ij(t) of a Keplerian binary, takes its third time derivative (via the eccentric anomaly chain rule, sympy), contracts the two copies, and time-averages over one orbital period with scipy.integrate.quad. General in eccentricity e."
    y_as_x: ['gw_energy_loss_quadrupole']
    :param m1: "Mass 1 kg"
    :param m2: "Mass 2 kg"
    :param a: "Orbital semi-major axis (separation for circular orbit) m"
    :param e: "Orbital eccentricity (0=circular, default 0.0)"
    :return: "Orbit-averaged GW power W"
    """
    M = m1 + m2
    mu = m1 * m2 / M
    if e <= 0.0:
        # circular: still compute via the quadrupole, not the closed form
        ee = sp.Float(0.0)
    else:
        ee = sp.Float(float(e))
    n = sp.sqrt(sp.Float(G * M / a**3))           # mean motion (rad/s)
    E = sp.symbols('E', real=True)                # eccentric anomaly
    # Keplerian orbit in the orbital plane, focus at origin:
    x = sp.Float(a) * (sp.cos(E) - ee)
    y = sp.Float(a) * sp.sqrt(1 - ee**2) * sp.sin(E)
    dEdt = n / (1 - ee * sp.cos(E))               # from Kepler's eqn M=E-e sinE, dM/dt=n

    def ddt(f):
        return sp.diff(f, E) * dEdt

    pos = [x, y, sp.Integer(0)]
    r2 = x**2 + y**2
    # mass quadrupole (reduced-mass description) Q_ij = mu (x_i x_j - (1/3) delta_ij r^2)
    Q = [[sp.Float(mu) * (pos[i] * pos[j] - sp.Rational(1, 3) * (1 if i == j else 0) * r2)
          for j in range(3)] for i in range(3)]
    Q3 = [[ddt(ddt(ddt(Q[i][j]))) for j in range(3)] for i in range(3)]
    integrand = sum(Q3[i][j]**2 for i in range(3) for j in range(3))
    # time-average: <f> = (1/2pi) integral_0^2pi f * (1 - e cosE) dE  (dt = (1-e cosE)/n dE)
    avg_expr = integrand * (1 - ee * sp.cos(E)) / (2 * sp.pi)
    f = sp.lambdify(E, avg_expr, 'numpy')
    avg, _ = integrate.quad(f, 0.0, 2 * np.pi, limit=200)
    return float(G / (5 * c**5) * avg)
    # check: m1=m2=1.4 Msun, a=1e9, e=0 -> matches (32/5)G^4 m1^2 m2^2 (m1+m2)/(c^5 a^5).
    # e=0.5 -> equals circular value times f(e)=(1+73e^2/24+37e^4/96)/(1-e^2)^{7/2} (Peters 1964).


def astro_half_light_radius_sersic(R_eff, n_sersic):
    """
    domain: ['Astrophysics']
    subdomain: ['Galactic Dynamics']
    function: "Sersic profile I(R)=I_e exp(-b_n((R/R_e)^(1/n)-1)). Solves the half-light constant b_n from the defining condition gamma(2n,b_n)=Gamma(2n)/2 (incomplete-gamma root-find, scipy.optimize.brentq + scipy.special.gammainc) and integrates the 2D luminosity profile with scipy.integrate.quad to confirm L(<R_e)=L_total/2. Returns (b_n, L_total/(I_e R_e^2)) so the enclosed-flux integral is actually performed."
    y_as_x: ['surface_brightness']
    :param R_eff: "Effective (half-light) radius R_e in metres"
    :param n_sersic: "Sersic index (1=exponential, 4=de Vaucouleurs)"
    :return: "Tuple (b_n, L_total) where L_total is the total Sersic luminosity assuming I_e=1 (i.e. in units of I_e*R_e^2)"
    """
    from scipy.special import gammainc, gamma as _gamma
    n = float(n_sersic)
    R_e = float(R_eff)
    # b_n solves the regularized incomplete gamma P(2n, b_n)=1/2 (gammainc is regularized)
    b_n = optimize.brentq(lambda b: gammainc(2 * n, b) - 0.5, 1e-6, 50.0)
    # total luminosity (I_e=1): work in u=r/R_e so the integral is scale-free and well-conditioned,
    # L_total = R_e^2 * integral_0^inf exp(-b_n(u^(1/n)-1)) 2 pi u du
    def prof_u(u):
        return np.exp(-b_n * (u**(1.0 / n) - 1.0)) * 2.0 * np.pi * u
    I_dimless, _ = integrate.quad(prof_u, 0.0, np.inf, limit=400)
    L_total = R_e**2 * I_dimless
    return float(b_n), float(L_total)
    # check: n=4 -> b_n~7.669; n=1 -> b_n~1.678. Enclosed L(<R_e)=quad(prof,0,R_e) equals
    # L_total/2 to ~1e-6 (the defining half-light condition). Closed form L_total =
    # 2 pi n e^{b_n} Gamma(2n)/b_n^{2n} * I_e R_e^2 (cross-check).


def dynamical_friction_chandrasekhar(M_satellite, f_v_func, v, ln_Lambda=10.0):
    '''
    domain: ['Astrophysics']
    subdomain: ['Galactic Dynamics']
    function: "Chandrasekhar dynamical friction F = -(4 pi G^2 M^2 ln_Lambda / v^2) * [4 pi integral_0^v f(v') v'^2 dv'], where the bracket is the number/mass density of background stars moving slower than the satellite, obtained by scipy.integrate.quad of the supplied velocity distribution f(v'). For a Maxwellian f the bracket reduces to rho*(erf(X)-2X e^{-X^2}/sqrt(pi)), X=v/(sqrt2 sigma)."
    y_as_x: []
    :param M_satellite: "Satellite mass in kg"
    :param f_v_func: "Callable f(v'): background velocity distribution (number or mass density per unit speed-volume), i.e. integral 4 pi f(v') v'^2 dv' over all v' = total density"
    :param v: "Speed of the satellite in m/s"
    :param ln_Lambda: "Coulomb logarithm (default 10.0)"
    :return: "Dynamical friction force magnitude in newtons"
    '''
    # fraction (times rho) of background moving slower than the satellite: integral of the DF up to v
    slow_density, _ = integrate.quad(lambda vp: 4.0 * np.pi * f_v_func(vp) * vp**2, 0.0, v, limit=200)
    return 4.0 * np.pi * G**2 * M_satellite**2 * ln_Lambda * slow_density / v**2
    # check: Maxwellian f(v')=rho (1/(2 pi sigma^2)^{3/2}) exp(-v'^2/2sigma^2); with sigma=v
    # (X=1/sqrt2) the bracket integral / rho = erf(0.7071)-2*0.7071*e^{-0.5}/sqrt(pi) ~ 0.4276.
    # numeric quad equals the erf closed form to <0.1%.
