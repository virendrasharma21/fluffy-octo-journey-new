def first_order_energy_correction(psi_n, V_func, x_bounds):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Perturbation Theory']
    function: "First-order energy correction (non-degenerate): E_n^(1) = <n|V|n> = integral psi_n*(x) V(x) psi_n(x) dx = V_nn"
    y_as_x: ['stark_effect_quadratic_hydrogen', 'zeeman_splitting']
    :param psi_n: "Normalized unperturbed eigenfunction psi_n(x), a callable x -> complex amplitude"
    :param V_func: "Perturbation potential V(x) in joules, a callable x -> float"
    :param x_bounds: "Tuple (a, b) giving the integration domain of x"
    :return: "First-order energy correction <n|V|n> in joules"
    '''
    # E_n^(1) = <n|V|n> = integral_a^b conj(psi_n) V psi_n dx, computed by real quadrature.
    # For a Hermitian perturbation the integral is real; |psi_n|^2 V is manifestly real,
    # so we integrate the real-valued density |psi_n(x)|^2 * V(x) directly.
    a, b = x_bounds

    def integrand(x):
        amp = psi_n(x)
        density = (amp.conjugate() * amp).real if np.iscomplexobj(np.asarray(amp)) else amp * amp
        return density * V_func(x)

    val, _err = integrate.quad(integrand, a, b, limit=200)
    return float(val)
    # check: infinite well psi_n = sqrt(2/L) sin(n pi x/L) on [0,L], V(x)=V0 (const)
    #   -> integral V0 * (2/L) sin^2 = V0 for every n (normalization). With L=1e-9, V0=1.6e-19, n=3
    #   -> E^(1) = 1.6e-19 J. Cross-check: linear ramp V(x)=eps*x gives <x>=L/2 -> E^(1)=eps*L/2,
    #   independent of n (eps=1.0, L=1e-9 -> 5e-10 J).
