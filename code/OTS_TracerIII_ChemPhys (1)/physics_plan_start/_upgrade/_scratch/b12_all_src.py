def density_of_states_3d(E, m_eff=None, E_of_k=None, k_max=None, n_grid=60,
                         broadening=None, spin_degeneracy=2):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Electronic Band Theory']
    function: "3D electronic density of states per unit volume as the Brillouin-zone integral g(E) = (g_s/(2*pi)^3) * integral_BZ delta(E - E(k)) d^3k (g_s the spin degeneracy), evaluated numerically by sampling a dispersion E(k) on a k-space grid and accumulating a Gaussian-broadened delta. Defaults to the free-electron parabolic band E = hbar^2 k^2/(2 m_eff) when no dispersion is supplied; arbitrary band structures (e.g. tight-binding) are handled via E_of_k and reveal van Hove singularities."
    y_as_x: ['fermi_energy_free_electron', 'sommerfeld_electronic_heat_capacity']
    :param E: "Energy at which to evaluate the DOS, in joules (measured from band bottom for the parabolic default)"
    :param m_eff: "Effective mass in kg (used only for the parabolic default; defaults to m_e)"
    :param E_of_k: "Optional callable (kx,ky,kz)->energy (J) giving the band dispersion; if None the parabolic free-electron band is used over a cube enclosing the E-isosurface"
    :param k_max: "Half-width of the cubic k-grid in 1/m (defaults to a value enclosing energy E for the parabolic band)"
    :param n_grid: "Number of grid points per k-axis (default 60)"
    :param broadening: "Gaussian energy broadening sigma in joules for the smeared delta (defaults to a few energy-bin widths)"
    :param spin_degeneracy: "Spin degeneracy factor g_s multiplying the orbital BZ integral (default 2)"
    :return: "Density of states per unit energy per unit volume in J^-1 m^-3"
    '''
    if m_eff is None:
        m_eff = m_e
    # Default dispersion: free-electron parabolic band on a cube enclosing the isosurface.
    if E_of_k is None:
        def E_of_k(kx, ky, kz):
            return (hbar**2 / (2.0 * m_eff)) * (kx**2 + ky**2 + kz**2)
        if k_max is None:
            k_at_E = np.sqrt(2.0 * m_eff * abs(E)) / hbar
            k_max = 1.3 * max(k_at_E, 1.0)
    if k_max is None:
        raise ValueError("k_max must be supplied for a custom dispersion")

    kx = np.linspace(-k_max, k_max, n_grid)
    dk = kx[1] - kx[0]
    KX, KY, KZ = np.meshgrid(kx, kx, kx, indexing="ij")
    Ek = np.asarray(E_of_k(KX, KY, KZ), dtype=float).ravel()

    # Gaussian-smeared delta(E - E(k)); Riemann sum of the BZ integral, then /(2*pi)^3 and x g_s.
    if broadening is None:
        broadening = max((Ek.max() - Ek.min()) / n_grid, 1e-300)
    cell_vol = dk**3
    gauss = np.exp(-0.5 * ((Ek - E) / broadening)**2) / (broadening * np.sqrt(2.0 * np.pi))
    g = spin_degeneracy * np.sum(gauss) * cell_vol / (2.0 * np.pi)**3
    return float(g)
    # check: parabolic band E=1 eV, m=m_e, g_s=2 -> grid integral ~ analytic
    #        (1/(2 pi^2))(2 m/hbar^2)^1.5 sqrt(E) within ~10%; tight-binding E=-2t sum cos(k a)
    #        peaks (van Hove) near E=0 above the band-edge DOS.


def electrocaloric_temperature_change(T, C_vol, dPdT_func=None, E1=0.0, E2=None,
                                      delta_P=None, E_applied=None):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Dielectrics', 'Ferroelectrics']
    function: "Electrocaloric adiabatic temperature change Delta_T = -(T/C) * integral_{E1}^{E2} (dP/dT)_E dE, evaluated by numerical field integration (scipy.integrate.quad) of the supplied pyroelectric response (dP/dT)(E). The field integral of the temperature-derivative of polarization is performed explicitly rather than approximated by a single linear term."
    y_as_x: []
    :param T: "Temperature in kelvin"
    :param C_vol: "Volumetric heat capacity in J/(m^3 K)"
    :param dPdT_func: "Callable E(V/m)->(dP/dT) in C/(m^2 K) at fixed field; if None a constant response is built from the legacy delta_P/(E2-E1)"
    :param E1: "Lower field limit in V/m (default 0)"
    :param E2: "Upper field limit in V/m (defaults to E_applied for backward compatibility)"
    :param delta_P: "Legacy: total polarization change in C/m^2 (used to build a constant dP/dT if dPdT_func is None)"
    :param E_applied: "Legacy: applied field in V/m, used as E2 when E2 is not given"
    :return: "Temperature change in kelvin"
    '''
    if E2 is None:
        E2 = E_applied
    if E2 is None:
        raise ValueError("Either E2 or E_applied (upper field limit) must be provided")
    if dPdT_func is None:
        # Backward-compatible constant pyroelectric response from a total polarization change.
        span = (E2 - E1) if (E2 - E1) != 0 else 1.0
        const_dPdT = (delta_P if delta_P is not None else 0.0) / span
        def dPdT_func(E):
            return const_dPdT
    val, _ = integrate.quad(dPdT_func, E1, E2)
    return float(-(T / C_vol) * val)
    # check: constant dP/dT=k -> Delta_T = -(T/C) k (E2-E1) (linear closed form);
    #        field-dependent dP/dT gives the integral-determined value.


