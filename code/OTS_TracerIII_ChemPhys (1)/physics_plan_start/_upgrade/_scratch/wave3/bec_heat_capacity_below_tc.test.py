import math
# Proposed-check value: at T = Tc the heat capacity has its cusp at
#   C/Nk_B = (15/4) * zeta(5/2)/zeta(3/2) ~ 1.9257
zeta52 = float(sp.zeta(sp.Rational(5, 2)))
zeta32 = float(sp.zeta(sp.Rational(3, 2)))
cusp = (15.0 / 4.0) * zeta52 / zeta32

Tc = 1.0  # value is scale-free in T/Tc, so any Tc works
val_at_Tc = bec_heat_capacity_below_tc(Tc, Tc)
assert abs(val_at_Tc - cusp) < 2e-3, (val_at_Tc, cusp)
assert abs(val_at_Tc - 1.9257) < 5e-3, val_at_Tc

# Limiting / closed-form case: the analytic result is C/Nk_B = cusp * (T/Tc)^(3/2).
# Check at T = Tc/2 (away from the boundary) against the exact closed form.
val_half = bec_heat_capacity_below_tc(0.5, 1.0)
expected_half = cusp * (0.5) ** 1.5
assert abs(val_half - expected_half) < 5e-3, (val_half, expected_half)
assert abs(val_half - 0.6808) < 5e-3, val_half

# Closed-form scaling check across several temperatures: C ~ (T/Tc)^{3/2}.
for frac in (0.3, 0.6, 0.9):
    v = bec_heat_capacity_below_tc(frac, 1.0)
    assert abs(v - cusp * frac ** 1.5) < 1e-2, (frac, v)

# Recovered zeta ratio matches the hard-coded constants of the old closed form.
assert abs(zeta52 / zeta32 - 0.51351) < 1e-4
print("bec_heat_capacity_below_tc OK", val_at_Tc, val_half)
