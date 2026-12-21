def chern_number_hall_conductance(H_of_k, k_grid=None, band=0, nk=80, bz=(2*np.pi, 2*np.pi)):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Topological Matter', 'Quantum Hall Effect']
    function: "Chern number C = (1/2pi) integral_BZ F_xy d^2k of an occupied Bloch band computed by the Fukui-Hatsugai-Suzuki lattice (link-variable) method, then Hall conductance sigma_xy = C e^2/h (TKNN). H_of_k(kx,ky) returns the Bloch Hamiltonian (Hermitian numpy matrix)."
    y_as_x: []
    :param H_of_k: "Callable (kx,ky)->Bloch Hamiltonian as a Hermitian numpy matrix (2D BZ)"
    :param k_grid: "Optional (kx_array, ky_array) BZ discretization; if None an nk x nk uniform mesh over bz is built"
    :param band: "Index of the band whose Chern number is computed (0 = lowest)"
    :param nk: "Mesh size per dimension when k_grid is None (default 80)"
    :param bz: "(Lx, Ly) Brillouin-zone spans used when k_grid is None (default (2pi,2pi))"
    :return: "Tuple (C, sigma_xy): integer Chern number and Hall conductance in siemens"
    '''
    if k_grid is None:
        kx = np.linspace(-bz[0] / 2.0, bz[0] / 2.0, nk, endpoint=False)
        ky = np.linspace(-bz[1] / 2.0, bz[1] / 2.0, nk, endpoint=False)
    else:
        kx, ky = np.asarray(k_grid[0], float), np.asarray(k_grid[1], float)
    nx, ny = len(kx), len(ky)

    # eigenvector of the requested band on a periodic grid (wrap index -> nx, ny)
    def vec(i, j):
        H = np.asarray(H_of_k(kx[i % nx], ky[j % ny]), complex)
        w, V = np.linalg.eigh(H)
        return V[:, band]

    psi = [[vec(i, j) for j in range(ny)] for i in range(nx)]

    def link(a, b):  # U(1) link variable, normalised
        z = np.vdot(a, b)
        return z / abs(z)

    F = 0.0  # total Berry flux
    for i in range(nx):
        for j in range(ny):
            u00 = psi[i][j]
            u10 = psi[(i + 1) % nx][j]
            u11 = psi[(i + 1) % nx][(j + 1) % ny]
            u01 = psi[i][(j + 1) % ny]
            # plaquette Berry flux: oriented loop u00 -> u01 -> u11 -> u10 -> u00
            # (matches the standard convention C=-1 for the QWZ lower band, 0<M<2)
            loop = link(u00, u01) * link(u01, u11) * link(u11, u10) * link(u10, u00)
            F += np.angle(loop)
    C = int(round(F / (2.0 * np.pi)))
    sigma_xy = C * e_charge**2 / h
    return C, sigma_xy
    # check: QWZ H=sin kx*sx+sin ky*sy+(M-cos kx-cos ky)*sz. M=1 (topological) -> C=-1,
    #        sigma_xy=-e^2/h; M=3 (trivial) -> C=0. Closed form: C counts d-vector wrapping.


def anomalous_hall_conductivity_berry(H_k_callable, n_occ=1, nkx=80, nky=80, bz=(2*np.pi, 2*np.pi)):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Topological Matter', 'Berry Phase']
    function: "Anomalous Hall conductivity sigma_xy = (e^2/hbar) sum_{n occ} integral_BZ Omega_n(k) d^2k/(2pi)^2 obtained by integrating the Berry curvature of the occupied bands of H_k_callable(kx,ky) via the Fukui-Hatsugai-Suzuki plaquette method. Returned in units of e^2/h (the integrated curvature equals 2*pi*C)."
    y_as_x: []
    :param H_k_callable: "Callable (kx,ky)->Bloch Hamiltonian as a Hermitian numpy matrix"
    :param n_occ: "Number of occupied (lowest) bands summed over (default 1)"
    :param nkx: "k-mesh size along kx (default 80)"
    :param nky: "k-mesh size along ky (default 80)"
    :param bz: "(Lx, Ly) Brillouin-zone spans (default (2pi,2pi))"
    :return: "Anomalous Hall conductivity in units of e^2/h (2D conductance quantum)"
    '''
    kx = np.linspace(-bz[0] / 2.0, bz[0] / 2.0, nkx, endpoint=False)
    ky = np.linspace(-bz[1] / 2.0, bz[1] / 2.0, nky, endpoint=False)
    nx, ny = nkx, nky

    # multiband non-Abelian link: det of overlap matrix of occupied subspace
    def occ(i, j):
        H = np.asarray(H_k_callable(kx[i % nx], ky[j % ny]), complex)
        w, V = np.linalg.eigh(H)
        return V[:, :n_occ]

    psi = [[occ(i, j) for j in range(ny)] for i in range(nx)]

    def link(A, B):  # U = det(A^dag B)/|det(...)|
        M = A.conj().T @ B
        d = np.linalg.det(M)
        return d / abs(d)

    F = 0.0
    for i in range(nx):
        for j in range(ny):
            u00 = psi[i][j]
            u10 = psi[(i + 1) % nx][j]
            u11 = psi[(i + 1) % nx][(j + 1) % ny]
            u01 = psi[i][(j + 1) % ny]
            loop = link(u00, u01) * link(u01, u11) * link(u11, u10) * link(u10, u00)
            F += np.angle(loop)
    C = F / (2.0 * np.pi)
    sigma_xy = C  # in units of e^2/h ; sum_n integral Omega/(2pi) = C
    return float(sigma_xy)
    # check: QWZ model, n_occ=1, M=1 -> integral Omega/(2pi) = C = -1 -> sigma_xy = -1 (e^2/h);
    #        M=3 trivial -> 0. Cross-check: (e^2/hbar)*integral Omega/(2pi)^2 = C*e^2/h.


