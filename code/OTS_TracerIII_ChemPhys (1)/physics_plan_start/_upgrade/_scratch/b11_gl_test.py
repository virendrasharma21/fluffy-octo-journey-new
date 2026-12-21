hbar = m.hbar
m_s = 2.0 * m.m_e

# ===== Check 1: uniform bulk SC, A=0, B=0 -> f = -alpha^2/(2 beta) =====
alpha_gl = -1.0e6      # J/m^3 (negative below Tc)
beta_gl = 5.0e5
psi0 = np.sqrt(-alpha_gl / beta_gl)
xs = np.linspace(-5e-9, 5e-9, 401)
f_uniform = m.gl_free_energy_density(lambda x: psi0 * np.ones_like(x), None, xs,
                                     alpha_gl, beta_gl, 0.0, m_s=m_s)
f_cond_expected = -alpha_gl**2 / (2.0 * beta_gl)
assert np.allclose(f_uniform, f_cond_expected, rtol=1e-9), \
    f"uniform f should equal condensation density {f_cond_expected}, got {f_uniform[0]}"

# field term adds B^2/(2 mu0)
B = 0.05
f_uniform_B = m.gl_free_energy_density(lambda x: psi0 * np.ones_like(x), None, xs,
                                       alpha_gl, beta_gl, B, m_s=m_s)
assert np.allclose(f_uniform_B - f_uniform, B**2 / (2 * m.mu_0), rtol=1e-9), "field term wrong"

# ===== Check 2: domain wall psi = psi0 tanh(x/(sqrt2 xi)) -> GL surface energy =====
# coherence length xi^2 = hbar^2 / (2 m_s |alpha|)
xi = hbar / np.sqrt(2.0 * m_s * abs(alpha_gl))
L = 60.0 * xi
N = 6001
xw = np.linspace(-L / 2, L / 2, N)

def psi_wall(x):
    return psi0 * np.tanh(x / (np.sqrt(2.0) * xi))

# gradient term must be NONZERO across the wall (the dropped physics)
f_wall, F_wall = m.gl_free_energy_density(psi_wall, None, xw, alpha_gl, beta_gl, 0.0,
                                          m_s=m_s, return_total=True)
f_bulk = -alpha_gl**2 / (2.0 * beta_gl)
# excess (surface) energy per unit area = integral (f - f_bulk) dx
sigma_num = F_wall - f_bulk * L
# Closed form (analytic GL domain-wall surface energy, xi^2=hbar^2/2m_s|alpha|):
#   sigma = integral beta (psi^2-psi0^2)^2 dx = (4 sqrt2/3) xi (alpha^2/beta).
# (Equivalently (8 sqrt2/3) xi * condensation density alpha^2/(2 beta); the literature
#  1.89 xi Bc^2/2mu0 differs only by the standard factor-2 in the xi/Hc conventions.)
sigma_closed = (4.0 * np.sqrt(2.0) / 3.0) * xi * (alpha_gl**2 / beta_gl)
assert abs(sigma_num - sigma_closed) / sigma_closed < 2e-3, \
    f"GL surface energy: numeric {sigma_num} vs closed {sigma_closed}"

# the gradient contribution alone must be strictly positive and order sigma
grad_only = np.trapezoid(f_wall - (alpha_gl * np.abs(psi_wall(xw))**2 +
                                   0.5 * beta_gl * np.abs(psi_wall(xw))**4), xw)
assert grad_only > 0, "gradient (kinetic) term must contribute positively"
# kinetic integral closed form for tanh wall = (hbar^2/2m_s) psi0^2 * (sqrt2/(3 xi)) * 2 ... verify >0 and finite
assert np.isfinite(grad_only)

# ===== Check 3: gauge/phase term — uniform |psi| with phase gradient and matching A gives zero kinetic =====
# psi = psi0 exp(i q x) with A_x = hbar q /(2 e): (-i hbar d/dx - 2 e A) psi = (hbar q - 2 e A) psi = 0
q = 1e8
def psi_phase(x):
    return psi0 * np.exp(1j * q * x)
A_match = hbar * q / (2.0 * m.e_charge)
f_gauge = m.gl_free_energy_density(psi_phase, lambda x: A_match * np.ones_like(x), xw,
                                   alpha_gl, beta_gl, 0.0, m_s=m_s)
# interior points (away from finite-difference edges) should have ~zero kinetic -> f ~ f_bulk
interior = slice(50, -50)
assert np.allclose(f_gauge[interior], f_bulk, rtol=1e-3), \
    f"gauge-invariant kinetic term should vanish when A cancels phase gradient: {f_gauge[3000]} vs {f_bulk}"

# ===== Check 4: 3D path — uniform bulk on a 3D grid -> condensation density everywhere =====
g3 = np.linspace(-2e-9, 2e-9, 9)
f3 = m.gl_free_energy_density(lambda X, Y, Z: psi0 * np.ones_like(X), None,
                              (g3, g3, g3), alpha_gl, beta_gl, 0.0, m_s=m_s)
assert f3.shape == (9, 9, 9)
assert np.allclose(f3, f_cond_expected, rtol=1e-9), f"3D uniform should be condensation density, got {f3.flat[0]}"

print("gl OK", f_uniform[0], f_cond_expected, sigma_num, sigma_closed, grad_only, f3.flat[0])