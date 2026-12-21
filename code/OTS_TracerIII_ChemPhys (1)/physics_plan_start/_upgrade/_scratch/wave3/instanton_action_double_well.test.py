# Test: instanton_action_double_well (defining WKB integral S = int sqrt(2 m V) dx)
S_inst = m.instanton_action_double_well

# Quartic double well V(x) = lambda*(x^2 - a^2)^2, minima at x = +/- a, V=0 there.
a = 1.0e-10            # m
omega_0 = 1.0e14       # rad/s
mass = m_e
lam = mass * omega_0**2 / (8.0 * a**2)   # so that omega_0^2 = 8 lambda a^2 / m

def V(x):
    return lam * (x**2 - a**2)**2

got = S_inst(V, mass, -a, a)

# Analytic instanton action: S = (2/3) m omega_0 a^2
exp = (2.0 / 3.0) * mass * omega_0 * a**2
assert np.isclose(got, exp, rtol=1e-6), f"quartic instanton action: got {got}, expected {exp}"

# Independent closed-form via the raw integral: sqrt(2 m lambda) * (4 a^3 / 3)
exp2 = np.sqrt(2.0 * mass * lam) * (4.0 * a**3 / 3.0)
assert np.isclose(got, exp2, rtol=1e-6), f"raw-integral form: got {got}, expected {exp2}"

# Sanity: a different omega_0 scales the action linearly in omega_0
omega_b = 2.0e14
lam_b = mass * omega_b**2 / (8.0 * a**2)
def Vb(x):
    return lam_b * (x**2 - a**2)**2
got_b = S_inst(Vb, mass, -a, a)
assert np.isclose(got_b / got, omega_b / omega_0, rtol=1e-6), "action must scale linearly with omega_0"

print("PASS instanton_action_double_well", got, exp)
