def first_passage_time_1d_diffusion(U_func, D, T=None, x0=0.0, a=0.0, b=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Stochastic Processes']
    function: "Mean first passage time for 1D overdamped diffusion in a potential U(x) to an absorbing boundary at b with a reflecting boundary at a, via the Kramers double INTEGRAL <t> = (1/D) * integral_{x0}^{b} dy e^{beta U(y)} integral_{a}^{y} e^{-beta U(z)} dz with beta = 1/(k_B T). The potential is supplied as a callable U(x) [J] and the nested integral is evaluated numerically with scipy.integrate.quad, so the genuine functional is computed rather than the free-diffusion limit. For U=0, a=0, b=L, x0=0 it reduces to L^2/(2D); for a linear (constant-force) potential it gives the exact tilted-well MFPT, and for a high barrier it exhibits Arrhenius exp(beta*DeltaU) scaling. Legacy mode: if the first argument is a number (not callable) it is treated as the distance L and the free result L^2/(2D) is returned."
    y_as_x: []
    :param U_func: "Potential energy U(x) in joules as a callable of position x [m]; OR a scalar distance L [m] in legacy free-diffusion mode (U=0)"
    :param D: "Diffusion coefficient in m^2/s"
    :param T: "Temperature in kelvin (sets beta = 1/(k_B T)); ignored in legacy scalar mode"
    :param x0: "Initial position in metres (lower limit of the outer integral)"
    :param a: "Reflecting-boundary position in metres (lower limit of the inner integral); default 0"
    :param b: "Absorbing-boundary position in metres (upper limit of the outer integral); required in potential mode"
    :return: "Mean first passage time in seconds"
    '''
    # Legacy free-diffusion fallback: a bare distance L -> <t> = L^2/(2D).
    if not callable(U_func):
        L = float(U_func)
        return L ** 2 / (2.0 * D)

    D = float(D)
    x0 = float(x0)
    a = float(a)
    if b is None:
        raise ValueError("absorbing-boundary position b is required in potential mode")
    b = float(b)
    if T is None:
        raise ValueError("temperature T is required in potential mode")
    beta = 1.0 / (k_B * float(T))

    # Inner integral I(y) = integral_a^y exp(-beta U(z)) dz, then the outer
    # integral of exp(+beta U(y)) I(y) dy from x0 to b.  Both via quad.
    def _inner(y):
        val, _ = integrate.quad(lambda z: np.exp(-beta * U_func(z)), a, y, limit=200)
        return val

    def _outer(y):
        return np.exp(beta * U_func(y)) * _inner(y)

    val, _ = integrate.quad(_outer, x0, b, limit=200)
    return val / D
    # check: U=0 (callable returning 0), D=1e-9, T=300, x0=0, a=0, b=2 -> L^2/(2D)=4/(2e-9)=2.0e9 s.
    #        Linear potential U(x) = -F x with alpha = beta F has the exact closed form
    #        <t> = (1/(D*alpha)) * (L - (1 - exp(-alpha L))/alpha); e.g. beta F = 1 /m, L=2, D=1e-9
    #        gives 1.135335e9 s, reproduced to ~1e-15 relative error.  A Gaussian barrier of
    #        height DeltaU raises <t> by the Arrhenius factor ~ exp(beta DeltaU).
