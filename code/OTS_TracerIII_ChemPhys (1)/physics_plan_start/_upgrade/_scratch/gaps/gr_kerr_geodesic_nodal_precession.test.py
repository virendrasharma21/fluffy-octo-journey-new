# Integrate a slightly inclined orbit in the Kerr metric and extract the Lense-Thirring nodal
# precession rate; it must match the weak-field frame-dragging result Omega_LT = 2 a / r^3
# (geometric units G=c=M=1, J = M a).
a_spin = 0.5
r_orb = 20.0
rate = m.gr_kerr_geodesic_nodal_precession(a_spin, r_orb, n_orbits=5, inclination=0.05)
lt_closed = 2.0 * a_spin / r_orb**3          # = 2 G J /(c^2 r^3) in geometric units
assert rate > 0.0                            # prograde frame dragging => prograde node advance
assert abs(rate - lt_closed) / lt_closed < 0.02, (rate, lt_closed)

# Scaling check: at larger radius the rate must follow the 1/r^3 frame-dragging law.
rate_far = m.gr_kerr_geodesic_nodal_precession(a_spin, 40.0, n_orbits=5, inclination=0.05)
lt_far = 2.0 * a_spin / 40.0**3
assert abs(rate_far - lt_far) / lt_far < 0.03, (rate_far, lt_far)
# ratio of rates ~ (r1/r2)^3 = 8
assert abs((rate / rate_far) - 8.0) / 8.0 < 0.05, (rate / rate_far)
print("gr_kerr_geodesic_nodal_precession OK: rate=%.6e closed(2a/r^3)=%.6e ratio=%.4f"
      % (rate, lt_closed, rate / lt_closed))
