# ================================================================================
# DOMAIN 16: OTHER PHYSICS — special functions of mathematical physics.
# Generated for RLVR ground-truth library. Each function wraps a scipy.special
# routine using the convention standard in physics; conventions documented per
# function (esp. Hankel modulus, physicists' Hermite H_n, ellipj parameter m=k^2).
# Available (no imports/redefines): np; scipy special, optimize, integrate, stats;
# constants module as const. Scalar in -> one real number out.
# ================================================================================


def bessel_function_cylindrical(n, x):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Special Functions']
    function: "Cylindrical Bessel function of the first kind J_n(x), the regular-at-origin solution of x^2 y'' + x y' + (x^2 - n^2) y = 0. Wraps scipy.special.jv(n, x); order n may be non-integer."
    y_as_x: []
    :param n: "Order n of the Bessel function (dimensionless; integer or real)"
    :param x: "Argument x (dimensionless radial/phase argument)"
    :return: "Value of J_n(x) (dimensionless real number)"
    '''
    return float(special.jv(n, x))
    # check: J_0(0)=1; J_1(0)=0; J_0(2.4048256)~0 (first zero of J_0)


def hankel_function(n, x):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Special Functions']
    function: "Modulus of the Hankel function of the first kind, |H^(1)_n(x)| where H^(1)_n(x) = J_n(x) + i*Y_n(x) (outgoing cylindrical wave). Wraps scipy.special.hankel1(n, x) (complex) and returns abs(.) = sqrt(J_n(x)^2 + Y_n(x)^2); the complex phase is discarded so the scalar return is real."
    y_as_x: []
    :param n: "Order n of the Hankel function (dimensionless; integer or real)"
    :param x: "Argument x > 0 (dimensionless; Y_n diverges at x=0)"
    :return: "Modulus |H^(1)_n(x)| = sqrt(J_n^2 + Y_n^2) (dimensionless real number)"
    '''
    return float(np.abs(special.hankel1(n, x)))
    # check: |H1_0(1)| = sqrt(J0(1)^2+Y0(1)^2) ~ 0.77027 (J0(1)~0.76520, Y0(1)~0.08826)


def associated_legendre_function(l, m, x):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Special Functions']
    function: "Associated Legendre function P_l^m(x) via scipy.special.lpmv(m, l, x). scipy's lpmv INCLUDES the Condon-Shortley phase (-1)^m; no extra phase is applied here. Defined for |x|<=1, integer degree l>=0 and order m."
    y_as_x: []
    :param l: "Degree l (non-negative integer; dimensionless)"
    :param m: "Order m (integer, typically |m|<=l; dimensionless)"
    :param x: "Argument x with |x| <= 1 (e.g. cos(theta); dimensionless)"
    :return: "Value of P_l^m(x) (dimensionless real number)"
    '''
    return float(special.lpmv(m, l, x))
    # check: P_0^0(x)=1; P_1^0(0.5)=0.5 (=x); P_1^1(x)=-sqrt(1-x^2) -> P_1^1(0)=-1


def laguerre_polynomial(n, x):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Special Functions']
    function: "Laguerre polynomial L_n(x) (the alpha=0 / un-associated case), solution of x y'' + (1-x) y' + n y = 0. Wraps scipy.special.eval_laguerre(n, x). Normalization L_n(0)=1."
    y_as_x: []
    :param n: "Polynomial degree n (non-negative integer; dimensionless)"
    :param x: "Argument x (dimensionless)"
    :return: "Value of L_n(x) (dimensionless real number)"
    '''
    return float(special.eval_laguerre(n, x))
    # check: L_0(x)=1; L_1(x)=1-x -> L_1(3)=-2; L_2(2)=-1


def hermite_polynomial(n, x):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Special Functions']
    function: "Physicists' Hermite polynomial H_n(x) (the family appearing in the quantum harmonic-oscillator eigenfunctions), orthogonal w.r.t. weight exp(-x^2). Wraps scipy.special.eval_hermite(n, x). This is H_n, NOT the probabilists' He_n; e.g. H_1(x)=2x (not x)."
    y_as_x: []
    :param n: "Polynomial degree n (non-negative integer; dimensionless)"
    :param x: "Argument x (dimensionless)"
    :return: "Value of H_n(x) (dimensionless real number)"
    '''
    return float(special.eval_hermite(n, x))
    # check: H_0(x)=1; H_1(x)=2x -> H_1(3)=6; H_2(x)=4x^2-2 -> H_2(1)=2


def jacobi_elliptic_functions(u, m):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Special Functions']
    function: "Jacobi elliptic sine sn(u, m), the u-inverse of the incomplete elliptic integral of the first kind. Wraps scipy.special.ellipj(u, m), which returns (sn, cn, dn, ph); this returns sn only. PARAMETER convention: m = k^2 (the parameter, not the modulus k); quarter period K = special.ellipk(m)."
    y_as_x: []
    :param u: "Argument u (dimensionless; the elliptic 'angle' argument)"
    :param m: "Parameter m = k^2 with 0 <= m <= 1 (dimensionless; m is the parameter, not the modulus k)"
    :return: "Value of sn(u, m) (dimensionless real number)"
    '''
    sn, cn, dn, ph = special.ellipj(u, m)
    return float(sn)
    # check: m=0 -> sn(u,0)=sin(u) e.g. sn(1,0)=sin(1)~0.8415; sn(0,m)=0; sn(K(m),m)=1 at quarter period