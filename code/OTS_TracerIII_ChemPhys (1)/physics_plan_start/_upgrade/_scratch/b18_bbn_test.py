# ---- helium_4_mass_fraction_bbn (analytic default) ----
# Fiducial Planck point
yp = m.helium_4_mass_fraction_bbn(6.1, 3.046)
assert abs(yp - 0.2485) < 1e-9, yp
# N_eff dependence MUST now change the answer (old code dropped it)
yp_neff = m.helium_4_mass_fraction_bbn(6.1, 4.046)
assert abs(yp_neff - (0.2485 + 0.0016 * 0.25)) < 1e-9, yp_neff
assert abs(yp_neff - 0.2489) < 1e-9, yp_neff
assert yp_neff > yp, (yp_neff, yp)   # more relativistic species -> more He-4
# eta dependence (baryon density)
yp_eta = m.helium_4_mass_fraction_bbn(7.1, 3.046)
assert abs(yp_eta - (0.2485 + 0.0016 * 1.0)) < 1e-9, yp_eta
# Backward compatibility: single positional arg still works (old signature)
assert abs(m.helium_4_mass_fraction_bbn(6.1) - 0.2485) < 1e-9
# Lower eta -> lower Y_p (monotone in baryon density per the fit)
assert m.helium_4_mass_fraction_bbn(5.1, 3.046) < yp

# ---- full_network ODE path (real calculus) ----
yp_full = m.helium_4_mass_fraction_bbn(6.1, 3.046, full_network=True)
# Physically reasonable primordial helium fraction
assert 0.15 < yp_full < 0.35, yp_full
# Faster expansion (more neutrinos) -> earlier freeze-out -> MORE neutrons -> MORE He-4
yp_full_hi = m.helium_4_mass_fraction_bbn(6.1, 4.046, full_network=True)
assert yp_full_hi > yp_full, (yp_full_hi, yp_full)
# Returns a concrete float
assert isinstance(yp_full, float)
print("ALL B18_BBN ASSERTIONS PASSED")
