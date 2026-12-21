import math

# 1) radiation_view_factor_parallel_plates
F = m.radiation_view_factor_parallel_plates(1.0, 1.0)
# analytic coaxial disk: R1=R2=1, S=3, F=0.5*(3-sqrt(5))
S = 1.0 + (1.0 + 1.0) / 1.0
F_analytic = 0.5 * (S - math.sqrt(S**2 - 4.0))
assert abs(F_analytic - 0.38196601) < 1e-6
assert abs(F - 0.38196601) < 1e-4, F
# limiting: large L/r -> F small; check analytic agreement at a moderately far case
F100 = m.radiation_view_factor_parallel_plates(1.0, 100.0)
R1f = 1.0 / 100.0
Sf = 1.0 + (1.0 + R1f**2) / R1f**2
Ff = 0.5 * (Sf - math.sqrt(Sf**2 - 4.0))
assert abs(F100 - Ff) / Ff < 1e-6, (F100, Ff)   # relerr ~3.7e-10
# very large separation: view factor vanishes (~7.5e-9 at L=1e4)
F_far = m.radiation_view_factor_parallel_plates(1.0, 1e4)
assert F_far < 1e-7, F_far
print("view_factor OK", F, F100, F_far)

# 2) ekman_spiral_velocity  (constant Az check)
Az = 0.05
f = 1e-4
delta = math.sqrt(2 * Az / f)
u, v = m.ekman_spiral_velocity(delta, f_coriolis=f, Az_func=Az, U_geostrophic=10.0)
u_cf = 10.0 * (1 - math.exp(-1) * math.cos(1.0))
v_cf = 10.0 * math.exp(-1) * math.sin(1.0)
assert abs(u_cf - 8.0128) < 1e-3 and abs(v_cf - 3.0956) < 1e-3
assert abs(u - u_cf) / abs(u_cf) < 0.01, (u, u_cf)
assert abs(v - v_cf) / abs(v_cf) < 0.01, (v, v_cf)
# near surface u,v -> 0
u0, v0 = m.ekman_spiral_velocity(0.0, f_coriolis=f, Az_func=Az, U_geostrophic=10.0)
assert abs(u0) < 1e-3 and abs(v0) < 1e-3, (u0, v0)
# depth-dependent Az should run and be finite
ud, vd = m.ekman_spiral_velocity(delta, f_coriolis=f, Az_func=lambda z: 0.05 * (1 + 0.1 * z / delta),
                                 U_geostrophic=10.0)
assert math.isfinite(ud) and math.isfinite(vd)
print("ekman OK", u, v)

# 3) blasius_theorem_force
U, a, Gamma, rho = 10.0, 1.0, -5.0, 1.225
def dWdz(z):
    return U * (1 - a**2 / z**2) + 1j * Gamma / (2 * math.pi * z)
Fx, Fy = m.blasius_theorem_force(dWdz, contour_radius=2.0, rho=rho)
# Blasius contour integral must agree with the oracle's kutta_joukowski_lift
# convention L' = rho*V*Gamma (here -61.25 for Gamma=-5); magnitude 61.25.
KJ = m.kutta_joukowski_lift(rho, U, Gamma)
assert abs(Fy - KJ) < 1e-4, (Fy, KJ)
assert abs(abs(Fy) - 61.25) < 1e-4, Fy
assert abs(Fx) < 1e-4, Fx
# different contour radius gives the same force (theorem is contour-independent)
Fx3, Fy3 = m.blasius_theorem_force(dWdz, contour_radius=5.0, rho=rho)
assert abs(Fy3 - Fy) < 1e-4 and abs(Fx3) < 1e-4, (Fx3, Fy3)
print("blasius OK", Fx, Fy)

# 4) potential_flow_cylinder_drag
Fd, Fl = m.potential_flow_cylinder_drag(U_inf=10.0, a_radius=1.0, rho=1.225, Gamma=0.0)
assert abs(Fd) < 1e-8, Fd
assert abs(Fl) < 1e-8, Fl
Fd2, Fl2 = m.potential_flow_cylinder_drag(U_inf=10.0, a_radius=1.0, rho=1.225, Gamma=-5.0)
assert abs(Fd2) < 1e-8, Fd2
assert abs(Fl2 - 61.25) < 1e-6, Fl2   # -rho U Gamma = 61.25
print("dalembert OK", Fd, Fl, Fl2)

# 5) wave_group_velocity_general
g = 9.81
cg = m.wave_group_velocity_general(lambda k: math.sqrt(g * k), 0.1)
cphase = math.sqrt(g / 0.1)
assert abs(cphase - 9.9045) < 1e-3
assert abs(cg - 0.5 * cphase) < 1e-4, (cg, 0.5 * cphase)  # 4.952
# finite-depth gravity-capillary: just ensure finite and positive, and equals
# d/dk numerically of a known relation matches a coarse second numeric derivative
h, sigma, rho_w = 2.0, 0.072, 1000.0
def omega_gc(k):
    return math.sqrt((g * k + (sigma / rho_w) * k**3) * math.tanh(k * h))
cg2 = m.wave_group_velocity_general(omega_gc, 1.0)
fd = (omega_gc(1.0 + 1e-5) - omega_gc(1.0 - 1e-5)) / (2e-5)
assert abs(cg2 - fd) < 1e-4, (cg2, fd)
print("group_velocity OK", cg, cg2)
import math
import numpy as np

