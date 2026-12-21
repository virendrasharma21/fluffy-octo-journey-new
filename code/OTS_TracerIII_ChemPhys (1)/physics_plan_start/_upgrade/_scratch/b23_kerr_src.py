def kerr_metric(r, theta, M, a):
    '''
    domain: ['General Relativity']
    subdomain: ['Kerr Black Hole', 'Boyer-Lindquist Metric']
    function: "Full 4x4 Kerr metric tensor g_{mu nu} in Boyer-Lindquist coordinates (order t,r,theta,phi; signature -+++), including the off-diagonal frame-dragging term g_{t phi}. With rs=2GM/c^2, Sigma=r^2+a^2 cos^2 theta, Delta=r^2-rs r+a^2: g_tt=-(1-rs r/Sigma), g_t phi=-rs r a sin^2 theta/Sigma, g_rr=Sigma/Delta, g_thetatheta=Sigma, g_phiphi=(r^2+a^2+rs r a^2 sin^2 theta/Sigma) sin^2 theta. Returns the full matrix so downstream Christoffel/Riemann/curvature code can consume it."
    y_as_x: []
    :param r: "Boyer-Lindquist radial coordinate in metres"
    :param theta: "Polar angle in radians (theta=pi/2 is the equatorial plane)"
    :param M: "Black-hole mass in kg"
    :param a: "Spin length parameter a=J/(M c) in metres (0 <= a <= rs/2 for sub-extremal)"
    :return: "4x4 numpy array g_{mu nu} (rows/cols ordered t, r, theta, phi)"
    '''
    rs = 2.0 * G * M / c**2
    s2 = np.sin(theta)**2
    Sigma = r**2 + a**2 * np.cos(theta)**2
    Delta = r**2 - rs * r + a**2
    g = np.zeros((4, 4))
    g[0, 0] = -(1.0 - rs * r / Sigma)                                   # g_tt
    g[0, 3] = g[3, 0] = -rs * r * a * s2 / Sigma                        # g_t phi (frame drag)
    g[1, 1] = Sigma / Delta                                            # g_rr
    g[2, 2] = Sigma                                                     # g_theta theta
    g[3, 3] = (r**2 + a**2 + rs * r * a**2 * s2 / Sigma) * s2           # g_phi phi
    return g
    # check: a=0 -> diag Schwarzschild g_tt=-(1-rs/r), g_t phi=0, g_phiphi=r^2 sin^2 theta.
    #        det(g) = -Sigma^2 sin^2 theta (Kerr identity). a=0,r=rs -> g_tt=0 (horizon).
