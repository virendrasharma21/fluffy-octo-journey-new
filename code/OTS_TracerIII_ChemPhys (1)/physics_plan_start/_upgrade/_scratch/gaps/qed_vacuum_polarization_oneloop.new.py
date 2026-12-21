def qed_vacuum_polarization_oneloop(q2_over_m2, alpha=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Vacuum Polarization']
    function: "Renormalized one-loop QED vacuum-polarization function Pi_hat(q^2) (photon self-energy), defined by the Feynman-parameter integral Pi_hat(q^2) = -(2 alpha/pi) integral_0^1 dx x(1-x) ln[ m^2/(m^2 - x(1-x) q^2) ], subtracted so Pi_hat(0)=0 (on-shell scheme). The UV divergence and the epsilon-pole of dimensional regularization cancel in this finite difference; what remains is a genuine logarithmic Feynman-parameter quadrature (scipy.integrate.quad) with NO elementary closed form for general q^2. Evaluated here for spacelike momentum (q^2 < 0, i.e. q2_over_m2 < 0) where the integrand is real and the result is the running of the QED coupling, alpha(q^2)=alpha/(1-Pi_hat)."
    y_as_x: ['vacuum_polarization_uehling', 'qed_vacuum_polarization_pi_complex']
    :param q2_over_m2: "Dimensionless momentum transfer q^2/m^2 (negative for spacelike/Euclidean q^2)"
    :param alpha: "Fine-structure constant (defaults to scipy CODATA alpha ~ 1/137.036)"
    :return: "Renormalized vacuum-polarization Pi_hat(q^2) (dimensionless); Pi_hat(0)=0"
    '''
    import numpy as _np
    from scipy import integrate as _integ
    a = alpha_fs if alpha is None else float(alpha)
    r = float(q2_over_m2)

    def integrand(x):
        # m^2 - x(1-x) q^2 in units of m^2:  1 - x(1-x) r.  Positive for spacelike r<0.
        arg = 1.0 - x * (1.0 - x) * r
        return x * (1.0 - x) * _np.log(1.0 / arg)     # ln[m^2/(m^2 - x(1-x)q^2)]

    I, _err = _integ.quad(integrand, 0.0, 1.0, limit=300, epsabs=1e-14, epsrel=1e-12)
    return float(-(2.0 * a / _np.pi) * I)
    # check: small |q^2|<<m^2 -> Pi_hat -> -(2 alpha/pi)*( -q^2/(60 m^2) )*... leading term
    #   Pi_hat ~ (alpha/(15 pi)) (q^2/m^2) for q^2->0 (here r->0): slope d Pi/dr = alpha/(15 pi).
    #   Closed form (spacelike): Pi_hat = -(2 alpha/pi)[ -5/18 + (1/3) - ... ]; analytic check below.
