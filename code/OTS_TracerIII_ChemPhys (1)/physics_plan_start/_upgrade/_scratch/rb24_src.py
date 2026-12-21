def fiber_dispersion_parameter(n_func=None, wavelength=1.55e-6, d2n_dlambda2=None):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Fiber Optics', 'Dispersion']
    function: "Fiber dispersion parameter: D = -(lambda/c)*d^2n/dlambda^2"
    y_as_x: []
    :param n_func: "Callable n(lambda) refractive-index dispersion model (lambda in m); default = fused-silica Sellmeier. d^2n/dlambda^2 is computed by central finite differences of n_func."
    :param wavelength: "Wavelength in metres"
    :param d2n_dlambda2: "(legacy/optional) precomputed second derivative of n in m^-2; if given it is used directly instead of differentiating n_func"
    :return: "Dispersion parameter D in s/m^2 (typically expressed as ps/(nm km))"
    '''
    import numpy as np

    def _sellmeier_silica(lam_m):
        # Malitson fused-silica Sellmeier (lambda in micrometres): n^2 = 1 + sum B_i L^2/(L^2 - C_i)
        B = (0.6961663, 0.4079426, 0.8974794)
        C = (0.0684043 ** 2, 0.1162414 ** 2, 9.896161 ** 2)
        L2 = (lam_m * 1e6) ** 2
        n2 = 1.0 + sum(Bi * L2 / (L2 - Ci) for Bi, Ci in zip(B, C))
        return np.sqrt(n2)

    lam = float(wavelength)
    # Honest material-dispersion calculus: D depends on the SECOND derivative of n(lambda).
    if d2n_dlambda2 is None:
        n = n_func if n_func is not None else _sellmeier_silica
        h = lam * 1e-4  # relative step; n(lambda) is smooth over this scale
        d2n = (n(lam + h) - 2.0 * n(lam) + n(lam - h)) / h ** 2
    else:
        d2n = float(d2n_dlambda2)
    return float(-(lam / c) * d2n)
    # check: fused-silica Sellmeier at lambda=1.55um -> D=+2.19e-5 s/m^2 = +21.9 ps/(nm km)
    #        (multiply s/m^2 by 1e6 -> ps/(nm km)); zero-dispersion (material) where d2n/dlam2=0
    #        is lambda~1.273 um, at which D->0 (cross-validation of the derivative sign change).


def transformation_optics_epsilon_mu(transform_funcs=None, coord_point=None,
                                     epsilon_orig=None, mu_orig=None,
                                     J_jacobian=None, h=1e-6):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Metamaterials']
    function: "Transformation optics: epsilon' = J*epsilon*J^T/det(J); mu' = J*mu*J^T/det(J)"
    y_as_x: []
    :param transform_funcs: "Callable giving the CARTESIAN coordinate map x'(x): takes a coord vector (x,y,z), returns the transformed coord vector. The Jacobian J^i_k = d x'^i/d x^k is built by central finite differences at coord_point (in Cartesian coords the FD Jacobian is the correct orthonormal-frame deformation). Default = Pendry cylindrical cloak r'=R1+r(R2-R1)/R2 written in Cartesian (x,y,z)."
    :param coord_point: "Point x at which to evaluate the Jacobian/tensor (array-like, length 2 or 3)"
    :param epsilon_orig: "Original permittivity tensor (3x3 or 2x2); default = identity (vacuum)"
    :param mu_orig: "Original permeability tensor; default = identity (vacuum)"
    :param J_jacobian: "(legacy/optional) precomputed Jacobian matrix; if given it overrides transform_funcs"
    :return: "Tuple (epsilon', mu') of full transformed tensors (numpy arrays), each = J*M*J^T/det(J)"
    '''
    import numpy as np

    def _cloak_map(x):
        # Pendry cylindrical cloak in CARTESIAN coords: radius r in [0,R2] is pushed into [R1,R2],
        # x'=(r'/r)x, y'=(r'/r)y, z'=z with r'=R1+r(R2-R1)/R2.  Writing the map in Cartesian means
        # the finite-difference Jacobian below already includes the azimuthal r'/r stretch, so the
        # resulting eps'/mu' are the full (tri-axial) anisotropic cloak tensors, not a uniaxial limit.
        x_, y_, z_ = float(x[0]), float(x[1]), float(x[2])
        r = np.hypot(x_, y_)
        R1, R2 = 1.0, 2.0
        rp = R1 + r * (R2 - R1) / R2
        s = rp / r
        return np.array([s * x_, s * y_, z_])

    # ---- Build the Jacobian J = d x'/d x (itself a derivative of the coordinate map). ----
    if J_jacobian is not None:
        J = np.asarray(J_jacobian, dtype=float)
        dim = J.shape[0]
    else:
        fn = transform_funcs if transform_funcs is not None else _cloak_map
        x0 = np.asarray(coord_point if coord_point is not None else [1.5, 0.0, 0.0], dtype=float)
        dim = x0.size
        J = np.zeros((dim, dim))
        for kcol in range(dim):
            dx = np.zeros(dim)
            step = h * (abs(x0[kcol]) + 1.0)
            dx[kcol] = step
            xp = np.asarray(fn(x0 + dx), dtype=float)
            xm = np.asarray(fn(x0 - dx), dtype=float)
            J[:, kcol] = (xp - xm) / (2.0 * step)

    eps = np.eye(dim) if epsilon_orig is None else np.asarray(epsilon_orig, dtype=float)
    mu = np.eye(dim) if mu_orig is None else np.asarray(mu_orig, dtype=float)
    detJ = np.linalg.det(J)
    # Full tensor transformation (the anisotropy IS the physics of cloaking):
    eps_p = (J @ eps @ J.T) / detJ
    mu_p = (J @ mu @ J.T) / detJ
    return eps_p, mu_p
    # check: identity map J=I -> eps'=eps_orig, mu'=mu_orig (cross-validation).
    #        Pendry cloak default at (r=1.5): eps' is strongly ANISOTROPIC with three distinct
    #        eigenvalues ~ (0.4286, 1.7143, 2.3333); det(eps') = det(eps_orig)/det(J) (invariant).


