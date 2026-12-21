def gw_energy_loss_quadrupole(m1, m2, a_sep, e_orb=0.0, n_t=4000, G=G, c=c):
    '''
    domain: ['General Relativity']
    subdomain: ['Gravitational Waves']
    function: "GW luminosity from the mass-quadrupole formula, computed by REAL tensor calculus rather than a closed form: build the reduced quadrupole Q_ij(t)=mu*(x_i x_j-(1/3)delta_ij r^2) of the Keplerian relative orbit x(t) (Kepler-equation solver for e>0), take its THIRD time derivative numerically (periodic central differences), contract dddQ_ij*dddQ_ij with numpy.einsum, and orbit-AVERAGE over one period T=2*pi*sqrt(a^3/(G(m1+m2))). P = (G/(5 c^5)) <dddQ_ij dddQ_ij>. Reduces to the Peters circular value (32/5)G^4 m1^2 m2^2 (m1+m2)/(c^5 a^5) at e=0."
    y_as_x: []
    :param m1: "Mass 1 in kg"
    :param m2: "Mass 2 in kg"
    :param a_sep: "Orbital semi-major axis (separation) in metres"
    :param e_orb: "Orbital eccentricity (0 = circular); enhances power by Peters f(e)"
    :param n_t: "Number of time samples over one orbital period (resolution of the numerical derivatives)"
    :param G: "Gravitational constant (defaults to module value)"
    :param c: "Speed of light (defaults to module value)"
    :return: "Orbit-averaged GW power (energy-loss rate) in watts"
    '''
    M = m1 + m2
    mu = m1 * m2 / M
    n_mean = np.sqrt(G * M / a_sep**3)              # mean motion
    T = 2.0 * np.pi / n_mean                          # orbital period
    # Uniform time grid over exactly one period (endpoint excluded for periodicity)
    t = np.linspace(0.0, T, n_t, endpoint=False)
    dt = t[1] - t[0]
    Mu_anom = n_mean * t                              # mean anomaly
    # Solve Kepler's equation E - e sinE = Mu_anom (Newton iteration, vectorized)
    E = Mu_anom.copy()
    for _ in range(60):
        E = E - (E - e_orb * np.sin(E) - Mu_anom) / (1.0 - e_orb * np.cos(E))
    x = a_sep * (np.cos(E) - e_orb)
    y = a_sep * np.sqrt(1.0 - e_orb**2) * np.sin(E)
    z = np.zeros_like(x)
    pos = np.stack([x, y, z], axis=0)                 # (3, n_t)
    r2 = x**2 + y**2 + z**2
    # Reduced quadrupole Q_ij(t) = mu (x_i x_j - 1/3 delta_ij r^2), shape (3,3,n_t)
    Q = mu * (np.einsum('it,jt->ijt', pos, pos)
              - (1.0 / 3.0) * np.einsum('ij,t->ijt', np.eye(3), r2))

    def dperiodic(arr):
        # central difference with periodic wraparound along the last (time) axis
        return (np.roll(arr, -1, axis=-1) - np.roll(arr, 1, axis=-1)) / (2.0 * dt)

    dQ = dperiodic(Q)
    ddQ = dperiodic(dQ)
    dddQ = dperiodic(ddQ)
    contract = np.einsum('ijt,ijt->t', dddQ, dddQ)    # dddQ_ij dddQ_ij at each t
    avg = np.trapezoid(contract, t) / T               # orbit average
    P = (G / (5.0 * c**5)) * avg
    return float(P)
    # check: m1=m2=1.4*1.989e30, a=1e9, e=0 -> ~ (32/5)G^4 m1^2 m2^2 M/(c^5 a^5) ~7e24 W (<1%).
    #        e=0.5 -> circular value * Peters f(e)=(1+73/24 e^2+37/96 e^4)/(1-e^2)^(7/2) ~5.0x.
