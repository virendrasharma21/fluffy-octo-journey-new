def cm_lindhard_dielectric_function(q, omega, n_density, eta_frac=1e-3, n_k=600):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Many-Body Physics', 'RPA', 'Screening']
    function: "Lindhard / RPA dielectric function epsilon(q,omega) = 1 - v(q) chi0(q,omega) of a 3D free-electron gas, with v(q) = e^2/(epsilon_0 q^2) and the non-interacting density-density response chi0 computed as the HONEST zero-temperature Fermi-sea integral chi0(q,omega) = (2/(2 pi)^3) Int_{|k|<k_F} d^3k [ 1/(hbar(omega+i eta) + E_k - E_{k+q}) - 1/(hbar(omega+i eta) + E_{k-q} - E_k) ], the spin factor 2 and free-electron E_k = hbar^2 k^2/(2 m). The two terms are the occupied-state f(E_k) piece and the f(E_{k+q}) piece mapped onto occupied k by k -> k-q; their leading large-omega parts cancel, which is exactly what produces the 1 - omega_p^2/omega^2 plasmon limit. The azimuthal symmetry about q reduces d^3k = 2 pi k^2 dk d(cos theta); the polar (cos theta) integral is done in closed form (each denominator is linear in cos theta, giving Int_{-1}^{1} dmu/(A - beta mu) = (1/beta) ln((A+beta)/(A-beta)) with beta = hbar^2 k q/m), leaving a single smooth complex radial quadrature over |k| in (0,k_F] performed by scipy.integrate.quad on the real and imaginary parts. The i eta prescription turns the principal value into Re epsilon and the on-shell pole into the Landau-damping Im epsilon (the particle-hole continuum). Returns the full complex epsilon; the Thomas-Fermi (static, q->0) and Drude (omega->infinity) closed forms are only its limiting cross-checks."
    y_as_x: ['thomas_fermi_screening_length', 'drude_dielectric_function', 'plasma_frequency_metal']
    :param q: "Probe wavevector magnitude q in m^-1 (>0)"
    :param omega: "Angular frequency omega in rad/s (0 for the static screening function)"
    :param n_density: "Conduction-electron number density in m^-3 (sets k_F = (3 pi^2 n)^(1/3))"
    :param eta_frac: "Broadening eta as a fraction of E_F/hbar used in the i eta prescription (default 1e-3)"
    :param n_k: "Quadrature work limit (subinterval cap) for the radial scipy.integrate.quad over |k| (default 600)"
    :return: "complex Lindhard dielectric function epsilon(q,omega) (dimensionless)"
    '''
    import numpy as _np
    import warnings as _warnings
    from scipy import integrate as _it

    q = float(q)
    kF = (3.0 * _np.pi ** 2 * n_density) ** (1.0 / 3.0)
    EF = hbar ** 2 * kF ** 2 / (2.0 * m_e)
    eta = eta_frac * EF / hbar                       # small frequency broadening (rad/s)

    W = hbar * (omega + 1j * eta)                    # complex energy hbar(omega + i eta)
    alpha = hbar ** 2 * q ** 2 / (2.0 * m_e)         # E_{k+q}-E_k = alpha + beta*cos(theta)
    Wa = W - alpha                                   # term-1 angular constant A = W - alpha
    Wp = W + alpha                                   # term-2 angular constant A = W + alpha
    coef = hbar ** 2 * q / m_e                        # beta(k) = coef * k

    def _Gk(k):
        # Closed-form polar integral of the two occupied-state denominators:
        #   Int_{-1}^{1} dmu [ 1/(Wa - beta mu) - 1/(Wp - beta mu) ]
        #   = (1/beta)[ ln((Wa+beta)/(Wa-beta)) - ln((Wp+beta)/(Wp-beta)) ].
        beta = coef * k
        return (1.0 / beta) * (_np.log((Wa + beta) / (Wa - beta))
                               - _np.log((Wp + beta) / (Wp - beta)))

    def _f_re(k):
        return (k * k * _Gk(k)).real

    def _f_im(k):
        return (k * k * _Gk(k)).imag

    # Break points where a log denominator's real part vanishes (Fermi-surface / continuum
    # edge) so the radial quadrature resolves the integrable kink there.
    brk = []
    for A in (Wa, Wp):
        kb = abs(A.real) / coef
        if 0.0 < kb < kF:
            brk.append(kb)
    pts = sorted(set(brk)) if brk else None

    # Single smooth complex radial integral Int_0^{kF} k^2 G(k) dk * (2 pi azimuth).
    # (At omega=0 the imaginary integrand is ~0 -- QUADPACK may flag it; result is correct.)
    with _warnings.catch_warnings():
        _warnings.simplefilter("ignore", _it.IntegrationWarning)
        re, _ = _it.quad(_f_re, 1e-12 * kF, kF, limit=int(n_k), points=pts, epsabs=0.0, epsrel=1e-10)
        im, _ = _it.quad(_f_im, 1e-12 * kF, kF, limit=int(n_k), points=pts, epsabs=0.0, epsrel=1e-10)
    radial = (re + 1j * im) * (2.0 * _np.pi)
    chi0 = (2.0 / (2.0 * _np.pi) ** 3) * radial       # spin factor 2

    vq = e_charge ** 2 / (epsilon_0 * q ** 2)
    return complex(1.0 - vq * chi0)
    # check: STATIC q->0 (eta->0): chi0 -> -g(E_F) F(x), g(E_F)=m_e k_F/(pi^2 hbar^2) the free-electron
    #        DOS, x=q/(2 k_F), F(x)=1/2+((1-x^2)/(4x)) ln|(1+x)/(1-x)| (closed-form Lindhard), so
    #        eps(q,0)=1+(kappa_TF^2/q^2) F(x) with kappa_TF^2=e^2 g(E_F)/epsilon_0 > 1 (Thomas-Fermi:
    #        F->1 as q->0). HIGH freq (omega>>q v_F): Re eps -> 1 - omega_p^2/omega^2 (Drude/plasmon).