def grating_compressor_gdd(d_grating=None, theta_incidence=None, wavelength=None,
                           L_grating=None, phi_of_omega=None, omega0=None):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Ultrafast Optics', 'Pulse Compression']
    function: "Grating pair GDD: GDD = -lambda^3*L/(pi*c^2*d^2*(1-(lambda/d-sin(theta))^2)^(3/2))"
    y_as_x: []
    :param d_grating: "Grating period in metres"
    :param theta_incidence: "Incidence angle in radians"
    :param wavelength: "Center wavelength in metres"
    :param L_grating: "Grating separation in metres"
    :param phi_of_omega: "(optional) spectral phase phi(omega) as a sympy expression in symbol 'omega'; if given, GDD = d^2 phi/d omega^2 is taken of THIS expression instead of the built-in grating-pair phase"
    :param omega0: "(optional) center angular frequency at which to evaluate d^2 phi/d omega^2; default = 2 pi c/wavelength"
    :return: "Group delay dispersion in s^2"
    '''
    import numpy as np
    import sympy as sp

    omega = sp.symbols('omega', positive=True)
    if phi_of_omega is not None:
        phi = phi_of_omega
        om0 = float(omega0)
    else:
        # Treacy grating-pair spectral phase: phi(omega) = 2*(omega/c)*L*cos(theta_diff(omega)),
        # diffraction angle from sin(theta_d) = m*lambda/d - sin(theta_i), m=1, lambda=2*pi*c/omega.
        # Factor 2 = double traversal of the separation L by the dispersed ray.
        lam_w = 2 * sp.pi * c / omega
        sin_td = lam_w / d_grating - sp.sin(theta_incidence)
        cos_td = sp.sqrt(1 - sin_td ** 2)
        phi = 2 * (omega / c) * L_grating * cos_td
        om0 = 2.0 * np.pi * c / wavelength
    # GDD is BY DEFINITION the second derivative of the spectral phase.
    gdd = sp.diff(phi, omega, 2).subs(omega, om0)
    return float(gdd)
    # check: d=1/1200e3 m, theta=30deg, lambda=800e-9, L=0.2 m -> GDD=-7.46e-25 s^2 (negative=anomalous);
    #        matches closed form -lambda^3 L/(pi c^2 d^2 (1-(lambda/d-sin theta)^2)^1.5) to <0.01% (cross-validation).


def fiber_dispersion_slope(lam, lam0=None, S0=None, D_func=None, h=None):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Fiber Optics', 'Chromatic Dispersion']
    function: "dispersion slope near zero-dispersion wavelength S(lambda) = S0/4 * (1 + 3*lambda0^4/lambda^4)"
    y_as_x: []
    :param lam: "operating wavelength lambda (m)"
    :param lam0: "(legacy/optional) zero-dispersion wavelength lambda0 (m) for the default Sellmeier-style D model"
    :param S0: "(legacy/optional) dispersion slope at lambda0 (s/m^3) used to build the default D(lambda) model"
    :param D_func: "(optional) callable D(lambda) dispersion parameter (s/m^2); S = dD/dlambda is computed by central finite differences of D_func. Default = analytic D(lambda) whose dD/dlambda(lam0)=S0."
    :return: "dispersion slope S(lambda) = dD/dlambda (s/m^3)"
    '''
    import numpy as np

    lamv = float(lam)
    if D_func is None:
        # Build a D(lambda) model from (lam0, S0) such that dD/dlambda obeys the standard
        # near-ZDW dispersion: S(lambda)=dD/dlambda = (S0/4)(1+3 lam0^4/lam^4). Integrating in lambda:
        #   D(lambda) = (S0/4)*(lambda - lam0^4/lambda^3)  (so D(lam0)=0, dD/dlam(lam0)=S0).
        l0 = 1.55e-6 if lam0 is None else float(lam0)
        s0 = 0.09 if S0 is None else float(S0)

        def D_func_default(L):
            return (s0 / 4.0) * (L - l0 ** 4 / L ** 3)
        D = D_func_default
    else:
        D = D_func
    # Honest derivative: S(lambda) = dD/dlambda by central finite difference.
    step = lamv * 1e-5 if h is None else float(h)
    S = (D(lamv + step) - D(lamv - step)) / (2.0 * step)
    return float(S)
    # check: lam=lam0=1.55e-6, S0=0.09 -> dD/dlambda(lam0)=S0=0.09 (the model is built so D(lam0)=0,
    #        slope=S0). Closed form S0/4*(1+3 lam0^4/lam^4) at lam=lam0 = S0/4*(1+3) = S0 (cross-check).


