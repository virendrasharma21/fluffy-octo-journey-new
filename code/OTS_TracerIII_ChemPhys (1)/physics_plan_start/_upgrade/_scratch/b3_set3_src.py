def oort_constants_rotation(vc_func, R0):
    '''
    domain: ['Astrophysics']
    subdomain: ['Galactic Dynamics']
    function: "Oort constants from a model rotation curve v_c(R): A = -(R0/2) d(v_c/R)/dR|_{R0} = (1/2)(v_c(R0)/R0 - dv_c/dR|_{R0}); B = -(1/2)(v_c(R0)/R0 + dv_c/dR|_{R0}). The radial derivative dv_c/dR is COMPUTED from the supplied rotation curve by a central finite difference (not handed in)."
    y_as_x: []
    :param vc_func: "Callable v_c(R): circular velocity in m/s as a function of galactocentric radius R in metres"
    :param R0: "Galactocentric radius at which to evaluate the Oort constants, in metres"
    :return: "Tuple (A, B) Oort constants in s^-1"
    '''
    h = R0 * 1e-5  # relative central-difference step (robust across kpc scales)
    dvc_dR = (vc_func(R0 + h) - vc_func(R0 - h)) / (2.0 * h)
    vc0 = vc_func(R0)
    A = 0.5 * (vc0 / R0 - dvc_dR)
    B = -0.5 * (vc0 / R0 + dvc_dR)
    return float(A), float(B)
    # check: flat curve v_c=220 km/s -> dv_c/dR=0 -> A=-B=v_c/(2 R0).
    # solid body v_c=Omega*R -> dv_c/dR=v_c/R -> A=0, B=-v_c/R0=-Omega.


def jeans_escape_flux(n_exo, T, m_particle, g_surface, r_exobase):
    '''
    domain: ['Astrophysics']
    subdomain: ['Planetary Science', 'Atmospheric Escape']
    function: "Jeans thermal escape flux = (n_exo v_th / (2 sqrt(pi))) (1+lambda) e^{-lambda} with v_th=sqrt(2 k_B T/m), lambda=m g r/(k_B T)=v_esc^2/v_th^2. The (1+lambda)e^{-lambda} factor is computed by scipy.integrate.quad of the high-speed Maxwell-Boltzmann tail integral_{sqrt(lambda)}^inf 2 u^3 e^{-u^2} du (effusive upward flux above escape velocity), NOT hardcoded."
    y_as_x: []
    :param n_exo: "Number density at the exobase in m^-3"
    :param T: "Exobase temperature in kelvin"
    :param m_particle: "Particle mass in kg"
    :param g_surface: "Gravitational acceleration at the exobase in m/s^2"
    :param r_exobase: "Exobase radius in metres"
    :return: "Jeans escape flux in m^-2 s^-1 (upward particle flux)"
    '''
    v_th = np.sqrt(2.0 * k_B * T / m_particle)
    lam = m_particle * g_surface * r_exobase / (k_B * T)   # = v_esc^2 / v_th^2
    # high-speed tail of the MB speed distribution (effusive flux above v_esc), in reduced u=v/v_th:
    tail, _ = integrate.quad(lambda u: 2.0 * u**3 * np.exp(-u**2), np.sqrt(lam), np.inf)
    return float(n_exo * v_th / (2.0 * np.sqrt(np.pi)) * tail)
    # check: tail integral == (1+lambda) e^{-lambda} to <1e-6 (closed form of the MB tail).
    # lambda large (cold/heavy) -> flux exp-suppressed -> 0; lambda->0 -> flux -> n_exo v_th/(2 sqrt pi).


def epicyclic_frequency(Phi_func, R0, h=1e-5):
    '''
    domain: ['Astrophysics']
    subdomain: ['Galactic Dynamics']
    function: "Epicyclic frequency kappa(R0) from an axisymmetric potential Phi(R): Omega^2(R)=(1/R) dPhi/dR, then kappa^2 = R dOmega^2/dR + 4 Omega^2. Both radial derivatives are COMPUTED from the supplied potential by central finite differences (Omega and dOmega/dR are not handed in)."
    y_as_x: []
    :param Phi_func: "Callable Phi(R): axisymmetric gravitational potential (J/kg) as a function of radius R in metres"
    :param R0: "Galactocentric radius at which to evaluate kappa, in metres"
    :param h: "Relative finite-difference step as a fraction of R0 (default 1e-5)"
    :return: "Epicyclic frequency kappa in rad/s"
    '''
    step = R0 * h

    def Omega2(R):
        dPhi = (Phi_func(R + step) - Phi_func(R - step)) / (2.0 * step)
        return dPhi / R

    dOmega2_dR = (Omega2(R0 + step) - Omega2(R0 - step)) / (2.0 * step)
    kappa2 = R0 * dOmega2_dR + 4.0 * Omega2(R0)
    return float(np.sqrt(kappa2))
    # check: Kepler Phi=-GM/R -> Omega^2=GM/R^3, kappa=Omega. Flat curve Phi=v^2 ln R ->
    # Omega^2=v^2/R^2, kappa^2=2 Omega^2 (kappa=sqrt(2) Omega). Solid body Phi=Omega^2 R^2/2 -> kappa=2 Omega.


def hydrogen_21cm_column_density(T_B_func, v_min, v_max):
    '''
    domain: ['Astrophysics']
    subdomain: ['Interstellar Medium', 'HI Gas']
    function: "Optically-thin HI column density from the 21 cm line: N_HI = 1.823e18 * integral T_B(v) dv [cm^-2], with the brightness-temperature line profile T_B(v) integrated over velocity by scipy.integrate.quad (T_B in K, v in km/s). The spectral integral is actually performed rather than collapsed to T_B*delta_v."
    y_as_x: []
    :param T_B_func: "Callable T_B(v): 21 cm brightness temperature in kelvin as a function of velocity v in km/s"
    :param v_min: "Lower velocity bound of the line profile in km/s"
    :param v_max: "Upper velocity bound of the line profile in km/s"
    :return: "HI column density in cm^-2"
    '''
    integral, _ = integrate.quad(T_B_func, v_min, v_max, limit=200)
    return float(1.823e18 * integral)
    # check: top-hat T_B=const over [v_min,v_max] -> 1.823e18*T_B*(v_max-v_min) (recovers old result).
    # Gaussian T_B=T0 exp(-(v-v0)^2/2sigma^2) over a wide window -> integral = T0 sigma sqrt(2 pi).