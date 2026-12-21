# ============================================================
# Test 1: spectral_poisson_solver_1d  (now n-D spectral Poisson)
# ============================================================

# --- 1D primary check (proposed_check) ---
N = 64
L = 2.0 * np.pi
x = np.linspace(0.0, L, N, endpoint=False)
dx = x[1] - x[0]
rho = np.sin(2.0 * np.pi * x / L)              # = sin(x)
phi = m.spectral_poisson_solver_1d(rho, dx, N)
# analytic: phi = -(L/(2 pi))^2 sin(2 pi x/L) = -1*sin(x) here (L=2 pi)
phi_exact = -(L / (2.0 * np.pi)) ** 2 * np.sin(2.0 * np.pi * x / L)
assert phi.shape == rho.shape
assert np.max(np.abs(phi - phi_exact)) < 1e-10, np.max(np.abs(phi - phi_exact))

# residual: discrete spectral Laplacian should reproduce rho (zero-mean part)
# verify by re-applying the operator analytically (single mode)
assert abs(phi[0] - phi_exact[0]) < 1e-12

# --- 1D with a different box length L != N (general L/(2pi) factor) ---
N2 = 128
L2 = 5.0
x2 = np.linspace(0.0, L2, N2, endpoint=False)
dx2 = x2[1] - x2[0]
rho2 = np.sin(2.0 * np.pi * x2 / L2)
phi2 = m.spectral_poisson_solver_1d(rho2, dx2, N2)
phi2_exact = -(L2 / (2.0 * np.pi)) ** 2 * np.sin(2.0 * np.pi * x2 / L2)
assert np.max(np.abs(phi2 - phi2_exact)) < 1e-10, np.max(np.abs(phi2 - phi2_exact))

# --- 2D check: rho = sin(2pi x/Lx)*sin(2pi y/Ly) ---
# nabla^2[A sin(kx x) sin(ky y)] = -(kx^2+ky^2) A sin sin = rho  -> A = -1/(kx^2+ky^2)
Nx, Ny = 32, 48
Lx, Ly = 2.0 * np.pi, 4.0
xx = np.linspace(0.0, Lx, Nx, endpoint=False)
yy = np.linspace(0.0, Ly, Ny, endpoint=False)
dxx = xx[1] - xx[0]
dyy = yy[1] - yy[0]
X, Y = np.meshgrid(xx, yy, indexing='ij')
kx = 2.0 * np.pi / Lx
ky = 2.0 * np.pi / Ly
rho2d = np.sin(kx * X) * np.sin(ky * Y)
phi2d = m.spectral_poisson_solver_1d(rho2d, (dxx, dyy))
A = -1.0 / (kx ** 2 + ky ** 2)
phi2d_exact = A * np.sin(kx * X) * np.sin(ky * Y)
assert phi2d.shape == rho2d.shape
assert np.max(np.abs(phi2d - phi2d_exact)) < 1e-10, np.max(np.abs(phi2d - phi2d_exact))

# --- residual cross-check via finite-difference Laplacian (periodic) on the 2D solution ---
lap = (
    (np.roll(phi2d, -1, 0) - 2 * phi2d + np.roll(phi2d, 1, 0)) / dxx ** 2
    + (np.roll(phi2d, -1, 1) - 2 * phi2d + np.roll(phi2d, 1, 1)) / dyy ** 2
)
# finite-difference Laplacian of a single smooth mode ~ rho up to O(dx^2) discretization
assert np.max(np.abs(lap - rho2d)) < 5e-2, np.max(np.abs(lap - rho2d))

print("spectral_poisson_solver_1d OK")

# ============================================================
# Test 2: green_kubo_diffusion (now computes VACF from trajectory)
# ============================================================

# Synthetic Ornstein-Uhlenbeck velocities: stationary per-component variance s2, relaxation tau.
rng = np.random.default_rng(12345)
tau = 0.5            # s
s2 = 2.0             # per-component velocity variance (m/s)^2
dt = 0.01            # s
n_steps = 400000
a = np.exp(-dt / tau)
noise_amp = np.sqrt(s2 * (1.0 - a ** 2))
v = np.zeros((n_steps, 3))
# start from stationary distribution
v[0] = rng.normal(0.0, np.sqrt(s2), size=3)
xi = rng.normal(0.0, 1.0, size=(n_steps, 3))
for t in range(1, n_steps):
    v[t] = a * v[t - 1] + noise_amp * xi[t]

D = m.green_kubo_diffusion(v, dt)
# Analytic Green-Kubo: VACF(t)=<v.v>(0..t)=3*s2*exp(-t/tau); D=(1/3)int 3 s2 e^{-t/tau} = s2*tau
D_exact = s2 * tau
# v2 = <v.v> = 3*s2 ; stated form D = v2*tau/3 = 3*s2*tau/3 = s2*tau  (consistent)
assert abs(D - D_exact) / D_exact < 0.08, (D, D_exact)

# Legacy mode: pass a 1D VACF + time array -> must reduce to (1/3)*trapz(vacf, t)
t_arr = np.linspace(0.0, 5.0, 2000)
vacf_arr = 3.0 * s2 * np.exp(-t_arr / tau)
D_legacy = m.green_kubo_diffusion(vacf_arr, t_arr)
expected_legacy = (1.0 / 3.0) * np.trapezoid(vacf_arr, t_arr)
assert abs(D_legacy - expected_legacy) < 1e-12, (D_legacy, expected_legacy)
# and it should be close to s2*tau (analytic integral of truncated exp)
assert abs(D_legacy - s2 * tau) / (s2 * tau) < 0.05, (D_legacy, s2 * tau)

print("green_kubo_diffusion OK")
print("D (computed) =", D, " D_exact =", D_exact)
