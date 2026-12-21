# Test: landau_zener_probability integrates the 2-level time-dependent Schrodinger ODE
#   and recovers P_LZ = exp(-2 pi delta^2 / (hbar alpha)).
f = m.landau_zener_probability

delta = 1.0e-25  # J, off-diagonal coupling


def closed_form(d, alpha):
    return np.exp(-2.0 * np.pi * d ** 2 / (hbar * alpha))


# --- Primary check (proposed_check): intermediate sweep, ODE matches closed form to <1%.
# Pick alpha so the exponent = 0.7 -> P_LZ = exp(-0.7) ~ 0.4966.
alpha_mid = 2.0 * np.pi * delta ** 2 / (hbar * 0.7)
P_mid = f(delta, alpha_mid)
P_mid_closed = closed_form(delta, alpha_mid)
assert abs(P_mid_closed - 0.49658530) < 1e-6, f"closed-form sanity: {P_mid_closed}"
assert abs(P_mid - P_mid_closed) < 1e-2, \
    f"intermediate: ODE {P_mid} vs closed {P_mid_closed}"

# --- A second intermediate point (exponent 2.0) also within 1%.
alpha_2 = 2.0 * np.pi * delta ** 2 / (hbar * 2.0)
P_2 = f(delta, alpha_2)
assert abs(P_2 - closed_form(delta, alpha_2)) < 1e-2, \
    f"exponent=2: ODE {P_2} vs closed {closed_form(delta, alpha_2)}"

# --- Limiting case 1: fast sweep (alpha large, exponent -> 0) -> P_LZ -> 1 (diabatic).
alpha_fast = 2.0 * np.pi * delta ** 2 / (hbar * 0.02)
P_fast = f(delta, alpha_fast)
assert P_fast > 0.95, f"fast sweep should be ~diabatic (P->1), got {P_fast}"

# --- Limiting case 2: slow sweep (alpha small, exponent -> inf) -> P_LZ -> 0 (adiabatic).
alpha_slow = 2.0 * np.pi * delta ** 2 / (hbar * 5.0)
P_slow = f(delta, alpha_slow)
assert P_slow < 0.05, f"slow sweep should be ~adiabatic (P->0), got {P_slow}"

# --- Probability is bounded and ordered with sweep rate.
assert 0.0 <= P_slow <= P_mid <= P_fast <= 1.0, \
    f"monotonic in sweep rate failed: {P_slow}, {P_mid}, {P_fast}"

print("landau_zener_probability OK:",
      f"P_mid={P_mid:.4f} (closed {P_mid_closed:.4f}), fast={P_fast:.3f}, slow={P_slow:.3f}")
