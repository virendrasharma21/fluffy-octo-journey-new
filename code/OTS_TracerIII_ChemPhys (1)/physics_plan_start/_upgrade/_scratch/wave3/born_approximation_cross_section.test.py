# Test: born_approximation_cross_section (general Born amplitude via Fourier transform)
f = m.born_approximation_cross_section

# --- Yukawa potential V(r) = V0 * exp(-r/a) / r ---
V0 = 1.0e-30      # J*m
a = 1.0e-10       # m
mass = m_e        # reduced mass
k = 1.0e10        # 1/m

def V_yukawa(r):
    return V0 * np.exp(-r / a) / r

# Analytic Born result: dsigma/dOmega = (2 m V0 a^2 / hbar^2)^2 / (1 + q^2 a^2)^2
def analytic(theta):
    q = 2.0 * k * np.sin(theta / 2.0)
    pref = (2.0 * mass * V0 * a**2 / hbar**2)**2
    return pref / (1.0 + (q * a)**2)**2

# (1) Finite angle theta = pi/3 -> q*a = 1.0 exactly (since q = 2*k*sin(pi/6) = k = 1e10)
theta1 = np.pi / 3.0
got1 = f(V_yukawa, k, theta1, mass)
exp1 = analytic(theta1)
assert np.isclose(got1, exp1, rtol=1e-6), f"finite-angle Yukawa: got {got1}, expected {exp1}"

# (2) A second non-trivial angle theta = pi/2 -> q = 2 k sin(pi/4) = k*sqrt(2)
theta2 = np.pi / 2.0
got2 = f(V_yukawa, k, theta2, mass)
exp2 = analytic(theta2)
assert np.isclose(got2, exp2, rtol=1e-6), f"theta=pi/2 Yukawa: got {got2}, expected {exp2}"

# (3) Forward limit theta = 0 reduces to the old prefactor (2 m V0 a^2 / hbar^2)^2
got0 = f(V_yukawa, k, 0.0, mass)
exp0 = (2.0 * mass * V0 * a**2 / hbar**2)**2
assert np.isclose(got0, exp0, rtol=1e-6), f"forward limit: got {got0}, expected {exp0}"

# (4) Cross-section must FALL OFF with angle (old buggy code returned a constant)
assert got1 < got0, "cross-section must decrease from forward direction"
assert got2 < got1, "cross-section must keep decreasing with angle"

print("PASS born_approximation_cross_section", got1, exp1)
