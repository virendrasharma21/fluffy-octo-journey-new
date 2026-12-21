def gr_flrw_einstein_tensor_friedmann(a_val, adot, addot, rho=None, p=None, Lambda=0.0):
    '''
    domain: ['General Relativity', 'Cosmology']
    subdomain: ['Einstein Field Equations', 'FLRW Cosmology', 'Tensor Calculus']
    function: "Einstein tensor G_{mu nu} of the spatially flat FLRW metric diag(-c^2, a^2, a^2, a^2), COMPUTED by full tensor calculus: the metric with a generic scale factor a(t) is built symbolically, its Christoffel symbols are formed by differentiating the metric, the Riemann tensor and its Ricci contraction are assembled, the Ricci scalar is traced, and G_{mu nu}=R_{mu nu}-(1/2)R g_{mu nu} is returned (einstein_tensor_general). The DERIVED results are the two Friedmann equations: the time-time component gives G_tt = 3*adot^2/a^2 (-> H^2 = 8 pi G rho/3 + Lambda c^2/3) and the space-space component gives G_xx = -(2 a addot + adot^2)/c^2 (-> the acceleration equation). When rho and p are supplied the function also returns the Friedmann-equation residuals from G_{mu nu} = (8 pi G/c^4) T_{mu nu} + Lambda g_{mu nu}; these are ~0 only on a true solution. No Friedmann closed form is used in the body -- they emerge from the symbolic curvature chain; the closed forms appear only as the inline cross-check."
    y_as_x: ['einstein_tensor_general', 'ricci_tensor_general', 'ricci_scalar_general', 'christoffel_symbols', 'friedmann_equation_flat', 'friedmann_acceleration_equation']
    :param a_val: "Scale factor a(t) at the evaluation epoch (dimensionless, > 0)"
    :param adot: "First time derivative da/dt at the epoch (1/s); Hubble rate H = adot/a"
    :param addot: "Second time derivative d2a/dt2 at the epoch (1/s^2)"
    :param rho: "Optional total mass-energy density in kg/m^3; if given, the H^2 Friedmann residual is returned"
    :param p: "Optional total pressure in Pa (J/m^3); if given with rho, the acceleration residual is returned"
    :param Lambda: "Cosmological constant in 1/m^2 (default 0); enters both Friedmann equations"
    :return: "Dict with keys G_tt, G_xx (numeric Einstein-tensor components, computed via the tensor engine), H (=adot/a), and -- when rho/p supplied -- friedmann_residual and acceleration_residual (~0 on solution)"
    '''
    t_ = sp.Symbol('t', real=True)
    a_ = sp.Function('a')(t_)
    x_, y_, z_ = sp.symbols('x y z', real=True)
    coords = [t_, x_, y_, z_]
    # Flat FLRW metric, signature -+++; c kept explicit so G_tt carries the right units.
    metric = sp.diag(-c ** 2, a_ ** 2, a_ ** 2, a_ ** 2)
    # Tensor-calculus chain (NOT a closed form): Christoffel -> Riemann -> Ricci -> scalar -> Einstein.
    Gt = einstein_tensor_general(metric, coords)
    ad_ = sp.diff(a_, t_)
    add_ = sp.diff(a_, t_, 2)
    # Substitute the numeric scale factor and its derivatives at this epoch.
    subs = {add_: float(addot), ad_: float(adot), a_: float(a_val)}
    G_tt = float(sp.simplify(Gt[0, 0]).subs(subs))
    G_xx = float(sp.simplify(Gt[1, 1]).subs(subs))
    H = float(adot) / float(a_val)
    out = {"G_tt": G_tt, "G_xx": G_xx, "H": H}
    if rho is not None:
        # Field eq with cosmological constant: G_{mu nu} + Lambda g_{mu nu} = (8 pi G/c^4) T_{mu nu},
        # i.e. G_{mu nu} = (8 pi G/c^4) T_{mu nu} - Lambda g_{mu nu}. For a comoving perfect fluid,
        # T_tt = rho*c^4 (T^t_t = -rho c^2 lowered with g_tt = -c^2 gives +rho c^4). With g_tt = -c^2:
        # G_tt = 8 pi G rho + Lambda c^2  <=>  H^2 = (8 pi G/3) rho + Lambda c^2/3 (Friedmann I).
        rhs_tt = (8.0 * np.pi * G / c ** 4) * (rho * c ** 4) - Lambda * (-c ** 2)
        # Normalise by the (always non-zero) time-time curvature scale 3 adot^2/a^2 so the residual
        # stays meaningful even when the matter content makes a component pass through zero.
        scale_tt = 3.0 * float(adot) ** 2 / float(a_val) ** 2 + abs(Lambda) * c ** 2
        out["friedmann_residual"] = (G_tt - rhs_tt) / (scale_tt if scale_tt > 0 else 1.0)
        if p is not None:
            # Spatial field eq: G_xx = (8 pi G/c^4) T_xx - Lambda g_xx, with T_xx = p*a^2, g_xx = a^2.
            rhs_xx = (8.0 * np.pi * G / c ** 4) * (p * a_val ** 2) - Lambda * (a_val ** 2)
            # G_xx = -(2 a addot + adot^2)/c^2 can vanish for dust (p=0); normalise by the magnitude
            # of its constituent terms (non-zero whenever adot != 0), not by G_xx itself.
            scale_xx = (2.0 * abs(a_val * addot) + adot ** 2) / c ** 2 + abs(Lambda) * a_val ** 2
            out["acceleration_residual"] = (G_xx - rhs_xx) / (scale_xx if scale_xx > 0 else 1.0)
    return out
    # check: G_tt computed by the engine == 3*adot^2/a^2 (pure geometry) and
    #        G_xx == -(2*a*addot + adot^2)/c^2, both to ~1e-9 rel.
    #        For a matter-dominated solution a=1, H=adot, with rho = 3 H^2/(8 pi G) and p=0,
    #        Lambda=0 -> friedmann_residual ~ 0; acceleration residual ~0 when addot=-(4 pi G/3) rho a.
