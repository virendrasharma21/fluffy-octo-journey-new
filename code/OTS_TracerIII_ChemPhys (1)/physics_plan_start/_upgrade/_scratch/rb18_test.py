import numpy as np
import sympy as sp

# ---- other_christoffel_from_metric ----
th, ph = sp.symbols('theta phi', positive=True)
g_sphere = sp.Matrix([[1, 0], [0, sp.sin(th) ** 2]])
coords = [th, ph]
G = other_christoffel_from_metric(g_sphere, coords, {th: np.pi / 4, ph: 0.0})
assert G.shape == (2, 2, 2)
# Gamma^theta_{phi phi} = -sin*cos = -0.5 ; index [0][1][1]
assert abs(G[0, 1, 1] - (-0.5)) < 1e-9, G[0, 1, 1]
# Gamma^phi_{theta phi} = cot(pi/4) = 1.0 ; index [1][0][1]
assert abs(G[1, 0, 1] - 1.0) < 1e-9, G[1, 0, 1]
# Flat Cartesian -> all zero
xx, yy = sp.symbols('x y')
g_flat = sp.Matrix([[1, 0], [0, 1]])
Gf = other_christoffel_from_metric(g_flat, [xx, yy], {xx: 1.0, yy: 2.0})
assert np.allclose(Gf, 0.0)
# cross-check against the GR engine helper christoffel_symbols
Gref = christoffel_symbols(g_sphere, coords)
assert abs(float(Gref[0][1][1].subs({th: np.pi / 4})) - G[0, 1, 1]) < 1e-9

# ---- love_wave_velocity ----
vL = love_wave_velocity(3000.0, 4500.0, rho_layer=2700.0, rho_substrate=2700.0,
                        f=0.1, h_layer=10000.0, mode=0)
assert 3000.0 < vL < 4500.0, vL
# fh -> 0 limit: vanishing layer/low freq -> substrate velocity
vL_thin = love_wave_velocity(3000.0, 4500.0, rho_layer=2700.0, rho_substrate=2700.0,
                             f=1e-4, h_layer=10.0, mode=0)
assert abs(vL_thin - 4500.0) < 50.0, vL_thin
# fh -> inf limit: thick layer / high freq -> layer velocity (fundamental tends to v_s_layer)
vL_thick = love_wave_velocity(3000.0, 4500.0, rho_layer=2700.0, rho_substrate=2700.0,
                              f=50.0, h_layer=10000.0, mode=0)
assert abs(vL_thick - 3000.0) < 60.0, vL_thick

# ---- other_laplacian_spherical ----
# f = 1/r is harmonic -> 0 for r>0
val0 = other_laplacian_spherical(lambda r, t, p: 1 / r, 2.0, 1.0, 0.5)
assert abs(val0) < 1e-9, val0
# f = r^2 cos(theta) -> nabla^2 = 4 cos(theta); at theta=pi/3 -> 2.0
val1 = other_laplacian_spherical(lambda r, t, p: r ** 2 * sp.cos(t), 1.0, np.pi / 3, 0.0)
assert abs(val1 - 2.0) < 1e-9, val1

# ---- other_lorenz_fn ----
lam = other_lorenz_fn([1.0, 1.0, 1.0], T=40.0, n=8000, lyapunov=True)
assert abs(lam - 0.905) < 0.18, lam  # within ~10-20%, robust to integrator
traj_end = other_lorenz_fn([1.0, 1.0, 1.0], T=40.0, lyapunov=False)
assert abs(traj_end[0]) < 40 and abs(traj_end[1]) < 40 and -5 < traj_end[2] < 60, traj_end

# ---- other_lotka_volterra_fn ----
traj = other_lotka_volterra_fn(10.0, 5.0, 1.0, 0.1, 0.075, 1.5, T=20.0, n=4000)
assert traj.shape[0] == 3
drift = other_lotka_volterra_fn(10.0, 5.0, 1.0, 0.1, 0.075, 1.5, T=20.0, n=8000, conserved=True)
assert drift < 1e-4, drift
# orbit is closed/bounded and positive
assert np.all(traj[1] > 0) and np.all(traj[2] > 0)
assert traj[1].max() < 1000 and traj[2].max() < 1000

print("ALL_ASSERTS_OK")
