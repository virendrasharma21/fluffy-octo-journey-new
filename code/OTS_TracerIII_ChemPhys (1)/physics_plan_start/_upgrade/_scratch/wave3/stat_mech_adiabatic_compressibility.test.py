# Test for stat_mech_adiabatic_compressibility (isentrope V(P), real derivative).
# Ideal-gas adiabat P V^gamma = const -> V(P) = (C/P)**(1/gamma); kappa_S = 1/(gamma P).
gamma = 5.0 / 3.0
C = 1.0e5 * (2.0e-2) ** gamma          # pick C from a reference state (P=1e5, V=0.02)
isentrope_V = lambda P: (C / P) ** (1.0 / gamma)
P0 = 1.0e5
kS = stat_mech_adiabatic_compressibility(isentrope_V, P0)

# proposed_check value: kappa_S = 1/(gamma P) = 6e-6 /Pa
assert abs(kS - 1.0 / (gamma * P0)) < 1e-12 * (1.0 / (gamma * P0)), ("kappa_S", kS, 1.0 / (gamma * P0))
assert abs(kS - 6.0e-6) < 1e-10, ("expected 6e-6", kS)

# Cross-check the thermodynamic identity kappa_S/kappa_T = Cv/Cp = 1/gamma.
# For an ideal gas kappa_T = 1/P exactly, so kappa_S/kappa_T should equal 1/gamma.
kT = 1.0 / P0                                   # ideal-gas isothermal compressibility
assert abs(kS / kT - 1.0 / gamma) < 1e-9, ("kappa_S/kappa_T vs 1/gamma", kS / kT, 1.0 / gamma)
assert abs(kS / kT - 0.6) < 1e-9, ("ratio 0.6", kS / kT)

# Numeric-only isentrope callable must still differentiate via finite difference:
import numpy as _np
fd_isentrope = lambda P: float((C / P) ** (1.0 / gamma))  # same physics, plain float
kS2 = stat_mech_adiabatic_compressibility(fd_isentrope, P0)
assert abs(kS2 - 1.0 / (gamma * P0)) < 1e-6 * (1.0 / (gamma * P0)), ("fd kappa_S", kS2)
print("stat_mech_adiabatic_compressibility OK", kS, kT, kS / kT)
