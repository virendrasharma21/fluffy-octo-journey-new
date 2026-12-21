def sm_anharmonic_partition_phasespace(T, omega, lam, mass=None):
    """
    domain: ['Statistical Mechanics', 'Computational Physics']
    subdomain: ['Canonical Ensemble', 'Anharmonic Oscillator', 'Phase-Space Integral']
    function: "Classical canonical partition function and full thermodynamics of a 1D anharmonic oscillator with Hamiltonian H(x,p) = p^2/(2m) + 1/2 m omega^2 x^2 + lambda x^4, computed by DIRECT numerical evaluation of the phase-space integral Z = (1/h) integral integral exp(-beta H) dx dp (scipy.integrate.quad), NOT a closed form. The Gaussian momentum integral and the anharmonic configurational integral integral exp(-beta(1/2 m omega^2 x^2 + lambda x^4)) dx are each integrated numerically over a substitution-rescaled variable so the integrand has O(1) width at any temperature. Thermodynamics follow from F = -k_B T ln Z by central finite differences in temperature: entropy S = -(dF/dT), internal energy E = F + T S = -d ln Z/d beta, and heat capacity C_V = -T (d^2 F/dT^2). The quartic term has no elementary closed-form Z, so this is a genuine numerical statistical-mechanics calculation; the harmonic (lambda=0) limit gives the exact classical results used as the cross-check."
    y_as_x: ['helmholtz_free_energy_from_Z', 'canonical_partition_function_discrete']
    :param T: "Temperature in kelvin"
    :param omega: "Harmonic angular frequency in rad/s (sets the quadratic stiffness m*omega^2)"
    :param lam: "Quartic anharmonicity coefficient lambda in J/m^4 (lambda=0 -> classical harmonic oscillator; lambda>0 stiffens the well)"
    :param mass: "Particle mass in kg; defaults to the electron mass m_e when None"
    :return: "dict with keys Z (partition function, dimensionless), F (Helmholtz free energy, J), E (internal energy, J), C_V (heat capacity, J/K), S (entropy, J/K)"
    """
    import numpy as np
    from scipy.integrate import quad

    m_part = m_e if mass is None else float(mass)

    def _Z(temp):
        beta = 1.0 / (k_B * temp)
        # Momentum integral (1/h) * integral exp(-beta p^2/2m) dp, done numerically via
        # p = p_scale*u so quad sees a unit-width Gaussian: p_scale = sqrt(2 m k_B T).
        p_scale = np.sqrt(2.0 * m_part * k_B * temp)
        Ip = p_scale * quad(lambda u: np.exp(-u * u), -np.inf, np.inf)[0] / h
        # Configurational integral over the anharmonic potential; rescale x by the
        # harmonic thermal width x_scale = sqrt(k_B T/(m omega^2)) (positive omega assumed).
        x_scale = np.sqrt(k_B * temp / (m_part * omega ** 2))

        def cfg(u):
            xx = x_scale * u
            U = 0.5 * m_part * omega ** 2 * xx ** 2 + lam * xx ** 4
            return np.exp(-beta * U)

        Ix = x_scale * quad(cfg, -np.inf, np.inf, limit=200)[0]
        return Ip * Ix

    def _F(temp):
        return -k_B * temp * np.log(_Z(temp))

    Z = _Z(T)
    F = -k_B * T * np.log(Z)

    # Central finite differences of F(T) for the thermodynamic derivatives.
    dT = T * 1e-4
    F_p = _F(T + dT)
    F_m = _F(T - dT)
    S = -(F_p - F_m) / (2.0 * dT)                      # S = -dF/dT
    E = F + T * S                                      # E = F + T S
    C_V = -T * (F_p - 2.0 * F + F_m) / (dT ** 2)       # C_V = -T d^2F/dT^2

    return {"Z": float(Z), "F": float(F), "E": float(E),
            "C_V": float(C_V), "S": float(S)}
    # check: harmonic limit lam=0 -> Z = k_B T/(hbar*omega) exactly; E = k_B T (equipartition),
    #        C_V = k_B, S = k_B(1 + ln(k_B T/(hbar*omega))). Pure-quartic limit (omega->0)
    #        gives E = (3/4) k_B T by the virial theorem (<KE>=kT/2, <PE>=kT/4). For lam>0
    #        at fixed omega, Z and E/kT decrease and C_V < k_B (anharmonic stiffening).
