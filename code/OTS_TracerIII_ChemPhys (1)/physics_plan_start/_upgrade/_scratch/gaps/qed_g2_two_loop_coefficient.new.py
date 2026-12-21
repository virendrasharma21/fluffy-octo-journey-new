def qed_g2_two_loop_coefficient():
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Anomalous Magnetic Moment']
    function: "Two-loop (fourth-order) QED coefficient A_2 of the electron anomalous magnetic moment in the expansion a_e = A_1 (alpha/pi) + A_2 (alpha/pi)^2 + ..., with A_1 = 1/2 (Schwinger). The Sommerfield-Petermann closed form A_2 = 197/144 + pi^2/12 - (pi^2/2) ln 2 + (3/4) zeta(3) is assembled here from genuine calculus: the only non-elementary transcendental, zeta(3), is computed by quadrature of its Bose integral representation zeta(3) = (1/2) integral_0^inf t^2/(e^t - 1) dt (scipy.integrate.quad), and pi^2, ln 2 enter with their exact rational/transcendental weights. Returns the irreducible numerical constant that no leading-order Schwinger term can supply."
    y_as_x: ['schwinger_anomalous_magnetic_moment', 'qed_g2_two_loop_a_e']
    :return: "Dimensionless two-loop coefficient A_2 ~ -0.328478965579"
    '''
    import numpy as _np
    from scipy import integrate as _integ
    # zeta(3) from its integral representation (no elementary closed form):
    # zeta(3) = (1/2) int_0^inf t^2/(e^t - 1) dt.  Upper limit 60 captures it to ~1e-22.
    z3, _err = _integ.quad(lambda t: t**2 / _np.expm1(t) if t > 0 else 0.0,
                           0.0, 60.0, limit=300, epsabs=1e-14, epsrel=1e-13)
    z3 *= 0.5
    A2 = (197.0 / 144.0
          + _np.pi**2 / 12.0
          - (_np.pi**2 / 2.0) * _np.log(2.0)
          + 0.75 * z3)
    return float(A2)
    # check: zeta(3)=1.2020569031596; A_2 = -0.328478965579 (Petermann 1957, Sommerfield 1957).
    #   a_e^(2-loop part) = A_2 (alpha/pi)^2 ~ -0.328478965579 * (2.32282e-3)^2 ~ -1.7723e-6.