def gruneisen_parameter(V, dTheta_dV=None, theta_D=None, theta_of_V=None, dV=None):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Phonons', 'Thermal Properties']
    function: "Gruneisen parameter gamma = -(V/Theta_D) * dTheta_D/dV = -d ln Theta_D / d ln V, computed by differentiating the Debye-temperature-versus-volume function Theta_D(V) numerically (central finite difference) at the given volume. Falls back to the supplied derivative for backward compatibility."
    y_as_x: ['thermal_expansion_gruneisen']
    :param V: "Volume in m^3 at which to evaluate the parameter"
    :param dTheta_dV: "Legacy: precomputed derivative dTheta_D/dV in K/m^3 (used only if theta_of_V is None)"
    :param theta_D: "Legacy: Debye temperature in K (used only if theta_of_V is None)"
    :param theta_of_V: "Callable V(m^3)->Theta_D(K); when provided, Theta_D and its volume derivative are computed from it"
    :param dV: "Finite-difference step in m^3 (defaults to 1e-6 * V)"
    :return: "Gruneisen parameter (dimensionless)"
    '''
    if theta_of_V is not None:
        if dV is None:
            dV = 1e-6 * V
        th = float(theta_of_V(V))
        dth = (float(theta_of_V(V + dV)) - float(theta_of_V(V - dV))) / (2.0 * dV)
        return float(-V * dth / th)
    # Backward-compatible path: derivative supplied directly.
    return float(-V * dTheta_dV / theta_D)
    # check: Theta_D(V) = C V^(-1/2) -> -d ln Theta/d ln V = 1/2 exactly (independent of C, V).


def nearly_free_electron_gap(V_G=None, k=None, G=None, V_func=None, a=None,
                             m=None, n_planewaves=2):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Electronic Band Theory']
    function: "Nearly-free-electron band gap obtained by diagonalising the plane-wave secular matrix. With a 1D crystal potential V(x) of period a, the Fourier coefficient V_G = (1/a) integral_0^a V(x) e^{-iGx} dx is computed by integration and the 2x2 (or NxN) Hamiltonian H = diag(hbar^2 (k - nG)^2/2m) + off-diagonal V_G is diagonalised (numpy.linalg.eigh) to give the bands; the gap at the zone boundary k=G/2 is the derived difference E_+ - E_-. If V_G is supplied directly the closed form 2|V_G| is returned for backward compatibility."
    y_as_x: []
    :param V_G: "Legacy: Fourier component of the crystal potential at G, in joules (returns 2|V_G| directly)"
    :param k: "Wavevector in 1/m at which to evaluate the gap (defaults to the zone boundary G/2)"
    :param G: "Reciprocal lattice vector magnitude in 1/m (defaults to 2*pi/a)"
    :param V_func: "Callable x(m)->potential V(x) in joules over one period; V_G is computed from it by integration"
    :param a: "Real-space lattice period in m (required with V_func)"
    :param m: "Electron mass in kg (defaults to m_e)"
    :param n_planewaves: "Number of plane waves in the secular matrix (default 2)"
    :return: "Band gap in joules"
    '''
    if m is None:
        m = m_e
    if V_func is None:
        # Backward-compatible closed form.
        return float(2.0 * np.abs(V_G))
    if a is None:
        raise ValueError("Lattice period a is required when V_func is given")
    if G is None:
        G = 2.0 * np.pi / a
    if k is None:
        k = G / 2.0
    # Fourier coefficient V_G = (1/a) integral_0^a V(x) exp(-i G x) dx (complex integration).
    re, _ = integrate.quad(lambda x: V_func(x) * np.cos(G * x), 0.0, a)
    im, _ = integrate.quad(lambda x: -V_func(x) * np.sin(G * x), 0.0, a)
    VG = complex(re, im) / a
    # Plane-wave basis: k - n G for n centred around the coupled pair {0, 1}.
    ns = np.arange(n_planewaves)
    H = np.zeros((n_planewaves, n_planewaves), dtype=complex)
    for i, ni in enumerate(ns):
        H[i, i] = (hbar**2 * (k - ni * G)**2) / (2.0 * m)
    # Couple plane waves differing by one G with V_G (and its conjugate).
    for i in range(n_planewaves):
        for j in range(n_planewaves):
            if ns[j] - ns[i] == 1:
                H[i, j] = VG
            elif ns[j] - ns[i] == -1:
                H[i, j] = np.conj(VG)
    evals = np.linalg.eigvalsh(H)
    return float(evals[1] - evals[0])
    # check: V(x)=2|V_G| cos(Gx) -> V_G coefficient = |V_G|; eigh at k=G/2 gives gap = 2|V_G|.


