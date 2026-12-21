import numpy as np
import sympy as sp

gamma_E = float(sp.EulerGamma)
m = np.sqrt(2.0)

# Check 1: q^2 = 0 (symbolic branch). Pole residue exactly 1; finite = -gamma_E - ln(m^2/mu^2).
pole0, fin0 = qft_dimreg_bubble_epsilon_expansion(0.0, m, 1.0)
assert abs(pole0 - 1.0) < 1e-12, f"pole residue must be 1, got {pole0}"
expected_fin0 = -gamma_E - np.log(2.0)
assert abs(fin0 - expected_fin0) < 1e-9, f"finite(q2=0) wrong: {fin0} vs {expected_fin0}"

# Check 2: spacelike q^2 = -3 (numeric coefficient branch). Pole still 1.
# Finite part = -gamma_E + Pi_fin(-3) where Pi_fin(-3) = -0.9121000842 (the bubble finite part).
poleS, finS = qft_dimreg_bubble_epsilon_expansion(-3.0, m, 1.0)
assert abs(poleS - 1.0) < 1e-9, f"spacelike pole must be 1, got {poleS}"
expected_finS = -gamma_E + (-0.9121000842089926)
assert abs(finS - expected_finS) < 1e-6, f"finite(q2=-3) wrong: {finS} vs {expected_finS}"

# Check 3: the finite part equals -gamma_E + Pi_fin(q^2), where Pi_fin is the MS-bar bubble finite
# part computed here independently as int_0^1 -ln(Delta/mu^2) dx (same Feynman-parameter integral).
pi_fin, _ = integrate.quad(lambda x: -np.log((2.0 - x * (1.0 - x) * (-3.0)) / 1.0), 0.0, 1.0, limit=200)
assert abs(finS - (-gamma_E + pi_fin)) < 1e-6, f"cross-check vs Pi_fin failed: {finS} vs {-gamma_E + pi_fin}"

print("qft_dimreg_bubble_epsilon_expansion OK:", (pole0, fin0), (poleS, finS))
