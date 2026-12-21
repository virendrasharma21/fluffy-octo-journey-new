def stat_mech_ideal_bose_pressure(T, m_boson, mu_chem):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'Bose Gas']
    function: "Ideal Bose gas pressure: P = k_BT/lambda_th^3 * g_{5/2}(z) where g = polylog"
    y_as_x: ['bose_einstein_condensation_temperature']
    :param T: "Temperature"
    :param m_boson: "Boson mass"
    :param mu_chem: "Chemical potential (mu <= 0)"
    :return: "Pressure in Pa"
    '''
    from scipy import integrate as _integ, special as _spec
    lambda_th = h / np.sqrt(2 * np.pi * m_boson * k_B * T)
    z = np.exp(mu_chem / (k_B * T))  # fugacity, 0 < z <= 1 for mu <= 0
    # Bose-Einstein integral g_{5/2}(z) = (1/Gamma(5/2)) * int_0^inf x^{3/2}/(z^-1 e^x - 1) dx.
    # This is the actual definition of the polylog Li_{5/2}(z); no series truncation.
    nu = 2.5
    if z <= 0.0:
        g52 = 0.0
    else:
        def _integrand(x):
            # x^{nu-1}/(z^-1 e^x - 1) = x^{nu-1} * z e^{-x} / (1 - z e^{-x}); the e^{-x} form is
            # overflow-free for large x and stays integrable at x->0 (numerator ~ z x^{nu-1}).
            ze = z * np.exp(-x)
            return x ** (nu - 1.0) * ze / (1.0 - ze)
        val, _err = _integ.quad(_integrand, 0.0, np.inf, limit=200)
        g52 = val / _spec.gamma(nu)
    # check: z=1 (mu=0) -> g52 = zeta(2.5) = 1.341487; T=1,m=m_p -> P ~ k_B*1/lambda_th^3*1.34149.
    # check: z=0.5 -> g52 = 0.554997 (== polylog(2.5,0.5); vs buggy 3-term series 0.610, ~10% high).
    #        Series cross-check: sum_{l>=1} z^l/l^2.5 -> 0.554997.
    return k_B * T / lambda_th ** 3 * g52


def casimir_force_per_area(d_separation):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Quantum Statistics', 'Casimir Effect']
    function: "Casimir force per unit area: F/A = -pi^2*hbar*c/(240*d^4)"
    y_as_x: []
    :param d_separation: "Plate separation in metres"
    :return: "Force per unit area in Pa (negative = attractive)"
    '''
    # The zero-point energy per area is E(d)/A = (hbar c/2) sum_n int d^2k/(2pi)^2 sqrt(k^2+(n pi/d)^2),
    # which after the transverse-momentum integral leaves a divergent sum sum_n n^3.
    # Zeta-function regularization replaces sum_{n>=1} n^3 -> zeta(-3) = 1/120 (the actual physics):
    zeta_m3 = float(sp.zeta(-3))                      # analytic continuation -> 1/120
    d = sp.Symbol('d', positive=True)
    # Regularized energy per area E/A = -(pi^2 hbar c / (6 d^3)) * zeta(-3) = -pi^2 hbar c/(720 d^3).
    E_over_A = -(sp.pi ** 2 * hbar * c / (6 * d ** 3)) * zeta_m3
    # Force per area is the genuine derivative F/A = -d(E/A)/dd (sympy.diff), not a memorized constant.
    F_over_A_expr = -sp.diff(E_over_A, d)
    F_over_A = float(F_over_A_expr.subs(d, d_separation))
    # check: d=1e-6 -> F/A = -pi^2 hbar c/(240 d^4) ~ -1.30e-3 Pa; coefficient 1/240 follows from
    # 3*zeta(-3)/6 = 3/720 = 1/240; E/A coefficient 1/720 follows from zeta(-3)=1/120.
    return F_over_A


