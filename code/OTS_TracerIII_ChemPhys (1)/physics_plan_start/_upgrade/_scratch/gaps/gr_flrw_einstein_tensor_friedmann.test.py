# Test gr_flrw_einstein_tensor_friedmann: Einstein tensor of flat FLRW computed by the tensor
# engine must equal the pure-geometry forms G_tt = 3 adot^2/a^2 and G_xx = -(2 a addot + adot^2)/c^2,
# and the Friedmann residuals must vanish on a genuine matter-dominated solution.
G = m.G; c = m.c

a_val = 1.3
adot = 2.0e-18      # 1/s  (Hubble-like rate)
addot = -1.0e-36    # 1/s^2

res = m.gr_flrw_einstein_tensor_friedmann(a_val, adot, addot)
G_tt = res["G_tt"]; G_xx = res["G_xx"]; H = res["H"]

# (1) Pure-geometry checks (convention-free): these are DERIVED Friedmann ingredients.
G_tt_geo = 3.0 * adot**2 / a_val**2
G_xx_geo = -(2.0 * a_val * addot + adot**2) / c**2
assert abs(G_tt - G_tt_geo) / abs(G_tt_geo) < 1e-9, f"G_tt {G_tt} vs {G_tt_geo}"
assert abs(G_xx - G_xx_geo) / abs(G_xx_geo) < 1e-9, f"G_xx {G_xx} vs {G_xx_geo}"
assert abs(H - adot / a_val) < 1e-30, "H must equal adot/a"

# (2) Friedmann I residual: choose rho exactly consistent with H^2 = 8 pi G rho/3 (Lambda=0).
#     Then friedmann_residual must be ~0 (the field equation is satisfied).
rho_sol = 3.0 * H**2 / (8.0 * np.pi * G)
res2 = m.gr_flrw_einstein_tensor_friedmann(a_val, adot, addot, rho=rho_sol, Lambda=0.0)
assert abs(res2["friedmann_residual"]) < 1e-9, f"Friedmann I residual {res2['friedmann_residual']}"

# (3) Acceleration equation: addot/a = -(4 pi G/3)(rho + 3p/c^2). Pick p, then the required addot
#     makes acceleration_residual ~0. Use dust p=0 -> addot_sol = -(4 pi G/3) rho a.
p_sol = 0.0
addot_sol = -(4.0 * np.pi * G / 3.0) * rho_sol * a_val
res3 = m.gr_flrw_einstein_tensor_friedmann(a_val, adot, addot_sol, rho=rho_sol, p=p_sol, Lambda=0.0)
assert abs(res3["acceleration_residual"]) < 1e-7, f"acceleration residual {res3['acceleration_residual']}"

# (4) Cosmological-constant (de Sitter-like) consistency: vacuum rho=p=0 with Lambda, and
#     H^2 = Lambda c^2/3 -> friedmann_residual ~ 0.
Lam = 1.0e-52  # 1/m^2
H_dS = math.sqrt(Lam * c**2 / 3.0)
adot_dS = H_dS * a_val
res4 = m.gr_flrw_einstein_tensor_friedmann(a_val, adot_dS, addot, rho=0.0, Lambda=Lam)
assert abs(res4["friedmann_residual"]) < 1e-6, f"de Sitter Friedmann residual {res4['friedmann_residual']}"

print(f"OK FLRW Einstein/Friedmann: G_tt={G_tt:.4e} (geo {G_tt_geo:.4e}), G_xx={G_xx:.4e}; "
      f"Friedmann res={res2['friedmann_residual']:.1e}, accel res={res3['acceleration_residual']:.1e}, "
      f"deSitter res={res4['friedmann_residual']:.1e}")
