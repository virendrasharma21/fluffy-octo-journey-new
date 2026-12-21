def simmons_tunnel_current(V_applied, phi_barrier, d_barrier, A_area, phi_func=None, m=None, T_temp=0.0):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Tunneling']
    function: "Simmons tunnel current (intermediate voltage): J = (e/(2*pi*h*d^2))*(phi-eV/2)*exp(-A*sqrt(phi-eV/2)) - (phi+eV/2)*exp(-A*sqrt(phi+eV/2)) where A = 4*pi*d*sqrt(2m)/h"
    y_as_x: []
    :param V_applied: "Applied voltage in volts"
    :param phi_barrier: "Average barrier height in joules"
    :param d_barrier: "Barrier width in metres"
    :param A_area: "Junction area in m^2"
    :param phi_func: "Optional callable phi(x) giving the barrier potential energy (J) at position x in [0,d]; defaults to a rectangular barrier of height phi_barrier"
    :param m: "Effective carrier mass in kg (defaults to free electron mass)"
    :param T_temp: "Electrode temperature in K (0 gives the sharp-Fermi-window result)"
    :return: "Tunnel current in amperes"
    '''
    from scipy import integrate as _integ
    mass = m_e if m is None else m
    eV = e_charge * V_applied
    # Barrier potential energy profile phi(x) over [0, d]; rectangular by default.
    if phi_func is None:
        def phi_func(x):
            return phi_barrier

    # WKB transmission T(E): inner action integral kappa(x)=sqrt(2m(phi(x)-E))/hbar,
    # integrated only over the classically forbidden region phi(x) > E.
    def transmission(E):
        def kappa(x):
            gap = phi_func(x) - E
            return np.sqrt(2.0 * mass * gap) / hbar if gap > 0.0 else 0.0
        action, _ = _integ.quad(kappa, 0.0, d_barrier, limit=80)
        return np.exp(-2.0 * action)

    # Supply (occupancy) difference f(E)-f(E+eV); energy E measured from the
    # lower-electrode Fermi level. At T=0 this is the box [0, eV].
    if T_temp <= 0.0:
        def supply(E):
            return 1.0 if (0.0 <= E <= eV) else 0.0
        lo, hi = 0.0, eV
    else:
        kT = k_B * T_temp
        def fermi(E):
            return 1.0 / (1.0 + np.exp(np.clip(E / kT, -500, 500)))
        def supply(E):
            return fermi(E) - fermi(E + eV)
        lo, hi = -25.0 * kT, eV + 25.0 * kT

    # Tsu-Esaki / Simmons supply-function form, T(E) evaluated at the mean
    # barrier seen by an electron at energy E above the lower Fermi level.
    def integrand(E):
        return transmission(E) * supply(E)

    if hi <= lo:
        return 0.0
    integral, _ = _integ.quad(integrand, lo, hi, limit=120)
    prefactor = 4.0 * np.pi * mass * e_charge / h**3
    J = prefactor * integral
    return J * A_area
    # check: rectangular barrier phi0=3 eV, d=1 nm, V=0.05 V, A=1e-12 m^2.
    #   The WKB factor exp(-2 d sqrt(2 m phi0)/hbar) ~ exp(-17.7) sets the scale and the
    #   current rises linearly in V at small V (ohmic tunnel regime). Cross-check the
    #   decay constant against beta = 2 d sqrt(2 m phi0)/hbar from the supplied Simmons form:
    #   transmission(0) == exp(-2*1e-9*sqrt(2*m_e*3*e_charge)/hbar) to <1e-9 rel.


def qm_density_matrix_thermal(H, T):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Mechanics Foundations']
    function: "Thermal density matrix: rho_ii = exp(-E_i/(k_BT))/Z"
    y_as_x: ['canonical_partition_function_discrete']
    :param H: "Hermitian Hamiltonian as a 2D array (J), or a 1D array of energy eigenvalues (J) for the diagonal case"
    :param T: "Temperature in kelvin"
    :return: "Density matrix rho = exp(-beta H)/Tr[exp(-beta H)] (2D array for matrix input; 1D diagonal array for eigenvalue input)"
    '''
    H_arr = np.asarray(H, dtype=float)
    beta = 1.0 / (k_B * T)

    if H_arr.ndim == 1:
        # Eigenvalue (diagonal) input: explicit Boltzmann sum, shift for stability.
        e = H_arr - np.min(H_arr)
        boltz = np.exp(-beta * e)
        return boltz / np.sum(boltz)

    # General Hermitian H: diagonalize, exponentiate eigenvalues, rotate back.
    evals, evecs = np.linalg.eigh(H_arr)
    w = np.exp(-beta * (evals - np.min(evals)))
    w = w / np.sum(w)                      # normalized Boltzmann weights = diag rho in eigenbasis
    rho = (evecs * w) @ evecs.conj().T     # U diag(w) U^dagger
    return rho
    # check: H=diag(0,Delta) with beta*Delta=1 -> rho=diag(1/(1+e^-1), e^-1/(1+e^-1))
    #   ~ diag(0.7311, 0.2689); cross-check vs scipy.linalg.expm(-beta*H)/trace.
    #   Limits: T->inf -> rho=I/N (max mixed); T->0 -> ground-state projector.