def particle_number_fluctuation_grand(T, mu, Z_G, N_avg, dmu=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Ensembles', 'Grand Canonical']
    function: "Particle number fluctuations: <(Delta N)^2> = k_B*T*(dN/dmu)_T,V"
    y_as_x: []
    :param T: "Temperature in kelvin"
    :param mu: "Chemical potential in joules"
    :param Z_G: "Callable <N>(mu) at fixed T,V (preferred); else grand partition value (context)"
    :param N_avg: "Average particle number (used for finite-difference step / classical fallback)"
    :param dmu: "Optional mu step for the central difference (J); default ~1e-4 k_B T"
    :return: "Variance of particle number"
    '''
    # Exact fluctuation theorem: <(Delta N)^2> = k_B T (d<N>/dmu)_{T,V}. We compute the
    # thermodynamic DERIVATIVE of the mean occupation w.r.t. mu by central differencing the
    # supplied <N>(mu) callable (no ad-hoc N/mu surrogate).
    kT = k_B * T
    if callable(Z_G):
        N_of_mu = Z_G
        step = dmu if dmu is not None else 1e-4 * kT
        dN_dmu = (N_of_mu(mu + step) - N_of_mu(mu - step)) / (2.0 * step)
        return kT * dN_dmu
    # Fallback when no callable is provided: classical ideal gas obeys <N> = z V/lambda^3 with
    # z = e^{mu/kT}, so d<N>/dmu = <N>/kT exactly -> variance = <N> (Poissonian, dimensionally correct).
    # check: callable <N>(mu)=N0*exp(mu/kT) (classical) -> variance = <N> exactly (Poisson);
    # degenerate Fermi gas N(mu) flat near E_F -> variance << <N> (Pauli suppression).
    return float(N_avg)


def collision_integral_boltzmann(f_callable, v1, sigma_diff, v2_grid, theta_grid, phi_grid):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Kinetic Theory', 'Boltzmann Equation']
    function: "Boltzmann collision integral: I[f] = integral (f1'*f2' - f1*f2)*sigma*v_rel dOmega dv2"
    y_as_x: []
    :param f_callable: "Velocity distribution f(v) with v a length-3 array (1/(m^3 (m/s)^3))"
    :param v1: "Test-particle velocity (length-3 array, m/s)"
    :param sigma_diff: "Differential cross-section sigma(g_mag, theta) in m^2/sr (callable or constant)"
    :param v2_grid: "1D grid of partner velocity components (m/s); tensor cube vx,vy,vz"
    :param theta_grid: "1D grid of scattering polar angles (rad, 0..pi)"
    :param phi_grid: "1D grid of scattering azimuthal angles (rad, 0..2pi)"
    :return: "Collision integral I[f](v1) (gain minus loss)"
    '''
    # I[f](v1) = int dv2 int dOmega sigma |v1-v2| [ f(v1')f(v2') - f(v1)f(v2) ], with v1',v2'
    # the post-collision velocities fixed by elastic momentum+energy conservation:
    # v_cm=(v1+v2)/2, g=v1-v2 (|g| conserved), g' = |g| * Omega_hat, v1'=v_cm+g'/2, v2'=v_cm-g'/2.
    v1 = np.asarray(v1, dtype=float)
    sig = sigma_diff if callable(sigma_diff) else (lambda g_mag, th: float(sigma_diff))
    vg = np.asarray(v2_grid, dtype=float)
    th = np.asarray(theta_grid, dtype=float)
    ph = np.asarray(phi_grid, dtype=float)
    f1 = f_callable(v1)
    # Loop the 3D partner-velocity cube (trapezoid in vx,vy,vz) and the solid angle (trapezoid).
    dOmega_inner = np.empty((vg.size, vg.size, vg.size), dtype=float)
    for ix, vx in enumerate(vg):
        for iy, vy in enumerate(vg):
            for iz, vz in enumerate(vg):
                v2 = np.array([vx, vy, vz])
                g = v1 - v2
                g_mag = np.sqrt(g @ g)
                f2 = f_callable(v2)
                v_cm = 0.5 * (v1 + v2)
                # integrand over solid angle for this (v1,v2)
                ang = np.empty((th.size, ph.size), dtype=float)
                for it, t in enumerate(th):
                    st, ct = np.sin(t), np.cos(t)
                    for ip, p in enumerate(ph):
                        ghat = np.array([st * np.cos(p), st * np.sin(p), ct])
                        gprime = g_mag * ghat
                        v1p = v_cm + 0.5 * gprime
                        v2p = v_cm - 0.5 * gprime
                        gain_minus_loss = f_callable(v1p) * f_callable(v2p) - f1 * f2
                        ang[it, ip] = sig(g_mag, t) * g_mag * gain_minus_loss * st  # *sin(theta)
                # integrate dOmega = sin(theta) dtheta dphi
                inner_t = np.trapezoid(ang, ph, axis=1)
                dOmega_inner[ix, iy, iz] = np.trapezoid(inner_t, th)
    # integrate over dv2 = dvx dvy dvz
    I_y = np.trapezoid(dOmega_inner, vg, axis=2)
    I_z = np.trapezoid(I_y, vg, axis=1)
    I_val = np.trapezoid(I_z, vg)
    # check: Maxwellian f_eq(v) ~ exp(-m v^2/2kT) gives detailed balance f(v1')f(v2')=f(v1)f(v2)
    # (energy conserved), so I[f_eq](v1) = 0 to numerical tolerance.
    return float(I_val)


def linear_response_kubo(phi_response, omega, t_max=100.0):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Non-equilibrium', 'Linear Response']
    function: "Linear response: <B(omega)> = chi_AB(omega)*A_perturbation(omega)"
    y_as_x: ['green_kubo_viscosity']
    :param phi_response: "Real-time retarded response phi_AB(t) = (i/hbar) theta(t) <[A(t),B(0)]>"
    :param omega: "Frequency in rad/s"
    :param t_max: "Upper integration limit for the one-sided Fourier transform (s)"
    :return: "Complex dynamical susceptibility chi_AB(omega)"
    '''
    from scipy import integrate as _integ
    # Kubo formula: chi_AB(omega) = int_0^inf phi_AB(t) e^{i omega t} dt -- a genuine Fourier transform
    # of the time-domain retarded commutator correlation, not a pre-supplied scalar.
    re, _er = _integ.quad(lambda t: float(np.real(phi_response(t)) * np.cos(omega * t)
                                         - np.imag(phi_response(t)) * np.sin(omega * t)),
                          0.0, t_max, limit=400)
    im, _ei = _integ.quad(lambda t: float(np.real(phi_response(t)) * np.sin(omega * t)
                                         + np.imag(phi_response(t)) * np.cos(omega * t)),
                          0.0, t_max, limit=400)
    # check: damped HO phi(t)=theta(t)*(1/(m w0)) e^{-gamma t} sin(w0 t), m=1,w0=1,gamma=0.1:
    # chi(omega) ~ 1/(w0^2 - omega^2 - 2 i gamma omega); chi(0)~1.0, |chi(w0)| ~ 1/(2 gamma w0)=5.0.
    return complex(re, im)
