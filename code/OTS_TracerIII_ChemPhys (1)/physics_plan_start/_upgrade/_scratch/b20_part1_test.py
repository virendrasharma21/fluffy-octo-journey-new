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
