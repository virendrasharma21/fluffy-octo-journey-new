def density_matrix_purity(rho):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Mechanics Foundations']
    function: "Purity of a quantum state: gamma = Tr(rho^2) = sum_{ij}|rho_ij|^2. Pure state: gamma=1; maximally mixed (d-dim): gamma=1/d."
    y_as_x: []
    :param rho: "Density matrix as a (d x d) Hermitian array (Tr(rho)=1). A 1-D array/list is treated as a diagonal density matrix (its eigenvalues), so legacy eigenvalue calls still work."
    :return: "Purity (dimensionless, 1/d to 1 where d is Hilbert space dimension)"
    '''
    rho = np.asarray(rho, dtype=complex)
    if rho.ndim == 1:
        # Legacy / diagonal form: an array of populations (eigenvalues) -> build diagonal rho.
        rho = np.diag(rho)
    if rho.ndim != 2 or rho.shape[0] != rho.shape[1]:
        raise ValueError("rho must be a square (d x d) density matrix or a 1-D population/eigenvalue array")
    # General purity WITHOUT diagonalizing: gamma = Tr(rho @ rho) = sum_{ij} rho_ij * rho_ji.
    # For Hermitian rho this equals sum_{ij} |rho_ij|^2 (used as the inline cross-check).
    gamma = np.trace(rho @ rho).real
    return float(gamma)
    # check: rho=I/2 (maximally mixed qubit) -> 0.5.  Pure |+><+|=[[.5,.5],[.5,.5]] -> 1.0.
    # cross-check: np.sum(np.abs(rho)**2).real reproduces gamma for Hermitian rho (0.5 and 1.0 resp.).


def finite_square_well_bound_states(V0, L, m=None, return_energies=False):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Mechanics Foundations', 'Bound States']
    function: "Bound states of a 1-D finite square well found by ROOTING the transcendental matching conditions sqrt(z0^2-z^2)=z*tan(z) (even) and sqrt(z0^2-z^2)=-z*cot(z) (odd), z=sqrt(2mE)L/(2hbar), z0=sqrt(2mV0)L/(2hbar). The count is the number of roots in (0,z0)."
    y_as_x: []
    :param V0: "Well depth in joules"
    :param L: "Well width in metres"
    :param m: "Particle mass in kg (defaults to m_e)"
    :param return_energies: "If True, also return the list of bound-state energies in joules (ascending)"
    :return: "Number of bound states (int); or (count, [energies_J]) if return_energies=True"
    '''
    import math
    if m is None:
        m = m_e
    z0 = math.sqrt(2 * m * V0) * L / (2 * hbar)
    eps = 1e-9

    def g(z):
        v = z0 * z0 - z * z
        return math.sqrt(v) if v > 0.0 else 0.0

    def f_even(z):  # z*tan z = sqrt(z0^2 - z^2)
        return z * math.tan(z) - g(z)

    def f_odd(z):   # -z*cot z = sqrt(z0^2 - z^2)
        s = math.sin(z)
        if abs(s) < 1e-300:
            return 1e300
        return (-z * math.cos(z) / s) - g(z)

    z_roots = []
    # Even-parity branches: tan(z) rises 0 -> +inf on (k*pi, k*pi + pi/2).
    k = 0
    while k * math.pi < z0:
        a = k * math.pi + eps
        b = min(k * math.pi + math.pi / 2 - eps, z0 - 1e-12)
        if b > a and f_even(a) * f_even(b) < 0.0:
            z_roots.append(optimize.brentq(f_even, a, b, xtol=1e-12))
        k += 1
    # Odd-parity branches: -cot(z) rises -inf -> +inf on (k*pi + pi/2, (k+1)*pi).
    k = 0
    while k * math.pi + math.pi / 2 < z0:
        a = k * math.pi + math.pi / 2 + eps
        b = min((k + 1) * math.pi - eps, z0 - 1e-12)
        if b > a and f_odd(a) * f_odd(b) < 0.0:
            z_roots.append(optimize.brentq(f_odd, a, b, xtol=1e-12))
        k += 1

    z_roots.sort()
    count = len(z_roots)
    if return_energies:
        # z = sqrt(2 m E) L /(2 hbar)  =>  E = (2 hbar z / L)^2 / (2 m)
        energies = [(2.0 * hbar * z / L) ** 2 / (2.0 * m) for z in z_roots]
        return count, energies
    return count
    # check: V0,L,m chosen so z0=10 -> count=7 = floor(2*z0/pi)+1; z0~1.5 (<pi/2) -> exactly 1 bound state.
    # cross-check: lowest E (deep well) approaches infinite-well E1 = pi^2 hbar^2/(2 m L^2) as V0 -> inf.


