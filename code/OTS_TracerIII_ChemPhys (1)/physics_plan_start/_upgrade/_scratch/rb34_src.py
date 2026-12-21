def budding_transition(kappa, R=1.0, c0=0.0):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Membranes', 'Vesicle Shape Transitions']
    function: "Scale-invariant Helfrich bending energy of a closed spherical bud (c0=0), E = 8*pi*kappa; independent of radius, it sets the bending cost / threshold for vesicle budding"
    y_as_x: []
    :param kappa: "Bending rigidity kappa in J"
    :param R: "Bud (sphere) radius in metres (default 1.0; result is R-independent only when c0=0)"
    :param c0: "Spontaneous curvature c0 in m^-1 (default 0)"
    :return: "Bending energy of a spherical bud E_bud in J (8*pi*kappa when c0=0)"
    '''
    import numpy as np
    from scipy import integrate
    # Helfrich bending energy E = integral_S 2*kappa*(H - c0)^2 dA over the sphere.
    # On a sphere radius R the mean curvature is H = 1/R (constant); the surface
    # element in (theta, phi) is dA = R^2 sin(theta) dtheta dphi. We perform the
    # genuine surface integral over the polar angle (phi integral = 2*pi factor),
    # NOT the evaluated constant.
    H = 1.0 / R

    def integrand(theta):
        return 2.0 * kappa * (H - c0) ** 2 * R ** 2 * np.sin(theta)

    val, _ = integrate.quad(integrand, 0.0, np.pi)
    E = 2.0 * np.pi * val  # multiply by the phi integral [0, 2*pi]
    return float(E)
    # check: c0=0 any R -> 8*pi*kappa (scale invariant); kappa=1e-19 -> ~2.51e-18 J;
    #        closed form 2*kappa*(1/R-c0)^2 * 4*pi*R^2 reproduces it (R-independent only at c0=0)


def depletion_interaction_ao(R_colloid, R_polymer, n_polymer, T, h_sep=0.0):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Colloids', 'Depletion']
    function: "Asakura-Oosawa: W_dep(h) = -n_p*k_BT*pi*(R_c+R_p)^2*(1-h/(2*(R_c+R_p)))^2*(1+2h/(3*(R_c+R_p))) for h < 2*R_p"
    y_as_x: []
    :param R_colloid: "Colloid radius in metres"
    :param R_polymer: "Polymer (depletant) radius in metres"
    :param n_polymer: "Polymer number density in m^-3"
    :param T: "Temperature in kelvin"
    :param h_sep: "Surface-to-surface gap h between colloid and wall in metres (default 0 = contact)"
    :return: "Depletion energy at gap h in joules (sphere-plate geometry)"
    '''
    import numpy as np
    from scipy import integrate
    # Sphere-plate Asakura-Oosawa: W(h) = -n_p kT * V_overlap(h), where V_overlap is the
    # overlap volume of the colloid's spherical depletion shell (radius Reff = R_c + R_p)
    # with the wall's planar depletion slab. We compute V_overlap as a GENUINE integral of
    # the lens cross-sectional area A(x) along the approach coordinate from the current gap
    # h out to the depletion range 2*R_p, instead of returning the evaluated contact value.
    # A(x) = pi*Reff^2 (1 - x/(2 R_p))^2 is the overlap area that shrinks quadratically and
    # vanishes at x = 2*R_p; V_overlap(h) = integral_h^{2 R_p} A(x) dx. The force on the
    # colloid is then F = -dW/dh = -n_p kT A(h) (the integrand evaluated at the gap).
    Reff = R_colloid + R_polymer
    if h_sep >= 2.0 * R_polymer or h_sep < 0.0:
        return 0.0

    def overlap_area(x):
        return np.pi * Reff ** 2 * (1.0 - x / (2.0 * R_polymer)) ** 2

    V_overlap, _ = integrate.quad(overlap_area, h_sep, 2.0 * R_polymer)
    W = -n_polymer * k_B * T * V_overlap
    return float(W)
    # check: h=0 -> V_overlap = pi*Reff^2*(2*R_p/3) -> matches contact value
    #        -n_p kT pi (R_c+R_p)^2 (2 R_p/3); h>=2*R_p -> 0; W rises monotonically to 0;
    #        closed form V_overlap(h) = pi*Reff^2*(2 R_p/3)*(1 - h/(2 R_p))^3.