def pyroelectric_coefficient(dP_dT=None, P_s_func=None, T=None, dT=None):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Dielectrics', 'Ferroelectrics']
    function: "Pyroelectric coefficient p = dP_s/dT, computed as the temperature derivative of the spontaneous-polarization function P_s(T) by central finite difference at temperature T. Falls back to returning a supplied derivative for backward compatibility."
    y_as_x: []
    :param dP_dT: "Legacy: precomputed temperature derivative of polarization in C/(m^2 K) (returned unchanged if P_s_func is None)"
    :param P_s_func: "Callable T(K)->spontaneous polarization P_s in C/m^2; when provided the derivative is computed from it"
    :param T: "Temperature in kelvin at which to evaluate the derivative (required with P_s_func)"
    :param dT: "Finite-difference step in K (defaults to 1e-4 * T or 1e-3)"
    :return: "Pyroelectric coefficient in C/(m^2 K)"
    '''
    if P_s_func is None:
        return float(dP_dT)
    if T is None:
        raise ValueError("Temperature T is required when P_s_func is given")
    if dT is None:
        dT = max(1e-4 * abs(T), 1e-3)
    p = (float(P_s_func(T + dT)) - float(P_s_func(T - dT))) / (2.0 * dT)
    return float(p)
    # check: P_s(T)=P_0(1-T/T_c)^0.5 -> p = -P_0*0.5/T_c*(1-T/T_c)^(-0.5) (analytic derivative).


def reciprocal_lattice_vector_cubic(a, h_idx, k_idx, l_idx, lattice_vectors=None):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Crystal Structure', 'Diffraction']
    function: "Magnitude of the reciprocal lattice vector G_hkl for a general lattice. The reciprocal basis b_i = 2*pi (a_j x a_k)/(a_1.(a_2 x a_3)) is built from cross products of the direct lattice vectors (equivalently B = 2*pi*inv(A)^T); G = h b1 + k b2 + l b3 and |G| = sqrt(G.G), with the reciprocal metric tensor G*_{ij} = b_i.b_j. Defaults to the cubic case |G| = (2*pi/a) sqrt(h^2+k^2+l^2) when no lattice_vectors are supplied."
    y_as_x: ['structure_factor_bcc', 'structure_factor_fcc']
    :param a: "Cubic lattice constant in metres (used only for the cubic default)"
    :param h_idx: "Miller index h"
    :param k_idx: "Miller index k"
    :param l_idx: "Miller index l"
    :param lattice_vectors: "Optional 3x3 array whose rows are the direct lattice vectors a1,a2,a3 (m); enables triclinic/hexagonal/etc."
    :return: "Magnitude of reciprocal lattice vector in m^-1"
    '''
    if lattice_vectors is None:
        A = np.array([[a, 0.0, 0.0], [0.0, a, 0.0], [0.0, 0.0, a]], dtype=float)
    else:
        A = np.asarray(lattice_vectors, dtype=float)
    a1, a2, a3 = A[0], A[1], A[2]
    vol = np.dot(a1, np.cross(a2, a3))
    b1 = 2.0 * np.pi * np.cross(a2, a3) / vol
    b2 = 2.0 * np.pi * np.cross(a3, a1) / vol
    b3 = 2.0 * np.pi * np.cross(a1, a2) / vol
    B = np.array([b1, b2, b3])  # rows are reciprocal basis vectors
    G = h_idx * b1 + k_idx * b2 + l_idx * b3
    return float(np.linalg.norm(G))
    # check: cubic A=a*I -> |G|=(2 pi/a) sqrt(h^2+k^2+l^2); hexagonal lattice reproduces
    #        1/d^2 = (4/3)(h^2+hk+k^2)/a^2 + l^2/c^2 (i.e. |G|=2 pi/d_hexagonal).