def probability_current_1d(psi, dpsi_dx=None, m=None, x0=None, h=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Mechanics Foundations']
    function: "Probability current: j = (hbar/(2*m*i))*(psi_conj*dpsi/dx - psi*dpsi_conj/dx) = (hbar/m)*Im(psi_conj*dpsi/dx). The spatial derivative is computed here (sympy or central finite difference of a callable), not supplied."
    y_as_x: []
    :param psi: "Either a complex callable psi(x), a sympy expression in a single symbol, or (legacy) the precomputed complex value psi at the point"
    :param dpsi_dx: "Legacy: precomputed spatial derivative (complex). Leave None when psi is a callable/expression so the derivative is computed."
    :param m: "Particle mass in kg (defaults to m_e)"
    :param x0: "Point at which to evaluate j (required when psi is a callable or sympy expression)"
    :param h: "Step for the central finite difference when psi is a numeric callable; if None, auto-picked from the local variation scale of psi (Richardson-checked)"
    :return: "Probability current in m^-1 s^-1"
    '''
    if m is None:
        m = m_e

    if callable(psi):
        if x0 is None:
            raise ValueError("x0 is required when psi is a callable")
        p0 = complex(psi(x0))

        def _fd(step):
            return (complex(psi(x0 + step)) - complex(psi(x0 - step))) / (2.0 * step)

        if h is None:
            # Auto step: scale-relative with a small absolute floor, refined by Richardson
            # comparison so it works from quantum (1e-10 m) to macroscopic length scales.
            base = abs(x0) * 1e-6 if abs(x0) > 0.0 else 1e-13
            step = base
            dpsi = _fd(step)
            for _ in range(40):
                step2 = step * 0.1
                dpsi2 = _fd(step2)
                denom = max(abs(dpsi2), 1e-300)
                if abs(dpsi - dpsi2) <= 1e-6 * denom:
                    dpsi = dpsi2
                    break
                dpsi, step = dpsi2, step2
        else:
            dpsi = _fd(h)
        return float((hbar / m) * np.imag(np.conj(p0) * dpsi))

    if isinstance(psi, sp.Expr):
        if x0 is None:
            raise ValueError("x0 is required when psi is a sympy expression")
        syms = sorted(psi.free_symbols, key=lambda s: s.name)
        if len(syms) != 1:
            raise ValueError("sympy psi must depend on exactly one symbol")
        x = syms[0]
        dpsi_expr = sp.diff(psi, x)
        p0 = complex(psi.subs(x, x0))
        dpsi = complex(dpsi_expr.subs(x, x0))
        return float((hbar / m) * np.imag(np.conj(p0) * dpsi))

    # Legacy numeric path: psi and dpsi_dx supplied directly.
    if dpsi_dx is None:
        raise ValueError("dpsi_dx must be supplied when psi is a precomputed numeric value")
    return float((hbar / m) * np.imag(np.conj(psi) * dpsi_dx))
    # check: plane wave psi=exp(i k x), k=5e9 -> j = hbar*k/m (5e9 * hbar/m_e ~ 5.79e5 m/s flux).
    # cross-check: standing wave psi=cos(k x) (real) -> j = 0.


def qm_free_particle_dispersion(k, m_particle=None, return_group_velocity=False, dispersion=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Mechanics Foundations']
    function: "Free particle dispersion E=hbar^2*k^2/(2m); group velocity v_g = domega/dk computed as a DERIVATIVE (sympy.diff of omega(k)=E/hbar, or numeric gradient of a supplied dispersion), v_g = hbar*k/m."
    y_as_x: ['de_broglie_wavelength']
    :param k: "Wavenumber in m^-1"
    :param m_particle: "Mass in kg (defaults to m_e)"
    :param return_group_velocity: "If True, return the group velocity v_g=domega/dk (m/s) instead of the energy"
    :param dispersion: "Optional callable omega(k) (rad/s); if given, v_g is the numeric derivative of THIS dispersion"
    :return: "Energy in joules (default), or group velocity in m/s if return_group_velocity=True"
    '''
    if m_particle is None:
        m_particle = m_e
    k = float(k)

    if not return_group_velocity:
        return float(hbar ** 2 * k ** 2 / (2.0 * m_particle))

    if dispersion is not None:
        # Numeric derivative domega/dk of an arbitrary supplied dispersion relation.
        dk = max(abs(k), 1.0) * 1e-7
        vg = (float(dispersion(k + dk)) - float(dispersion(k - dk))) / (2.0 * dk)
        return float(vg)

    # Symbolic derivative of the free-particle dispersion omega(k) = hbar k^2 /(2 m).
    ks = sp.Symbol('k', real=True)
    omega = hbar * ks ** 2 / (2.0 * m_particle)
    vg_expr = sp.diff(omega, ks)
    return float(vg_expr.subs(ks, k))
    # check: k=1e10, m=m_e -> v_g = hbar*k/m_e = 1.158e6 m/s; phase velocity omega/k = 5.79e5 m/s (half).
    # cross-check: closed form v_g = hbar*k/m reproduces the symbolic-derivative result.


def qm_hydrogen_radial_probability_max(n, l, Z=1):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Mechanics Foundations', 'Hydrogen Atom']
    function: "Most probable radius = argmax of the radial probability density P(r)=r^2|R_nl(r)|^2, located by solving dP/dr=0 (the OUTERMOST/global peak). Circular orbit l=n-1 gives exactly r_mp = n^2 a_0/Z."
    y_as_x: ['hydrogen_atom_energy']
    :param n: "Principal quantum number"
    :param l: "Orbital quantum number"
    :param Z: "Nuclear charge (defaults to 1 for hydrogen)"
    :return: "Most probable radius in metres"
    '''
    from sympy.physics.hydrogen import R_nl
    n = int(n); l = int(l); Z = int(Z)
    if not (0 <= l <= n - 1):
        raise ValueError("require 0 <= l <= n-1")
    x = sp.Symbol('x', positive=True)  # dimensionless r in units of a_0
    R = R_nl(n, l, x, Z)               # sympy uses a_0=1 and folds Z into the radial scale
    P = x ** 2 * R ** 2               # radial probability density (up to constant)
    dP = sp.diff(P, x)
    # Solve dP/dr = 0 exactly; keep finite, real, positive interior critical points.
    crit = sp.solve(sp.Eq(dP, 0), x)
    cand = []
    for r in crit:
        rr = complex(r.evalf()) if not r.is_number else complex(r)
        if abs(rr.imag) < 1e-9 and rr.real > 0 and rr.real != float('inf'):
            cand.append(rr.real)
    if not cand:
        # Fallback: numeric maximization of P(r) over a generous range (units of a_0).
        f = sp.lambdify(x, -P, 'numpy')
        rs = np.linspace(1e-6, 4.0 * n * n, 20000)
        cand = [float(rs[np.argmin(f(rs))])]
    # Pick the GLOBAL maximum (largest P), tie-broken to the outermost peak.
    Pf = sp.lambdify(x, P, 'numpy')
    vals = [(float(Pf(r)), r) for r in cand]
    best_P = max(v for v, _ in vals)
    r_best = max(r for v, r in vals if abs(v - best_P) < 1e-12 * max(best_P, 1.0))
    return float(r_best * a_0)
    # check: n=2,l=1 -> r_mp = 4 a_0 = 2.117e-10 m (exact circular-orbit value n^2 a_0).
    # cross-check: n=2,l=0 (2s) has critical pts {0.764, 2, 5.236} a_0; global/outer peak r~5.236 a_0 (NOT 3 a_0).
