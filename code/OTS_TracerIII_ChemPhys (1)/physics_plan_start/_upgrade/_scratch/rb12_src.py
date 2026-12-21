def fission_fragment_kinetic_energy(Z1, A1, Z2, A2, r0=1.8e-15):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Nuclear Physics', 'Fission']
    function: "Fission fragment KE: most energy goes to fragments (~170 MeV for U-235), split inversely as masses"
    y_as_x: []
    :param Z1: "Light fragment proton number"
    :param A1: "Light fragment mass number"
    :param Z2: "Heavy fragment proton number"
    :param A2: "Heavy fragment mass number"
    :param r0: "Nuclear radius parameter in metres (scission touching spheres)"
    :return: "Tuple (E_total, E1, E2) of total and per-fragment kinetic energy in MeV"
    '''
    # Total fragment KE is the Coulomb repulsion energy released at the
    # scission point (two charged spheres just touching), NOT a hardcoded
    # constant.  d_scission = r0 (A1^1/3 + A2^1/3); the two fragments fly
    # apart back-to-back, so momentum conservation p1 = p2 fixes the split
    # E1/E2 = A2/A1 (non-relativistic: E = p^2/2m, m proportional to A).
    import numpy as np
    d = r0 * (np.cbrt(float(A1)) + np.cbrt(float(A2)))           # m
    E_K_J = (e_charge**2) * (Z1 * Z2) / (4.0 * np.pi * epsilon_0 * d)  # J
    E_total = E_K_J / (1e6 * eV)                                  # MeV
    E1 = E_total * A2 / (A1 + A2)                                 # lighter fragment, larger KE
    E2 = E_total * A1 / (A1 + A2)
    return (float(E_total), float(E1), float(E2))
    # check: Z1=38,A1=95 (Sr), Z2=54,A2=139 (Xe), r0=1.8e-15
    #   -> E_total ~= 168.5 MeV (within the measured 165-185 MeV band for U-235),
    #      E1 ~= 100.1, E2 ~= 68.4, and E1/E2 = A2/A1 = 139/95.
    #   Closed-form cross-check: E_total = 1.43996 MeV.fm * Z1*Z2 / [r0_fm*(A1^1/3+A2^1/3)].
    #   Equal-mass split (A1=A2,Z1=Z2) gives E1 == E2 by symmetry.


def neutrino_oscillation_three_flavor(theta_12, theta_23, theta_13, delta_cp, dm21_sq, dm31_sq, L_km, E_GeV, alpha=0, beta=0):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Particle Physics', 'Neutrino Physics']
    function: "Three-flavor nu_e survival probability (approximate): P ≈ 1 - sin^2(2*theta_13)*sin^2(Delta_31) - cos^4(theta_13)*sin^2(2*theta_12)*sin^2(Delta_21)"
    y_as_x: []
    :param theta_12: "Solar mixing angle in radians"
    :param theta_23: "Atmospheric mixing angle in radians"
    :param theta_13: "Reactor mixing angle in radians"
    :param delta_cp: "CP phase in radians"
    :param dm21_sq: "Solar mass splitting in eV^2"
    :param dm31_sq: "Atmospheric mass splitting in eV^2"
    :param L_km: "Baseline in km"
    :param E_GeV: "Neutrino energy in GeV"
    :param alpha: "Initial flavor index (0=e,1=mu,2=tau); default 0"
    :param beta: "Final flavor index (0=e,1=mu,2=tau); default 0 -> P_ee"
    :return: "Oscillation probability P(nu_alpha -> nu_beta) (default electron survival)"
    '''
    # Full 3-flavor PMNS evolution rather than the two-scale approximation.
    # Build the complex unitary U = R23 . U13(delta_cp) . R12, form the mass
    # Hamiltonian in the flavor basis, and evolve by U diag(exp(-i phi_j)) U^dag
    # (= exp(-i H L); U diagonalizes H so this is exact and carries all the
    # complex/CP-violating interference the approximation discards).
    import numpy as np
    s12, c12 = np.sin(theta_12), np.cos(theta_12)
    s23, c23 = np.sin(theta_23), np.cos(theta_23)
    s13, c13 = np.sin(theta_13), np.cos(theta_13)
    R23 = np.array([[1, 0, 0], [0, c23, s23], [0, -s23, c23]], dtype=complex)
    U13 = np.array([[c13, 0, s13 * np.exp(-1j * delta_cp)],
                    [0, 1, 0],
                    [-s13 * np.exp(1j * delta_cp), 0, c13]], dtype=complex)
    R12 = np.array([[c12, s12, 0], [-s12, c12, 0], [0, 0, 1]], dtype=complex)
    U = R23 @ U13 @ R12
    # Phase per mass eigenstate: m_j^2 L /(2E).  Using the practical convention
    # sin^2(1.27 dm^2[eV^2] L[km]/E[GeV]) for the oscillation argument dm^2 L/(4E),
    # the per-eigenstate phase is 2*1.27 = 2.54 * m_j^2 L / E.  (m_1^2 = 0.)
    msq = np.array([0.0, dm21_sq, dm31_sq])
    phase = 2.54 * msq * L_km / E_GeV
    evol = U @ np.diag(np.exp(-1j * phase)) @ U.conj().T   # exp(-i H L), flavor basis
    amp = evol[beta, alpha]                                # <nu_beta| U(L) |nu_alpha>
    return float(np.abs(amp) ** 2)
    # check: NuFIT-like theta12=asin(sqrt(.307)), theta13=asin(sqrt(.022)),
    #   theta23=asin(sqrt(.55)), delta=-pi/2, dm21=7.4e-5, dm31=2.5e-3,
    #   L=1300 km, E=2 GeV -> P_ee (alpha=beta=0) ~= 0.929, close to the
    #   approximate closed form (~0.930).  Unitarity: sum_beta P=1.
    #   CP check: P(e->mu) flips with delta_cp -> -delta_cp.
    #   Two-flavor limit theta13=0, dm21=0: P(mu->mu) = 1 - sin^2(2 theta23) sin^2(1.27 dm31 L/E).