def anomalous_hall_conductivity_intrinsic(H_of_k, occupied=1, bz_bounds=((-np.pi, np.pi), (-np.pi, np.pi)), n_grid=80):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Transport Phenomena', 'Hall Effect']
    function: "Intrinsic anomalous Hall conductivity sigma_xy = -(e^2/hbar) sum_{n occ} integral_BZ Omega_n(k) d^2k/(2pi)^2, computing the occupied-band Berry curvature of H_of_k(kx,ky) over the BZ by the Fukui-Hatsugai-Suzuki plaquette method. Returned in units of e^2/h."
    y_as_x: ['anomalous_hall_conductivity_berry']
    :param H_of_k: "Callable (kx,ky)->Bloch Hamiltonian as a Hermitian numpy matrix"
    :param occupied: "Number of occupied (lowest) bands summed over (default 1)"
    :param bz_bounds: "((kx_min,kx_max),(ky_min,ky_max)) Brillouin-zone bounds (default +/-pi)"
    :param n_grid: "k-mesh size per dimension (default 80)"
    :return: "Anomalous Hall conductivity in units of e^2/h"
    '''
    (kx0, kx1), (ky0, ky1) = bz_bounds
    kx = np.linspace(kx0, kx1, n_grid, endpoint=False)
    ky = np.linspace(ky0, ky1, n_grid, endpoint=False)
    nx, ny = n_grid, n_grid

    def occ(i, j):
        H = np.asarray(H_of_k(kx[i % nx], ky[j % ny]), complex)
        w, V = np.linalg.eigh(H)
        return V[:, :occupied]

    psi = [[occ(i, j) for j in range(ny)] for i in range(nx)]

    def link(A, B):
        M = A.conj().T @ B
        d = np.linalg.det(M)
        return d / abs(d)

    F = 0.0
    for i in range(nx):
        for j in range(ny):
            u00 = psi[i][j]
            u10 = psi[(i + 1) % nx][j]
            u11 = psi[(i + 1) % nx][(j + 1) % ny]
            u01 = psi[i][(j + 1) % ny]
            loop = link(u00, u01) * link(u01, u11) * link(u11, u10) * link(u10, u00)
            F += np.angle(loop)
    C = F / (2.0 * np.pi)
    # sigma_xy = -(e^2/hbar)*integral Omega/(2pi)^2 = -C*(e^2/h); return in units of e^2/h
    return float(-C)
    # check: QWZ M=1 -> C=-1 -> sigma_xy=+1 (e^2/h); M=3 -> 0. Sign opposite to _berry by convention.


def bcs_energy_gap_zero_T(hbar_omega_D, N0V):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Superconductivity', 'BCS Theory']
    function: "BCS energy gap at T=0 obtained by solving the gap integral 1/(N0V) = integral_0^{hbar*omega_D} dxi/sqrt(xi^2+Delta^2) = arcsinh(hbar*omega_D/Delta) for Delta(0). Closed-form Delta(0)=hbar*omega_D/sinh(1/N0V) (weak coupling -> 2*hbar*omega_D*exp(-1/N0V)). Universal ratio 2*Delta(0)/(k_B*Tc)=3.528 is the cross-check."
    y_as_x: ['bcs_gap_temperature']
    :param hbar_omega_D: "Debye energy cutoff hbar*omega_D in joules"
    :param N0V: "Dimensionless BCS coupling N(0)*V_pair"
    :return: "Zero-temperature energy gap Delta(0) in joules"
    '''
    from scipy import optimize, integrate

    def gap_integral(Delta):
        val, _ = integrate.quad(lambda xi: 1.0 / np.sqrt(xi**2 + Delta**2),
                                0.0, hbar_omega_D)
        return val - 1.0 / N0V

    # bracket Delta between a tiny value and the cutoff (integral is monotonic decreasing in Delta)
    lo, hi = hbar_omega_D * 1e-8, hbar_omega_D * 1e3
    Delta0 = optimize.brentq(gap_integral, lo, hi, xtol=1e-30, rtol=1e-12)
    return float(Delta0)
    # check: closed form Delta(0)=hbar*omega_D/sinh(1/N0V); with N0V=0.3, hbar_omega_D=k_B*300:
    #        Delta0 ~ 2*hbar_omega_D*exp(-1/0.3); and 2*Delta(0)/(k_B*Tc) -> 3.528 (Tc from gap eq).


