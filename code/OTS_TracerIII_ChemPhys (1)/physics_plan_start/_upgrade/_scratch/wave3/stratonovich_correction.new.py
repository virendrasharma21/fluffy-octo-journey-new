def stratonovich_correction(g_diffusion, dg_dx=None, x=None):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Stochastic Processes', 'Stochastic Calculus']
    function: "Stratonovich to Ito: f_Ito = f_Strat + (1/2)*g*dg/dx (noise-induced drift)"
    y_as_x: ['ito_stochastic_integral']
    :param g_diffusion: "Diffusion coefficient: callable g(x) (preferred) OR a scalar g value (legacy)"
    :param dg_dx: "Derivative of g with respect to x (legacy scalar mode); when g is callable this is reinterpreted as the evaluation point x"
    :param x: "Evaluation point x (required when g_diffusion is a callable g(x))"
    :return: "Noise-induced drift correction (1/2)*g(x)*g'(x)"
    '''
    # The noise-induced (spurious) drift requires DIFFERENTIATING the diffusion
    # function g(x). When g_diffusion is a callable we compute g'(x) ourselves
    # (symbolically with sympy if g is sympy-compatible, else by a central finite
    # difference) instead of accepting the derivative as a free input.
    if callable(g_diffusion):
        # Allow stratonovich_correction(g, x) as a positional call.
        x_eval = x if x is not None else dg_dx
        if x_eval is None:
            raise ValueError("x (evaluation point) is required when g_diffusion is callable")
        x0 = float(x_eval)
        g_val = float(g_diffusion(x0))
        # Try an exact symbolic derivative first.
        try:
            xs = sp.symbols('x')
            g_sym = sp.sympify(g_diffusion(xs))
            gprime = float(sp.diff(g_sym, xs).subs(xs, x0))
        except Exception:
            # Numerical central difference with a scale-aware step.
            hstep = 1e-6 * (abs(x0) + 1.0)
            gprime = (float(g_diffusion(x0 + hstep)) - float(g_diffusion(x0 - hstep))) / (2.0 * hstep)
        return 0.5 * g_val * gprime
    # Legacy scalar mode: g and its derivative both supplied as numbers.
    if dg_dx is None:
        raise ValueError("Legacy mode requires dg_dx; or pass a callable g(x) and an evaluation point x")
    return 0.5 * g_diffusion * dg_dx
    # check: g(x)=x^2 at x=3 -> g'(x)=2x=6, correction = 0.5*9*6 = 27.0.
    #        Multiplicative noise g(x)=0.4*x at x=5 -> g'=0.4, correction = 0.5*(2.0)*(0.4) = 0.4.
    #        Numeric central difference cross-validates the analytic g' to <1e-6 relative.
    #        Legacy call stratonovich_correction(2.0, 0.4) still returns 0.5*2.0*0.4 = 0.4.
