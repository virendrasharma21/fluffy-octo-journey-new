def gr_weak_lensing_convergence_power(l_multipole, P_matter, chi_s, Omega_m=0.315, H0=2.18e-18):
    """
    domain: ['General Relativity']
    subdomain: ['Gravitational Lensing']
    function: "Weak-lensing convergence power spectrum via the Limber line-of-sight integral: P_kappa(l) = integral_0^{chi_s} [W(chi)^2 / chi^2] P_delta(k=l/chi, chi) dchi, with lensing kernel W(chi)=(3/2)(H0/c)^2 Omega_m (chi/a)(chi_s-chi)/chi_s and a=1 (comoving, static-matter test). The integral over comoving distance is done with scipy.integrate.quad; P_matter is now a CALLABLE P_delta(k, chi)->power (m^3), not a scalar."
    y_as_x: ['lensing_convergence']
    :param l_multipole: "Angular multipole l (dimensionless)"
    :param P_matter: "Callable P_delta(k, chi) returning the 3D matter power spectrum (m^3) at comoving wavenumber k=l/chi (1/m) and distance chi (m)"
    :param chi_s: "Comoving distance to the source plane in metres"
    :param Omega_m: "Matter density parameter (default 0.315)"
    :param H0: "Hubble constant in SI (1/s); default 2.18e-18 ~ 67.3 km/s/Mpc"
    :return: "Convergence angular power spectrum C_l = P_kappa(l) (dimensionless)"
    """
    pref = 1.5 * (H0 / c) ** 2 * Omega_m

    def kernel_sq_over_chi2(chi):
        # W(chi) = (3/2)(H0/c)^2 Omega_m * (chi / a(chi)) * (chi_s - chi)/chi_s, a=1 (static test)
        W = pref * chi * (chi_s - chi) / chi_s
        return (W ** 2) / chi ** 2

    def integrand(chi):
        k = l_multipole / chi
        return kernel_sq_over_chi2(chi) * P_matter(k, chi)

    # avoid the chi=0 (k->inf) and chi=chi_s (W=0) endpoints; both contribute negligibly
    eps = chi_s * 1e-6
    val, _ = integrate.quad(integrand, eps, chi_s - eps, limit=200)
    return val
    # check: P_delta(k,chi)=A k^-2 with A>0, chi_s=3 Gpc, l=1000 -> finite positive C_l.
    #        Thin-lens cross-validation: a narrow P_delta peaked at chi_l collapses the
    #        Limber integral to the single-plane value W(chi_l)^2/chi_l^2 * P(l/chi_l) * width.
