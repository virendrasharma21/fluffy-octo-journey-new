import numpy as np
from scipy import special

# Exact closed form: S(p=0, d=2) = Cl_2(pi/3) / (sqrt(3) * (2 pi)^2 * m^2),
# where the Bessel moment int_0^inf t K0(t)^3 dt = Cl_2(pi/3)/sqrt(3) = 0.5859768096723647.
B_exact = 0.5859768096723647  # = Cl_2(pi/3)/sqrt(3)

# Check 1: m = 1 GeV
S1 = qft_sunset_twoloop_equalmass(1.0)
expected1 = B_exact / ((2.0 * np.pi) ** 2 * 1.0 ** 2)
assert abs(S1 - expected1) < 1e-8, f"m=1 wrong: {S1} vs {expected1}"

# Check 2: 1/m^2 scaling -> S(m=2) = S(m=1)/4
S2 = qft_sunset_twoloop_equalmass(2.0)
assert abs(S2 - S1 / 4.0) < 1e-9, f"1/m^2 scaling broken: {S2} vs {S1/4}"

# Check 3: the underlying Bessel moment matches the Clausen value independently.
# Reconstruct B from the returned S: B = S * (2 pi)^2 * m^2
B_recovered = S1 * (2.0 * np.pi) ** 2 * 1.0 ** 2
assert abs(B_recovered - B_exact) < 1e-8, f"Bessel moment wrong: {B_recovered} vs {B_exact}"

# Check 4: Clausen identity Cl_2(pi/3) = sqrt(3) * B_exact (sanity on the closed form itself)
# Cl_2(pi/3) ~ 1.0149416...; verify via the known numeric value.
assert abs(np.sqrt(3.0) * B_exact - 1.0149416064096536) < 1e-9

print("qft_sunset_twoloop_equalmass OK:", S1, S2)
