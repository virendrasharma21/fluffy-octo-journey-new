# Test: Green-Kubo viscosity as time integral of stress ACF vs closed form for exponential ACF.
G0 = 1e6      # Pa^2
tau = 1e-12   # s
V = 1e-26     # m^3
T = 300.0     # K
kB = const.k

# Callable autocorrelation C(t) = G0 * exp(-t/tau); integrate to convergence (t_max ~ many tau)
C = lambda t: G0 * np.exp(-t / tau)
t_max = 50.0 * tau
eta = m.green_kubo_viscosity(V, T, C, t_max)

# Closed form: integral_0^inf G0 exp(-t/tau) dt = G0*tau  -> eta = V*G0*tau/(k_B*T)
eta_cf = V * G0 * tau / (kB * T)
assert abs(eta - eta_cf) / eta_cf < 1e-2, f"eta {eta} vs closed form {eta_cf}"

# Cross-check: trapezoid of a finely-sampled exp matches the analytic integral G0*tau to <1%
t_fine = np.linspace(0.0, t_max, 200000)
trap = np.trapezoid(C(t_fine), t_fine)
assert abs(trap - G0 * tau) / (G0 * tau) < 1e-2, f"trap {trap} vs {G0*tau}"

# Precomputed-ACF-array path should agree with the callable path
t_grid = np.linspace(0.0, t_max, 4001)
acf_arr = C(t_grid)
eta_arr = m.green_kubo_viscosity(V, T, acf_arr, t_grid)
assert abs(eta_arr - eta_cf) / eta_cf < 2e-2, f"array eta {eta_arr} vs {eta_cf}"

# Limiting case: doubling the volume doubles the viscosity (linear in V)
eta_2V = m.green_kubo_viscosity(2.0 * V, T, C, t_max)
assert abs(eta_2V - 2.0 * eta) / (2.0 * eta) < 1e-6, f"linearity in V failed: {eta_2V} vs {2*eta}"
