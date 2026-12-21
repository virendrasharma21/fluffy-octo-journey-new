import numpy as np

# Check 1: q^2 = 0 limit is the exact closed form -ln(m^2/mu^2).
m = np.sqrt(2.0)
val0 = qft_scalar_vacuum_polarization_finite(0.0, m, 1.0)
assert abs(val0 - (-np.log(2.0))) < 1e-9, f"q2=0 limit wrong: {val0} vs {-np.log(2.0)}"

# Check 2: spacelike q^2 = -3 GeV^2 against the independent sympy closed integral
#   int_0^1 -ln(m^2 + x(1-x)*Q2) dx  (Q2 = 3, m^2 = 2)  =  -0.9121000842...
val_sp = qft_scalar_vacuum_polarization_finite(-3.0, m, 1.0)
expected = -0.9121000842089926
assert abs(val_sp - expected) < 1e-7, f"spacelike wrong: {val_sp} vs {expected}"

# Check 3: monotonic decrease with mu (larger mu -> more negative finite part by exactly +ln(mu^2) shift)
v_mu1 = qft_scalar_vacuum_polarization_finite(-3.0, m, 1.0)
v_mu2 = qft_scalar_vacuum_polarization_finite(-3.0, m, 2.0)
# Pi_fin(mu) - Pi_fin(1) = +ln(mu^2) integrated over x = ln(4) = 2 ln 2
assert abs((v_mu2 - v_mu1) - np.log(4.0)) < 1e-9, f"mu shift wrong: {v_mu2 - v_mu1} vs {np.log(4.0)}"

print("qft_scalar_vacuum_polarization_finite OK:", val0, val_sp)
