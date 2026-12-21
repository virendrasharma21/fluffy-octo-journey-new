# ============================================================================
# 02_quantum.py  --  Quantum Physics equations (operator / scattering identities)
# Numerically-validated scalar realizations for the RLVR ground-truth library.
# Appended to a master module that already defines: np, const, special, optimize,
# integrate, stats, and the physical-constant aliases (c, h, hbar, k_B, ...).
# Each function takes scalar c-number inputs and returns one real number (or bool).
# Operator identities are realized via their defining scalar quantities
# (commutator values, two-point functions, phase shifts) per the project spec.
# ============================================================================


def baker_campbell_hausdorff(X, Y, K1=0.0, K2=0.0, K3=0.0):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Operators', 'Lie Algebra Identities']
    function: "Baker-Campbell-Hausdorff exponent in e^X e^Y = e^Z, truncated to third order: Z = X + Y + (1/2)*K1 + (1/12)*(K2 - K3), with the nested-commutator c-number inputs K1=[X,Y], K2=[X,[X,Y]], K3=[Y,[X,Y]]. When all commutators vanish (commuting operators) Z reduces to X+Y."
    y_as_x: []
    :param X: "Scalar realization (eigenvalue / c-number) of operator X (same units as Z)"
    :param Y: "Scalar realization (eigenvalue / c-number) of operator Y (same units as Z)"
    :param K1: "Single commutator value [X,Y] (default 0 for commuting case; same units as Z)"
    :param K2: "Double commutator value [X,[X,Y]] (default 0; same units as Z)"
    :param K3: "Double commutator value [Y,[X,Y]] (default 0; same units as Z)"
    :return: "BCH exponent Z to third order (same units as X, Y; dimensionless if inputs are)"
    '''
    return X + Y + 0.5 * K1 + (1.0 / 12.0) * (K2 - K3)
    # check: K1=K2=K3=0 -> Z = X+Y (commuting operators, exact). e.g. X=1,Y=2 -> 3.0. OK.


def zassenhaus_formula(K1):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Operators', 'Lie Algebra Identities']
    function: "Second-order Zassenhaus exponent in the dual expansion e^{X+Y} = e^X e^Y e^{C2} e^{C3}..., where the leading correction is C2 = -(1/2)*[X,Y] = -(1/2)*K1. This is the sign-flipped partner of the BCH (1/2)[X,Y] term. Input is the c-number commutator value K1=[X,Y]."
    y_as_x: []
    :param K1: "Commutator value [X,Y] (c-number; same units as the C2 exponent)"
    :return: "Second-order Zassenhaus exponent C2 = -(1/2)*K1 (same units as K1)"
    '''
    return -0.5 * K1
    # check: K1=2 -> C2 = -1.0. (Sign opposite to BCH's +1/2 [X,Y].) OK.


def wick_theorem(G12, G34, G13, G24, G14, G23):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Field Theory', 'Perturbation Theory']
    function: "Wick's theorem for the 4-point function of free (Gaussian) fields: the time-ordered vacuum expectation <T 1234> equals the sum over all pairings of two-point contractions, <1234> = <12><34> + <13><24> + <14><23>. Inputs are the six Wick contractions (propagators) G_ij = <i j>."
    y_as_x: []
    :param G12: "Two-point contraction <1 2> (propagator units; e.g. for fields, field^2)"
    :param G34: "Two-point contraction <3 4> (same units as G12)"
    :param G13: "Two-point contraction <1 3> (same units as G12)"
    :param G24: "Two-point contraction <2 4> (same units as G12)"
    :param G14: "Two-point contraction <1 4> (same units as G12)"
    :param G23: "Two-point contraction <2 3> (same units as G12)"
    :return: "Four-point function <1234> as the sum of three pairwise-contraction products (units of G^2)"
    '''
    return G12 * G34 + G13 * G24 + G14 * G23
    # check: all contractions = 1 -> 1*1 + 1*1 + 1*1 = 3.0 (three distinct pairings of 4 points). OK.


def normal_ordering(n):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Quantum Operators', 'Second Quantization']
    function: "Normal-ordering shift for a single bosonic mode. Since [a, a_dagger]=1, the anti-normal product equals the normal-ordered product plus one: a a_dagger = :a a_dagger: + 1. In the number state |n> the normal-ordered piece gives <n|a_dagger a|n>=n, so <n| a a_dagger |n> = n + 1. This returns that occupation-shifted expectation, making the commutator (+1) explicit."
    y_as_x: []
    :param n: "Boson occupation number n of the Fock state |n> (non-negative integer, dimensionless)"
    :return: "Expectation <n| a a_dagger |n> = n + 1 (dimensionless)"
    '''
    return n + 1
    # check: n=0 (vacuum) -> <0|a a_dagger|0> = 1 (pure commutator term, since a_dagger a|0>=0). OK.


def lippmann_schwinger_equation(E, E0, eps=1e-3):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Scattering Theory', "Green's Functions"]
    function: "Modulus of the free-particle outgoing-wave Green's function (resolvent) that drives the Lippmann-Schwinger equation |psi> = |phi> + G0(E^+) V |psi>. The retarded Green's function pole structure is G0(E) = 1/(E - E0 + i*eps); the +i*eps prescription selects outgoing boundary conditions. This returns |G0(E)| = 1/sqrt((E-E0)^2 + eps^2)."
    y_as_x: []
    :param E: "Scattering energy E (joules, or eV/natural units if consistent with E0)"
    :param E0: "Reference / intermediate-state energy E0 (same units as E)"
    :param eps: "Positive infinitesimal regulator eps for the +i*eps (outgoing) prescription (same units as E; default 1e-3)"
    :return: "Modulus |G0(E)| = 1/sqrt((E-E0)^2 + eps^2) (units of inverse energy)"
    '''
    return 1.0 / np.sqrt((E - E0)**2 + eps**2)
    # check: E-E0=1, eps=1e-3 -> 1/sqrt(1+1e-6) ~ 1.0 (off resonance, modulus ~ 1/|E-E0|). OK.


def s_matrix_unitarity(delta):
    '''
    domain: ['Quantum Physics']
    subdomain: ['Scattering Theory', 'S-Matrix']
    function: "Single-channel S-matrix unitarity check. Elastic partial-wave scattering gives S = exp(2*i*delta) with real phase shift delta, so probability conservation requires |S|^2 = 1 for every delta. This realizes S = exp(2i*delta) and returns |S|^2 = exp(2i*delta)*exp(-2i*delta), which is identically 1 (unitarity)."
    y_as_x: []
    :param delta: "Real elastic scattering phase shift delta in radians"
    :return: "|S|^2 = |exp(2i*delta)|^2 (dimensionless; identically 1.0 by unitarity)"
    '''
    S = np.exp(2j * delta)
    return float(np.abs(S)**2)
    # check: any delta (e.g. delta=0.73) -> |exp(2i*delta)|^2 = 1.0 exactly (no absorption => unitary). OK.