import math

# --- soft_matter_zeta_potential_definition ---
# 1) proposed_check: low potential (~k_BT/e) recovers the linear thin-layer formula.
zeta_low = m.soft_matter_zeta_potential_definition(0.025, 1e9, 1e-9)
linear = 0.025 * math.exp(-1.0)
assert abs(zeta_low - 0.00921) < 3e-4, zeta_low
# 25 mV ~ k_BT/e is only mildly nonlinear: ~2% below the linear estimate.
assert abs(zeta_low - linear) / linear < 3e-2, (zeta_low, linear)

# 2) Closed-form Gouy-Chapman cross-check (exact for ANY potential):
#    tanh(beta*zeta/4) = tanh(beta*psi0/4) * exp(-kappa*d).
def gc_closed_form(psi0, kappa, d, z=1, T=298.0):
    beta = z * const.e / (const.k * T)
    t = math.tanh(beta * psi0 / 4.0) * math.exp(-kappa * d)
    return 4.0 / beta * math.atanh(t)

for psi0 in (0.010, 0.050, 0.100, 0.200):
    num = m.soft_matter_zeta_potential_definition(psi0, 1e9, 1e-9)
    cf = gc_closed_form(psi0, 1e9, 1e-9)
    assert abs(num - cf) < 1e-4, (psi0, num, cf)

# 3) Limiting case: nonlinear suppression. At high surface potential the true zeta
#    must lie BELOW the naive linear psi0*exp(-kappa*d); at low potential they agree.
hi = m.soft_matter_zeta_potential_definition(0.100, 1e9, 1e-9)
assert hi < 0.100 * math.exp(-1.0), hi          # nonlinear suppression vs linear 0.0368 V
assert abs(hi - 0.02911) < 5e-4, hi             # matches closed-form Gouy-Chapman (~0.0291 V)
lo = m.soft_matter_zeta_potential_definition(0.005, 1e9, 1e-9)
assert abs(lo - 0.005 * math.exp(-1.0)) / (0.005 * math.exp(-1.0)) < 1e-3, lo

# 4) Zero distance returns the surface potential exactly.
assert abs(m.soft_matter_zeta_potential_definition(0.040, 1e9, 0.0) - 0.040) < 1e-9

print("PASS soft_matter_zeta_potential_definition")
