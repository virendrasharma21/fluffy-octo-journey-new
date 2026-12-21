import numpy as np

# Check 1: SU(3), beta=3 -> sigma*a^2 = -ln(beta/18) = -ln(1/6) = 1.791759469...
s1 = qcd_wilson_loop_string_tension_lattice(3.0, N_colors=3)
assert abs(s1 - (-np.log(3.0 / 18.0))) < 1e-9, f"SU(3) beta=3 wrong: {s1} vs {-np.log(1/6)}"

# Check 2: SU(3), beta=5 -> -ln(5/18) = 1.280934...
s2 = qcd_wilson_loop_string_tension_lattice(5.0, N_colors=3)
assert abs(s2 - (-np.log(5.0 / 18.0))) < 1e-9, f"SU(3) beta=5 wrong: {s2} vs {-np.log(5/18)}"

# Check 3: SU(2) (N=2 -> 2*N^2 = 8) -> -ln(beta/8); confinement => positive string tension.
s3 = qcd_wilson_loop_string_tension_lattice(2.0, N_colors=2)
assert abs(s3 - (-np.log(2.0 / 8.0))) < 1e-9, f"SU(2) beta=2 wrong: {s3} vs {-np.log(0.25)}"
assert s3 > 0.0, "strong-coupling string tension must be positive (confinement)"

# Check 4: smaller beta (stronger coupling) -> larger string tension (monotonic).
assert qcd_wilson_loop_string_tension_lattice(2.0, 3) > qcd_wilson_loop_string_tension_lattice(6.0, 3)

print("qcd_wilson_loop_string_tension_lattice OK:", s1, s2, s3)
