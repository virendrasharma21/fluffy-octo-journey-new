# Pseudo-spectral viscous Burgers turbulence: the energy spectrum develops the
# classic Burgers k^{-2} law once shocks form. The slope is EMERGENT from the PDE solve.
slope = fluid_burgers_spectral_energy_spectrum_slope(N=256, nu=2e-3, t_final=2.0, seed=1)
assert isinstance(slope, float), f"expected float, got {type(slope)}"

# Burgers shock spectrum ~ k^{-2}; clearly steeper than Kolmogorov -5/3 (=-1.667).
assert -2.6 < slope < -1.5, f"Burgers inertial slope out of band: {slope}"
assert slope < -5.0/3.0 + 0.15, f"expected steeper than Kolmogorov -5/3, got {slope}"

print(f"Burgers energy-spectrum slope = {slope:.3f} (Burgers k^-2 law => ~ -2)")
