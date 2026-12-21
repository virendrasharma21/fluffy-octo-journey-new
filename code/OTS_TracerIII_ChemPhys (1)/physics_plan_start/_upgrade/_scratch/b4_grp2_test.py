import numpy as np

# --- kramers_opacity ---
# calibration point reproduces the textbook closed form exactly
rho, T, Z = 1.0, 1e6, 0.02
ref_cgs = 4.34e21 * (Z + 0.001) * (rho*1e-3) * T**(-3.5)
ref_si = ref_cgs * 0.1
got = m.kramers_opacity(rho, T, Z)
assert abs(got - ref_si)/ref_si < 1e-6, (got, ref_si)

# T-scaling slope ~ -3.5 at fixed rho (the integral, not a hardcoded power)
Ts = np.array([1e5, 3e5, 1e6, 3e6, 1e7])
ks = np.array([m.kramers_opacity(1.0, t, Z) for t in Ts])
slopeT = np.polyfit(np.log(Ts), np.log(ks), 1)[0]
assert abs(slopeT - (-3.5)) < 0.05, slopeT

# rho-scaling slope ~ +1 at fixed T
rhos = np.array([0.1, 0.3, 1.0, 3.0, 10.0])
kr = np.array([m.kramers_opacity(r, 1e6, Z) for r in rhos])
slopeR = np.polyfit(np.log(rhos), np.log(kr), 1)[0]
assert abs(slopeR - 1.0) < 1e-6, slopeR

# --- astro_free_free_rosseland_opacity ---
ne = ni = 1e28
kff = m.astro_free_free_rosseland_opacity(ne, ni, 1e6)
assert np.isfinite(kff) and kff > 0, kff
# explicit-constant magnitude: order 1-1e3 m^2/kg for these dense hot conditions
assert 1e-2 < kff < 1e4, kff
# T^-7/2 mass-opacity scaling at fixed densities
Ts2 = np.array([1e5, 3e5, 1e6, 3e6, 1e7])
kffs = np.array([m.astro_free_free_rosseland_opacity(ne, ni, t) for t in Ts2])
slope_ff = np.polyfit(np.log(Ts2), np.log(kffs), 1)[0]
assert abs(slope_ff - (-3.5)) < 0.05, slope_ff
print("grp2 numbers:", got, ref_si, slopeT, slopeR, kff, slope_ff)