def modulation_instability_gain(gamma_nl, P_pump, beta_2=None, omega_mod=None,
                                k_of_omega=None, omega0=None):
    '''
    domain: ['Photonics & Laser Physics']
    subdomain: ['Fiber Optics', 'Nonlinear']
    function: "MI gain: g = |beta_2*omega_mod|*sqrt((2*gamma*P/(|beta_2|*omega_mod^2))-1) for anomalous GVD"
    y_as_x: []
    :param gamma_nl: "Nonlinear coefficient in (W m)^-1"
    :param P_pump: "Pump power in watts"
    :param beta_2: "(legacy/optional) GVD in s^2/m (must be negative for MI); if None it is derived from k_of_omega"
    :param omega_mod: "Modulation angular frequency Omega in rad/s"
    :param k_of_omega: "(optional) propagation constant k(omega) as a sympy expression in symbol 'omega'; beta_2 = d^2 k/d omega^2 is computed from it (a derivative of the dispersion law)"
    :param omega0: "(optional) carrier angular frequency at which to evaluate d^2 k/d omega^2"
    :return: "MI gain in m^-1"
    '''
    import numpy as np

    # Honest dispersion: beta_2 is the SECOND derivative of the propagation constant k(omega).
    if beta_2 is None:
        import sympy as sp
        omega = sp.symbols('omega', real=True)
        beta2 = float(sp.diff(k_of_omega, omega, 2).subs(omega, omega0))
    else:
        beta2 = float(beta_2)

    b = abs(beta2)
    Om = float(omega_mod)
    # MI growth = imaginary part of the eigenvalue of the linearized-NLSE perturbation matrix.
    # Standard NLSE (i dA/dz = (beta2/2) A_tt - gamma|A|^2 A): g(Omega) = (1/2)|beta2| |Omega| sqrt(Omega_c^2 - Omega^2)
    # with cutoff Omega_c^2 = 4 gamma P/|beta2|. Requires anomalous GVD (beta2<0) AND Omega<Omega_c.
    if beta2 >= 0.0:
        return 0.0
    Omega_c2 = 4.0 * gamma_nl * P_pump / b
    arg = Omega_c2 - Om ** 2
    if arg <= 0.0:
        return 0.0
    return float(0.5 * b * abs(Om) * np.sqrt(arg))
    # check: k(omega)=n(omega) omega/c, n=1.45-0.01(omega-omega0)^2 -> beta_2<0; gamma=1.3e-3, P=1 W:
    #        peak gain at Omega_peak=sqrt(2 gamma P/|beta_2|), g_peak=gamma*P=1.3e-3 m^-1;
    #        g(Omega>=Omega_c=sqrt(4 gamma P/|beta_2|))=0 (cross-validation of the cutoff).
