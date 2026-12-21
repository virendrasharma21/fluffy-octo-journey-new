def gr_binary_pulsar_periastron_advance(M_total, P_b, e, a=None):
    """
    domain: ['General Relativity']
    subdomain: ['Experimental Tests']
    function: "Relativistic periastron advance rate, obtained by integrating the Schwarzschild radial orbit equation: per orbit Delta_phi = 2*int_{r_p}^{r_a} (L/(r^2 sqrt(E^2 - V(r)))) dr - 2*pi with the geodesic effective potential V(r)=(1-r_s/r)(1+L^2/r^2); the specific energy E and angular momentum L are fixed by the turning points r_p=a(1-e), r_a=a(1+e). The cubic r^3(E^2-V)=(E^2-1)(r-r_p)(r-r_a)(r-r_3) is factored analytically so the turning-point sqrt singularities cancel under r=r_p+(r_a-r_p)sin^2(theta). The advance per orbit is divided by P_b. PN limit 6*pi*G*M/(c^2 a(1-e^2))/P_b is used only as a cross-check."
    y_as_x: ['orbital_precession_schwarzschild']
    :param M_total: "Total mass in kg"
    :param P_b: "Orbital period in seconds"
    :param e: "Orbital eccentricity (0<=e<1)"
    :param a: "Semi-major axis in metres; default derived from Kepler's third law a=(G*M*(P_b/2pi)^2)^(1/3)"
    :return: "Periastron advance rate in rad/s"
    """
    if a is None:
        a = (G * M_total * (P_b / (2.0 * np.pi))**2)**(1.0 / 3.0)
    r_s = 2.0 * G * M_total / c**2
    r_p = a * (1.0 - e)
    r_a = a * (1.0 + e)

    # Turning points V(r_p)=V(r_a)=E^2 fix L^2 then E^2 (geometrized: lengths in m, L in m, E dimensionless).
    # L2 = (A_a-A_p)/(A_p/r_p^2 - A_a/r_a^2) with the common factor (r_a-r_p) divided out analytically
    # to avoid catastrophic cancellation for near-circular (r_p ~ r_a) orbits.
    A_p = 1.0 - r_s / r_p
    num = r_s / (r_p * r_a)
    den = (r_a + r_p) / (r_p**2 * r_a**2) - r_s * (r_a**2 + r_a * r_p + r_p**2) / (r_p**3 * r_a**3)
    L2 = num / den
    E2 = A_p * (1.0 + L2 / r_p**2)
    L = np.sqrt(L2)

    # r^3 (E^2 - V) = (E2-1) r^3 + r_s r^2 - L2 r + r_s L2 = (E2-1)(r-r_p)(r-r_a)(r-r3).
    # Vieta (product of roots) gives the third (inner) root exactly, avoiding ill-conditioned
    # root-finding when r_p ~ r_a (near-circular orbits):
    r3 = r_s * L2 / ((1.0 - E2) * r_p * r_a)

    def integrand_theta(th):
        s = np.sin(th)
        r = r_p + (r_a - r_p) * s * s
        # dr/sqrt(E2-V) = 2 dtheta / sqrt((1-E2)(r-r3)/r^3); the s*cos(th) factors cancel analytically
        return (L / (r * r)) * 2.0 / np.sqrt((1.0 - E2) * (r - r3) / r**3)

    half, _ = integrate.quad(integrand_theta, 0.0, np.pi / 2.0, limit=200)
    delta_phi = 2.0 * half - 2.0 * np.pi
    return delta_phi / P_b
    # check: PSR B1913+16 M=2.83 Msun, P_b=27907 s, e=0.617 -> ~2.34e-9 rad/s (~4.2 deg/yr);
    #        matches PN 6 pi G M /(c^2 a (1-e^2)) / P_b
