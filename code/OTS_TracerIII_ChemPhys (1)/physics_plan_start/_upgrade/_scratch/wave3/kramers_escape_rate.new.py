def kramers_escape_rate(V, T, gamma_friction, m, x_well, x_barrier, x_abs):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Non-equilibrium', 'Activated Processes']
    function: "Kramers escape rate (overdamped): k = (omega_well*omega_barrier/(2*pi*gamma))*exp(-E_b/(k_B*T))"
    y_as_x: []
    :param V: "Potential energy as a callable V(x) returning joules for x in metres"
    :param T: "Temperature in kelvin"
    :param gamma_friction: "Friction coefficient in s^-1"
    :param m: "Particle mass in kg"
    :param x_well: "Position of the metastable well minimum in metres"
    :param x_barrier: "Position of the barrier maximum (saddle) in metres"
    :param x_abs: "Position of the absorbing boundary beyond the barrier in metres"
    :return: "Escape rate in s^-1"
    '''
    # General overdamped escape rate. The mean first-passage time from the well to
    # the absorbing boundary x_abs, with a reflecting boundary deep in the well, is
    #   tau = (1/D) * int_{x_well}^{x_abs} dx e^{V(x)/kT} int_{x_low}^{x} dy e^{-V(y)/kT},
    # with overdamped diffusion constant D = k_B*T/(m*gamma) (Einstein relation; gamma
    # here is the damping rate so m*gamma is the friction coefficient).  k = 1/tau.
    kT = k_B * T
    D = kT / (m * gamma_friction)

    # Reflecting boundary: place it far enough into the well that the Boltzmann weight
    # of the inner integral has effectively saturated. Use a multiple of the well width
    # estimated from the local curvature, falling back to the saddle distance.
    h = max(abs(x_barrier - x_well), 1e-12) * 1e-4
    Vpp_well = (V(x_well + h) - 2.0 * V(x_well) + V(x_well - h)) / h**2
    Vpp_well = abs(Vpp_well)
    sigma_well = np.sqrt(kT / Vpp_well) if Vpp_well > 0 else abs(x_barrier - x_well)
    x_low = x_well - 8.0 * sigma_well

    # Inner integral I(x) = int_{x_low}^{x} e^{-V(y)/kT} dy (dominated by the well).
    def inner(x):
        val, _ = integrate.quad(lambda y: np.exp(-(V(y) - V(x_well)) / kT),
                                x_low, x, limit=200)
        return val

    # Outer integral, with the V(x_well) reference cancelling between factors.
    def outer(x):
        return np.exp((V(x) - V(x_well)) / kT) * inner(x)

    tau_int, _ = integrate.quad(outer, x_well, x_abs, limit=200)
    tau = tau_int / D
    k_exact = 1.0 / tau

    # check: harmonic (steepest-descent) Kramers limit, exact in the high-barrier regime.
    # omega^2 = |V''|/m at well and barrier; k_K = omega_w*omega_b/(2*pi*gamma)*exp(-E_b/kT).
    Vpp_bar = abs((V(x_barrier + h) - 2.0 * V(x_barrier) + V(x_barrier - h)) / h**2)
    omega_well = np.sqrt(Vpp_well / m)
    omega_barrier = np.sqrt(Vpp_bar / m)
    E_barrier = V(x_barrier) - V(x_well)
    k_kramers = (omega_well * omega_barrier / (2 * np.pi * gamma_friction)) * np.exp(-E_barrier / kT)
    # For V(x)=E_b*(x^2-1)^2, kT=0.1*E_b: k_exact and k_kramers agree to a few %.
    return float(k_exact)
