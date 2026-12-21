# Test: first_order_energy_correction performs the real matrix-element integral
#   E_n^(1) = <n|V|n> = integral psi_n*(x) V(x) psi_n(x) dx.
f = m.first_order_energy_correction

L = 1.0e-9  # 1 nm infinite-well width


def psi(n):
    return lambda x: np.sqrt(2.0 / L) * np.sin(n * np.pi * x / L)


# --- Primary check (proposed_check): constant perturbation V(x) = V0 -> E^(1) = V0 for all n.
V0 = 1.6e-19  # J

for n in (1, 2, 3, 5):
    E1 = f(psi(n), lambda x: V0, (0.0, L))
    assert abs(E1 - V0) < 1e-6 * V0, f"constant V0, n={n}: got {E1}, expected {V0}"

# --- Closed-form / limiting cross-check: linear ramp V(x) = eps * x.
#   <n|x|n> = L/2 for the infinite well, so E^(1) = eps * L / 2, independent of n.
eps = 1.0  # J/m
expected_ramp = eps * L / 2.0
for n in (1, 2, 4):
    E1 = f(psi(n), lambda x: eps * x, (0.0, L))
    assert abs(E1 - expected_ramp) < 1e-4 * expected_ramp, \
        f"linear ramp, n={n}: got {E1}, expected {expected_ramp}"

# --- n-dependence sanity: a narrow bump near the centre shifts levels by an n-dependent
#   amount, so different n must NOT all give the same correction.
x0 = L / 2.0
w = L / 50.0
bump = lambda x: V0 * np.exp(-((x - x0) ** 2) / (2.0 * w ** 2))
E1_n1 = f(psi(1), bump, (0.0, L))
E1_n2 = f(psi(2), bump, (0.0, L))
# n=1 has an antinode at center, n=2 has a node at center -> n=1 shift >> n=2 shift.
assert E1_n1 > E1_n2 > 0.0, f"centered bump: n1={E1_n1}, n2={E1_n2} (expected n1 > n2 > 0)"

print("first_order_energy_correction OK:",
      "constant->V0, ramp->eps*L/2, bump n-dependent")
