def jerk_parameter(Omega_m, Omega_Lambda, w=-1.0, z=0.0):
    '''
    domain: ['Cosmology']
    subdomain: ['Friedmann Models']
    function: "Cosmographic jerk j(z) from the expansion history: with E(z)=sqrt(Omega_m(1+z)^3+Omega_de(1+z)^{3(1+w)}+Omega_Lambda) and q(z)=(1+z)E'/E-1, j=q(2q+1)+(1+z)dq/dz; H',q' from sympy.diff. Omega_de=1-Omega_m-Omega_Lambda (flat)."
    y_as_x: ['deceleration_parameter']
    :param Omega_m: "Present matter density parameter"
    :param Omega_Lambda: "Cosmological-constant density parameter (the non-evolving piece)"
    :param w: "Constant equation-of-state of the evolving dark-energy component Omega_de=1-Omega_m-Omega_Lambda (w=-1 reproduces LCDM)"
    :param z: "Redshift at which to evaluate the jerk"
    :return: "Dimensionless jerk parameter j(z) (=1 for pure LCDM)"
    '''
    import sympy as sp

    zs = sp.Symbol('z', nonnegative=True)
    Ode = 1.0 - Omega_m - Omega_Lambda
    E2 = (Omega_m * (1 + zs)**3
          + Ode * (1 + zs)**(3 * (1 + w))
          + Omega_Lambda)
    E = sp.sqrt(E2)
    Ep = sp.diff(E, zs)                    # dE/dz via symbolic differentiation
    q = (1 + zs) * Ep / E - 1             # deceleration parameter q(z)
    dq = sp.diff(q, zs)                   # dq/dz
    j_expr = q * (2 * q + 1) + (1 + zs) * dq
    return float(j_expr.subs(zs, z))
    # check: Om=0.3, OLam=0.7, w=-1 -> j=1.0 exactly (LCDM closed form, all z);
    #   flat wCDM j(0)=1+(9/2) w(1+w) Omega_de: w=-0.9, Ode=0.7 -> 0.7165 != 1.


def slow_roll_parameter_epsilon(V_callable, phi, M_pl=None, h=1e-6, return_eta=False):
    '''
    domain: ['Cosmology']
    subdomain: ['Inflation']
    function: "Slow-roll epsilon from the inflaton potential by differentiation: epsilon=(M_pl^2/2)(V'/V)^2 with V'(phi) from a central finite difference of the supplied V(phi); M_pl=sqrt(hbar c/(8 pi G)). Optional eta=M_pl^2 V''/V via the second derivative."
    y_as_x: []
    :param V_callable: "Callable V(phi): inflaton potential as a function of the field value phi (any consistent energy units)"
    :param phi: "Field value phi at which to evaluate the slow-roll parameter (same units assumed by V_callable)"
    :param M_pl: "Reduced Planck mass; if None computed as sqrt(hbar*c/(8*pi*G)). Pass M_pl=1 for reduced-Planck units"
    :param h: "Finite-difference step (in phi units) used for the numerical derivative"
    :param return_eta: "If True return the tuple (epsilon, eta) with eta=M_pl^2 V''/V; otherwise return epsilon"
    :return: "Slow-roll parameter epsilon (dimensionless), or (epsilon, eta) if return_eta"
    '''
    import numpy as np

    if M_pl is None:
        from scipy import constants as const
        M_pl = np.sqrt(const.hbar * const.c / (8.0 * np.pi * const.G))

    # Scale the finite-difference step to the field magnitude to avoid round-off:
    # ~eps_machine^(1/3) for the first derivative, ^(1/4) for the second.
    scale = max(abs(phi), 1.0)
    h1 = h * scale
    V0 = float(V_callable(phi))
    Vp = (float(V_callable(phi + h1)) - float(V_callable(phi - h1))) / (2.0 * h1)
    epsilon = 0.5 * M_pl**2 * (Vp / V0)**2
    if return_eta:
        h2 = max(h, 1e-4) * scale            # larger step: V'' is far more round-off sensitive
        Vpp = (float(V_callable(phi + h2)) - 2.0 * V0 + float(V_callable(phi - h2))) / h2**2
        eta = M_pl**2 * Vpp / V0
        return float(epsilon), float(eta)
    return float(epsilon)
    # check: V=0.5*m^2*phi^2, M_pl=1 -> epsilon=2/phi^2; phi=15 -> 2/225=0.008889;
    #   slow-roll ends epsilon=1 at phi=sqrt(2)*M_pl; eta for this V = 2*M_pl^2/phi^2 = epsilon.