def bcs_gap_temperature(T, Tc, hbar_omega_D=None, N0V=None):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Superconductivity', 'BCS Theory']
    function: "BCS gap Delta(T) from the self-consistent gap equation 1 = N0V*integral_0^{hbar*omega_D} dxi*tanh(sqrt(xi^2+Delta^2)/(2*k_B*T))/sqrt(xi^2+Delta^2), root-found for Delta at each T. If hbar_omega_D/N0V are omitted the weak-coupling cutoff is reconstructed from Tc. Delta->0 as T->Tc; Delta(0)/k_B*Tc -> 1.764."
    y_as_x: []
    :param T: "Temperature in kelvin (returns 0 for T>=Tc)"
    :param Tc: "Critical temperature in kelvin"
    :param hbar_omega_D: "Debye energy cutoff in joules; if None, reconstructed from Tc via the weak-coupling relation hbar_omega_D = k_B*Tc*(pi/(2*e^gamma))*exp(1/N0V)"
    :param N0V: "Dimensionless coupling N(0)*V; if None a representative weak-coupling value 0.3 is used"
    :return: "Energy gap Delta(T) in joules"
    '''
    from scipy import optimize, integrate

    if T >= Tc:
        return 0.0
    if N0V is None:
        N0V = 0.3
    if hbar_omega_D is None:
        # weak-coupling relation kTc = (2 e^gamma/pi) hbar_omega_D exp(-1/N0V)
        # => hbar_omega_D = k_B*Tc * (pi/(2 e^gamma)) * exp(1/N0V)
        gamma = 0.5772156649015329
        hbar_omega_D = k_B * Tc * (np.pi / (2.0 * np.exp(gamma))) * np.exp(1.0 / N0V)

    def gap_eq(Delta):
        val, _ = integrate.quad(
            lambda xi: np.tanh(np.sqrt(xi**2 + Delta**2) / (2.0 * k_B * T))
            / np.sqrt(xi**2 + Delta**2),
            0.0, hbar_omega_D, limit=200)
        return N0V * val - 1.0

    # at low T Delta is bounded above by ~Delta(0); bracket [tiny, several*kTc]
    hi = 10.0 * k_B * Tc
    flo = gap_eq(hbar_omega_D * 1e-9)
    fhi = gap_eq(hi)
    if flo * fhi > 0:  # no sign change (T essentially at Tc) -> gap closed
        return 0.0
    Delta = optimize.brentq(gap_eq, hbar_omega_D * 1e-9, hi, xtol=1e-30, rtol=1e-12)
    return float(Delta)
    # check: T->0 gives Delta(0)=1.764 k_B Tc; near Tc Delta ~ 1.74 k_B Tc sqrt(1-T/Tc);
    #        Delta(T=Tc)=0.


def effective_mass_from_curvature(E_of_k, k0=0.0, dk=None):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Electronic Band Theory']
    function: "Effective mass from band curvature m* = hbar^2 / (d^2E/dk^2), computing the curvature of the dispersion E(k) by central finite differences. Scalar k0 -> scalar m* (kg); tuple/array k0 -> the 3x3 effective-mass tensor m* = hbar^2 * inverse(Hessian of E)."
    y_as_x: ['intrinsic_carrier_concentration', 'density_of_states_3d']
    :param E_of_k: "Callable dispersion relation: E_of_k(k) (scalar k) or E_of_k(kx,ky,kz) (vector k0) returning energy in joules"
    :param k0: "Wavevector at which to evaluate (1/m); scalar for a 1D band or a 3-tuple/array for the tensor"
    :param dk: "Finite-difference step in 1/m; defaults to 1e-3 of the local |k| scale (min 1e6 1/m)"
    :return: "Effective mass in kg (scalar k0) or the 3x3 inverse-Hessian effective-mass tensor in kg (vector k0)"
    '''
    k0arr = np.atleast_1d(np.asarray(k0, dtype=float))

    # scalar (1D) case -> single curvature
    if k0arr.size == 1:
        k = float(k0arr[0])
        if dk is None:
            dk = max(abs(k), 1.0) * 1e-3
            if dk == 1e-3:  # k==0 fallback
                dk = 1e7
        d2E = (E_of_k(k + dk) - 2.0 * E_of_k(k) + E_of_k(k - dk)) / dk**2
        return float(hbar**2 / d2E)

    # vector case -> Hessian of E(k); m* = hbar^2 * inv(Hessian)
    k = k0arr.astype(float)
    n = k.size
    if dk is None:
        scale = np.linalg.norm(k)
        dk = (scale if scale > 0 else 1.0) * 1e-3
        if dk == 1e-3:
            dk = 1e7
    Hess = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i == j:
                kp, km = k.copy(), k.copy()
                kp[i] += dk
                km[i] -= dk
                Hess[i, i] = (E_of_k(*kp) - 2.0 * E_of_k(*k) + E_of_k(*km)) / dk**2
            else:
                kpp, kpm, kmp, kmm = k.copy(), k.copy(), k.copy(), k.copy()
                kpp[i] += dk; kpp[j] += dk
                kpm[i] += dk; kpm[j] -= dk
                kmp[i] -= dk; kmp[j] += dk
                kmm[i] -= dk; kmm[j] -= dk
                Hess[i, j] = (E_of_k(*kpp) - E_of_k(*kpm) - E_of_k(*kmp) + E_of_k(*kmm)) / (4.0 * dk**2)
    # (1/m*)_{ij} = (1/hbar^2) d2E/dki dkj  ->  m* = hbar^2 * inv(Hessian)
    return hbar**2 * np.linalg.inv(Hess)
    # check: tight-binding E=eps0-2t cos(ka): d2E/dk2 = 2 t a^2 cos(ka); at k=0 m*=hbar^2/(2 t a^2),
    #        at k=pi/a m*=-hbar^2/(2 t a^2) (hole). Free electron E=hbar^2 k^2/2m recovers m for all k.


