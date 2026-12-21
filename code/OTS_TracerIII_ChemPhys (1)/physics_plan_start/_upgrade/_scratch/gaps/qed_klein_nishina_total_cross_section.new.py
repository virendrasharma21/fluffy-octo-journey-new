def qed_klein_nishina_total_cross_section(E_photon_keV):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Quantum Electrodynamics', 'Compton Scattering']
    function: "Total Klein-Nishina (Compton) cross section sigma_KN(x) obtained by INTEGRATING the QED differential cross section dsigma/dOmega over the full solid angle, dOmega = 2*pi*sin(theta) dtheta with theta in [0,pi] (scipy.integrate.quad). The differential cross section carries the photon-energy parameter x = E/(m_e c^2) explicitly through the Compton factor P(theta)=1/(1+x(1-cos theta)): dsigma/dOmega = (r_e^2/2) P^2 (P + 1/P - sin^2 theta). The energy dependence is propagated through the quadrature rather than reciting the closed-form total; r_e is the classical electron radius. Reduces to the Thomson limit sigma_T = (8 pi/3) r_e^2 as x -> 0."
    y_as_x: ['klein_nishina_cross_section', 'compton_edge_energy']
    :param E_photon_keV: "Incident photon energy in keV (x = E/(m_e c^2), with m_e c^2 = 510.99895 keV)"
    :return: "Total Compton/Klein-Nishina cross section sigma_KN in m^2 (per electron)"
    '''
    import numpy as _np
    from scipy import integrate as _integ
    r_e = const.physical_constants['classical electron radius'][0]   # ~2.8179403e-15 m
    mec2_keV = (m_e * c**2) / (1e3 * const.e)                        # 510.99895 keV
    x = float(E_photon_keV) / mec2_keV

    def dsigma_dOmega(theta):
        P = 1.0 / (1.0 + x * (1.0 - _np.cos(theta)))                # E'/E ratio
        return 0.5 * r_e**2 * P**2 * (P + 1.0 / P - _np.sin(theta)**2)

    def integrand(theta):
        return dsigma_dOmega(theta) * 2.0 * _np.pi * _np.sin(theta)  # azimuth done analytically

    sigma, _err = _integ.quad(integrand, 0.0, _np.pi, limit=300, epsabs=1e-40, epsrel=1e-12)
    return float(sigma)
    # check: x->0 -> Thomson sigma_T = (8 pi/3) r_e^2 = 6.6524587e-29 m^2 (E=0.001 keV agrees).
    #   E=510.99895 keV (x=1) -> closed-form KN sigma = 2 pi r_e^2 {(1+x)/x^2[2(1+x)/(1+2x)
    #   - ln(1+2x)/x] + ln(1+2x)/(2x) - (1+3x)/(1+2x)^2} = 2.8654e-29 m^2; quad reproduces it.
