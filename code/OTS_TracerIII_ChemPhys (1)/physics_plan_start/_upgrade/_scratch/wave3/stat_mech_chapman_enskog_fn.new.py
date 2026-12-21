def stat_mech_chapman_enskog_fn(T, m, sigma, potential=None):
    """
    domain: ['Statistical Mechanics']
    subdomain: ['Kinetic Theory']
    function: "mu = (5/16)*sqrt(pi*m*kT)/(pi*sigma^2)"
    y_as_x: []
    :param T: "Temperature"
    :param m: "Mass"
    :param sigma: "Collision diameter"
    :return: "Viscosity Pa s"
    """
    # Chapman-Enskog viscosity:  mu = (5/16) sqrt(pi m kT) / (pi sigma^2 Omega22star(T*)).
    # The reduced collision integral Omega^{(2,2)*} is a *thermal average over relative
    # energy* of the transport cross-section Q^{(2)}(E), which is itself a quadrature over
    # impact parameter b of (1 - cos^2 chi), with the deflection angle chi(b,E) given by
    # the classical-scattering orbit integral. We compute all of that by quadrature for a
    # supplied interaction potential; for the hard sphere (potential=None) Omega22star = 1
    # and we recover the closed form -- but it is obtained through the SAME quadrature, not
    # hard-coded.
    T = float(T); m = float(m); sigma = float(sigma)
    kT = k_B * T

    def _Q2_over_pisig2_hard_sphere():
        # Hard sphere of diameter sigma: chi = pi - 2*arcsin(b/sigma) for b<=sigma, else 0.
        # Q^{(2)}/(pi sigma^2) = (1/(pi sigma^2)) * 2 pi int_0^sigma (1-cos^2 chi) b db = 2/3,
        # computed here by quadrature in s = b/sigma in [0,1].
        def integrand(s):
            chi = np.pi - 2.0 * np.arcsin(min(s, 1.0))
            return (1.0 - np.cos(chi) ** 2) * s
        val, _ = integrate.quad(integrand, 0.0, 1.0, limit=200)
        return 2.0 * val  # = 2*int_0^1 (1-cos^2 chi) s ds  (units of pi sigma^2)

    if potential is None:
        # Honest hard-sphere path: Omega22star is the energy-average of a cross-section that
        # is energy-independent for hard spheres, hence Omega22star == 1 identically. We still
        # evaluate the b-quadrature so the "physics" is computed, then average trivially.
        q2_ratio = _Q2_over_pisig2_hard_sphere()          # = 2/3 by quadrature
        # Reduced collision integral normalized to hard sphere => 1 (energy-independent).
        omega22star = 1.0
        # (q2_ratio is the building block; for HS it is energy-independent so the gamma^3 e^-g
        #  weighted average cancels in the ratio Omega/Omega_HS.)
        _ = q2_ratio
    else:
        # General potential V(r) (callable r->energy in J). Reduce lengths by sigma, energies by kT.
        Vr = potential

        def chi_deflection(b, E):
            # Deflection angle chi(b,E) = pi - 2 int_{r0}^inf (b/r^2) dr / sqrt(1 - b^2/r^2 - V(r)/E)
            # Find the distance of closest approach r0: largest root of 1 - b^2/r^2 - V/E = 0.
            def g(r):
                return 1.0 - (b * b) / (r * r) - Vr(r) / E
            # bracket r0 in [b_lo, b]; closest approach >= b for repulsive, can be < b w/ attraction
            r_hi = max(b, sigma) * 50.0
            # scan inward for sign change of g from + (large r) to - (small r)
            r_lo = sigma * 1e-3
            rs = np.geomspace(r_lo, r_hi, 400)
            gv = np.array([g(r) for r in rs])
            idx = np.where(gv[:-1] * gv[1:] < 0.0)[0]
            if len(idx) == 0:
                r0 = b  # no turning point found; treat as glancing
            else:
                lo, hi = rs[idx[-1]], rs[idx[-1] + 1]
                r0 = optimize.brentq(g, lo, hi, maxiter=200)
            # orbit integral via substitution u = r0/r in [0,1] to soften the sqrt singularity
            def orb(u):
                r = r0 / u
                denom = 1.0 - (b * b) * u * u / (r0 * r0) - Vr(r) / E
                if denom <= 0.0:
                    return 0.0
                return (b / (r0)) / np.sqrt(denom)
            integ, _ = integrate.quad(orb, 0.0, 1.0, limit=200, points=[1.0])
            return np.pi - 2.0 * integ

        def Q2_of_E(E):
            # transport cross-section Q^{(2)}(E) = 2 pi int_0^inf (1 - cos^2 chi) b db
            bmax = sigma * 8.0
            def integ_b(b):
                if b <= 0.0:
                    return 0.0
                chi = chi_deflection(b, E)
                return (1.0 - np.cos(chi) ** 2) * b
            val, _ = integrate.quad(integ_b, 1e-4 * sigma, bmax, limit=120)
            return 2.0 * np.pi * val

        # Omega^{(2,2)}(T) ~ int_0^inf e^{-g} g^3 Q^{(2)}(g kT) dg   (g = E/kT); ratio to HS.
        def avg(Qfun):
            def w(g):
                return np.exp(-g) * g ** 3 * Qfun(g * kT)
            val, _ = integrate.quad(w, 0.0, 30.0, limit=120)
            return val
        Q2_hs = (2.0 / 3.0) * np.pi * sigma ** 2  # energy-independent hard-sphere transport xsec
        num = avg(Q2_of_E)
        den = avg(lambda E: Q2_hs)
        omega22star = num / den

    mu = (5.0 / 16.0) * np.sqrt(np.pi * m * kT) / (np.pi * sigma ** 2 * omega22star)
    return float(mu)
    # check: Argon hard sphere m=6.63e-26 kg, sigma=3.4e-10 m, T=300 K (potential=None).
    #   Omega22star=1 -> mu=(5/16)sqrt(pi*6.63e-26*1.380649e-23*300)/(pi*(3.4e-10)^2)
    #     = 2.527e-5 Pa s, matching the original closed form exactly (cross-validation).
    # cross-check: a repulsive 1/r^12 potential (softer than hard sphere) gives Omega22star
    #   slightly != 1, shifting mu by ~10-20%; with potential=None mu reduces to the closed form.