def seebeck_coefficient_mott(T, E_F, sigma=None, dsigma_dE=None, sigma_of_E=None, dE=None):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Transport Phenomena', 'Thermoelectrics']
    function: "Mott formula for the diffusion Seebeck coefficient S = -(pi^2 k_B^2 T)/(3 e) * [d ln sigma(E)/dE]_{E=E_F}, computed by central finite differentiation of the energy-resolved conductivity sigma(E) at the Fermi level. Falls back to the supplied sigma and dsigma/dE for backward compatibility."
    y_as_x: ['thermoelectric_figure_of_merit']
    :param T: "Temperature in kelvin"
    :param E_F: "Fermi energy in joules (point at which the logarithmic derivative is taken)"
    :param sigma: "Legacy: electrical conductivity in S/m at E_F (used with dsigma_dE if sigma_of_E is None)"
    :param dsigma_dE: "Legacy: energy derivative of conductivity at E_F in S/(m J)"
    :param sigma_of_E: "Callable E(J)->sigma(E) in S/m; when provided sigma and its derivative are computed from it"
    :param dE: "Finite-difference step in joules (defaults to 1e-4 * E_F)"
    :return: "Seebeck coefficient in V/K"
    '''
    prefactor = -(np.pi**2 * k_B**2 * T) / (3.0 * e_charge)
    if sigma_of_E is not None:
        if dE is None:
            dE = 1e-4 * abs(E_F)
        s0 = float(sigma_of_E(E_F))
        ds = (float(sigma_of_E(E_F + dE)) - float(sigma_of_E(E_F - dE))) / (2.0 * dE)
        return float(prefactor * ds / s0)
    return float(prefactor * dsigma_dE / sigma)
    # check: sigma(E)=sigma0 (E/E_F)^p -> (1/sigma)(dsigma/dE)|_EF = p/E_F,
    #        S = -(pi^2 k_B^2 T p)/(3 e E_F); p=1.5, E_F=5 eV, T=300 K -> ~ -3.9e-5 V/K.


def sommerfeld_electronic_heat_capacity(n_density, T, E_F, g_of_E=None, mu=None, E_max=None):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Electronic Band Theory', 'Thermal Properties']
    function: "Electronic heat capacity per unit volume as the exact integral C_el = integral_0^inf g(E) (E - mu) (df/dT) dE, with f the Fermi-Dirac function and df/dT computed analytically. The density of states g(E) and chemical potential mu may be supplied; by default the free-electron g(E) = (3 n)/(2 E_F) sqrt(E/E_F) with mu=E_F is used, and the integral is evaluated by scipy.integrate.quad. The Sommerfeld leading term gamma*T = (pi^2/3) k_B^2 T g(E_F) is recovered only in the low-temperature limit."
    y_as_x: []
    :param n_density: "Electron number density in m^-3 (used for the free-electron default g(E))"
    :param T: "Temperature in kelvin"
    :param E_F: "Fermi energy in joules (used for the default g and default mu)"
    :param g_of_E: "Optional callable E(J)->density of states (J^-1 m^-3); defaults to the free-electron sqrt(E) form"
    :param mu: "Chemical potential in joules (defaults to E_F)"
    :param E_max: "Upper integration limit in joules (defaults to mu + 30 k_B T)"
    :return: "Electronic heat capacity per unit volume in J/(m^3 K)"
    '''
    if mu is None:
        mu = E_F
    if g_of_E is None:
        def g_of_E(E):
            return (3.0 * n_density) / (2.0 * E_F) * np.sqrt(np.clip(E, 0.0, None) / E_F)
    if E_max is None:
        E_max = mu + 30.0 * k_B * T

    def integrand(E):
        x = (E - mu) / (k_B * T)
        # df/dT at fixed mu = (E-mu)/(k_B T^2) * e^x/(e^x+1)^2
        ex = np.exp(-np.abs(x))                      # stable logistic derivative
        dfermi_dT = (E - mu) / (k_B * T**2) * ex / (1.0 + ex)**2
        return g_of_E(E) * (E - mu) * dfermi_dT

    val, _ = integrate.quad(integrand, 0.0, E_max, limit=200)
    return float(val)
    # check: free-electron g -> low-T quad result ~ (pi^2/2) n k_B^2 T/E_F = gamma T (Sommerfeld);
    #        deviates by O((kT/E_F)^2) at k_B T ~ 0.1 E_F.


