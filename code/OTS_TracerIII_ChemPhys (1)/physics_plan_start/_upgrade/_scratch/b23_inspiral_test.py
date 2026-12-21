Gc = const.G
cc = const.c
Msun = 1.989e30
Mc = 1.2 * Msun
t_c = 100.0
f = m.gw_inspiral_frequency(Mc, t_c, f_start_Hz=10.0)
# closed-form leading-order chirp
f_closed = (1.0 / np.pi) * (5.0 / (256.0 * t_c))**(3.0/8) * (Gc * Mc / cc**3)**(-5.0/8)
assert abs(f - f_closed) < 1e-2 * f_closed, (f, f_closed)
# tens of Hz sanity
assert 5.0 < f < 100.0, f

# A different time-to-coalescence: 1 s before merger -> higher frequency, still matches closed form
f1 = m.gw_inspiral_frequency(Mc, 1.0, f_start_Hz=10.0)
f1_closed = (1.0 / np.pi) * (5.0 / (256.0 * 1.0))**(3.0/8) * (Gc * Mc / cc**3)**(-5.0/8)
assert abs(f1 - f1_closed) < 1e-2 * f1_closed, (f1, f1_closed)
assert f1 > f  # closer to merger -> higher freq

# Larger chirp mass (heavier binary) at fixed t_c -> lower frequency.
# f_start must sit BELOW the band: a 30 Msun binary is only ~3 Hz 100 s before merger.
Mc2 = 30.0 * Msun
f2 = m.gw_inspiral_frequency(Mc2, t_c, f_start_Hz=1.0)
f2_closed = (1.0 / np.pi) * (5.0 / (256.0 * t_c))**(3.0/8) * (Gc * Mc2 / cc**3)**(-5.0/8)
assert abs(f2 - f2_closed) < 1.5e-2 * f2_closed, (f2, f2_closed)
assert f2 < f  # heavier -> lower frequency at the same time before merger
print("inspiral ok", f, f_closed, f1, f1_closed)
