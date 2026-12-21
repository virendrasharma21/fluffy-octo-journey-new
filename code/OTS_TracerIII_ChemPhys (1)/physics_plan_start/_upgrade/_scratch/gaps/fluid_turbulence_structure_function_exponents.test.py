import numpy as np

res = fluid_turbulence_structure_function_exponents()
p = np.array(res["p"]); z = np.array(res["zeta_p"]); zess = np.array(res["zeta_p_ESS"])
assert list(p) == [1, 2, 3, 4, 5, 6]
i3 = list(p).index(3)
# ESS normalisation: zeta_3/zeta_3 == 1 exactly
assert abs(zess[i3] - 1.0) < 1e-9, zess[i3]
# low-order matches K41: zeta_2/zeta_3 ~ 2/3
assert 0.62 < zess[list(p).index(2)] < 0.72, zess[list(p).index(2)]
# raw exponents increasing in p
assert np.all(np.diff(z) > 0), z
# INTERMITTENCY: high-order ESS exponent falls below the K41 self-similar value
i6 = list(p).index(6)
assert zess[i6] < 2.0, zess[i6]                 # below K41 p/3 line (=2.0 at p=6)
# anomaly metric: concavity vs self-similar p/3 -> negative
anomaly = zess[i6] - 2.0 * zess[i3]
assert anomaly < -0.02, anomaly
print("structure_function_exponents OK zeta6_ESS=%.3f anomaly=%.3f" % (zess[i6], anomaly))
