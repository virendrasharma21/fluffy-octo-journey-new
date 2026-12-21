# Gamma=2 polytrope (P = K rho^2, SI K=0.016) -> integrate the TOV ODE over a central-density
# sweep and recover the full mass-radius curve with an interior maximum (the TOV limit).
K = 0.016
Gam = 2.0
eos_rho = lambda Pp: (max(Pp, 0.0) / K) ** (1.0 / Gam)   # rho(P) = sqrt(P/K)
eos_P = lambda rr: K * rr ** Gam                          # P(rho) = K rho^2
rho_c = np.logspace(17.5, 19.0, 18)

res = m.tov_mass_radius_curve(eos_rho, eos_P, rho_c)
M_sun = m.M_sun

# Curve must be populated and arrays aligned.
assert res['M'].size >= 10
assert res['R'].size == res['M'].size == res['rho_c'].size

# Maximum mass (TOV limit) is a genuine INTERIOR turnover, ~2.09 M_sun.
M_max_solar = res['M_max'] / M_sun
assert 1.9 < M_max_solar < 2.3, M_max_solar
imax = int(np.argmax(res['M']))
assert 0 < imax < res['M'].size - 1, imax            # turnover is interior, not an endpoint

# Radius at M_max in the realistic neutron-star band (~8-14 km).
R_km = res['R_at_M_max'] / 1e3
assert 8.0 < R_km < 14.0, R_km

# Below the turnover M increases with rho_c; above it M decreases (the curve folds back).
assert res['M'][imax] > res['M'][0]
assert res['M'][imax] > res['M'][-1]

# Consistency with the existing scalar TOV-limit solver (same EOS, same scan).
M_max_ref = m.tov_limit(eos_rho, rho_c)
assert abs(res['M_max'] - M_max_ref) / M_max_ref < 0.02, (res['M_max'], M_max_ref)
print("tov_mass_radius_curve OK: M_max=%.4f Msun at R=%.2f km (n=%d points)"
      % (M_max_solar, R_km, res['M'].size))
