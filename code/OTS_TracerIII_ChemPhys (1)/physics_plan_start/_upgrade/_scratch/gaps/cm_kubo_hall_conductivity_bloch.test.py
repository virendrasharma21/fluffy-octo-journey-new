# Test cm_kubo_hall_conductivity_bloch: the Kubo current-current sum must reproduce the
# quantized TKNN Hall conductivity sigma_xy = C e^2/h (integer Chern number), and agree
# with the independent Fukui-Hatsugai Chern computation in the live oracle.
import numpy as np

f = m.cm_kubo_hall_conductivity_bloch
e_charge = m.e_charge
h = m.h

# Topological phase u=1 -> C = -1 (lower band)
r1 = f(1.0, n_k=36)
assert r1["chern"] == -1, f"u=1 chern: {r1['chern']} (sigma={r1['sigma_xy_e2h']})"
assert abs(r1["sigma_xy_e2h"] - (-1.0)) < 0.05, f"u=1 sigma_xy/e2h off: {r1['sigma_xy_e2h']}"

# Opposite mass u=-1 -> C = +1
r2 = f(-1.0, n_k=36)
assert r2["chern"] == 1, f"u=-1 chern: {r2['chern']}"
assert abs(r2["sigma_xy_e2h"] - 1.0) < 0.05, f"u=-1 sigma off: {r2['sigma_xy_e2h']}"

# Trivial phase |u|>2 -> C = 0
r3 = f(3.0, n_k=36)
assert r3["chern"] == 0, f"u=3 chern: {r3['chern']}"
assert abs(r3["sigma_xy_e2h"]) < 0.05, f"u=3 sigma should be ~0: {r3['sigma_xy_e2h']}"

# SI conductance is exactly sigma_xy_e2h * (e^2/h) by construction, and ~ -e^2/h for u=1.
assert abs(r1["sigma_xy_SI"] - r1["sigma_xy_e2h"] * e_charge**2 / h) < 1e-18, "SI != e2h*(e^2/h)"
assert abs(r1["sigma_xy_SI"] - (-1.0) * e_charge**2 / h) < 0.05 * (e_charge**2 / h), \
    f"SI conductance off: {r1['sigma_xy_SI']}"

# Cross-check against the live oracle's independent Fukui-Hatsugai Chern number for QWZ.
sx = np.array([[0, 1], [1, 0]], complex)
sy = np.array([[0, -1j], [1j, 0]], complex)
sz = np.array([[1, 0], [0, -1]], complex)
def Hk(kx, ky):
    return np.sin(kx)*sx + np.sin(ky)*sy + (1.0 + np.cos(kx) + np.cos(ky))*sz
C_oracle, _sig = m.chern_number_hall_conductance(Hk, nk=40)
assert C_oracle == r1["chern"], f"Kubo C {r1['chern']} != Fukui-Hatsugai C {C_oracle}"

print("Kubo Hall: u=1 ->", round(r1["sigma_xy_e2h"], 4), "e2/h (C=", r1["chern"],
      "); u=-1 ->", round(r2["sigma_xy_e2h"], 4), "; u=3 ->", round(r3["sigma_xy_e2h"], 4),
      "| oracle C =", C_oracle)