def hysteresis_loop_energy_loss(B_r, H_c=None, H_array=None, B_array=None):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Magnetism', 'Hysteresis']
    function: "Hysteresis energy loss per cycle as the area enclosed by the B-H loop, W = oint H dB, computed from a traced closed loop (H_array, B_array) via the shoelace polygon-area formula (equivalent to integrating H dB once around the loop). Falls back to the rectangular approximation W = 4*B_r*H_c when only the two scalar loop parameters are given."
    y_as_x: []
    :param B_r: "Remanent magnetization in tesla (used for the rectangular approximation)"
    :param H_c: "Coercive field in A/m (used for the rectangular approximation)"
    :param H_array: "Sequence of H values (A/m) tracing one closed B-H loop in order"
    :param B_array: "Sequence of B values (T) tracing one closed B-H loop in order"
    :return: "Energy loss per unit volume per cycle in J/m^3"
    '''
    if H_array is not None and B_array is not None:
        H = np.asarray(H_array, dtype=float)
        B = np.asarray(B_array, dtype=float)
        # Shoelace area of the closed (H,B) polygon = |oint H dB| = |oint B dH|.
        area = 0.5 * np.abs(np.dot(H, np.roll(B, -1)) - np.dot(B, np.roll(H, -1)))
        return float(area)
    # Backward-compatible rectangular-loop approximation.
    return float(4.0 * B_r * H_c)
    # check: square loop vertices (+/-H_c, +/-B_r) -> area = 4 H_c B_r (closed form);
    #        elliptical loop H=H_c cos t, B=B_r sin t -> area = pi H_c B_r (~0.785x rectangular).
