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
