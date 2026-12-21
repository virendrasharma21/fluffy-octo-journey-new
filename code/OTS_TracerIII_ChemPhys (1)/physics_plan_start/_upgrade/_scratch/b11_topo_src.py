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
