def kramers_moyal_expansion_drift(p_func, x, dx, x_range=(-50.0, 50.0)):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Stochastic Processes']
    function: "Kramers-Moyal drift: a_1(x) = <Delta_x>/Delta_t = lim_{dt->0} (1/dt) * integral (x'-x) P(x'|x;dt) dx', the first moment of the transition kernel divided by dt. Evaluated by scipy.integrate.quad of (x'-x)*p(x'|x;dt) over x_range. For an Ornstein-Uhlenbeck kernel with mean x-k*x*dt the closed form a_1(x) = -k*x is retained only as the cross-check."
    y_as_x: ['fokker_planck_drift_diffusion']
    :param p_func: "Transition kernel: callable p(x_prime, x, dt) returning the conditional density P(x'|x;dt)"
    :param x: "Position x at which the drift coefficient is evaluated"
    :param dx: "Time increment Delta_t (dt) of the transition kernel in seconds"
    :param x_range: "Integration limits (x_min, x_max) for the displacement integral over x'"
    :return: "Drift coefficient a_1(x) (first KM coefficient) in units of x per unit time"
    '''
    dt = float(dx)
    x_lo, x_hi = float(x_range[0]), float(x_range[1])

    def integrand(x_prime):
        return (x_prime - x) * p_func(x_prime, x, dt)

    # Transition kernels at small dt are sharply peaked near x' = x; pass the peak
    # location as a quad breakpoint so the adaptive rule does not miss the spike.
    pts = [p for p in (x,) if x_lo < p < x_hi]
    moment1, _ = integrate.quad(integrand, x_lo, x_hi, limit=400,
                                points=pts if pts else None)
    a1 = moment1 / dt
    return float(a1)
    # check: OU kernel p(x'|x;dt)=Normal(mean=x-k*x*dt, var=2*D*dt), k=0.5,D=1,x=2,dt=1e-3 ->
    #        a_1 = integral (x'-x) N dx' / dt = (mean-x)/dt = -k*x = -1.0 (within <1e-2);
    #        cross-check vs analytic OU drift -k*x.
