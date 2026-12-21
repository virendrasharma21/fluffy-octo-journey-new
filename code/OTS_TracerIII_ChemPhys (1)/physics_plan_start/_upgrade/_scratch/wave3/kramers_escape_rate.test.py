# Test: overdamped Kramers escape over a symmetric double well.
# V(x) = E_b*(x^2-1)^2  ->  minima at x=+-1 (V=0), barrier at x=0 (V=E_b).
# V''(well)=8*E_b, V''(barrier)=4*E_b -> omega_w=sqrt(8 E_b/mass), omega_b=sqrt(4 E_b/mass).
E_b = 1.0
mass = 1.0
gamma = 1.0
def V(x):
    return E_b * (x**2 - 1.0)**2

# Low temperature: barrier >> kT, steepest descent should be accurate.
T = 0.1 * E_b / k_B            # k_B*T = 0.1*E_b
k_exact = m.kramers_escape_rate(V, T, gamma, mass, x_well=-1.0, x_barrier=0.0, x_abs=1.0)

# Closed-form harmonic Kramers rate (the # check), computed independently here.
kT = k_B * T
D = kT / (mass * gamma)
omega_w = np.sqrt(8.0 * E_b / mass)
omega_b = np.sqrt(4.0 * E_b / mass)
k_kramers = (omega_w * omega_b / (2 * np.pi * gamma)) * np.exp(-E_b / kT)

# The function must return a concrete float and a positive rate.
assert isinstance(k_exact, float)
assert k_exact > 0.0

# Cross-validation: exact MFPT rate vs harmonic-saddle closed form agree to a few %.
rel = abs(k_exact - k_kramers) / k_kramers
assert rel < 0.10, (k_exact, k_kramers, rel)

# Independent re-derivation of the exact MFPT double integral (sanity on the integral).
def inner(x):
    val, _ = integrate.quad(lambda y: np.exp(-(V(y) - V(-1.0)) / kT), -1.0 - 8.0*np.sqrt(kT/(8*E_b)), x, limit=200)
    return val
tau, _ = integrate.quad(lambda x: np.exp((V(x) - V(-1.0)) / kT) * inner(x), -1.0, 1.0, limit=200)
k_ref = D / tau
assert abs(k_exact - k_ref) / k_ref < 1e-3, (k_exact, k_ref)

# Limiting behaviour: as kT -> E_b the barrier is no longer >> kT and the harmonic
# approximation degrades (the two estimates diverge), exactly as the physics demands.
T_hi = 1.0 * E_b / k_B
k_exact_hi = m.kramers_escape_rate(V, T_hi, gamma, mass, x_well=-1.0, x_barrier=0.0, x_abs=1.0)
kT_hi = k_B * T_hi
k_kramers_hi = (omega_w * omega_b / (2 * np.pi * gamma)) * np.exp(-E_b / kT_hi)
rel_hi = abs(k_exact_hi - k_kramers_hi) / k_kramers_hi
assert rel_hi > rel, (rel_hi, rel)

print("kramers_escape_rate OK", k_exact, k_kramers, rel, rel_hi)
