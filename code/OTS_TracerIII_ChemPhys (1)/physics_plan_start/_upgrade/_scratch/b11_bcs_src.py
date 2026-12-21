def bcs_energy_gap_zero_T(hbar_omega_D, N0V):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Superconductivity', 'BCS Theory']
    function: "BCS energy gap at T=0 obtained by solving the gap integral 1/(N0V) = integral_0^{hbar*omega_D} dxi/sqrt(xi^2+Delta^2) = arcsinh(hbar*omega_D/Delta) for Delta(0). Closed-form Delta(0)=hbar*omega_D/sinh(1/N0V) (weak coupling -> 2*hbar*omega_D*exp(-1/N0V)). Universal ratio 2*Delta(0)/(k_B*Tc)=3.528 is the cross-check."
    y_as_x: ['bcs_gap_temperature']
    :param hbar_omega_D: "Debye energy cutoff hbar*omega_D in joules"
    :param N0V: "Dimensionless BCS coupling N(0)*V_pair"
    :return: "Zero-temperature energy gap Delta(0) in joules"
    '''
    from scipy import optimize, integrate

    def gap_integral(Delta):
        val, _ = integrate.quad(lambda xi: 1.0 / np.sqrt(xi**2 + Delta**2),
                                0.0, hbar_omega_D)
        return val - 1.0 / N0V

    # bracket Delta between a tiny value and the cutoff (integral is monotonic decreasing in Delta)
    lo, hi = hbar_omega_D * 1e-8, hbar_omega_D * 1e3
    Delta0 = optimize.brentq(gap_integral, lo, hi, xtol=1e-30, rtol=1e-12)
    return float(Delta0)
    # check: closed form Delta(0)=hbar*omega_D/sinh(1/N0V); with N0V=0.3, hbar_omega_D=k_B*300:
    #        Delta0 ~ 2*hbar_omega_D*exp(-1/0.3); and 2*Delta(0)/(k_B*Tc) -> 3.528 (Tc from gap eq).


def bcs_gap_temperature(T, Tc, hbar_omega_D=None, N0V=None):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Superconductivity', 'BCS Theory']
    function: "BCS gap Delta(T) from the self-consistent gap equation 1 = N0V*integral_0^{hbar*omega_D} dxi*tanh(sqrt(xi^2+Delta^2)/(2*k_B*T))/sqrt(xi^2+Delta^2), root-found for Delta at each T. If hbar_omega_D/N0V are omitted the weak-coupling cutoff is reconstructed from Tc. Delta->0 as T->Tc; Delta(0)/k_B*Tc -> 1.764."
    y_as_x: []
    :param T: "Temperature in kelvin (returns 0 for T>=Tc)"
    :param Tc: "Critical temperature in kelvin"
    :param hbar_omega_D: "Debye energy cutoff in joules; if None, reconstructed from Tc via the weak-coupling relation hbar_omega_D = k_B*Tc*(pi/(2*e^gamma))*exp(1/N0V)"
    :param N0V: "Dimensionless coupling N(0)*V; if None a representative weak-coupling value 0.3 is used"
    :return: "Energy gap Delta(T) in joules"
    '''
    from scipy import optimize, integrate

    if T >= Tc:
        return 0.0
    if N0V is None:
        N0V = 0.3
    if hbar_omega_D is None:
        # weak-coupling relation kTc = (2 e^gamma/pi) hbar_omega_D exp(-1/N0V)
        # => hbar_omega_D = k_B*Tc * (pi/(2 e^gamma)) * exp(1/N0V)
        gamma = 0.5772156649015329
        hbar_omega_D = k_B * Tc * (np.pi / (2.0 * np.exp(gamma))) * np.exp(1.0 / N0V)

    def gap_eq(Delta):
        val, _ = integrate.quad(
            lambda xi: np.tanh(np.sqrt(xi**2 + Delta**2) / (2.0 * k_B * T))
            / np.sqrt(xi**2 + Delta**2),
            0.0, hbar_omega_D, limit=200)
        return N0V * val - 1.0

    # at low T Delta is bounded above by ~Delta(0); bracket [tiny, several*kTc]
    hi = 10.0 * k_B * Tc
    flo = gap_eq(hbar_omega_D * 1e-9)
    fhi = gap_eq(hi)
    if flo * fhi > 0:  # no sign change (T essentially at Tc) -> gap closed
        return 0.0
    Delta = optimize.brentq(gap_eq, hbar_omega_D * 1e-9, hi, xtol=1e-30, rtol=1e-12)
    return float(Delta)
    # check: T->0 gives Delta(0)=1.764 k_B Tc; near Tc Delta ~ 1.74 k_B Tc sqrt(1-T/Tc);
    #        Delta(T=Tc)=0.
