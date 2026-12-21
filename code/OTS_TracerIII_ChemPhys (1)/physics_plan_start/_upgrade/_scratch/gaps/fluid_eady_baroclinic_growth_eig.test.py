# Eady most-unstable mode: growth ~0.31 (THE famous prefactor, derived), k*~1.6, c_r=0.5.
res = m.fluid_eady_baroclinic_growth_eig(n_z=60, n_k=80)
assert abs(res['growth_rate'] - 0.31) < 0.01, f"Eady max growth wrong: {res}"
assert 1.4 < res['wavenumber'] < 1.85, f"Eady k* wrong: {res}"
assert abs(res['phase_speed'] - 0.5) < 0.02, f"Eady steering-level phase speed wrong: {res}"

# Cross-check against the EXACT Eady dispersion relation evaluated at the recovered k*.
k = res['wavenumber']
val = (k / 2 - 1.0 / math.tanh(k / 2)) * (k / 2 - math.tanh(k / 2))
ci_exact = (1.0 / k) * math.sqrt(-val) if val < 0 else 0.0
assert abs(res['c_i'] - ci_exact) < 0.01, f"c_i {res['c_i']} vs exact {ci_exact}"
print("fluid_eady_baroclinic_growth_eig OK", res, "exact c_i", ci_exact)