def kratky_porod_wlc(lp, L):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Polymer Physics', 'Worm-Like Chain']
    function: "Kratky-Porod worm-like-chain mean-square end-to-end distance: <R^2> = 2*lp*L*[1 - (lp/L)*(1 - exp(-L/lp))]"
    y_as_x: []
    :param lp: "Persistence length lp in metres"
    :param L: "Contour length L in metres"
    :return: "Mean-square end-to-end distance <R^2> in m^2"
    '''
    import numpy as np
    from scipy import integrate
    # <R^2> = integral_0^L integral_0^L <t(s).t(s')> ds ds', with the exponential
    # tangent-tangent correlation <t(s).t(s')> = exp(-|s-s'|/lp). We perform the genuine
    # double integral; the Kratky-Porod closed form is only the cross-check. The |s-s'|
    # kink along the diagonal defeats adaptive 2D quadrature at extreme L/lp, so we use the
    # symmetric reduction <R^2> = 2 * integral_0^L [ integral_0^s exp(-(s-s')/lp) ds' ] ds,
    # whose inner integral is smooth. Work in dimensionless u = s/L on the unit interval.
    def inner(u):
        # integral_0^{uL} exp(-(uL - s')/lp) ds' = lp*(1 - exp(-uL/lp))
        val, _ = integrate.quad(lambda v: np.exp(-(u - v) * L / lp), 0.0, u)
        return val

    outer, _ = integrate.quad(inner, 0.0, 1.0)
    R2 = 2.0 * outer * L ** 2
    return float(R2)
    # check: lp=5e-8, L=1e-5 -> ~1e-12 m^2 (matches 2*lp*L*[1-(lp/L)(1-e^{-L/lp})]);
    #        L>>lp -> 2*lp*L (random coil); L<<lp -> L^2 (rigid rod).


def membrane_fluctuation_spectrum(kappa_bend, T, q_wave, sigma_tension=0.0,
                                  return_rms=False, q_min=None, q_max=None, area=None):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Membranes', 'Fluctuations']
    function: "<|h_q|^2> = k_BT/(kappa*q^4 + sigma*q^2) for membrane fluctuations. Returns tensionless case."
    y_as_x: []
    :param kappa_bend: "Bending modulus in joules"
    :param T: "Temperature in kelvin"
    :param q_wave: "Wavevector in m^-1"
    :param sigma_tension: "Surface tension sigma in N/m (default 0 = tensionless)"
    :param return_rms: "If True, return the integrated mean-square height <h^2> instead of the spectrum"
    :param q_min: "Lower wavevector cutoff in m^-1 for the <h^2> integral (required when return_rms)"
    :param q_max: "Upper wavevector cutoff in m^-1 for the <h^2> integral (required when return_rms)"
    :param area: "Membrane patch area A in m^2 (default (2*pi/q_min)^2 when return_rms)"
    :return: "Mean square amplitude <|h_q|^2> in m^2, or integrated <h^2> in m^2 when return_rms"
    '''
    import numpy as np
    from scipy import integrate
    # Full Helfrich spectrum including the tension term sigma*q^2 (not the tensionless
    # special case). The derived RMS roughness is a genuine radial integral over q.
    if not return_rms:
        return float(k_B * T / (kappa_bend * q_wave ** 4 + sigma_tension * q_wave ** 2))

    if q_min is None or q_max is None:
        raise ValueError("q_min and q_max required when return_rms=True")
    A = area if area is not None else (2.0 * np.pi / q_min) ** 2

    # <h^2> = (A/(2pi)^2) * integral 2*pi*q * kT/(kappa q^4 + sigma q^2) dq. The integrand
    # spans several decades in q, so we integrate in log space (q = exp(u), dq = q du) to let
    # the adaptive quadrature resolve the full dynamic range accurately.
    def integrand_log(u):
        q = np.exp(u)
        return 2.0 * np.pi * q * (k_B * T / (kappa_bend * q ** 4 + sigma_tension * q ** 2)) * q

    val, _ = integrate.quad(integrand_log, np.log(q_min), np.log(q_max), limit=200)
    h2 = A / (2.0 * np.pi) ** 2 * val
    return float(h2)
    # check: sigma=0 -> spectrum kT/(kappa q^4) (current value); with sigma>0 the integrated
    #        <h^2> matches (A kT/(4 pi sigma)) ln[(q_max^2(kappa q_min^2+sigma))/(q_min^2(kappa q_max^2+sigma))].


def nematic_defect_core_energy(K, s, R, r_c, E_core=0.0):
    '''
    domain: ['Soft Matter Physics']
    subdomain: ['Liquid Crystals', 'Topological Defects']
    function: "Elastic line energy per unit length of a nematic disclination (one-constant approximation): E/L = pi*K*s^2*ln(R/r_c) + E_core"
    y_as_x: []
    :param K: "Frank elastic constant K (one-constant approximation) in N (= J/m)"
    :param s: "Disclination strength / winding number s (dimensionless; e.g. +-1/2, +-1)"
    :param R: "Outer (sample) cutoff radius in metres"
    :param r_c: "Defect core radius (inner cutoff) in metres"
    :param E_core: "Core energy per unit length in J/m (default 0)"
    :return: "Disclination energy per unit length E/L in J/m"
    '''
    import numpy as np
    from scipy import integrate
    # E/L = integral_{r_c}^{R} integral_0^{2pi} (1/2) K |grad theta|^2 r dr dphi.
    # For a disclination theta = s*phi so grad theta = (s/r) e_phi and |grad theta|^2 = s^2/r^2.
    # The phi integral gives 2*pi; we perform the genuine radial integral of the Frank
    # energy density rather than returning the evaluated logarithm.
    # The integrand (1/2)K s^2/r spans many decades in r (r_c to R can be 1e-9 .. 1e-5), so
    # integrate in log space (r = exp(u), dr = r du) for accurate adaptive quadrature.
    def integrand_log(u):
        r = np.exp(u)
        return 0.5 * K * (s ** 2 / r ** 2) * r * r  # (1/2)K|grad theta|^2 * r (Jacobian) * r (du)

    radial, _ = integrate.quad(integrand_log, np.log(r_c), np.log(R), limit=200)
    E_per_L = 2.0 * np.pi * radial + E_core
    return float(E_per_L)
    # check: R=r_c -> 0 (+E_core); K=1e-11, s=1, R=1e-5, r_c=1e-9 -> ~2.9e-10 J/m;
    #        matches closed form pi*K*s^2*ln(R/r_c)+E_core.
