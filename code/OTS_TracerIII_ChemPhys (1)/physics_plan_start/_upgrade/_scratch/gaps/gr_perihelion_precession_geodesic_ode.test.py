# Schwarzschild perihelion precession by ODE integration vs the weak-field closed form
# Delta_phi_closed = 6 pi G M / (c^2 a (1 - e^2)).  Mercury parameters.
M = 1.989e30          # solar mass (kg)
a = 5.79e10           # Mercury semi-major axis (m)
e = 0.2056            # Mercury eccentricity

dphi_ode = gr_perihelion_precession_geodesic_ode(M, a, e, n_orbits=12)
dphi_closed = 6.0 * math.pi * G * M / (c**2 * a * (1.0 - e**2))

assert isinstance(dphi_ode, float), f"return must be float, got {type(dphi_ode)}"
assert dphi_ode > 0.0, f"precession must be positive (prograde), got {dphi_ode}"
# weak-field GR: ODE integration must reproduce the closed form to better than 0.5%
rel = abs(dphi_ode - dphi_closed) / dphi_closed
assert rel < 5e-3, f"ODE precession {dphi_ode:.6e} vs closed {dphi_closed:.6e}, rel err {rel:.2e}"

# Scaling check: precession scales like 1/(a (1-e^2)) -> larger orbit precesses less.
dphi_far = gr_perihelion_precession_geodesic_ode(M, 2.0 * a, e, n_orbits=10)
assert dphi_far < dphi_ode, "precession should decrease for a larger semi-major axis"
ratio = dphi_ode / dphi_far
assert abs(ratio - 2.0) < 0.05, f"precession ratio should be ~2 for 2x semi-major axis, got {ratio:.4f}"

print(f"OK precession ODE={dphi_ode:.6e} closed={dphi_closed:.6e} rel={rel:.2e}")
