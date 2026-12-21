def phonon_group_velocity(omega_callable, k, h=1e-3):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Phonons', 'Lattice Dynamics']
    function: "Phonon group velocity v_g = domega/dk computed by differentiating the dispersion relation omega(k) (central finite difference), instead of accepting the derivative as input"
    y_as_x: ['thermal_conductivity_kinetic']
    :param omega_callable: "Phonon dispersion relation omega(k), a callable mapping wavevector k (rad/m) to angular frequency (rad/s)"
    :param k: "Wavevector at which to evaluate the group velocity, in rad/m"
    :param h: "Finite-difference step in k (rad/m); default 1e-3"
    :return: "Group velocity v_g = domega/dk in m/s"
    '''
    # Central finite difference of the dispersion: v_g = domega/dk.
    # Use a step that stays well above float round-off even for large |k|.
    step = h
    if abs(k) > 1.0 and h * abs(k) > step:
        step = h * abs(k)
    f_plus = float(omega_callable(k + step))
    f_minus = float(omega_callable(k - step))
    v_g = (f_plus - f_minus) / (2.0 * step)
    return v_g
    # check: 1D monatomic chain omega(k)=omega_m*sin(k*a/2), omega_m=5e13, a=3e-10.
    #   At k=0   -> v_g = omega_m*a/2 = 7500 m/s (long-wavelength sound speed).
    #   At k=pi/a (zone boundary) -> v_g = omega_m*(a/2)*cos(pi/2) = 0 (standing wave).
    # Closed form cross-check: d/dk[omega_m*sin(k a/2)] = omega_m*(a/2)*cos(k a/2).


def thomson_coefficient(S_callable, T, h=1e-3):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Transport Phenomena', 'Thermoelectrics']
    function: "Thomson coefficient mu_T = T * dS/dT, computed by differentiating the temperature-dependent Seebeck coefficient S(T) (central finite difference) instead of accepting dS/dT as input"
    y_as_x: []
    :param S_callable: "Seebeck coefficient S(T), a callable mapping temperature T (K) to Seebeck coefficient (V/K)"
    :param T: "Temperature in kelvin"
    :param h: "Finite-difference step in temperature (K); default 1e-3"
    :return: "Thomson coefficient mu_T in V/K"
    '''
    # mu_T(T) = T * dS/dT, with dS/dT from a central finite difference of S(T).
    step = h
    if abs(T) > 1.0 and h * abs(T) > step:
        step = h * abs(T)
    dS_dT = (float(S_callable(T + step)) - float(S_callable(T - step))) / (2.0 * step)
    return T * dS_dT
    # check: Mott metallic Seebeck S(T)=c*T, c=1e-8 V/K^2 -> dS/dT=c, mu_T=c*T.
    #   At T=300 -> mu_T = 300*1e-8 = 3e-6 V/K (matches analytic T*c).
    # Second case: S(T)=a*T+b*T^3 -> mu_T = T*(a + 3 b T^2).


