import numpy as np

# ---------- fluid_vorticity_2d ----------
# Solid-body rotation u=-Omega y, v=Omega x, Omega=2 -> omega_z = 2*Omega = 4.
Omega = 2.0
u_sb = lambda x, y: -Omega * y
v_sb = lambda x, y: Omega * x
assert abs(m.fluid_vorticity_2d(u_sb, v_sb, 1.0, 1.0) - 4.0) < 1e-6, m.fluid_vorticity_2d(u_sb, v_sb, 1.0, 1.0)
# Irrotational point vortex -> omega_z ~ 0 away from origin.
u_v = lambda x, y: -y / (x**2 + y**2)
v_v = lambda x, y:  x / (x**2 + y**2)
assert abs(m.fluid_vorticity_2d(u_v, v_v, 1.0, 2.0)) < 1e-4, m.fluid_vorticity_2d(u_v, v_v, 1.0, 2.0)
# 3D solid-body rotation about z: omega = (0,0,2 Omega).
u3 = lambda x, y, z: -Omega * y
v3 = lambda x, y, z:  Omega * x
w3 = lambda x, y, z: 0.0
om3 = m.fluid_vorticity_2d(u3, v3, 1.0, 1.0, w_func=w3, z0=0.5)
assert np.allclose(om3, [0.0, 0.0, 4.0], atol=1e-5), om3

# ---------- navier_stokes_pressure_gradient ----------
# Uniform flow v=U const, p = p0 - rho*g*x -> dp/dx=-rho*g, d2v=0, dv/dx=0 -> a = g.
rho, g_ = 1.2, 9.8
v_unif = lambda x: 5.0
p_hyd = lambda x: 1e5 - rho * g_ * x
a = m.navier_stokes_pressure_gradient(rho, v_unif, 0.0, p_hyd, 0.3)
assert abs(a - g_) < 1e-4, a
# Poiseuille channel: v=(G/(2 mu))(x^2 - H^2), p const, steady balance -> viscous term mu*d2v/dx2 = G,
# and the returned acceleration equals -v*dv/dx (convective) since dp/dx=0, plus mu d2v/dx2/rho.
G_, mu_, H_ = 2.0, 0.5, 1.0
v_pois = lambda x: (G_ / (2 * mu_)) * (x**2 - H_**2)
p_const = lambda x: 7.0
# at x0=0: dv/dx=0 so convective term=0; mu*d2v/dx2 = mu*(G/mu)=G; a=(0 + G)/rho
a2 = m.navier_stokes_pressure_gradient(1.0, v_pois, mu_, p_const, 0.0)
assert abs(a2 - G_) < 1e-3, a2

# ---------- boundary_layer_displacement_thickness ----------
# Blasius dimensionless constant ~1.7208.
assert abs(m.boundary_layer_displacement_thickness() - 1.7208) < 2e-3, m.boundary_layer_displacement_thickness()
# delta*/delta ~ 0.344 -> with delta=1, result ~0.344.
assert abs(m.boundary_layer_displacement_thickness(1.0) - 0.344) < 2e-3, m.boundary_layer_displacement_thickness(1.0)
# linear profile u/U=y/delta over [0,delta], delta=1, U=1 -> delta* = 0.5.
lin = lambda y: y
assert abs(m.boundary_layer_displacement_thickness(u_profile=lin, U_inf=1.0, y_max=1.0) - 0.5) < 1e-9, \
    m.boundary_layer_displacement_thickness(u_profile=lin, U_inf=1.0, y_max=1.0)

# ---------- boundary_layer_momentum_thickness ----------
# Blasius constant ~0.664.
assert abs(m.boundary_layer_momentum_thickness() - 0.664) < 2e-3, m.boundary_layer_momentum_thickness()
# theta/delta ~ 0.133.
assert abs(m.boundary_layer_momentum_thickness(1.0) - 0.133) < 2e-3, m.boundary_layer_momentum_thickness(1.0)
# linear profile -> theta = delta/6 ~ 0.16667.
assert abs(m.boundary_layer_momentum_thickness(u_profile=lin, U_inf=1.0, y_max=1.0) - 1/6) < 1e-9, \
    m.boundary_layer_momentum_thickness(u_profile=lin, U_inf=1.0, y_max=1.0)
# Shape factor H = delta*/theta ~ 2.59 for Blasius.
H = m.boundary_layer_displacement_thickness(1.0) / m.boundary_layer_momentum_thickness(1.0)
assert abs(H - 2.59) < 0.02, H

