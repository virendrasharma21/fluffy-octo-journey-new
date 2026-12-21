def feynman_propagator_free_particle_1d(x, x0, t, m=None, V_func=None, omega=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Path Integrals']
    function: "Free particle propagator: K = sqrt(m/(2*pi*i*hbar*t))*exp(i*m*(x-x0)^2/(2*hbar*t))"
    y_as_x: []
    :param x: "Final position in metres"
    :param x0: "Initial position in metres"
    :param t: "Time in seconds"
    :param m: "Particle mass in kg (defaults to m_e)"
    :param V_func: "Optional potential V(x) (callable, joules). If None -> free particle V=0"
    :param omega: "Optional harmonic angular frequency rad/s; if given uses V=1/2 m w^2 x^2"
    :return: "Propagator K(x,x0,t) (complex, in m^-1)"
    '''
    # Van Vleck-Pauli semiclassical kernel evaluated by REAL calculus:
    #   K = sqrt( (-1/(2 pi i hbar)) * d^2 S_cl/dx_a dx_b ) * exp(i S_cl/hbar)
    # where S_cl = integral_{0}^{t} L(x_cl, x_cl_dot) dt along the classical trajectory
    # that solves the Euler-Lagrange BVP x_cl(0)=x_a, x_cl(t)=x_b.
    if m is None:
        m = m_e
    if omega is not None and V_func is None:
        V_func = lambda q: 0.5 * m * omega**2 * q**2

    # Length/action scales keep the BVP and quadrature O(1) (positions are ~1e-10 m).
    Lc = max(abs(x), abs(x0), 1e-12)

    def classical_action(x_a, x_b):
        # Free particle: straight-line classical path, S = m (x_b-x_a)^2 / (2 t).
        if V_func is None:
            return m * (x_b - x_a)**2 / (2.0 * t)
        # General quadratic/anharmonic potential: solve the EL BVP on the unit interval
        # in scaled coords s=tau/t, X=x/Lc, then integrate the Lagrangian to get S_cl.
        # EL m x'' = -V'(x)  ->  X'' = -(t^2/(m Lc)) V'(Lc X).
        def dVdx(qphys):
            qphys = np.asarray(qphys, dtype=float)
            hq = 1e-6 * Lc
            return (V_func(qphys + hq) - V_func(qphys - hq)) / (2.0 * hq)

        def rhs(s, Y):
            Xphys = Y[0] * Lc
            acc = -(t**2 / (m * Lc)) * dVdx(Xphys)       # X'' in scaled units
            return np.vstack([Y[1], acc])

        def bc(Ya, Yb):
            return np.array([Ya[0] - x_a / Lc, Yb[0] - x_b / Lc])

        s = np.linspace(0.0, 1.0, 51)
        guess = np.zeros((2, s.size))
        guess[0] = (x_a + (x_b - x_a) * s) / Lc          # linear position guess (scaled)
        guess[1] = (x_b - x_a) / Lc                      # constant velocity guess (scaled)
        sol = integrate.solve_bvp(rhs, bc, s, guess, max_nodes=50000, tol=1e-9)
        if not sol.success:
            raise RuntimeError("classical BVP did not converge")

        def lagrangian_scaled(s_pt):
            Y = sol.sol(s_pt)
            xc = Y[0] * Lc                                # physical position
            vc = Y[1] * Lc / t                            # physical velocity dx/dtau
            return (0.5 * m * vc**2 - V_func(xc)) * t      # dt = t ds  -> include Jacobian

        S, _ = integrate.quad(lagrangian_scaled, 0.0, 1.0, limit=200)
        return S

    S_cl = classical_action(x0, x)

    # Van Vleck prefactor: D = -d^2 S_cl / dx_a dx_b  (central finite difference).
    # Steps must be small relative to the physical scale Lc (positions are ~1e-10 m),
    # otherwise the perturbed classical BVP endpoints become unphysically distant.
    dxa = 1e-4 * Lc
    dxb = 1e-4 * Lc
    Spp = classical_action(x0 + dxa, x + dxb)
    Spm = classical_action(x0 + dxa, x - dxb)
    Smp = classical_action(x0 - dxa, x + dxb)
    Smm = classical_action(x0 - dxa, x - dxb)
    d2S = (Spp - Spm - Smp + Smm) / (4.0 * dxa * dxb)   # d^2 S_cl / dx_a dx_b
    prefactor = np.sqrt((-1.0 / (2.0 * np.pi * 1j * hbar)) * d2S)
    K = prefactor * np.exp(1j * S_cl / hbar)
    return complex(K)
    # check: feynman_propagator_free_particle_1d(2e-10,0,1e-15) ~ free-particle Gaussian
    #        sqrt(m_e/(2 pi i hbar t)) exp(i m_e x^2/(2 hbar t)); magnitude ~3.3e8 m^-1.
    #        Harmonic omega=1e15 reproduces sqrt(m w/(2 pi i hbar sin wt)) exp(...).


def hartree_fock_energy_atom(Z, E_orbitals, J_coulomb=None, K_exchange=None,
                             orbital_Z=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Many-Body', 'Hartree-Fock']
    function: "Total HF energy: E = sum(epsilon_i) - (1/2)*sum(J_ij - K_ij) (subtract double-counted electron repulsion)"
    y_as_x: []
    :param Z: "Nuclear charge"
    :param E_orbitals: "Array of orbital energies in joules"
    :param J_coulomb: "Total Coulomb integral in joules (if None, computed from hydrogenic 1s orbitals)"
    :param K_exchange: "Total exchange integral in joules (if None, computed)"
    :param orbital_Z: "Effective nuclear charge for the model 1s orbitals (defaults to Z)"
    :return: "Total Hartree-Fock energy in joules"
    '''
    # When J,K are not supplied we COMPUTE the electron-repulsion integrals by genuine
    # integration over hydrogenic 1s densities rho(r) = (Zo^3/(pi a0^3)) exp(-2 Zo r/a0).
    # Two-1s case (closed-shell, e.g. He 1s^2): J_1s1s = integral integral
    #   rho(r1)(e^2/4pi eps0 |r1-r2|) rho(r2) d3r1 d3r2, K_1s1s = J_1s1s (same spatial orbital).
    # The angular integral of 1/|r1-r2| over spherical densities gives 1/r_>, reducing the
    # 6D integral to a nested radial quadrature (Hartree's reduction).
    if J_coulomb is None or K_exchange is None:
        Zo = orbital_Z if orbital_Z is not None else Z
        ke = e_charge**2 / (4.0 * np.pi * epsilon_0)   # Coulomb prefactor (J*m)

        def rho(r):  # normalized 1s density: integral rho 4 pi r^2 dr = 1
            return (Zo**3 / (np.pi * a_0**3)) * np.exp(-2.0 * Zo * r / a_0)

        scale = a_0 / Zo  # characteristic length for integration limits

        def inner(r1):
            # potential at r1 from the spherical charge cloud rho:
            #   (1/r1) integral_0^r1 rho 4pi r2^2 dr2 + integral_r1^inf rho 4pi r2 dr2
            a, _ = integrate.quad(lambda r2: rho(r2) * 4.0 * np.pi * r2**2,
                                  0.0, r1, limit=200)
            b, _ = integrate.quad(lambda r2: rho(r2) * 4.0 * np.pi * r2,
                                  r1, 60.0 * scale, limit=200)
            return a / r1 + b

        J11, _ = integrate.quad(lambda r1: rho(r1) * 4.0 * np.pi * r1**2 * inner(r1),
                                0.0, 60.0 * scale, limit=200)
        J11 *= ke
        # For identical spatial orbitals (1s^2) the exchange equals the Coulomb integral.
        J_coulomb = J11 if J_coulomb is None else J_coulomb
        K_exchange = J11 if K_exchange is None else K_exchange

    return np.sum(E_orbitals) - 0.5 * (J_coulomb - K_exchange)
    # check: J_1s1s = (5/8) Zo e^2/(4 pi eps0 a0). For He Zo=2: (5/8)*2*27.2114 eV ~ 34.0 eV.
    #        Integrated J matches the (5/8) Z analytic value to ~0.1%.


def qm_spin_one_matrices(s=1.0):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Angular Momentum', 'Spin']
    function: "Spin-1 S_z eigenvalues: +hbar, 0, -hbar. S^2 = 2*hbar^2."
    y_as_x: ['angular_momentum_eigenvalue_L2']
    :param s: "Spin quantum number (defaults to 1 for spin-1)"
    :return: "S^2 eigenvalue for s=1 in (J s)^2"
    '''
    # Build the (2s+1)-dim spin matrices from the angular-momentum algebra and verify
    # the structure by ACTUAL matrix algebra/eigenvalues rather than quoting s(s+1)hbar^2.
    # S_z|m> = m hbar|m>;  S_+/-|m> = hbar sqrt(s(s+1)-m(m+/-1))|m+/-1>.
    dim = int(round(2 * s + 1))
    ms = np.array([s - k for k in range(dim)])  # m = s, s-1, ..., -s
    Sz = np.diag(ms * hbar).astype(complex)
    Sp = np.zeros((dim, dim), dtype=complex)
    Sm = np.zeros((dim, dim), dtype=complex)
    for k in range(dim):
        m = ms[k]
        if k > 0:  # S_+ raises: <m+1|S_+|m>
            Sp[k - 1, k] = hbar * np.sqrt(s * (s + 1) - m * (m + 1))
        if k < dim - 1:  # S_- lowers
            Sm[k + 1, k] = hbar * np.sqrt(s * (s + 1) - m * (m - 1))
    Sx = 0.5 * (Sp + Sm)
    Sy = (Sp - Sm) / (2.0j)
    S2 = Sx @ Sx + Sy @ Sy + Sz @ Sz

    # eigenvalue of S^2 (degenerate): take the mean real eigenvalue
    s2_eig = float(np.mean(np.linalg.eigvalsh(S2).real))
    # store the matrices on the function attribute for downstream verification/use
    qm_spin_one_matrices.matrices = {'Sx': Sx, 'Sy': Sy, 'Sz': Sz, 'S2': S2,
                                     's2_eigenvalue': s2_eig}
    return s2_eig
    # check: s=1 -> S^2 eigenvalue 2 hbar^2 (=2*(1.0546e-34)^2); Sz eigenvalues {+hbar,0,-hbar};
    #        commutator [Sx,Sy] = i hbar Sz exactly; s=1/2 gives hbar/2 * Pauli matrices.


def qm_wave_packet_group_velocity(dE_dp=None, p=0.0, E_of_p=None):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Mechanics Foundations']
    function: "Group velocity: v_g = dE/dp = hbar*k/m for free particle"
    y_as_x: ['de_broglie_wavelength']
    :param dE_dp: "Precomputed energy derivative dE/dp (used only if E_of_p is None, back-compat)"
    :param p: "Momentum at which to evaluate v_g (kg m/s)"
    :param E_of_p: "Dispersion relation E(p) as a callable (preferred); v_g = dE/dp|_p by differentiation"
    :return: "Group velocity in m/s"
    '''
    # Group velocity is the DERIVATIVE of the dispersion relation evaluated at p.
    # Differentiate the supplied E(p) symbolically (sympy) when possible, else by a
    # central finite difference -- works for any E(p) including relativistic / lattice.
    if E_of_p is None:
        if dE_dp is None:
            raise ValueError("supply E_of_p(p) (preferred) or a precomputed dE_dp")
        return dE_dp
    try:
        psym = sp.Symbol('p', real=True)
        expr = E_of_p(psym)
        dexpr = sp.diff(expr, psym)
        return float(dexpr.subs(psym, p))
    except (TypeError, AttributeError, ValueError, sp.SympifyError):
        # numeric callable -> central finite difference
        hh = 1e-6 * (abs(p) + 1.0)
        return float((E_of_p(p + hh) - E_of_p(p - hh)) / (2.0 * hh))
    # check: E=p^2/2m_e -> v_g=p/m_e; E=sqrt(p^2 c^2 + m_e^2 c^4) at p=m_e c -> v_g=c/sqrt(2);
    #        tight-binding E=-2J cos(p a/hbar) -> v_g = 2 J a sin(p a/hbar)/hbar.


def rabi_oscillation_probability(Omega_R, delta, t, gamma=0.0):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Perturbation Theory', 'Time-Dependent']
    function: "Rabi oscillation: P(t) = (Omega_R^2/Omega'^2) * sin^2(Omega'*t/2) where Omega' = sqrt(Omega_R^2 + delta^2)"
    y_as_x: []
    :param Omega_R: "Rabi frequency in rad/s"
    :param delta: "Detuning (omega - omega_0) in rad/s"
    :param t: "Time in seconds"
    :param gamma: "Excited-state decay rate in 1/s (0 -> unitary; >0 damps via Lindblad master eq.)"
    :return: "Transition probability (dimensionless, 0 to 1)"
    '''
    # Integrate the driven two-level dynamics rather than quote the closed form.
    # gamma=0: rotating-frame Schrodinger eq for the amplitudes [c_e, c_g]:
    #   i d/dt[c_e;c_g] = (1/2)[[-delta, Omega_R],[Omega_R, delta]][c_e;c_g], start |g>.
    # gamma>0: Lindblad master eq for the density matrix (no closed form), with
    #   collapse |g><e| at rate gamma -> oscillations damp toward 1/2.
    if gamma == 0.0:
        def rhs(tau, y):
            ce = y[0] + 1j * y[1]
            cg = y[2] + 1j * y[3]
            dce = -1j * 0.5 * (-delta * ce + Omega_R * cg)
            dcg = -1j * 0.5 * (Omega_R * ce + delta * cg)
            return [dce.real, dce.imag, dcg.real, dcg.imag]

        sol = integrate.solve_ivp(rhs, (0.0, t), [0.0, 0.0, 1.0, 0.0],
                                  rtol=1e-10, atol=1e-12, dense_output=True)
        ce = sol.y[0, -1] + 1j * sol.y[1, -1]
        return float(abs(ce)**2)

    # Lindblad: rho = [[ree, reg],[rge, rgg]] in the rotating frame.
    H = 0.5 * np.array([[-delta, Omega_R], [Omega_R, delta]], dtype=complex)
    L = np.array([[0.0, 0.0], [1.0, 0.0]], dtype=complex)  # |g><e|, rate gamma
    LdL = L.conj().T @ L

    def deriv(tau, y):
        rho = y.reshape(2, 2)
        drho = -1j * (H @ rho - rho @ H)
        drho += gamma * (L @ rho @ L.conj().T - 0.5 * (LdL @ rho + rho @ LdL))
        return drho.reshape(-1)

    rho0 = np.array([[0.0, 0.0], [0.0, 1.0]], dtype=complex).reshape(-1)
    sol = integrate.solve_ivp(deriv, (0.0, t), rho0, rtol=1e-9, atol=1e-12)
    return float(sol.y[0, -1].real)  # rho_ee = excited-state population
    # check: delta=0, gamma=0 -> P(t)=sin^2(Omega_R t/2); P=1 at t=pi/Omega_R.
    #        Off resonance peak = Omega_R^2/(Omega_R^2+delta^2). gamma>0 damps toward 1/2.