def touschek_lifetime(gamma_beam, N_b, sigma_x, sigma_y, sigma_z, sigma_xp, delta_p_max, r_e=2.818e-15):
    '''
    domain: ['High Energy & Particle Physics']
    subdomain: ['Accelerator Physics']
    function: "Touschek lifetime: 1/tau ∝ N/(gamma^2*sigma_x*sigma_y*sigma_z*delta_p^3) (simplified scaling)"
    y_as_x: []
    :param gamma_beam: "Lorentz factor"
    :param N_b: "Particles per bunch"
    :param sigma_x: "Horizontal beam size in metres"
    :param sigma_y: "Vertical beam size in metres"
    :param sigma_z: "Bunch length in metres"
    :param sigma_xp: "RMS horizontal angular divergence (rad)"
    :param delta_p_max: "Momentum acceptance"
    :param r_e: "Classical electron radius in metres"
    :return: "Inverse Touschek lifetime rate in s^-1"
    '''
    # The Touschek rate is an integral over the Moller cross section weighted by
    # the local Gaussian momentum distribution: 1/tau = prefactor * C(xi), where
    # C(xi) is the Piwinski Touschek function and xi = (delta_p/(gamma sigma_xp))^2.
    # We evaluate C(xi) by quadrature instead of dropping it (the simplified
    # scaling is exactly prefactor with C(xi) discarded).
    import numpy as np
    from scipy import integrate as _integ
    xi = (delta_p_max / (gamma_beam * sigma_xp)) ** 2
    # Piwinski kernel: C(xi) = sqrt(xi) * int_0^1 [ (1/u - (1/2) ln(1/u)) e^{-xi/u} ] du
    kernel = lambda u: (1.0 / u - 0.5 * np.log(1.0 / u)) * np.exp(-xi / u)
    C_val, _ = _integ.quad(kernel, 0.0, 1.0, limit=200)
    C_xi = np.sqrt(xi) * C_val
    prefactor = (r_e ** 2 * c * N_b) / (8.0 * np.pi * gamma_beam ** 2
                                        * sigma_x * sigma_y * sigma_z * delta_p_max ** 3)
    return float(prefactor * C_xi)
    # check: gamma=6000, N=1e10, sigma_x=200e-6, sigma_y=20e-6, sigma_z=5e-3,
    #   sigma_xp=30e-6, delta_p=0.01 -> xi=0.00309, C(xi)=0.263, rate~3.46e-4 s^-1
    #   (tau ~ 2890 s, a realistic storage-ring Touschek lifetime).
    #   Limit cross-check: C(xi) -> 0 as xi -> inf (large acceptance), and the
    #   bare prefactor reproduces the original scaling N/(gamma^2 sx sy sz dp^3)
    #   up to constants and the dropped C(xi) factor.
