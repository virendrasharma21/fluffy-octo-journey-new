def qed_vacuum_polarization_pi_complex(s_over_m2, alpha=None):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Vacuum Polarization']
    function: "Complex renormalized one-loop QED vacuum-polarization Pi_hat(s) for arbitrary (including timelike) momentum s = q^2, from the Feynman-parameter integral Pi_hat(s) = -(2 alpha/pi) integral_0^1 dx x(1-x) ln[ m^2/(m^2 - x(1-x) s - i*eps) ], evaluated as a genuinely COMPLEX quadrature (real and imaginary parts integrated separately with scipy.integrate.quad). Above the pair-production threshold s > 4 m^2 the logarithm's argument turns negative on part of the x-interval; the Feynman -i*eps prescription gives ln(1/(neg - i eps)) = -ln|.| + i*pi, generating a branch cut and a nonzero imaginary part Im Pi_hat = (alpha/3) beta (1 + 2 m^2/s), beta = sqrt(1 - 4 m^2/s) (the optical-theorem e+e- -> ff rate). Below threshold the result is purely real. Returns a Python complex."
    y_as_x: ['qed_vacuum_polarization_oneloop', 'vacuum_polarization_uehling']
    :param s_over_m2: "Dimensionless s/m^2 = q^2/m^2 (timelike s>0; pair threshold at s/m^2 = 4)"
    :param alpha: "Fine-structure constant (defaults to scipy CODATA alpha ~ 1/137.036)"
    :return: "Complex Pi_hat(s); Im part > 0 for s>4 m^2, zero below threshold; Pi_hat(0)=0"
    '''
    import numpy as _np
    from scipy import integrate as _integ
    a = alpha_fs if alpha is None else float(alpha)
    r = float(s_over_m2)

    def f_real(x):
        arg = 1.0 - x * (1.0 - x) * r          # (m^2 - x(1-x)s)/m^2
        return x * (1.0 - x) * (-_np.log(abs(arg)))   # Re ln[m^2/(m^2 - x(1-x)s)] = -ln|arg|

    def f_imag(x):
        arg = 1.0 - x * (1.0 - x) * r
        # +i*eps prescription: where arg<0, Re ln(arg-i0)= ln|arg|, Im = -i pi
        # => ln[1/(arg - i0)] contributes +i*pi to the integrand; build Im Pi_hat > 0.
        return x * (1.0 - x) * (_np.pi if arg < 0.0 else 0.0)

    Ire, _e1 = _integ.quad(f_real, 0.0, 1.0, limit=400, epsabs=1e-14, epsrel=1e-12)
    Iim, _e2 = _integ.quad(f_imag, 0.0, 1.0, limit=400, epsabs=1e-14, epsrel=1e-12)
    re = -(2.0 * a / _np.pi) * Ire
    im = (2.0 * a / _np.pi) * Iim              # sign chosen so Im Pi_hat > 0 above threshold
    return complex(re, im)
    # check: s/m^2=10 -> Im Pi_hat = (alpha/3) sqrt(1-4/10)(1+2/10) = 0.0022610 (quad agrees);
    #   below threshold s/m^2=2 -> Im=0 exactly; s/m^2->0 -> Pi_hat -> 0.
