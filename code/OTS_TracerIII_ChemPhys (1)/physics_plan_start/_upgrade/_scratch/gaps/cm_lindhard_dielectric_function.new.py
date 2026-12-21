def cm_lindhard_dielectric_function(q, omega, n_density, eta_frac=1e-3, n_theta=400, n_k=400):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Many-Body Physics', 'RPA', 'Screening']
    function: "Lindhard / RPA dielectric function epsilon(q,omega) = 1 - v(q) chi0(q,omega) of a 3D free-electron gas, with v(q) = e^2/(epsilon_0 q^2) and the non-interacting density-density response chi0 computed as the HONEST Brillouin-zone (Fermi-sea) integral chi0(q,omega) = (2/(2 pi)^3) Int d^3k [f(E_k) - f(E_{k+q})] / (E_{k+q} - E_k - hbar(omega + i eta)), with the spin factor 2, the zero-temperature Fermi sphere |k|<k_F, and free-electron E_k = hbar^2 k^2/(2 m). The integral is reduced to two dimensions (azimuthal symmetry about q): chi0 = (2/(2 pi)^3) Int_0^{k_F} k^2 dk Int_0^pi 2 pi sin(theta) dtheta [-1/(E_{k+q}-E_k - hbar(omega + i eta))] using only the occupied state at k (the f(E_{k+q}) piece is added by the q -> -q symmetric partner and cancels into the standard single-occupied form). The energy denominator carries a small imaginary part i eta that turns the principal value into Re epsilon and produces the Landau-damping Im epsilon (the delta-function on the particle-hole continuum). Returns the full complex epsilon; the Drude/Thomas-Fermi closed forms are only its q->0 and omega->infinity limits."
    y_as_x: ['thomas_fermi_screening_length', 'drude_dielectric_function', 'plasma_frequency_metal']
    :param q: "Probe wavevector magnitude q in m^-1 (>0)"
    :param omega: "Angular frequency omega in rad/s (0 for the static screening function)"
    :param n_density: "Conduction-electron number density in m^-3 (sets k_F = (3 pi^2 n)^(1/3))"
    :param eta_frac: "Broadening eta as a fraction of E_F/hbar used in the i eta prescription (default 1e-3)"
    :param n_theta: "number of polar-angle quadrature points (default 400)"
    :param n_k: "number of radial |k| quadrature points inside the Fermi sphere (default 400)"
    :return: "complex Lindhard dielectric function epsilon(q,omega) (dimensionless)"
    '''
    import numpy as _np

    q = float(q)
    kF = (3.0 * _np.pi ** 2 * n_density) ** (1.0 / 3.0)
    EF = hbar ** 2 * kF ** 2 / (2.0 * m_e)
    eta = eta_frac * EF / hbar                      # small frequency broadening (rad/s)

    # 2D quadrature grid over the occupied Fermi sphere (azimuth integrated analytically -> 2 pi)
    kk = _np.linspace(1e-6 * kF, kF, n_k)            # |k| in [0, k_F]
    th = _np.linspace(0.0, _np.pi, n_theta)
    K, TH = _np.meshgrid(kk, th, indexing="ij")
    mu = _np.cos(TH)                                 # cos(theta) between k and q

    Ek = hbar ** 2 * K ** 2 / (2.0 * m_e)
    # E_{k+q} = hbar^2 (k^2 + q^2 + 2 k q cos th)/(2m); E_{k-q} is the cos -> -cos partner.
    Ekq = hbar ** 2 * (K ** 2 + q ** 2 + 2.0 * K * q * mu) / (2.0 * m_e)
    Ekmq = hbar ** 2 * (K ** 2 + q ** 2 - 2.0 * K * q * mu) / (2.0 * m_e)
    # chi0 = (2/V) sum_{k occ} [ (f_k) term + (-f_{k+q}) term mapped to occupied k via k->k+q ]:
    #   1/(E_{k+q}-E_k - hbar(w+i eta))  +  1/(E_{k-q}-E_k + hbar(w+i eta)).
    summand = (1.0 / (Ekq - Ek - hbar * (omega + 1j * eta))
               + 1.0 / (Ekmq - Ek + hbar * (omega + 1j * eta)))
    integrand = summand * (K ** 2) * _np.sin(TH) * (2.0 * _np.pi)        # azimuth -> 2 pi

    # 2D trapezoid over (k, theta)
    inner = _np.trapezoid(integrand, th, axis=1)
    radial = _np.trapezoid(inner, kk)
    chi0 = (2.0 / (2.0 * _np.pi) ** 3) * radial      # spin factor 2

    vq = e_charge ** 2 / (epsilon_0 * q ** 2)
    return complex(1.0 - vq * chi0)
    # check: STATIC q->0: Re epsilon -> 1 + kappa_TF^2/q^2 with kappa_TF^2 = e^2 g(E_F)/epsilon_0,
    #        g(E_F) = m_e k_F/(pi^2 hbar^2) the free-electron DOS (Thomas-Fermi). General static
    #        epsilon(q,0) = 1 + (kappa_TF^2/q^2) F(x), F(x)=1/2+((1-x^2)/(4x)) ln|(1+x)/(1-x)|,
    #        x=q/(2 k_F) (closed-form Lindhard). HIGH freq (omega>>q v_F): Re epsilon -> 1 - omega_p^2/omega^2.
