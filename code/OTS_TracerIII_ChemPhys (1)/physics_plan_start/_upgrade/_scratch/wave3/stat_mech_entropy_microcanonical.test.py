# Test for stat_mech_entropy_microcanonical: real phase-space-volume integral.
# Closed-form (EXACT in 2D): two 1D free particles, H=(p1^2+p2^2)/(2m).
# Region H<=E is a disc of radius R=sqrt(2mE) in (p1,p2). The phase-space VOLUME
# (over the 2 momenta) is Sigma(E)=pi*R^2 = pi*2*m*E (linear in E), so the density
# of states omega=dSigma/dE=2*pi*m (constant in E). Then S = k_B*ln(omega*delta_E).
import numpy as _np
m_part = 1.0
H2 = lambda z: (z[0] ** 2 + z[1] ** 2) / (2.0 * m_part)
E = 2.0
R = _np.sqrt(2.0 * m_part * E)                 # = 2.0
L = R + 0.6                                     # box must contain the disc (kept tight for speed)
bounds2 = [(-L, L), (-L, L)]
dE = 1.0e-3

S = stat_mech_entropy_microcanonical(H2, 2, E, dE, bounds2)
omega_exact = 2.0 * _np.pi * m_part            # dSigma/dE for the 2D disc
S_exact = float(k_B * _np.log(omega_exact * dE))

# proposed_check value: omega = 2*pi*m -> S = k_B ln(2*pi*m*delta_E)
assert abs(S - S_exact) < 5e-3 * abs(S_exact), ("2D microcanonical S", S, S_exact)

# Recover omega from the returned entropy and compare to the closed form 2*pi*m.
omega_back = _np.exp(S / k_B) / dE
assert abs(omega_back - omega_exact) < 1e-2 * omega_exact, ("omega 2D", omega_back, omega_exact)

# Consistency with the Boltzmann-entropy helper referenced in y_as_x:
# S = k_B ln(W) with W = omega*delta_E (accessible microstates in the shell).
assert abs(S - boltzmann_entropy(omega_exact * dE)) < 5e-3 * abs(S_exact), \
    ("vs boltzmann_entropy", S, boltzmann_entropy(omega_exact * dE))

# Limiting check: the integral-derived omega must be independent of the shell
# width delta_E (S shifts by k_B*ln(dE2/dE1)). Verify the (omega) extracted from
# two different delta_E agree -> confirms omega comes from the phase-space
# derivative, not from delta_E.
dE2 = 5.0e-3
S2 = stat_mech_entropy_microcanonical(H2, 2, E, dE2, bounds2)
omega_back2 = _np.exp(S2 / k_B) / dE2
assert abs(omega_back2 - omega_back) < 1e-2 * omega_exact, ("omega invariance", omega_back2, omega_back)
print("stat_mech_entropy_microcanonical OK", S, S_exact, omega_back, omega_back2)