# 6) biot_savart_induced_velocity
# (a) long straight filament along z through origin; eval at (h,0,0), h=1.
Gamma = 1.0
h = 1.0
zline = np.linspace(-1e5, 1e5, 200001)
fil = np.column_stack([np.zeros_like(zline), np.zeros_like(zline), zline])
v = m.biot_savart_induced_velocity(fil, Gamma, [h, 0.0, 0.0])
# Infinite line: |v| = Gamma/(2 pi h); for +z-oriented line at +x point, v points +y.
v_expected = Gamma / (2.0 * math.pi * h)
assert abs(v[1] - v_expected) < 1e-4, (v, v_expected)
assert abs(v[0]) < 1e-6 and abs(v[2]) < 1e-6, v
assert abs(np.linalg.norm(v) - v_expected) < 1e-4
# (b) circular ring radius R=1 in z=0 plane, eval at centre -> v_z = Gamma/(2R)
R = 1.0
th = np.linspace(0.0, 2.0 * np.pi, 4001)
ring = np.column_stack([R * np.cos(th), R * np.sin(th), np.zeros_like(th)])
vc = m.biot_savart_induced_velocity(ring, Gamma, [0.0, 0.0, 0.0])
assert abs(vc[2] - Gamma / (2.0 * R)) < 1e-4, vc   # 0.5
assert abs(vc[0]) < 1e-6 and abs(vc[1]) < 1e-6, vc
# (c) ring on axis at height z0: v_z = Gamma R^2 / (2 (R^2+z0^2)^1.5)
z0 = 0.7
vz0 = m.biot_savart_induced_velocity(ring, Gamma, [0.0, 0.0, z0])
vz0_cf = Gamma * R**2 / (2.0 * (R**2 + z0**2) ** 1.5)
assert abs(vz0[2] - vz0_cf) < 1e-4, (vz0, vz0_cf)
print("biot_savart OK", v[1], vc[2], vz0[2])

# 7) kelvin_circulation_rate
# (a) conservative accel a = -grad(phi), phi = x^2+y^2+z^2 -> a=-2(x,y,z)
def accel_cons(x):
    return np.array([-2 * x[0], -2 * x[1], -2 * x[2]])
def vel_dummy(x):
    return np.zeros(3)
thc = np.linspace(0.0, 2.0 * np.pi, 2000, endpoint=False)
loop = np.column_stack([np.cos(thc), np.sin(thc), np.zeros_like(thc)])
dG = m.kelvin_circulation_rate(vel_dummy, accel_cons, loop)
assert abs(dG) < 1e-6, dG   # Kelvin: vanishes for conservative force
# (b) non-conservative a = (-y, x, 0); oint a.dl = 2*Area = 2 pi for unit circle
def accel_nc(x):
    return np.array([-x[1], x[0], 0.0])
dG2 = m.kelvin_circulation_rate(vel_dummy, accel_nc, loop)
assert abs(dG2 - 2.0 * math.pi) < 1e-3, dG2
print("kelvin OK", dG, dG2)

# 8) fluid_circulation
# (a) point vortex around circle radius R -> Gamma0, independent of R
Gamma0 = 3.0
def v_vortex(x, y):
    r2 = x * x + y * y
    return (-Gamma0 * y / (2 * math.pi * r2), Gamma0 * x / (2 * math.pi * r2))
def circle(t, R=1.0):
    return (R * math.cos(t), R * math.sin(t))
G_R1 = m.fluid_circulation(v_vortex, lambda t: circle(t, 1.0), (0.0, 2 * math.pi))
G_R5 = m.fluid_circulation(v_vortex, lambda t: circle(t, 5.0), (0.0, 2 * math.pi))
assert abs(G_R1 - Gamma0) < 1e-4, G_R1
assert abs(G_R5 - Gamma0) < 1e-4, G_R5   # independent of radius
# (b) curl-free (uniform) flow around a closed loop -> 0
def v_uniform(x, y):
    return (2.0, -1.0)
G_uni = m.fluid_circulation(v_uniform, lambda t: circle(t, 2.0), (0.0, 2 * math.pi))
assert abs(G_uni) < 1e-6, G_uni
print("circulation OK", G_R1, G_R5, G_uni)

# 9) fluid_divergence
# (a) u=x, v=-y, w=0 -> div=0
d0 = m.fluid_divergence(lambda x, y, z: x, lambda x, y, z: -y, lambda x, y, z: 0.0,
                        (1.0, 2.0, 3.0))
assert abs(d0) < 1e-6, d0
# (b) u=x, v=y, w=z -> div=3
d3 = m.fluid_divergence(lambda x, y, z: x, lambda x, y, z: y, lambda x, y, z: z,
                        (1.0, 2.0, 3.0))
assert abs(d3 - 3.0) < 1e-6, d3
# (c) nonlinear field u=x^2, v=sin(y), w=z*y -> div = 2x + cos(y) + y at (1,0,2)= 2+1+0=3
d_nl = m.fluid_divergence(lambda x, y, z: x**2, lambda x, y, z: math.sin(y),
                          lambda x, y, z: z * y, (1.0, 0.0, 2.0))
assert abs(d_nl - 3.0) < 1e-4, d_nl
print("divergence OK", d0, d3, d_nl)