def berry_phase_two_level(d_path):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Topological Matter']
    function: "Berry phase of the lower band of a two-level Hamiltonian H(R)=(1/2) d(R).sigma, computed as the gauge-invariant Wilson-loop (discrete Berry connection) product around the closed parameter path d(R); equals -1/2 the solid angle subtended by the d-vector loop"
    y_as_x: []
    :param d_path: "Array of shape (N,3): the field vector d(R)=(dx,dy,dz) traced around a closed loop in parameter space"
    :return: "Berry phase in radians"
    '''
    d = np.asarray(d_path, dtype=float)
    if d.ndim != 2 or d.shape[1] != 3:
        raise ValueError("d_path must have shape (N, 3)")
    sx = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
    sy = np.array([[0.0, -1j], [1j, 0.0]], dtype=complex)
    sz = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)
    N = d.shape[0]
    # Lower-band eigenvector at each parameter point via Hermitian diagonalization.
    states = []
    for i in range(N):
        dx, dy, dz = d[i]
        H = 0.5 * (dx * sx + dy * sy + dz * sz)
        w, v = np.linalg.eigh(H)            # ascending eigenvalues
        states.append(v[:, 0])              # lower band
    # Wilson loop: product of overlaps around the closed path (wrap last->first).
    prod = 1.0 + 0.0j
    for i in range(N):
        u_i = states[i]
        u_j = states[(i + 1) % N]
        prod *= np.vdot(u_i, u_j)           # <u_i | u_{i+1}>
    gamma = np.angle(prod)                  # = Im(log(prod)), gauge-invariant; = -Omega/2 (mod 2pi)
    return float(gamma)
    # check: d_path a circle at fixed polar angle theta on the unit sphere ->
    #   solid angle Omega = 2*pi*(1-cos theta), Berry phase = -Omega/2 = -pi*(1-cos theta).
    #   theta=pi/2 (equatorial great circle) -> gamma = -pi (mod 2pi).
    #   A loop hugging the north pole (theta->0) -> Omega->0 -> gamma->0.


def fuchs_sondheimer_thin_film(rho_bulk, mfp, thickness, p_specularity=0.0):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Transport Phenomena', 'Thin Films']
    function: "Fuchs-Sondheimer thin-film resistivity: evaluates the full angular integral for the conductivity reduction (kappa = thickness/mfp) and inverts it, rho_film = rho_bulk / (rho_bulk/rho_film); the thick-film 1 + 3(1-p)/(8 kappa) form is only a large-kappa cross-check"
    y_as_x: []
    :param rho_bulk: "Bulk resistivity in ohm m"
    :param mfp: "Bulk mean free path in metres"
    :param thickness: "Film thickness in metres"
    :param p_specularity: "Surface specularity parameter p (0=diffuse, 1=specular)"
    :return: "Thin film resistivity in ohm m"
    '''
    from scipy import integrate as _integ
    kappa = thickness / mfp
    p = p_specularity
    if p >= 1.0:
        # Fully specular: no surface scattering, integral -> 0, film = bulk.
        return rho_bulk
    # rho_bulk/rho_film = 1 - (3/(2 kappa))(1-p) * INT_1^inf (1/t^3 - 1/t^5)(1-e^{-kappa t})/(1 - p e^{-kappa t}) dt
    def _integrand(t):
        ekt = np.exp(-kappa * t)
        return (1.0 / t**3 - 1.0 / t**5) * (1.0 - ekt) / (1.0 - p * ekt)
    I, _err = _integ.quad(_integrand, 1.0, np.inf, limit=200)
    ratio = 1.0 - (3.0 / (2.0 * kappa)) * (1.0 - p) * I   # = sigma_film/sigma_bulk = rho_bulk/rho_film
    rho_film = rho_bulk / ratio
    return rho_film
    # check: p=0, kappa=10 (thick) -> rho_film/rho_bulk ~ 1 + 3/(8*10) = 1.0375 (<1% from integral).
    #   p=0, kappa=0.1 (thin) -> ratio strongly enhanced (rho_film/rho_bulk of order several);
    #     the asymptotic 1+3/(0.8)=4.75 badly overestimates, so the integral is required.
    #   p=1 (specular) -> integral term vanishes, rho_film = rho_bulk for all kappa.


def landauer_conductance(t_matrix):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Transport Phenomena', 'Quantum Transport']
    function: "Landauer conductance G = (2 e^2/h) Tr(t-dagger t) computed from the complex transmission amplitude matrix t (the transmission block of the scattering matrix); the transmission eigenvalues are eig(t-dagger t)"
    y_as_x: []
    :param t_matrix: "Complex transmission amplitude matrix t of shape (Nch, Nch) (the transmission block of the S-matrix)"
    :return: "Conductance in siemens"
    '''
    G0 = 2.0 * e_charge**2 / h
    t = np.atleast_2d(np.asarray(t_matrix, dtype=complex))
    M = t.conj().T @ t                      # t-dagger t (Hermitian, positive semidefinite)
    G = G0 * np.trace(M).real               # Tr(t-dagger t) = sum of transmission eigenvalues
    return float(G)
    # check: single open channel t=[[1]] -> Tr=1 -> G = 2 e^2/h = G0.
    #   t=diag(1,0.5,0) -> sum T_n = 1.25 -> G = 1.25 G0.
    #   Cross-check: Tr(t-dagger t) == sum(numpy.linalg.eigvalsh(t-dagger t)).
    #   A rotated unitary t (perfect transmission) -> Tr(t-dagger t) = Nch.