# ---------- fanno_flow_friction ----------
assert abs(m.fanno_flow_friction(1.0)) < 1e-12, m.fanno_flow_friction(1.0)
assert abs(m.fanno_flow_friction(0.5) - 1.069060) < 1e-4, m.fanno_flow_friction(0.5)
assert abs(m.fanno_flow_friction(2.0) - 0.304997) < 1e-4, m.fanno_flow_friction(2.0)
# numeric integral matches closed form to ~1e-9
def fanno_closed(M, gamma=1.4):
    return (1 - M**2) / (gamma * M**2) + (gamma + 1) / (2 * gamma) * np.log(
        (gamma + 1) * M**2 / (2 + (gamma - 1) * M**2))
for M in [0.3, 0.5, 0.8, 1.5, 2.0, 3.0]:
    assert abs(m.fanno_flow_friction(M) - fanno_closed(M)) < 1e-8, (M, m.fanno_flow_friction(M), fanno_closed(M))

# ---------- fluid_euler_equation_1d ----------
# u const, p const -> a = g.
u_c = lambda x: 4.0
p_c = lambda x: 9.0
assert abs(m.fluid_euler_equation_1d(u_c, p_c, 1.0, 0.5, g=3.0) - 3.0) < 1e-5, \
    m.fluid_euler_equation_1d(u_c, p_c, 1.0, 0.5, g=3.0)
# u=a*x, p const -> a_mat = -u*du/dx = -a^2 * x0.
aa = 2.0
u_lin = lambda x: aa * x
assert abs(m.fluid_euler_equation_1d(u_lin, p_c, 1.0, 0.7) - (-(aa**2) * 0.7)) < 1e-4, \
    m.fluid_euler_equation_1d(u_lin, p_c, 1.0, 0.7)
# pressure-driven: u const=0, p = p0 - K x -> a = -dp/dx/rho + g = K/rho.
u_zero = lambda x: 0.0
K = 6.0
p_lin = lambda x: 100.0 - K * x
assert abs(m.fluid_euler_equation_1d(u_zero, p_lin, 2.0, 0.0) - K / 2.0) < 1e-3, \
    m.fluid_euler_equation_1d(u_zero, p_lin, 2.0, 0.0)

# ---------- fluid_separation_pressure_gradient ----------
# No args -> 0.0.
assert m.fluid_separation_pressure_gradient() == 0.0
# Howarth flow U_e = U0(1 - x/L), U0=L=nu=1 -> separation x/L ~ 0.123.
Ue = lambda x: 1.0 * (1.0 - x / 1.0)
xs = m.fluid_separation_pressure_gradient(U_e=Ue, nu=1.0, x_range=(0.01, 0.99))
assert abs(xs - 0.123) < 5e-3, xs

# ---------- fluid_velocity_potential ----------
# Legacy passthrough.
assert m.fluid_velocity_potential(v_irrotational=3.3) == 3.3
# Uniform flow phi = U x -> v = (U,0,0); symbolic.
x, y, z = sp.symbols('x y z')
U = 5.0
v_unif_pot = m.fluid_velocity_potential(phi=U * x, point=(1.0, 2.0, 3.0))
assert np.allclose(v_unif_pot, [U, 0.0, 0.0], atol=1e-9), v_unif_pot
# Point source phi = (mdot/2pi) ln(r), r=sqrt(x^2+y^2): v_r = mdot/(2 pi r). callable, 2D.
mdot = 4.0
phi_src = lambda X, Y: (mdot / (2 * np.pi)) * np.log(np.sqrt(X**2 + Y**2))
vp = m.fluid_velocity_potential(phi=phi_src, point=(3.0, 4.0))  # r=5
r = 5.0
speed = np.hypot(vp[0], vp[1])
assert abs(speed - mdot / (2 * np.pi * r)) < 1e-5, (speed, mdot / (2 * np.pi * r))

# ---------- fluid_vorticity_definition ----------
# Legacy: dv_dx - du_dy.
assert abs(m.fluid_vorticity_definition(du_dy=1.0, dv_dx=3.0) - 2.0) < 1e-12
# Solid-body rotation -> omega_z = 2 Omega = 4.
assert abs(m.fluid_vorticity_definition(u=u_sb, v=v_sb, point=(1.0, 1.0)) - 4.0) < 1e-6, \
    m.fluid_vorticity_definition(u=u_sb, v=v_sb, point=(1.0, 1.0))
# Simple shear u=k y, v=0 -> omega_z = -k.
kk = 3.0
u_sh = lambda X, Y: kk * Y
v_sh = lambda X, Y: 0.0
assert abs(m.fluid_vorticity_definition(u=u_sh, v=v_sh, point=(0.5, 0.5)) - (-kk)) < 1e-6, \
    m.fluid_vorticity_definition(u=u_sh, v=v_sh, point=(0.5, 0.5))
# 3D solid-body rotation about z -> (0,0,2Omega).
om3b = m.fluid_vorticity_definition(u=u3, v=v3, point=(1.0, 1.0, 0.5), w=w3)
assert np.allclose(om3b, [0.0, 0.0, 4.0], atol=1e-5), om3b

print("ALL ASSERTIONS PASSED")
