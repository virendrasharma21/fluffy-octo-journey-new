# Test: Kramers-Moyal first moment integral vs analytic Ornstein-Uhlenbeck drift -k*x.
k = 0.5
D = 1.0
x = 2.0
dt = 1e-3

def ou_kernel(x_prime, x_cond, dt_):
    mean = x_cond - k * x_cond * dt_
    var = 2.0 * D * dt_
    return np.exp(-((x_prime - mean) ** 2) / (2.0 * var)) / np.sqrt(2.0 * np.pi * var)

a1 = m.kramers_moyal_expansion_drift(ou_kernel, x, dt, x_range=(-50.0, 50.0))

# Analytic OU drift coefficient (the # check / closed form)
a1_analytic = -k * x  # = -1.0
assert abs(a1 - a1_analytic) < 1e-2, f"a1 {a1} vs analytic {a1_analytic}"

# Limiting / second case: at x=0 the OU drift vanishes
a1_zero = m.kramers_moyal_expansion_drift(ou_kernel, 0.0, dt, x_range=(-50.0, 50.0))
assert abs(a1_zero) < 1e-2, f"a1 at x=0 should be ~0, got {a1_zero}"

# Pure-diffusion kernel (zero drift, symmetric Gaussian about x) -> a_1 = 0
def diff_kernel(x_prime, x_cond, dt_):
    var = 2.0 * D * dt_
    return np.exp(-((x_prime - x_cond) ** 2) / (2.0 * var)) / np.sqrt(2.0 * np.pi * var)

a1_diff = m.kramers_moyal_expansion_drift(diff_kernel, 3.0, dt, x_range=(-50.0, 50.0))
assert abs(a1_diff) < 1e-2, f"pure-diffusion drift should be ~0, got {a1_diff}"
