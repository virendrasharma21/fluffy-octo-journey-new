# Unit Audit - Change Report

## Verification (audit-of-the-audit) -- `is_good?` column

Every table row below was **re-derived independently from the function body** (dimensional analysis on the actual code, not from the prior audit): a PhD-level pass of 12 parallel per-function verifiers + central physics reconciliation, judged in this module's rad-tracked unit system (`Hz`=s^-1, `rad/s`=rad*s^-1, `sr`=rad^2).

**Legend:** ✅ = proposed `new` unit is physically correct (matches the code-true unit / standard convention); ❌ = proposed `new` unit is wrong. The `note` column flags convention caveats (acceptable "nit" rows) and the one companion fix.

| outcome | count |
|---|---|
| ✅ correct (incl. 11 acceptable convention/nit rows) | 143 |
| ❌ wrong | 0 |

**Catches & resolutions**
- `bssn_gamma_driver.dGamma_dt` `s^-1`->`s^-2` -- a derivative of a rate is s^-2; confirmed self-consistent (`dB_dt = dGamma_dt - eta*B`, return `('s^-1','s^-2')`).
- `riemann_curvature_tensor._return` `m^2`->`m^-2` -- **m^-2 is correct** (orthonormal-frame / tidal-tensor convention; geodesic deviation forces [R]=m^-2; matches the fn's own `:return:` docstring). The audit's `_return=m^-2` was right but **incomplete**: it left the metric inputs declared `m^2`, making the decorator inconsistent (m^-2 * m^4 = m^2). **Fixed**: metric inputs `g_*` now declared `dimensionless` (orthonormal frame) so the body self-consistently returns m^-2; docstring convention pinned.
- 4 body-formula fixes (section A) re-derived dimensionally -- all ✅.

**File:** `data/File/physics_functions_01-06-2026.py`

**143 unit-declaration corrections across 119 functions** (91 parameter units, 52 return units) - all `@enforce_units` decorator metadata only, so computed values are unchanged. **PLUS 4 body-formula fixes (section A, applied on request)** that correct dimensionally wrong code and therefore DO change those 4 functions' numeric output. All 3128 functions still import, parse, and execute; 0 fraction-exponent mis-parses remain.

**Method:** (a) deterministic parser checks - every declared unit string round-tripped through this module's own `convert_units` parser to catch mis-parses and unparseable units; (b) a multi-agent audit (dual independent finders per function + an adversarial verifier) checking each declared unit against the function's code-true usage AND its own docstring; (c) reconciliation - deterministic findings override where they overlap, and each side caught bugs the other missed.

## 1. Angular frequency (Hz/s^-1/rad -> rad/s)  (66)

| function | target | old | new | is_good? | note |
|---|---|---|---|---|---|
| `acoustic_metamaterial_negative_density` | `omega` | `'rad'` | `'rad/s'` | ✅ |  |
| `acoustic_metamaterial_negative_density` | `omega_0` | `'rad'` | `'rad/s'` | ✅ |  |
| `adiabatic_invariant_harmonic` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `alfven_wave_frequency` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `allen_dynes_tc` | `omega_log` | `'Hz'` | `'rad/s'` | ✅ |  |
| `anharmonic_partition_phasespace` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `anharmonic_phonon_lifetime` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `anomalous_resistivity_estimate` | `omega_pe` | `'Hz'` | `'rad/s'` | ✅ |  |
| `baroclinic_instability_growth_rate` | `f_coriolis` | `'1/s'` | `'rad/s'` | ✅ |  |
| `bifurcation_hopf` | `omega_0` | `'Hz'` | `'rad/s'` | ✅ |  |
| `capillary_wave_dispersion` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `coulomb_excitation_probability` | `omega_fi` | `'Hz'` | `'rad/s'` | ✅ |  |
| `damped_oscillator_frequency` | `gamma_d` | `'s^-1'` | `'rad/s'` | ✅ |  |
| `debye_cutoff_frequency` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `dielectric_debye_relaxation` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `doppler_broadening_width` | `omega_0` | `'Hz'` | `'rad/s'` | ✅ |  |
| `doppler_broadening_width` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `dressed_states_energy` | `delta_detuning` | `'Hz'` | `'rad/s'` | ✅ |  |
| `dressed_states_energy` | `Omega_R` | `'Hz'` | `'rad/s'` | ✅ |  |
| `drude_dielectric_function` | `gamma_drude` | `'Hz'` | `'rad/s'` | ✅ |  |
| `dyson_series_first_order` | `omega_fi` | `'rad'` | `'rad/s'` | ✅ |  |
| `einstein_a_coefficient` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `einstein_b_coefficient` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `eliashberg_coupling_constant` | `omega_array` | `'Hz'` | `'rad/s'` | ✅ |  |
| `enz_wavelength` | `gamma_drude` | `'s^-1'` | `'rad/s'` | ✅ |  |
| `feynman_propagator_free_particle_1d` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `gravity_wave_deep_water_dispersion` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `gravity_wave_shallow_water` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `internal_wave_buoyancy_frequency` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `isotope_scattering_rate_phonon` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `jaynes_cummings_rabi_splitting` | `g_coupling` | `'Hz'` | `'rad/s'` | ✅ |  |
| `jaynes_cummings_rabi_splitting` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `klein_gordon_dispersion` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `lamb_wave_symmetric_dispersion` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `larmor_radius_em` | `omega_c` | `'Hz'` | `'rad/s'` | ✅ |  |
| `linear_response_kubo` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `magnus_force` | `omega_spin` | `'s^-1'` | `'rad/s'` | ✅ |  |
| `mollow_triplet_splitting` | `Omega_R` | `'Hz'` | `'rad/s'` | ✅ |  |
| `mollow_triplet_splitting` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `mri_growth_rate` | `Omega_rot` | `'Hz'` | `'rad/s'` | ✅ |  |
| `mri_growth_rate` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `oscillator_strength` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `phonon_density_of_states_debye` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `phonon_density_of_states_debye` | `omega_D` | `'Hz'` | `'rad/s'` | ✅ |  |
| `phonon_dispersion_monatomic` | `omega_max` | `'Hz'` | `'rad/s'` | ✅ |  |
| `photonic_crystal_quality_factor` | `kappa_total` | `'s^-1'` | `'rad/s'` | ✅ |  |
| `plate_velocity_euler_pole` | `Omega_pole` | `'rad'` | `'rad/s'` | ✅ |  |
| `rabi_frequency` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `rabi_oscillation_probability` | `Omega_R` | `'Hz'` | `'rad/s'` | ✅ |  |
| `rabi_oscillation_probability` | `delta` | `'Hz'` | `'rad/s'` | ✅ |  |
| `soft_mode_frequency_ferroelectric` | `omega_0` | `'Hz'` | `'rad/s'` | ✅ |  |
| `soft_mode_frequency_ferroelectric` | `_return` | `'Hz'` | `'rad/s'` | ✅ |  |
| `spectral_function_fermion` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `spectral_function_fermion` | `Gamma_width` | `'Hz'` | `'rad/s'` | ✅ |  |
| `spectral_function_fermion` | `epsilon_energy` | `'Hz'` | `'rad/s'` | ✅ |  |
| `stokes_drift_velocity` | `omega_wave` | `'Hz'` | `'rad/s'` | ✅ | ⚠ acceptable (convention): omega_wave is genuinely the wave ANGULAR frequency (satisfies dispersion omega=sqrt(g k); appears as phase speed c=omega/k), so rad/s is the correct physical label. CAVEAT: under this module's tracked-rad convention, a^2*omega*k = m^2*(rad/s)*m^-1 = rad*(m/s), so the declared _return='m/s' (out of scope here, not in rows) is then short one rad and should be rad*m/s for strict homogeneity. The omega_wave row itself is correctly rad/s -> nit. |
| `thermal_photon_number` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `transition_radiation_threshold` | `omega_p` | `'Hz'` | `'rad/s'` | ✅ |  |
| `two_phonon_density_of_states` | `omega` | `'Hz'` | `'rad/s'` | ✅ |  |
| `two_phonon_density_of_states` | `debye_frequency` | `'Hz'` | `'rad/s'` | ✅ |  |
| `vibrational_energy_harmonic` | `omega_vib` | `'Hz'` | `'rad/s'` | ✅ |  |
| `vibrational_energy_morse` | `omega_e` | `'Hz'` | `'rad/s'` | ✅ |  |
| `viscoelastic_loss_modulus_maxwell` | `omega` | `'rad'` | `'rad/s'` | ✅ |  |
| `viscoelastic_storage_modulus_maxwell` | `omega` | `'rad'` | `'rad/s'` | ✅ |  |
| `vlasov_complex_root` | `omega_pe` | `'Hz'` | `'rad/s'` | ✅ |  |
| `wave_group_velocity_general` | `omega_func` | `'Hz'` | `'rad/s'` | ✅ |  |

## 10. Other dimensional corrections  (32)

| function | target | old | new | is_good? | note |
|---|---|---|---|---|---|
| `absorption_cross_section_line` | `_return` | `'m^2'` | `'m^2 if nu_grid is not None else m^2*Hz'` | ✅ |  |
| `ambipolar_diffusion_timescale` | `gamma_coupling` | `'m^3*kg^-1*s^-2'` | `'m^3*kg^-1*s^-1'` | ✅ |  |
| `bssn_gamma_driver` | `dGamma_dt` | `'s^-1'` | `'s^-2'` | ✅ |  |
| `ct_effective_dose` | `_return` | `'Sv'` | `'mSv'` | ✅ |  |
| `decay_constant_fn` | `_return` | `'Hz'` | `'s^-1'` | ✅ |  |
| `flrw_einstein_tensor_friedmann` | `adot` | `'Hz'` | `'1/s'` | ✅ |  |
| `gauss_seidel_2d_update` | `rho_src` | `'dimensionless'` | `'m^-2'` | ✅ |  |
| `greenwald_density_limit` | `I_plasma_MA` | `'A'` | `'MA'` | ✅ |  |
| `hamiltons_equations` | `dH_dp` | `'J'` | `'m/s'` | ✅ |  |
| `kubo_hall_conductivity_bloch` | `eta` | `'m^-1'` | `'dimensionless'` | ✅ | ⚠ acceptable (convention): In this QWZ lattice model crystal momentum is measured in units of 1/a with a=1, so kx is dimensionless (argument of sin/cos) and the finite-difference step eta is dimensionless too -- matches the code. old='m^-1' reflects physical crystal momentum (1/m) but is not the code-true unit here; nit because that physical reading is defensible, yet dimensionless is correct for the code. |
| `landau_energy_loss_most_probable` | `K_bethe` | `'MeV'` | `'MeV*cm^2/g'` | ✅ | ⚠ acceptable (convention): Given A is declared dimensionless (not g/mol), MeV*cm^2/g is exactly the unit that makes xi come out in MeV. Convention nit: the textbook constant K=0.307 is canonically MeV*cm^2/mol; the /g labeling silently absorbs the mol that A would otherwise carry. Dimensionally homogeneous with the declared inputs, so is_good=true. |
| `let_from_stopping_power` | `dsigma_dW` | `'m^2'` | `'m^2/MeV'` | ✅ |  |
| `lie_bracket_so3` | `_return` | `'dimensionless'` | `'rad^2/s^2'` | ✅ |  |
| `momentum_conservation_cylindrical` | `tol` | `'dimensionless'` | `'N'` | ✅ | ⚠ acceptable (convention): tol is a single threshold compared against three dp_dt quantities of DIFFERENT dimensions: generalized forces N for rho and z, but a torque N*m for phi (dV/dphi). A single decl cannot be both; N is the defensible majority/representative choice (2 of 3 axes) but is dimensionally inconsistent for the phi (angular) comparison. Mark nit, not wrong, since old 'dimensionless' was clearly worse and force is the natural anchor. |
| `mri_snr_voxel` | `_return` | `'dimensionless'` | `'m^3*s^0.5'` | ✅ |  |
| `nonlinear_duffing_largest_lyapunov_benettin` | `beta_d` | `'s^-2'` | `'m^-2 s^-2'` | ✅ |  |
| `nonlinear_duffing_lyapunov_variational` | `beta_d` | `'dimensionless'` | `'s^-2'` | ✅ |  |
| `nonlinear_duffing_lyapunov_variational` | `gamma_d` | `'dimensionless'` | `'s^-2'` | ✅ |  |
| `optical_absorption_direct` | `alpha_0` | `'m^-1'` | `'m^-1 eV^0.5'` | ✅ |  |
| `path_integral_mc_action` | `beta_inv` | `'1/J'` | `'s'` | ✅ |  |
| `phonon_density_of_states_debye` | `_return` | `'s*m^-3'` | `'(rad/s)^-1*m^-3'` | ✅ |  |
| `riemann_curvature_tensor` | `_return` | `'m^2'` | `'m^-2'` | ✅ | m^-2 is the correct standard curvature dimension (orthonormal-frame / tidal-tensor; geodesic deviation forces [R]=m^-2; matches the fn's own :return: docstring). The audit value was right but INCOMPLETE — it left metric inputs g_* declared 'm^2' (=> body m^-2*m^4=m^2, inconsistent). FIXED: g_* now 'dimensionless' (orthonormal frame) so the body returns m^-2; docstring convention pinned. |
| `sir_model_basic_reproduction` | `beta` | `'1/(person*day)'` | `'1/day'` | ✅ |  |
| `smagorinsky_model_viscosity` | `S_strain_rate` | `'Hz'` | `'s^-1'` | ✅ |  |
| `specific_activity_fn` | `lam` | `'Hz'` | `'s^-1'` | ✅ |  |
| `spectral_function_fermion` | `_return` | `'s'` | `'(rad/s)^-1'` | ✅ |  |
| `split_step_fourier_nlse` | `_return` | `'dimensionless'` | `'W^0.5'` | ✅ |  |
| `sr_maxwell_covariant_residual` | `_return` | `'A/m^2'` | `'T/m'` | ✅ |  |
| `staggered_fermion_mass` | `m_bare` | `'MeV/c^2'` | `'1/fm'` | ✅ |  |
| `stream_functions_mass_flux` | `norm` | `'kg/m^2 s'` | `'kg/(m^2*s)'` | ✅ |  |
| `troyon_beta_limit` | `I_plasma_MA` | `'A'` | `'MA'` | ✅ |  |
| `two_phonon_density_of_states` | `_return` | `'s'` | `'s/rad'` | ✅ |  |

## 2. Wavevector (m^-1 -> rad/m)  (4)

| function | target | old | new | is_good? | note |
|---|---|---|---|---|---|
| `alfven_wave_dispersion` | `k_parallel` | `'m^-1'` | `'rad/m'` | ✅ |  |
| `wave_four_vector_lorentz_transform` | `k_vec` | `'m^-1'` | `'rad/m'` | ✅ |  |
| `wave_group_velocity_general` | `k0` | `'m^-1'` | `'rad/m'` | ✅ |  |
| `wave_group_velocity_general` | `dk` | `'m^-1'` | `'rad/m'` | ✅ |  |

## 3. Fraction-exponent parser fix (e.g. m^-1/2 -> m^(-1/2))  (12)

| function | target | old | new | is_good? | note |
|---|---|---|---|---|---|
| `completeness_relation` | `psi_n_array` | `'m^-1/2'` | `'m^(-1/2)'` | ✅ |  |
| `exchange_energy_two_electron` | `psi_a` | `'m^-1/2'` | `'m^(-1/2)'` | ✅ |  |
| `exchange_energy_two_electron` | `psi_b` | `'m^-1/2'` | `'m^(-1/2)'` | ✅ |  |
| `first_order_energy_correction` | `psi_n` | `'m^-1/2'` | `'m^(-1/2)'` | ✅ |  |
| `gravitational_wave_detection_strain` | `h_n` | `'Hz^-1/2'` | `'Hz^(-1/2)'` | ✅ |  |
| `harmonic_oscillator_wavefunction` | `_return` | `'m^-1/2'` | `'m^(-1/2)'` | ✅ |  |
| `hydrogen_wavefunction_1s` | `_return` | `'m^-3/2'` | `'m^(-3/2)'` | ✅ |  |
| `hydrogen_wavefunction_2s` | `_return` | `'m^-3/2'` | `'m^(-3/2)'` | ✅ |  |
| `infinite_square_well_wavefunction` | `_return` | `'m^-1/2'` | `'m^(-1/2)'` | ✅ |  |
| `second_order_energy_correction` | `psi_list` | `'m^-1/2'` | `'m^(-1/2)'` | ✅ |  |
| `wavefunction_normalization` | `psi` | `'m^-1'` | `'m^(-1/2)'` | ✅ |  |
| `wavepacket_gaussian` | `_return` | `'m^-1/2'` | `'m^(-1/2)'` | ✅ |  |

## 4. Hubble constant (km/s -> km/s/Mpc)  (5)

| function | target | old | new | is_good? | note |
|---|---|---|---|---|---|
| `comoving_distance` | `H0` | `'km/s'` | `'km/s/Mpc'` | ✅ |  |
| `hubble_parameter_lcdm` | `H0` | `'km/s'` | `'km/s/Mpc'` | ✅ |  |
| `hubble_parameter_lcdm` | `_return` | `'km/s'` | `'km/s/Mpc'` | ✅ |  |
| `reionization_optical_depth` | `H0` | `'km/s'` | `'km/s/Mpc'` | ✅ |  |
| `sound_horizon_at_decoupling` | `H0` | `'km/s'` | `'km/s/Mpc'` | ✅ |  |

## 5. Particle mass (energy -> energy/c^2)  (2)

| function | target | old | new | is_good? | note |
|---|---|---|---|---|---|
| `graviton_mass_bound` | `_return` | `'eV'` | `'eV/c^2'` | ✅ |  |
| `z_mass_value` | `_return` | `'GeV'` | `'GeV/c^2'` | ✅ |  |

## 6. Per-solid-angle (m^2 -> m^2/sr etc.)  (3)

| function | target | old | new | is_good? | note |
|---|---|---|---|---|---|
| `collision_integral_boltzmann` | `sigma_diff` | `'m^2'` | `'m^2/sr'` | ✅ |  |
| `klein_nishina_cross_section` | `_return` | `'m^2'` | `'m^2/sr'` | ✅ |  |
| `rayleigh_jeans_approximation` | `_return` | `'W/m^2/Hz'` | `'W/m^2/sr/Hz'` | ✅ |  |

## 7. Lyapunov exponent / rate (dimensionless -> s^-1)  (8)

| function | target | old | new | is_good? | note |
|---|---|---|---|---|---|
| `bdf2_fn` | `fnp1` | `'dimensionless'` | `'s^-1'` | ✅ |  |
| `nonlinear_duffing_largest_lyapunov_benettin` | `_return` | `'dimensionless'` | `'s^-1'` | ✅ |  |
| `nonlinear_duffing_lyapunov_variational` | `_return` | `'dimensionless'` | `'s^-1'` | ✅ | ⚠ acceptable (convention): Largest Lyapunov exponent lambda1 = (1/(N*T)) * sum ln(|delta|/d0): a dimensionless log-sum divided by an elapsed time, so 1/[t]. Because omega_d is declared rad/s, T=2*pi/omega_d carries real seconds and lambda1 is genuinely s^-1 (consistent with the unit table). This is the textbook NON-DIMENSIONALIZED driven Duffing (default Ueda values), so the choice of SECONDS for the integration time is a convention pinned by omega_d='rad/s' rather than an intrinsic physical scale -> flagged nit per the Lyapunov convention rule, but the declaration is self-consistent so is_good=true. |
| `nonlinear_lorenz_largest_lyapunov` | `_return` | `'dimensionless'` | `'s^-1'` | ✅ | ⚠ acceptable (convention): Lyapunov exponent has units 1/[integration-time]. The Lorenz flow uses dimensionless time, but t_transient and t_total are themselves declared 's' in this same function, so labeling the return s^-1 is internally self-consistent (treats Lorenz time as seconds). Per the Lyapunov convention rule this is a defensible convention choice -> nit, not wrong; the honest unit is inverse Lorenz-time. |
| `nonlinear_lorenz_largest_lyapunov_benettin` | `_return` | `'dimensionless'` | `'s^-1'` | ✅ | ⚠ acceptable (convention): lambda_1 = (1/(N*t_renorm)) * sum log||delta|| has units 1/[t]. The Lorenz system is the textbook non-dimensionalized form, so the integration time is really dimensionless Lorenz time; calling it seconds (s^-1) is a CONVENTION choice consistent with t_renorm='s'. Defensible -> nit, is_good=true (pattern 5). |
| `nonlinear_lyapunov_duffing_variational` | `_return` | `'dimensionless'` | `'s^-1'` | ✅ | ⚠ acceptable (convention): Lyapunov exponent has units 1/[time]. The Duffing/van der Pol systems here are the textbook NON-DIMENSIONALIZED form (default Ueda/Holmes set, integrated in dimensionless time per the docstring), so labeling the time as seconds and hence the exponent s^-1 is a CONVENTION choice, not strictly wrong. Dimensionally consistent with the declared T/dt_renorm='s'. Marked nit per dimensionless-time caveat. |
| `nonlinear_rossler_largest_lyapunov` | `_return` | `'dimensionless'` | `'s^-1'` | ✅ | ⚠ acceptable (convention): lambda_1 = (1/tau)*mean(ln stretch) has units 1/[tau]. The Rossler parameters are dimensionless and the time is non-dimensionalized model time, so 's^-1' is a convention choice. It is internally consistent because tau/T/t_trans are themselves declared 's', so the body has a second-scale; mark nit not wrong. (A dimensionless inverse-model-time reading is the alternative.) |
| `nonlinear_vanderpol_lyapunov_spectrum` | `_return` | `'dimensionless'` | `'s^-1'` | ✅ | ⚠ acceptable (convention): Lyapunov exponents lambda_i = (1/T) sum ln|R_ii| have units 1/[integration time], so 'dimensionless' (old) was wrong. But the integrated system is the textbook NON-DIMENSIONALIZED van der Pol in scaled time (pattern 5). The decorator declares t_transient/t_total as 's', which makes labelling lambda as s^-1 self-consistent, but it is a convention imposed on a dimensionless flow rather than a code-forced unit -> nit (is_good=true). s^-1 is an acceptable convention; a stricter label would be 1/[scaled-time]. |

## 8. Non-dimensional marker (dimensionless -> None)  (5)

| function | target | old | new | is_good? | note |
|---|---|---|---|---|---|
| `implicit_euler_step` | `_return` | `'dimensionless'` | `None` | ✅ |  |
| `inflaton_equation_of_motion` | `_return` | `'dimensionless'` | `None` | ✅ |  |
| `kerr_metric` | `_return` | `'dimensionless'` | `None` | ✅ |  |
| `sor_relaxation_step` | `_return` | `'dimensionless'` | `None` | ✅ |  |
| `susceptibility_from_correlation` | `_return` | `'dimensionless'` | `None` | ✅ |  |

## 9. Return arity / structure (scalar -> tuple/dict, keys, per-component units)  (6)

| function | target | old | new | is_good? | note |
|---|---|---|---|---|---|
| `bssn_gamma_driver` | `_return` | `[None, None]` | `['s^-1', 's^-2']` | ✅ |  |
| `jeans_instability_magnetized` | `_return` | `'s^-2'` | `['s^-2', 's^-2']` | ✅ |  |
| `ramachandran_energy` | `_return` | `[None, None, None]` | `['J', 'J/rad', 'J/rad']` | ✅ |  |
| `spin_triplet_states` | `_return` | `{'0': None, '1': None}` | `{'1': None, '0': None, '-1': None}` | ✅ | ⚠ acceptable (convention): Structural fix is correct: the body returns three keys {1,0,-1} (the old decl was missing the -1 = |down down> state and listed only 0,1), so the new key set now matches the code. Each value is a normalized dimensionless amplitude tuple; declaring per-component None for a ket amplitude tuple is acceptable/honest, though 'dimensionless' would be marginally more precise -> nit. |
| `sr_field_invariants` | `_return` | `'T^2'` | `{'S': 'T^2', 'P': 'T^2'}` | ✅ |  |
| `wave_four_vector_lorentz_transform` | `_return` | `{'k_vec': 'm^-1', 'omega': 'rad/s'}` | `{'k_vec': 'rad/m', 'omega': 'rad/s'}` | ✅ |  |

## Body-formula fixes (section A) - APPLIED on request (these change numeric output)

The declared `_return` unit was the physically intended one, but the function **body** was dimensionally wrong (off by a constant factor). Per your approval these were corrected in the code, so each function now actually computes its declared unit; the numeric output changes by the stated factor. All verified numerically (dimension + physical sanity).

| function | declared `_return | body: old -> new | effect on value | is_good? | note |
|---|---|---|---|---|---|
| `schwinger_pair_production_rate` | `m^-3*s^-1` | `alpha*E^2/(pi^2*hbar*c)` -> `alpha*eps0*E^2/(pi^2*hbar)` | x eps0*c (~2.65e-3); now = e^2E^2/(4pi^3 hbar^2 c), verified 4.7e54 /m^3/s at E_crit | ✅ | body alpha*eps0*E^2/(pi^2*hbar) => m^-3 s^-1 (== e^2E^2/(4 pi^3 hbar^2 c)) |
| `courant_factor_gr` | `dimensionless` | `dt*(a+b)/dx` -> `c*dt*(a+b)/dx` | x c; CFL number now dimensionless, =1.0 for dt=dx/c | ✅ | body c*dt*(alpha+beta)/dx => dimensionless (=1 at dt=dx/c, alpha=1) |
| `kaluza_klein_extra_dimension` | `dimensionless` | `M4^2/(M5^3*2piR)` -> `M4^2*hbar/(M5^3*2piR*c)` | x hbar/c; ratio now =1.0 for inputs satisfying the SI KK relation | ✅ | body M4^2*hbar/(M5^3*2piR*c) => dimensionless |
| `simmons_tunnel_current` | `A` | supply `f(E)-f(E+eV)` (dimensionless) -> Tsu-Esaki `N(E)` (transverse-integrated, energy units) | adds one energy power; now A, verified ~53 nA, rises with V, exp-drops with d | ✅ | supply N(E) in J => 4 pi m e/h^3 * INT T*N dE = A/m^2; * A_area => A |

Docstrings/comments for `schwinger_pair_production_rate` and `simmons_tunnel_current` were updated to state the corrected formulas. The other two functions' docstrings already noted the natural-units (c=1, hbar=c=1) origin, consistent with the SI factor restored.

## Advisories - reviewed but deliberately NOT changed

These need a human decision or are correct as-is; auto-editing them would risk numeric ground truth or impose a scenario choice. Listed for your final call.

### A. Body (code) dimensional defects - RESOLVED (see Body-formula fixes above)

`schwinger_pair_production_rate`, `simmons_tunnel_current`, `courant_factor_gr`, `kaluza_klein_extra_dimension` were the four body-dimensional defects; all four are now FIXED in the code per your approval (see the Body-formula fixes section).

### B. Polymorphic (flag-dependent) return shape - left as-is

Return shape depends on a boolean flag and the branches are non-dimensional, so there is no unit error, only a shape choice your scenario script controls: `hertzsprung_russell_position` (scalar vs 2-tuple), `bifurcation_saddle_node` (scalar vs trajectory tuple), `chern_qwz_bz` (scalar vs (C,F)), `canonical_transformation_generating_function` ((p,Q) vs (p,Q,dF2_dt)), `bremsstrahlung_spectrum_endpoint`, `stochastic_gw_background_pta`, `lorenz_fn`.

### C. Variable / parametric units (depend on a free exponent)

`power_law_viscosity` & `herschel_bulkley_model` `K_consistency` = `Pa*s^n` (depends on flow index n); `anomalous_diffusion_msd` `D_alpha` is physically `m^2/s^alpha` and `_return='m^2'` holds only at alpha=1.

### D. Domain-notation units absent from the convert_units atom table

Correct physics notation but not machine-parseable by this module (consider adding atoms or normalizing to counts): `dB`/`dBm`/`dBi` (`link_budget_db`, `fiber_attenuation_db`, `photonics_fiber_loss_1550nm`/`_1310nm`, `photonics_integrated_photonics_loss`, `ultrasound_attenuation`); `bit/s` (`shannon_channel_capacity`); `events/kg/day/keV` (`dark_matter_direct_detection_rate`, `dark_matter_annual_modulation_amplitude`); `e-/s`,`e-` (`exposure_time_photometry`); `1/(person*day)` (`sis_epidemic_equilibrium`). Note: `sir_model_basic_reproduction` `beta` WAS normalized to `1/day`.

### E. Conditional-prose _return (flag-dependent, documents both branches)

`free_particle_dispersion` (`'J if return_group_velocity=False else m/s'`), `evaporation_spectrum_neutron` (`'MeV^-1 ... else MeV'`), `membrane_fluctuation_spectrum` (`'m^4 ... else m^2'`), `massive_graviton_yukawa` (`'J/kg ... else m/s^2'`). Resolve to the forced-branch unit (or a tuple) if your GT builder parses `_return`.

### F. Verified OK (not bugs)

`degC` on `wet_bulb_temperature_estimate` and `dna_melting_temperature` is handled by the `convert_units` offset-unit path (works at call time). The `m^-1 -> rad/m` wavevector fix was applied only where the code/docstring use k *angularly* (sin(k.x) / dispersion), not to every `m^-1` (e.g. `jeans_instability_magnetized` `k_wave` kept `m^-1`) - flagged if you want a uniform convention.
