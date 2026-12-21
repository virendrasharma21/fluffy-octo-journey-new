def cm_vlasov_complex_root(k_lambda_D, omega_pe=1.0, v_th_e=1.0, omega_guess=None):
    '''
    domain: ['Applied Physics', 'Plasma Physics']
    subdomain: ['Kinetic Theory', 'Landau Damping', 'Plasma Dispersion Function']
    function: "Complex Langmuir-wave eigenfrequency omega = omega_r + i*gamma of a Maxwellian electron plasma, obtained by numerically ROOT-FINDING the full kinetic (Vlasov) dispersion relation eps(omega,k) = 1 + (1/(k^2 lambda_D^2)) [1 + zeta Z(zeta)] = 0 in the COMPLEX omega-plane, with zeta = omega/(sqrt(2) k v_th) and the Fried-Conte plasma dispersion function Z(zeta) = i*sqrt(pi)*wofz(zeta) evaluated on the Landau contour via the Faddeeva function scipy.special.wofz (the principal-value velocity integral plus the resonance-pole residue). The complex root is found with scipy.optimize.fsolve on (Re eps, Im eps) as two real equations in (Re omega, Im omega); this yields the real oscillation frequency and the (negative) collisionless Landau-damping rate TOGETHER from one analytic-continuation residue calculation, generalizing the separate Bohm-Gross real-frequency and weak-damping closed forms. Returns the unit-omega_pe complex frequency; for k*lambda_D -> 0 Re(omega)/omega_pe -> 1 + (3/2)(k lambda_D)^2 (Bohm-Gross) and Im(omega) -> 0^- (vanishing damping)."
    y_as_x: ['langmuir_wave_dispersion', 'landau_damping_rate', 'plasma_dispersion_function', 'vlasov_equation_linearized_dielectric']
    :param k_lambda_D: "dimensionless wavenumber k*lambda_D (Debye-length units); damping grows rapidly once k lambda_D ~ 0.3-0.5"
    :param omega_pe: "electron plasma frequency in rad/s (default 1.0 -> omega returned in units of omega_pe)"
    :param v_th_e: "electron thermal speed v_th in m/s (default 1.0; lambda_D = v_th/omega_pe sets k = k_lambda_D*omega_pe/v_th)"
    :param omega_guess: "optional complex initial guess for omega/omega_pe (default: Bohm-Gross 1 + 1.5*(k lambda_D)^2 with small negative imaginary seed)"
    :return: "complex eigenfrequency omega (rad/s) = omega_r + i*gamma; gamma<0 is Landau damping"
    '''
    import numpy as _np
    from scipy import special as _sp
    from scipy.optimize import fsolve as _fsolve

    kld = float(k_lambda_D)
    lam_D = v_th_e / omega_pe                 # omega_pe = v_th / lambda_D
    k = kld / lam_D                           # physical wavenumber (1/m)

    def eps(omega_c):
        zeta = omega_c / (_np.sqrt(2.0) * k * v_th_e)
        Z = 1j * _np.sqrt(_np.pi) * _sp.wofz(zeta)     # Landau-contour plasma dispersion function
        return 1.0 + (1.0 / (k * k * lam_D * lam_D)) * (1.0 + zeta * Z)

    # Bohm-Gross real seed (in omega_pe units), tiny negative-imaginary nudge onto the damped sheet.
    if omega_guess is None:
        wr0 = _np.sqrt(1.0 + 3.0 * kld * kld)
        w0 = (wr0 - 0.01j) * omega_pe
    else:
        w0 = complex(omega_guess) * omega_pe

    def resid(xy):
        w = xy[0] + 1j * xy[1]
        e = eps(w)
        return [e.real, e.imag]

    sol = _fsolve(resid, [w0.real, w0.imag], full_output=True)
    x = sol[0]
    omega = complex(x[0], x[1])
    return omega
    # check: k lambda_D=0.3, omega_pe=v_th=1 -> Re(omega) ~ 1.16 (Bohm-Gross 1+1.5*0.09=1.135, kinetic
    #        shift upward), Im(omega) ~ -0.012 (Landau damping, negative). eps(omega) ~ 0 (|eps|<1e-8).
    #        k lambda_D=0.5 -> stronger damping, Im(omega) ~ -0.15 < Im at 0.3. k lambda_D->0: Im->0^-.
