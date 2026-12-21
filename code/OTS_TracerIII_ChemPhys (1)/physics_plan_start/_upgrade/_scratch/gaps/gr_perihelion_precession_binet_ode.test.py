# Mercury's orbit around the Sun.
a = 5.7909e10      # m
e = 0.2056
dphi = gr_perihelion_precession_binet_ode(M_sun, a, e)

# Weak-field closed form (the # check), independent of the ODE integration.
dphi_weak = 6.0 * np.pi * G * M_sun / (c**2 * a * (1 - e**2))

# ODE-integrated result must match the weak-field formula to high relative accuracy.
assert dphi > 0, dphi
assert abs(dphi - dphi_weak) / dphi_weak < 1e-3, (dphi, dphi_weak)

# Sanity: per orbit ~5.0e-7 rad; over a century Mercury makes 100/0.2408 ~415 orbits,
# giving ~43 arcsec/century.
orbits_per_century = 100.0 / 0.2408
arcsec = dphi * orbits_per_century * (180.0/np.pi) * 3600.0
assert 42.0 < arcsec < 44.0, arcsec

# A more relativistic case (tight orbit) should precess much more; still matches weak form closely
# only when weak, so just check monotonic growth as a shrinks.
d_tight = gr_perihelion_precession_binet_ode(M_sun, a/10.0, e)
assert d_tight > dphi

print('Mercury: ODE Delta_phi=%.6e rad/orbit ; weak-field=%.6e ; ->%.3f arcsec/century'
      % (dphi, dphi_weak, arcsec))
