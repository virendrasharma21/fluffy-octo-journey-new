import numpy as np

r = fluid_burgers_spectral_energy_slope()
slope = r["slope"]
# Fully formed Burgers shock -> E(k) ~ k^-2 inertial range (NOT Kolmogorov -5/3).
assert -2.1 < slope < -1.9, ("Burgers slope should be ~ -2", slope)
# Clearly distinct from Kolmogorov -5/3 = -1.667.
assert abs(slope - (-5.0 / 3.0)) > 0.2, ("must not collapse to -5/3", slope)

# Energy must dissipate: total spectral energy at a later time < earlier time.
e_early = sum(fluid_burgers_spectral_energy_slope(t_final=0.6)["E_k"])
e_late = sum(fluid_burgers_spectral_energy_slope(t_final=1.8)["E_k"])
assert e_late < e_early, ("viscous decay expected", e_early, e_late)

# Spectrum entries are real, finite, non-negative.
Ek = np.array(r["E_k"])
assert np.all(np.isfinite(Ek)) and np.all(Ek >= 0.0)
print("OK Burgers spectrum: slope=%.3f  E_tot(0.6)=%.4e > E_tot(1.8)=%.4e" %
      (slope, e_early, e_late))