def kronig_penney_condition(P_param, ka, a=1.0, m=m_e, band=0):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Electronic Band Theory', 'Kronig-Penney Model']
    function: "Kronig-Penney band energy: solve the transcendental relation P*sin(alpha*a)/(alpha*a)+cos(alpha*a)=cos(ka), alpha=sqrt(2*m*E)/hbar, for E of the requested allowed band at Bloch phase ka. Free-electron limit P->0 gives E=hbar^2 k^2/(2m); P->infinity gives the square-well levels alpha*a=n*pi."
    y_as_x: ['nearly_free_electron_gap']
    :param P_param: "Kronig-Penney parameter P = m*V0*b*a/hbar^2 (dimensionless)"
    :param ka: "Bloch phase ka (dimensionless, typically 0 to pi)"
    :param a: "Lattice period a in metres (default 1.0)"
    :param m: "Carrier mass in kg (default electron mass)"
    :param band: "Band index (0 = lowest allowed band)"
    :return: "Band energy E_band(ka) in joules"
    '''
    from scipy import optimize

    rhs = np.cos(ka)

    def f(x):  # x = alpha*a ; LHS of the K-P relation
        return P_param * np.sin(x) / x + np.cos(x)

    def g(x):
        return f(x) - rhs

    # The allowed band energies are the successive roots in x = alpha*a > 0 of
    # f(x) = cos(ka). Collect every sign change of g on a fine grid, refine each
    # with brentq, and return the (band)-th smallest positive root. This is robust
    # in the gapless P->0 limit (roots of cos x = cos(ka) -> band 0 is x = ka).
    x_max = (band + 3) * np.pi
    xs = np.linspace(1e-7, x_max, 400000)
    gv = g(xs)
    roots = []
    sign = np.sign(gv)
    for idx in range(len(xs) - 1):
        if sign[idx] == 0:
            roots.append(xs[idx])
        elif sign[idx] * sign[idx + 1] < 0:
            roots.append(optimize.brentq(g, xs[idx], xs[idx + 1], xtol=1e-13, rtol=1e-14))
    # de-duplicate near-coincident roots (tangent touchings counted once)
    roots = sorted(roots)
    uniq = []
    for r in roots:
        if not uniq or r - uniq[-1] > 1e-6:
            uniq.append(r)
    if band >= len(uniq):
        raise ValueError(f"band {band} not found; only {len(uniq)} band solutions located up to alpha*a={x_max:.2f}")
    x_root = uniq[band]
    alpha = x_root / a
    E = (hbar * alpha)**2 / (2.0 * m)
    return float(E)
    # check: P->0, band=0 -> x=ka -> E=hbar^2 k^2/(2m) exactly. P=2pi, a=5e-10, ka=0 -> E_0 ~ few eV
    #        with alpha*a near first allowed root (~1.9 rad). P->inf -> alpha*a -> n*pi (square well).


def madelung_energy(basis_charges, basis_positions, lattice_vectors, r0, eta=None, n_real=8, n_recip=8):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Crystal Structure', 'Ionic Crystals']
    function: "Madelung energy per ion pair E = -alpha*e^2/(4*pi*epsilon_0*r0), where the Madelung constant alpha is computed from the conditionally-convergent lattice sum by Ewald summation (real-space erfc term + reciprocal-space Gaussian term - self term) over the ionic basis. Returns (E_per_pair in joules, alpha)."
    y_as_x: ['born_lande_lattice_energy']
    :param basis_charges: "Sequence of ion charge numbers z_i in the unit cell (signed; cell must be charge neutral)"
    :param basis_positions: "Cartesian positions of the basis ions (array (N,3), same length units as lattice_vectors)"
    :param lattice_vectors: "3x3 array whose rows are the primitive/conventional lattice vectors a1,a2,a3"
    :param r0: "Nearest-neighbour distance in metres (used to scale alpha and the energy)"
    :param eta: "Ewald splitting parameter (1/length); if None set to sqrt(pi)/V^(1/3)"
    :param n_real: "Half-range of real-space lattice translations summed (default 8)"
    :param n_recip: "Half-range of reciprocal-space G vectors summed (default 8)"
    :return: "Tuple (E_per_pair, alpha): Madelung energy per ion pair in joules (negative = attractive) and the computed Madelung constant"
    '''
    from scipy import special

    q = np.asarray(basis_charges, dtype=float)
    pos = np.asarray(basis_positions, dtype=float)
    A = np.asarray(lattice_vectors, dtype=float)
    V = abs(np.linalg.det(A))                       # cell volume (in length units of A)
    B = 2.0 * np.pi * np.linalg.inv(A).T            # reciprocal lattice rows
    if eta is None:
        eta = np.sqrt(np.pi) / V**(1.0 / 3.0)
    nat = len(q)

    # real-space sum: 0.5 sum_{i,j,R} q_i q_j erfc(eta r)/r, excluding the i=j,R=0 self term
    E_real = 0.0
    rr = range(-n_real, n_real + 1)
    for n1 in rr:
        for n2 in rr:
            for n3 in rr:
                R = n1 * A[0] + n2 * A[1] + n3 * A[2]
                for i in range(nat):
                    for j in range(nat):
                        d = pos[i] - pos[j] + R
                        r = np.sqrt(d @ d)
                        if r < 1e-12:
                            continue
                        E_real += q[i] * q[j] * special.erfc(eta * r) / r
    E_real *= 0.5

    # reciprocal-space sum: 0.5 (4pi/V) sum_{G!=0} exp(-G^2/4eta^2)/G^2 |S(G)|^2
    E_recip = 0.0
    gg = range(-n_recip, n_recip + 1)
    for m1 in gg:
        for m2 in gg:
            for m3 in gg:
                if m1 == 0 and m2 == 0 and m3 == 0:
                    continue
                G = m1 * B[0] + m2 * B[1] + m3 * B[2]
                G2 = G @ G
                S = np.sum(q * np.exp(1j * (pos @ G)))
                E_recip += np.exp(-G2 / (4.0 * eta**2)) / G2 * (S.real**2 + S.imag**2)
    E_recip *= 0.5 * 4.0 * np.pi / V

    # self-energy correction
    E_self = -eta / np.sqrt(np.pi) * np.sum(q**2)

    # total electrostatic energy of the cell in units of (e^2/(4 pi eps0)) * (1/length_of_A)
    E_tot_reduced = E_real + E_recip + E_self
    n_pairs = nat / 2.0
    # energy per ion pair = -alpha / r0  (in the same reduced units) -> alpha dimensionless
    alpha = -(E_tot_reduced / n_pairs) * r0
    E_per_pair = -alpha * e_charge**2 / (4.0 * np.pi * epsilon_0 * r0)
    return float(E_per_pair), float(alpha)
    # check: NaCl (FCC, +/- alternating, r0=a/2) -> alpha=1.74756; CsCl -> 1.76267;
    #        ZnS zincblende -> 1.63806. Recovers the standard lattice energy for z+=z-=1.


