import numpy as np
Msun = 1.989e30

# M=0.6 Msun -> R ~ 8500 km (allow generous tolerance for integrated structure)
R06 = m.white_dwarf_radius(0.6*Msun, mu_e=2.0)
print("R(0.6 Msun) km =", R06/1e3)
assert 6.5e6 < R06 < 1.1e7, R06/1e3  # ~6500-11000 km bracket around 8500 km

# non-relativistic mass-radius slope: R ~ M^-1/3 at low mass
R03 = m.white_dwarf_radius(0.3*Msun, mu_e=2.0)
R045 = m.white_dwarf_radius(0.45*Msun, mu_e=2.0)
print("R(0.3),R(0.45) km =", R03/1e3, R045/1e3)
# ratio R03/R06 should be near 2^(1/3) ~ 1.26 in the NR regime (allow 1.15-1.45)
ratio = R03/R06
assert 1.15 < ratio < 1.5, ratio
assert R03 > R045 > R06, (R03, R045, R06)  # radius decreases with mass

# approaching M_Ch the radius collapses
R13 = m.white_dwarf_radius(1.3*Msun, mu_e=2.0)
print("R(1.3 Msun) km =", R13/1e3)
assert R13 < R06, (R13, R06)
assert R13 < 4e6, R13  # well below low-mass radii
print("WD numbers:", R06/1e3, R03/1e3, R13/1e3, ratio)