def gl_free_energy_density(psi_callable, A_callable, r_grid, alpha_gl, beta_gl, B_applied, m_s=2*m_e, return_total=False):
    '''
    domain: ['Condensed Matter Physics']
    subdomain: ['Superconductivity', 'Ginzburg-Landau Theory']
    function: "Ginzburg-Landau free energy density f = alpha*|psi|^2 + (beta/2)*|psi|^4 + (1/(2*m_s))|(-i*hbar*grad - 2*e*A)psi|^2 + B^2/(2*mu_0), including the gradient (kinetic) term obtained by differentiating the order parameter psi(r) on r_grid (numpy.gradient). Returns the local density array (J/m^3); with return_total=True also the integral F = integral f over the grid (J/m^2 in 1D, J in 3D)."
    y_as_x: []
    :param psi_callable: "Callable r->complex order parameter psi(x) (1D grid) or psi(x,y,z); evaluated on r_grid"
    :param A_callable: "Callable r->vector potential A (tesla*metre); same arg signature as psi_callable; None means A=0"
    :param r_grid: "1D array of coordinates (m) for a 1D profile, or a tuple (x,y,z) of 1D arrays for 3D"
    :param alpha_gl: "GL alpha parameter (J/m^3 per |psi|^2 units; negative below Tc)"
    :param beta_gl: "GL beta parameter (positive)"
    :param B_applied: "Applied magnetic flux density B in tesla (uniform field energy term)"
    :param m_s: "Mass of the superconducting carriers (default 2*m_e, Cooper pair)"
    :param return_total: "If True also return the integrated free energy F over r_grid"
    :return: "Local free-energy density (J/m^3) as a numpy array; if return_total, tuple (f_density, F_integrated)"
    '''
    grid = r_grid
    if isinstance(grid, (tuple, list)) and len(grid) == 3 and np.ndim(grid[0]) == 1:
        # 3D: build meshgrid
        x, y, z = [np.asarray(g, float) for g in grid]
        X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
        psi = psi_callable(X, Y, Z).astype(complex)
        grads = np.gradient(psi, x, y, z, edge_order=2)  # d psi/dx, d psi/dy, d psi/dz
        if A_callable is None:
            Avec = [np.zeros_like(X) for _ in range(3)]
        else:
            Avec = A_callable(X, Y, Z)
        kinetic = np.zeros_like(X, dtype=float)
        for j in range(3):
            term = (-1j * hbar * grads[j]) - (2.0 * e_charge * Avec[j] * psi)
            kinetic += np.abs(term)**2
        kinetic /= (2.0 * m_s)
        coords = (x, y, z)
    else:
        # 1D
        x = np.asarray(grid, float)
        psi = np.asarray(psi_callable(x), complex)
        gpsi = np.gradient(psi, x, edge_order=2)
        if A_callable is None:
            Ax = np.zeros_like(x, dtype=float)
        else:
            Ax = np.asarray(A_callable(x), float)
        term = (-1j * hbar * gpsi) - (2.0 * e_charge * Ax * psi)
        kinetic = np.abs(term)**2 / (2.0 * m_s)
        coords = (x,)

    abspsi2 = np.abs(psi)**2
    f_condensation = alpha_gl * abspsi2 + 0.5 * beta_gl * abspsi2**2
    f_field = B_applied**2 / (2.0 * mu_0)
    f_density = f_condensation + kinetic + f_field

    if return_total:
        F = f_density
        for ax, cg in enumerate(coords):
            F = np.trapezoid(F, cg, axis=0) if F.ndim > 0 else F
        return f_density, float(F)
    return f_density
    # check: uniform psi=sqrt(-alpha/beta), A=0, B=0 -> grad=0 -> f = -alpha^2/(2 beta) (condensation
    #        energy density). Domain wall psi=psi0 tanh(x/(sqrt2 xi)), xi^2=hbar^2/2m_s|alpha| ->
    #        nonzero gradient; excess integrates to GL surface energy sigma=(4 sqrt2/3) xi (alpha^2/beta).
