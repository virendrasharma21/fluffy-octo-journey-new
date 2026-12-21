# Domain-prefix removal — physics_functions_01-06-2026.py

**Date:** 2026-06-07  ·  **Scope:** function-name domain prefixes (e.g. `qm_`, `cm_`, `he_`, `gr_`, `mhd_`).

## What was done

- **609 functions renamed** — leading domain/topic prefix stripped (the `domain:` field already records the domain).
- **53 functions kept** their prefix (load-bearing physics, name collision, or disambiguating sub-field tag — see below).
- All references updated **in the same file**: `def` signatures, executable code call-sites & registry strings, the `y_as_x` and `dynamical_problem_other_group_members` cross-reference fields, and (round 2) docstring prose + code comments.
- Verified: file parses, 3140 unique defs, module imports, renamed cross-calls compute correctly, 0 old names remain anywhere.

## Method — three gates + per-function physics judgment

A name's prefix was removed only if **all** held:
1. **Domain match** — the prefix abbreviates the function's own `domain:` field.
2. **Not load-bearing** — a per-function reading of the `function:` description confirmed the token is a redundant tag, *not* physics central to the name (e.g. `he`=helium, `cm`=center-of-mass, `sm`=Standard Model, `soft`=soft-phonon-mode).
3. **No collision** — the stripped name stays unique across all 3140 functions, and is not a generic name needing the prefix to disambiguate.

Gate 2 was evaluated by 31 parallel physics-expert agents (one per batch of ~22 functions).

## Functions that KEPT their prefix (53)

### Load-bearing per description (15) — bare name would be ambiguous/generic
| name | why kept |
|---|---|
| basic_weight | basic is the domain tag, but stripped 'weight' is a highly generic word (statistical weight, weighting factor, averaging weight). Loses the gravitational W=mg m |
| cosmo_sigma_r_definition | cosmo is a tag, but bare sigma_r is ambiguous: it reads as radial stress component in mechanics/elasticity, not the cosmological RMS overdensity sigma(R). Remov |
| fluid_euler_equation_1d | 'Euler equation' is polysemous (rigid-body Euler eqns, Euler-Lagrange, Euler identity). Dropping 'fluid' makes euler_equation_1d ambiguous; the tag disambiguate |
| fluid_gravity_wave_phase | Surface gravity-wave phase speed; 'gravity_wave' collides conceptually with GR gravitational waves. Dropping 'fluid' loses the disambiguation, making gravity_wa |
| laser_brightness | 'laser' tags domain, but bare 'brightness' is generic (radiance/astronomical brightness/photometry). Removal loses the specific laser-radiance meaning, making t |
| laser_output_power | 'laser' tags domain, but bare 'output_power' is generic to any device/source. Removal makes the name ambiguous; the specific CW laser rate-equation power is los |
| laser_slope_efficiency | 'laser' tags domain, but 'slope_efficiency' is generic (LEDs, solar cells, laser diodes all have one) and collides conceptually with laser_diode_slope_efficienc |
| med_bed_fn | 'med' tags domain, but 'bed' (Biologically Effective Dose) is a dictionary word / could read as packed-bed; without the medical tag 'bed_fn' is ambiguous and lo |
| med_inverse_square_fn | med is a redundant tag, but inverse_square_fn is a universal law (gravity/EM/acoustics/radiation); stripping makes it generic/ambiguous about the dose applicati |
| mhd_beta_from_temperatures | 'beta' is severely overloaded; 'beta_from_temperatures' collides with thermodynamic beta=1/(k_B T), which is literally beta from temperature. Dropping mhd loses |
| mhd_beta_two_temp | 'two_temp' hints plasma (Te,Ti) but is only a modifier; 'beta' remains overloaded (QFT/decay/thermo). 'beta_two_temp' is not a hard, self-evident plasma-beta na |
| mhd_cfl_condition | CFL is a generic, domain-agnostic numerical stability criterion (hydro/advection/MHD). 'cfl_condition' alone loses that this is the MHD fast-magnetosonic CFL; m |
| mhd_total_pressure_fn | Bare total_pressure_fn is genuinely ambiguous with fluid-dynamics stagnation (static+dynamic) pressure; here it specifically means gas+magnetic Pg+B^2/2mu0. Rem |
| mhd_wave_phase_diagram | Bare wave_phase_diagram is generic (any wave physics); the MHD Friedrichs three-mode (fast/Alfven/slow) phase-velocity diagram meaning rests on the mhd token. R |
| qm_variational_principle | 'variational_principle' is generic across physics (Hamilton, Fermat, Gibbs-Bogoliubov, GR). Dropping qm makes it ambiguous; this is specifically the Rayleigh-Ri |

### False-friends (3) — prefix is physics, not the domain
| name | why kept |
|---|---|
| laser_diode_slope_efficiency | domain_match=false (Applied Physics); 'laser' modifies 'diode' to mean a lasing laser-diode (above-threshold differential quantum efficiency), distinct from a g |
| laser_threshold_current_density | domain_match=false (Applied Physics); 'laser' denotes the lasing threshold of an injection laser diode (Gamma*g_th=alpha_i+alpha_m), describing the physics, not |
| soft_mode_frequency_ferroelectric | False friend: 'soft' is the soft phonon mode (Cochran law), not the soft-matter domain (domain is Condensed Matter). Stripping to 'mode_frequency_ferroelectric' |

### Name collisions (3) — prefix needed to de-duplicate
| name | would collide as | why kept |
|---|---|---|
| mhd_ohms_law | ohms_law | This is the GENERALIZED MHD Ohm law E+vxB=etaJ, distinct from circuit Ohm law V=IR. Bare ohms_law is ambiguous (and collision=true); stripping loses the MHD-spe |
| sm_photon_number_density | photon_number_density | Blackbody equilibrium photon number density; domain matches. 'sm' redundant; stripped name specific. (Note: collision flagged, n=2, handled separately.) |
| cmb_photon_number_density | photon_number_density | 'photon_number_density' is generic for any blackbody; cmb fixes it to the CMB. collision=true (2 candidates) and domain_match=false both confirm cmb is load-bea |

### Disambiguating sub-topic tags (32) — bare name too generic
| name | why kept |
|---|---|
| cmb_acoustic_peak_spacing | domain_match=false: cmb denotes the CMB itself, not the stated domain Cosmology. Acoustic peak spacing also arises in BAO; 'cmb' disambiguates the CMB power spe |
| cmb_angular_power_spectrum_cl | Angular power spectra exist for many sky fields (galaxy, lensing). 'cmb' specifies which one; stripped 'angular_power_spectrum_cl' is generic. domain_match=fals |
| cmb_b_mode_primordial | domain_match=false; cmb names the physical system. 'b_mode_primordial' alone is generic for a curl polarization mode; cmb fixes it to CMB B-mode power, so remov |
| cmb_distortion_from_energy_injection | Stripped 'distortion_from_energy_injection' is highly generic. cmb specifies the mu/y CMB spectral distortion. domain_match=false: cmb is the subject noun, load |
| cmb_energy_density | 'energy_density' is extremely generic (any field/medium). cmb identifies the blackbody photon field; removal makes it ambiguous. domain_match=false confirms loa |
| cmb_lensing_potential | Lensing potential is a general weak-lensing quantity (galaxy/source lensing). cmb specifies CMB lensing of last-scattering photons; stripped name is ambiguous.  |
| cmb_polarization_e_mode | domain_match=false; cmb is the physical system. 'polarization_e_mode' is generic for any E-mode field; cmb specifies the CMB E-mode reionization spectrum, so re |
| cmb_temperature_at_redshift | Stripped 'temperature_at_redshift' is generic: gas/IGM/kinetic temperatures also vary with z. The cmb tag specifies the CMB blackbody monopole T(z)=T0(1+z); rem |
| em_curl | Stripped 'curl' is a generic vector operator used in every domain (filed Basic Physics), not EM-specific. Removal makes the name generic/ambiguous; em_ serves a |
| em_divergence | Stripped 'divergence' is a universal vector operator (Basic Physics), not EM-specific; removal makes the name generic/ambiguous. em_ disambiguates the module na |
| em_gradient | Stripped 'gradient' is a universal operator (Basic Physics) and highly collision-prone (optimization/ML); removal makes the name generic/ambiguous. em_ is the d |
| em_laplacian | Stripped 'laplacian' is a universal differential operator (Basic Physics), not EM-specific; removal makes the name generic/ambiguous. em_ serves as namespace di |
| em_shower_depth | False friend: domain is High-Energy/Particle (calorimetry); 'em' = electromagnetic shower vs hadronic shower. Load-bearing — stripping to shower_depth loses the |
| em_wave_speed | Stripped 'wave_speed' is generic (sound, strings, water waves all have one); removal loses the electromagnetic specificity (v=c/√(εrμr)). em_ tags EM but is nee |
| gw_energy_loss_quadrupole | Stripped 'energy_loss_quadrupole' is ambiguous between gravitational and EM quadrupole radiation (func_head draws the Larmor analogy). gw_ disambiguates; remova |
| gw_memory_effect | 'memory_effect' is generic (magnetic/spin/optical/shape memory, hysteresis). gw disambiguates the Christodoulou gravitational-wave memory; stripping makes the n |
| gw_number_of_cycles | 'number_of_cycles' is fully generic (any oscillatory/periodic process). gw is essential to specify GW cycles accumulated during inspiral; removal loses the conc |
| gw_quadrupole_formula_luminosity | 'quadrupole_formula_luminosity' is ambiguous: EM also has a quadrupole radiation/luminosity formula. gw distinguishes the Einstein gravitational quadrupole lumi |
| gw_stochastic_omega | 'stochastic_omega' is generic; Omega_GW(f) for a stochastic GW background only reads as such with gw. Without it the name suggests any stochastic density parame |
| qcd_lambda_from_alpha | 'lambda_from_alpha' is generic (lambda/alpha appear everywhere). qcd specifies extracting Lambda_QCD from alpha_s; without it the name reads as an arbitrary lam |
| qcd_running_coupling_one_loop | 'running_coupling_one_loop' is shared by QED/QCD/electroweak. Per the qcd_ vs qed_ running-coupling case, the prefix disambiguates the strong coupling; removal  |
| qcd_running_coupling_two_loop | 'running_coupling_two_loop' applies equally to QED/electroweak/QCD; qcd_ disambiguates the SU(3) strong coupling (classic qcd_ vs qed_ collision). Stripping los |
| qed_running_coupling | Canonical disambiguation case: 'running_coupling' is generic across QED/QCD/electroweak. Dropping 'qed' loses which coupling runs (vacuum polarization here, alp |
| solar_cell_efficiency | Domain is Applied Physics, not Solar; 'solar' is half of the device noun 'solar cell'. Stripped 'cell_efficiency' is generic (battery/fuel/bio cell). Load-beari |
| solar_cell_fill_factor | 'solar' is part of the device name 'solar cell', not a domain label (domain=Applied Physics). Stripped 'cell_fill_factor' loses photovoltaic-device identity. Lo |
| solar_cell_iv | 'solar' names the device (solar cell), not the domain. Stripped 'cell_iv' is cryptic/generic (any cell's I-V). Load-bearing; specificity lost. |
| solar_cell_open_circuit_voltage | 'solar' is part of device name 'solar cell'. Open-circuit voltage applies to any cell/battery; stripped 'cell_open_circuit_voltage' is generic. Load-bearing; me |
| solar_cell_temperature_coefficient_voc | 'solar' identifies the photovoltaic device, not the domain. Stripped 'cell_temperature_coefficient_voc' becomes generic (any cell). Load-bearing; specificity lo |
| solar_constant | 'Solar constant' is a specific named physical quantity (S_0). Stripped 'constant' is meaningless/maximally generic. 'solar' is the defining noun, not a domain l |
| solar_flare_energy | 'Solar flare' is the specific phenomenon (GOES X-class); 'solar' disambiguates from stellar/magnetar/lens flares. Stripped 'flare_energy' loses that specificity |
| solar_neutrino_flux | 'solar' specifies the source: the Sun's pp/CNO neutrino flux at Earth. Stripping to neutrino_flux is generic/ambiguous (reactor, atmospheric, supernova, geo). L |
| solar_wind_density_r | 'solar wind' is an inseparable compound noun for the Sun's plasma outflow (Parker expansion). Stripping leaves wind_density_r, meaningless/ambiguous. 'solar' is |

## Functions RENAMED (609) — full old → new mapping

Grouped by prefix. `#refs` = cross-reference sites updated in `y_as_x`/`dynamical_problem_other_group_members`.

| old name | new name | prefix | #refs |
|---|---|---|---|
| astro_chandrasekhar_dynamical_friction_force | chandrasekhar_dynamical_friction_force | astro | 4 |
| astro_column_density_definition | column_density_definition | astro | 16 |
| astro_compton_cooling_time | compton_cooling_time | astro | 10 |
| astro_dispersion_measure_distance | dispersion_measure_distance | astro | 2 |
| astro_dust_to_gas_ratio | dust_to_gas_ratio | astro | 15 |
| astro_dynamical_friction_timescale | dynamical_friction_timescale | astro | 4 |
| astro_eddington_luminosity_solar | eddington_luminosity_solar | astro | 6 |
| astro_eddington_ratio_agn | eddington_ratio_agn | astro | 6 |
| astro_free_fall_time | free_fall_time | astro | 6 |
| astro_free_free_opacity | free_free_opacity | astro | 14 |
| astro_gravitational_wave_inspiral_power | gravitational_wave_inspiral_power | astro | 4 |
| astro_half_light_radius_sersic | half_light_radius_sersic | astro | 5 |
| astro_hernquist_rotation_curve | hernquist_rotation_curve | astro | 11 |
| astro_hertzsprung_russell_position | hertzsprung_russell_position | astro | 10 |
| astro_inverse_compton_luminosity | inverse_compton_luminosity | astro | 10 |
| astro_ionization_parameter | ionization_parameter | astro | 10 |
| astro_kennicutt_schmidt | kennicutt_schmidt | astro | 4 |
| astro_lane_emden_first_zero_bvp | lane_emden_first_zero_bvp | astro | 18 |
| astro_mass_luminosity_exponent | mass_luminosity_exponent | astro | 12 |
| astro_mass_radius_neutron_star_approximate | mass_radius_neutron_star_approximate | astro | 5 |
| astro_molecular_cloud_mass | molecular_cloud_mass | astro | 8 |
| astro_plummer_circular_velocity | plummer_circular_velocity | astro | 11 |
| astro_pressure_scale_height | pressure_scale_height | astro | 22 |
| astro_spectral_index_synchrotron | spectral_index_synchrotron | astro | 13 |
| astro_star_formation_rate | star_formation_rate | astro | 6 |
| astro_stellar_radius_from_LT | stellar_radius_from_LT | astro | 10 |
| astro_supernova_remnant_radius | supernova_remnant_radius | astro | 6 |
| astro_synchrotron_cooling_time | synchrotron_cooling_time | astro | 13 |
| astro_tidal_stripping_radius | tidal_stripping_radius | astro | 5 |
| astro_virial_mass_galaxy_cluster | virial_mass_galaxy_cluster | astro | 16 |
| astro_virial_radius_nfw | virial_radius_nfw | astro | 7 |
| astro_virial_theorem_cluster | virial_theorem_cluster | astro | 14 |
| astro_xray_luminosity_accretion | xray_luminosity_accretion | astro | 13 |
| basic_amperes_law_solenoid | amperes_law_solenoid | basic | 7 |
| basic_angular_acceleration | angular_acceleration | basic | 12 |
| basic_angular_momentum_conservation | angular_momentum_conservation | basic | 9 |
| basic_archimedes_buoyancy | archimedes_buoyancy | basic | 8 |
| basic_conservation_of_energy | conservation_of_energy | basic | 16 |
| basic_conservation_of_momentum | conservation_of_momentum | basic | 14 |
| basic_coulombs_law_fn | coulombs_law_fn | basic | 5 |
| basic_de_broglie | de_broglie | basic | 2 |
| basic_density | density | basic | 8 |
| basic_displacement_current | displacement_current | basic | 3 |
| basic_em_impedance_free_space | em_impedance_free_space | basic | 6 |
| basic_em_wave_relation_E_B | em_wave_relation_E_B | basic | 9 |
| basic_energy_conservation_fn | energy_conservation_fn | basic | 0 |
| basic_faradays_law_fn | faradays_law_fn | basic | 5 |
| basic_first_law_thermo | first_law_thermo | basic | 9 |
| basic_gausss_law_fn | gausss_law_fn | basic | 9 |
| basic_grating_dispersion | grating_dispersion | basic | 5 |
| basic_heat_capacity_ratio_diatomic | heat_capacity_ratio_diatomic | basic | 6 |
| basic_heat_capacity_ratio_monatomic | heat_capacity_ratio_monatomic | basic | 9 |
| basic_hookes_law | hookes_law | basic | 8 |
| basic_internal_energy_monatomic | internal_energy_monatomic | basic | 13 |
| basic_lorentz_force_fn | lorentz_force_fn | basic | 12 |
| basic_maxwells_wave_equation | maxwells_wave_equation | basic | 7 |
| basic_michelson_path_difference | michelson_path_difference | basic | 4 |
| basic_momentum_conservation_fn | momentum_conservation_fn | basic | 0 |
| basic_newtons_second_law | newtons_second_law | basic | 15 |
| basic_newtons_third_law | newtons_third_law | basic | 13 |
| basic_photoelectric_threshold | photoelectric_threshold | basic | 1 |
| basic_pressure_definition | pressure_definition | basic | 4 |
| basic_second_law_entropy | second_law_entropy | basic | 7 |
| basic_thermal_equilibrium | thermal_equilibrium | basic | 5 |
| basic_universal_gravitation | universal_gravitation | basic | 18 |
| cm_acceleration_from_forces | acceleration_from_forces | cm | 15 |
| cm_chern_number_haldane | chern_number_haldane | cm | 8 |
| cm_chern_qwz_bz | chern_qwz_bz | cm | 10 |
| cm_classical_turning_points | classical_turning_points | cm | 9 |
| cm_contact_potential_difference | contact_potential_difference | cm | 6 |
| cm_debye_temp_common | debye_temp_common | cm | 7 |
| cm_double_well_wkb_instanton | double_well_wkb_instanton | cm | 4 |
| cm_electron_effective_mass_common | electron_effective_mass_common | cm | 6 |
| cm_escape_speed_from_potential | escape_speed_from_potential | cm | 7 |
| cm_ferromagnet_tc_common | ferromagnet_tc_common | cm | 8 |
| cm_field_emission_current | field_emission_current | cm | 6 |
| cm_force_from_potential_1d | force_from_potential_1d | cm | 15 |
| cm_friction_force_regime | friction_force_regime | cm | 9 |
| cm_gravitational_pe_uniform | gravitational_pe_uniform | cm | 8 |
| cm_inertia_tensor | inertia_tensor | cm | 10 |
| cm_inertia_tensor_point_masses | inertia_tensor_point_masses | cm | 9 |
| cm_kinetic_friction_force | kinetic_friction_force | cm | 9 |
| cm_kubo_hall_conductivity_bloch | kubo_hall_conductivity_bloch | cm | 7 |
| cm_lattice_constants | lattice_constants | cm | 21 |
| cm_lifshitz_transition_dos | lifshitz_transition_dos | cm | 3 |
| cm_lindhard_dielectric_function | lindhard_dielectric_function | cm | 5 |
| cm_mobility_edge_3d | mobility_edge_3d | cm | 2 |
| cm_momentum_from_force_integral | momentum_from_force_integral | cm | 12 |
| cm_net_force | net_force | cm | 13 |
| cm_newton_first_law_equilibrium | newton_first_law_equilibrium | cm | 11 |
| cm_newton_second_law_calculus | newton_second_law_calculus | cm | 14 |
| cm_oscillation_period_in_potential | oscillation_period_in_potential | cm | 17 |
| cm_pendulum_potential_energy | pendulum_potential_energy | cm | 7 |
| cm_potential_energy_from_force_1d | potential_energy_from_force_1d | cm | 18 |
| cm_potential_energy_from_force_3d | potential_energy_from_force_3d | cm | 12 |
| cm_principal_moments_and_axes | principal_moments_and_axes | cm | 9 |
| cm_rolling_with_slipping | rolling_with_slipping | cm | 9 |
| cm_semiconductor_gap_ge | semiconductor_gap_ge | cm | 7 |
| cm_semiconductor_gap_inp | semiconductor_gap_inp | cm | 7 |
| cm_superconductor_tc_common | superconductor_tc_common | cm | 5 |
| cm_surface_tension_liquid_metal | surface_tension_liquid_metal | cm | 4 |
| cm_thermionic_emission_richardson | thermionic_emission_richardson | cm | 6 |
| cm_trajectory_from_force | trajectory_from_force | cm | 7 |
| cm_variable_mass_dvdt | variable_mass_dvdt | cm | 11 |
| cm_vlasov_complex_root | vlasov_complex_root | cm | 6 |
| cm_weiss_mean_field_magnetization_curve | weiss_mean_field_magnetization_curve | cm | 5 |
| cm_work_done_along_path | work_done_along_path | cm | 17 |
| cm_work_function_common | work_function_common | cm | 6 |
| cm_zak_phase_ssh | zak_phase_ssh | cm | 4 |
| comp_anderson_thermostat_reassign | anderson_thermostat_reassign | comp | 3 |
| comp_autocorrelation_time_fn | autocorrelation_time_fn | comp | 6 |
| comp_bdf2_fn | bdf2_fn | comp | 4 |
| comp_bdf2_step | bdf2_step | comp | 8 |
| comp_bisection_fn | bisection_fn | comp | 2 |
| comp_blackman_window_fn | blackman_window_fn | comp | 4 |
| comp_bootstrap_fn | bootstrap_fn | comp | 4 |
| comp_cholesky_fn | cholesky_fn | comp | 5 |
| comp_condition_number_fn | condition_number_fn | comp | 3 |
| comp_cross_correlation_fn | cross_correlation_fn | comp | 2 |
| comp_dmc_branching | dmc_branching | comp | 4 |
| comp_ewald_real_fn | ewald_real_fn | comp | 3 |
| comp_fe_generalized_alpha | fe_generalized_alpha | comp | 5 |
| comp_fe_mass_1d_fn | fe_mass_1d_fn | comp | 5 |
| comp_fe_quadratic_shape | fe_quadratic_shape | comp | 5 |
| comp_fe_shape_function_linear | fe_shape_function_linear | comp | 8 |
| comp_fe_shape_linear_fn | fe_shape_linear_fn | comp | 8 |
| comp_fe_stiffness_1d_fn | fe_stiffness_1d_fn | comp | 9 |
| comp_gradient_descent_fn | gradient_descent_fn | comp | 2 |
| comp_hann_window_fn | hann_window_fn | comp | 4 |
| comp_hmc_accept_fn | hmc_accept_fn | comp | 3 |
| comp_immersed_boundary_force | immersed_boundary_force | comp | 1 |
| comp_jacobian_determinant_2d | jacobian_determinant_2d | comp | 8 |
| comp_multigrid_prolongation | multigrid_prolongation | comp | 5 |
| comp_multigrid_restriction | multigrid_restriction | comp | 5 |
| comp_multigrid_restriction_fn | multigrid_restriction_fn | comp | 5 |
| comp_newton_raphson_fn | newton_raphson_fn | comp | 9 |
| comp_polyakov_loop_deconfinement | polyakov_loop_deconfinement | comp | 3 |
| comp_predictor_corrector_fn | predictor_corrector_fn | comp | 5 |
| comp_predictor_corrector_step | predictor_corrector_step | comp | 6 |
| comp_prolongation_fn | prolongation_fn | comp | 5 |
| comp_qr_eigenvalues_fn | qr_eigenvalues_fn | comp | 6 |
| comp_random_walk_fn | random_walk_fn | comp | 4 |
| comp_simpsons_fn | simpsons_fn | comp | 4 |
| comp_sparse_matvec_fn | sparse_matvec_fn | comp | 5 |
| comp_spectral_poisson_fn | spectral_poisson_fn | comp | 3 |
| comp_trapezoidal_fn | trapezoidal_fn | comp | 4 |
| comp_wilson_fermion_action | wilson_fermion_action | comp | 2 |
| comp_wilson_plaquette_fn | wilson_plaquette_fn | comp | 4 |
| coord_cartesian_to_cylindrical | cartesian_to_cylindrical | coord | 8 |
| coord_cartesian_to_spherical | cartesian_to_spherical | coord | 8 |
| coord_cylindrical_to_cartesian | cylindrical_to_cartesian | coord | 8 |
| coord_cylindrical_to_spherical | cylindrical_to_spherical | coord | 7 |
| coord_jacobian_cylindrical | jacobian_cylindrical | coord | 8 |
| coord_jacobian_spherical | jacobian_spherical | coord | 9 |
| coord_scale_factors_cylindrical | scale_factors_cylindrical | coord | 8 |
| coord_scale_factors_spherical | scale_factors_spherical | coord | 8 |
| coord_spherical_to_cartesian | spherical_to_cartesian | coord | 10 |
| coord_spherical_to_cylindrical | spherical_to_cylindrical | coord | 7 |
| coord_vector_cartesian_to_cylindrical | vector_cartesian_to_cylindrical | coord | 8 |
| coord_vector_cartesian_to_spherical | vector_cartesian_to_spherical | coord | 10 |
| coord_vector_cylindrical_to_cartesian | vector_cylindrical_to_cartesian | coord | 7 |
| coord_vector_cylindrical_to_spherical | vector_cylindrical_to_spherical | coord | 6 |
| coord_vector_spherical_to_cartesian | vector_spherical_to_cartesian | coord | 7 |
| coord_vector_spherical_to_cylindrical | vector_spherical_to_cylindrical | coord | 6 |
| coord_volume_element_cylindrical_integral | volume_element_cylindrical_integral | coord | 7 |
| coord_volume_element_spherical_integral | volume_element_spherical_integral | coord | 8 |
| cosmo_bao_scale | bao_scale | cosmo | 12 |
| cosmo_bbk_transfer_fn | bbk_transfer_fn | cosmo | 14 |
| cosmo_cmb_dipole | cmb_dipole | cosmo | 5 |
| cosmo_cmb_first_peak | cmb_first_peak | cosmo | 8 |
| cosmo_dark_energy_coincidence | dark_energy_coincidence | cosmo | 10 |
| cosmo_density_evolution_matter | density_evolution_matter | cosmo | 11 |
| cosmo_density_evolution_radiation | density_evolution_radiation | cosmo | 15 |
| cosmo_hubble_constant_si | hubble_constant_si | cosmo | 8 |
| cosmo_inflation_efolds_minimum | inflation_efolds_minimum | cosmo | 9 |
| cosmo_nfw_concentration | nfw_concentration | cosmo | 7 |
| cosmo_number_neutrino_species | number_neutrino_species | cosmo | 11 |
| cosmo_omega_matter_z | omega_matter_z | cosmo | 11 |
| cosmo_press_schechter_fraction | press_schechter_fraction | cosmo | 10 |
| cosmo_primordial_scalar_amplitude | primordial_scalar_amplitude | cosmo | 12 |
| cosmo_reionization_tau | reionization_tau | cosmo | 8 |
| cosmo_supernova_hubble_diagram | supernova_hubble_diagram | cosmo | 6 |
| cosmo_tensor_scalar_bound | tensor_scalar_bound | cosmo | 10 |
| cosmo_thermal_relic_xsec | thermal_relic_xsec | cosmo | 6 |
| em_ampere_maxwell_residual | ampere_maxwell_residual | em | 10 |
| em_charge_in_potential_energy | charge_in_potential_energy | em | 11 |
| em_coulomb_potential_energy | coulomb_potential_energy | em | 10 |
| em_delta3_normalization | delta3_normalization | em | 5 |
| em_delta_sifting_1d | delta_sifting_1d | em | 4 |
| em_dipole_density_from_delta | dipole_density_from_delta | em | 7 |
| em_electric_dipole_energy | electric_dipole_energy | em | 10 |
| em_faraday_residual | faraday_residual | em | 7 |
| em_gauss_law_residual | gauss_law_residual | em | 15 |
| em_gauss_magnetism_residual | gauss_magnetism_residual | em | 10 |
| em_lorentz_force | lorentz_force | em | 8 |
| em_magnetic_dipole_energy | magnetic_dipole_energy | em | 7 |
| em_point_charge_density | point_charge_density | em | 8 |
| em_potential_energy_from_field_line_integral | potential_energy_from_field_line_integral | em | 5 |
| em_potential_from_charge_density | potential_from_charge_density | em | 10 |
| fluid_added_mass_sphere | added_mass_sphere | fluid | 2 |
| fluid_bond_number_fn | bond_number_fn | fluid | 6 |
| fluid_boundary_layer_transition | boundary_layer_transition | fluid | 7 |
| fluid_bulk_viscosity_compressible | bulk_viscosity_compressible | fluid | 4 |
| fluid_burgers_cole_hopf_spectral_evolve | burgers_cole_hopf_spectral_evolve | fluid | 2 |
| fluid_burgers_spectral_energy_slope | burgers_spectral_energy_slope | fluid | 2 |
| fluid_burgers_spectral_energy_spectrum_slope | burgers_spectral_energy_spectrum_slope | fluid | 2 |
| fluid_capillary_number_fn | capillary_number_fn | fluid | 5 |
| fluid_circulation_definition | circulation_definition | fluid | 15 |
| fluid_continuity_incompressible_fn | continuity_incompressible_fn | fluid | 11 |
| fluid_critical_depth_open_channel | critical_depth_open_channel | fluid | 10 |
| fluid_drag_on_flat_plate | drag_on_flat_plate | fluid | 6 |
| fluid_drag_sphere_stokes | drag_sphere_stokes | fluid | 9 |
| fluid_eady_baroclinic_growth_eig | eady_baroclinic_growth_eig | fluid | 5 |
| fluid_film_reynolds_number | film_reynolds_number | fluid | 6 |
| fluid_flow_rate_from_velocity | flow_rate_from_velocity | fluid | 17 |
| fluid_froude_similarity_fn | froude_similarity_fn | fluid | 8 |
| fluid_hele_shaw | hele_shaw | fluid | 3 |
| fluid_hele_shaw_flow | hele_shaw_flow | fluid | 6 |
| fluid_hydraulic_jump_depth | hydraulic_jump_depth | fluid | 6 |
| fluid_kinematic_viscosity | kinematic_viscosity | fluid | 8 |
| fluid_kinematic_viscosity_fn | kinematic_viscosity_fn | fluid | 3 |
| fluid_magnus_force | magnus_force | fluid | 6 |
| fluid_mass_conservation_incompressible | mass_conservation_incompressible | fluid | 11 |
| fluid_navier_stokes_energy_spectrum_fft | navier_stokes_energy_spectrum_fft | fluid | 11 |
| fluid_pipe_network_continuity | pipe_network_continuity | fluid | 6 |
| fluid_poiseuille_wall_shear | poiseuille_wall_shear | fluid | 8 |
| fluid_pressure_coefficient_stagnation | pressure_coefficient_stagnation | fluid | 12 |
| fluid_pressure_drop_laminar_pipe | pressure_drop_laminar_pipe | fluid | 10 |
| fluid_rayleigh_number_thermal | rayleigh_number_thermal | fluid | 6 |
| fluid_reynolds_pipe_transition | reynolds_pipe_transition | fluid | 10 |
| fluid_sabra_shell_model_spectrum_slope | sabra_shell_model_spectrum_slope | fluid | 7 |
| fluid_saffman_lift | saffman_lift | fluid | 3 |
| fluid_separation_pressure_gradient | separation_pressure_gradient | fluid | 4 |
| fluid_settling_stokes_regime | settling_stokes_regime | fluid | 7 |
| fluid_specific_speed | specific_speed | fluid | 2 |
| fluid_specific_speed_pump | specific_speed_pump | fluid | 4 |
| fluid_stagnation_pressure | stagnation_pressure | fluid | 12 |
| fluid_stagnation_pressure_fn | stagnation_pressure_fn | fluid | 6 |
| fluid_torricelli | torricelli | fluid | 8 |
| fluid_total_head_fn | total_head_fn | fluid | 8 |
| fluid_turbulence_structure_function_exponents | turbulence_structure_function_exponents | fluid | 7 |
| fluid_turbulent_cascade_rate | turbulent_cascade_rate | fluid | 12 |
| fluid_turbulent_intensity | turbulent_intensity | fluid | 9 |
| fluid_velocity_potential | velocity_potential | fluid | 11 |
| fluid_venturi_meter | venturi_meter | fluid | 8 |
| fluid_vorticity_2d | vorticity_2d | fluid | 7 |
| fluid_vorticity_definition | vorticity_definition | fluid | 4 |
| fluid_wake_law | wake_law | fluid | 6 |
| fluid_weir_rect | weir_rect | fluid | 7 |
| gr_binary_pulsar_periastron_advance | binary_pulsar_periastron_advance | gr | 7 |
| gr_blackhole_specific_heat_hawking_luminosity | blackhole_specific_heat_hawking_luminosity | gr | 8 |
| gr_bondi_mass_loss | bondi_mass_loss | gr | 7 |
| gr_brans_dicke_omega_limit | brans_dicke_omega_limit | gr | 5 |
| gr_bssn_conformal_connection | bssn_conformal_connection | gr | 12 |
| gr_cosmic_censorship_weak | cosmic_censorship_weak | gr | 2 |
| gr_curvature_invariants_from_metric | curvature_invariants_from_metric | gr | 11 |
| gr_eddington_finkelstein_r | eddington_finkelstein_r | gr | 5 |
| gr_einstein_tensor_at_point | einstein_tensor_at_point | gr | 12 |
| gr_flrw_einstein_tensor_friedmann | flrw_einstein_tensor_friedmann | gr | 5 |
| gr_frame_dragging_rate | frame_dragging_rate | gr | 6 |
| gr_geodesic_circular_velocity | geodesic_circular_velocity | gr | 11 |
| gr_geodesic_deviation | geodesic_deviation | gr | 12 |
| gr_geodesic_orbit_precession | geodesic_orbit_precession | gr | 11 |
| gr_gravitational_wave_polarizations | gravitational_wave_polarizations | gr | 4 |
| gr_graviton_mass_bound | graviton_mass_bound | gr | 4 |
| gr_gw_chirp_from_freq | gw_chirp_from_freq | gr | 12 |
| gr_gw_luminosity_distance_from_strain | gw_luminosity_distance_from_strain | gr | 3 |
| gr_hawking_evaporation_mass | hawking_evaporation_mass | gr | 8 |
| gr_israel_junction | israel_junction | gr | 1 |
| gr_kerr_area | kerr_area | gr | 15 |
| gr_kerr_geodesic_nodal_precession | kerr_geodesic_nodal_precession | gr | 7 |
| gr_kerr_horizon_radius | kerr_horizon_radius | gr | 16 |
| gr_kerr_isco_radius | kerr_isco_radius | gr | 10 |
| gr_kerr_kretschmann_numeric | kerr_kretschmann_numeric | gr | 8 |
| gr_kerr_kretschmann_scalar | kerr_kretschmann_scalar | gr | 7 |
| gr_kerr_maximum_efficiency | kerr_maximum_efficiency | gr | 7 |
| gr_kerr_temperature | kerr_temperature | gr | 8 |
| gr_kretschmann_invariant_at_point | kretschmann_invariant_at_point | gr | 8 |
| gr_lens_magnification_sis | lens_magnification_sis | gr | 8 |
| gr_momentum_constraint_violation | momentum_constraint_violation | gr | 12 |
| gr_numerical_courant | numerical_courant | gr | 12 |
| gr_penrose_diagram_compactification | penrose_diagram_compactification | gr | 2 |
| gr_penrose_efficiency_max | penrose_efficiency_max | gr | 7 |
| gr_perihelion_precession_binet_ode | perihelion_precession_binet_ode | gr | 11 |
| gr_perihelion_precession_geodesic_ode | perihelion_precession_geodesic_ode | gr | 11 |
| gr_photon_orbit_impact | photon_orbit_impact | gr | 6 |
| gr_ppn_shapiro_delay | ppn_shapiro_delay | gr | 8 |
| gr_schwarzschild_isco_energy | schwarzschild_isco_energy | gr | 17 |
| gr_schwarzschild_kretschmann_tensor | schwarzschild_kretschmann_tensor | gr | 9 |
| gr_stress_energy_em | stress_energy_em | gr | 0 |
| gr_surface_area_schwarzschild | surface_area_schwarzschild | gr | 10 |
| gr_weak_lensing_convergence_power | weak_lensing_convergence_power | gr | 3 |
| gw_inspiral_frequency | inspiral_frequency | gw | 13 |
| gw_inspiral_frequency_domain_waveform | inspiral_frequency_domain_waveform | gw | 13 |
| gw_inspiral_matched_filter_snr | inspiral_matched_filter_snr | gw | 13 |
| gw_inspiral_time_to_merger | inspiral_time_to_merger | gw | 7 |
| gw_inspiral_waveform | inspiral_waveform | gw | 12 |
| gw_petersformula_orbital_decay | petersformula_orbital_decay | gw | 7 |
| gw_ringdown_damping_time | ringdown_damping_time | gw | 5 |
| gw_ringdown_frequency | ringdown_frequency | gw | 5 |
| gw_strain_from_quadrupole | strain_from_quadrupole | gw | 11 |
| he_baryon_number_conservation | baryon_number_conservation | he | 6 |
| he_bethe_bloch_approx | bethe_bloch_approx | he | 4 |
| he_binding_energy_per_nucleon_fn | binding_energy_per_nucleon_fn | he | 9 |
| he_calorimeter_resolution_fn | calorimeter_resolution_fn | he | 9 |
| he_center_of_mass_energy_formula | center_of_mass_energy_formula | he | 4 |
| he_cherenkov_angle_fn | cherenkov_angle_fn | he | 3 |
| he_cherenkov_threshold_fn | cherenkov_threshold_fn | he | 3 |
| he_cms_energy_collider_fn | cms_energy_collider_fn | he | 4 |
| he_cross_section_to_events | cross_section_to_events | he | 4 |
| he_decay_constant_fn | decay_constant_fn | he | 6 |
| he_em_shower_max_fn | em_shower_max_fn | he | 9 |
| he_four_factor_fn | four_factor_fn | he | 4 |
| he_higgs_mass_fn | higgs_mass_fn | he | 5 |
| he_isospin_symmetry | isospin_symmetry | he | 9 |
| he_lepton_number_conservation | lepton_number_conservation | he | 5 |
| he_luminosity_fn | luminosity_fn | he | 4 |
| he_mandelstam_t | mandelstam_t | he | 8 |
| he_moliere_radius_fn | moliere_radius_fn | he | 9 |
| he_nuclear_radius_fn | nuclear_radius_fn | he | 9 |
| he_parity_of_particle | parity_of_particle | he | 4 |
| he_qcd_alpha_s_fn | qcd_alpha_s_fn | he | 10 |
| he_radiation_length_fn | radiation_length_fn | he | 9 |
| he_specific_activity_fn | specific_activity_fn | he | 7 |
| he_strangeness_conservation | strangeness_conservation | he | 5 |
| he_w_z_mass_ratio | w_z_mass_ratio | he | 7 |
| laser_beam_divergence | beam_divergence | laser | 5 |
| laser_beam_quality_m2 | beam_quality_m2 | laser | 6 |
| laser_cavity_mode_spacing | cavity_mode_spacing | laser | 9 |
| laser_cavity_round_trip_time | cavity_round_trip_time | laser | 9 |
| laser_gain_threshold | gain_threshold | laser | 13 |
| med_absorbed_dose_definition | absorbed_dose_definition | med | 8 |
| med_carbon_ion_rbe | carbon_ion_rbe | med | 9 |
| med_compton_scatter_angle_energy | compton_scatter_angle_energy | med | 6 |
| med_ct_contrast_to_noise | ct_contrast_to_noise | med | 4 |
| med_ct_noise_formula | ct_noise_formula | med | 7 |
| med_dose_area_product | dose_area_product | med | 5 |
| med_dose_rate_effect_factor | dose_rate_effect_factor | med | 16 |
| med_dose_volume_histogram | dose_volume_histogram | med | 8 |
| med_effective_dose_fn | effective_dose_fn | med | 10 |
| med_electron_beam_d80 | electron_beam_d80 | med | 4 |
| med_electron_beam_energies | electron_beam_energies | med | 7 |
| med_electron_beam_practical_range | electron_beam_practical_range | med | 5 |
| med_eqd2_fn | eqd2_fn | med | 9 |
| med_equivalent_dose_fn | equivalent_dose_fn | med | 8 |
| med_gamma_camera_sensitivity | gamma_camera_sensitivity | med | 6 |
| med_hvl_fn | hvl_fn | med | 7 |
| med_inverse_square_correction | inverse_square_correction | med | 20 |
| med_isodose_definition | isodose_definition | med | 14 |
| med_larmor_fn | larmor_fn | med | 6 |
| med_linac_photon_energies | linac_photon_energies | med | 4 |
| med_lq_survival_fn | lq_survival_fn | med | 9 |
| med_mri_gradient_echo_signal | mri_gradient_echo_signal | med | 6 |
| med_mri_snr_voxel | mri_snr_voxel | med | 2 |
| med_pair_production_energy_split | pair_production_energy_split | med | 8 |
| med_pet_sensitivity | pet_sensitivity | med | 3 |
| med_photon_beam_quality_tpr | photon_beam_quality_tpr | med | 21 |
| med_proton_rbe | proton_rbe | med | 9 |
| med_radiation_weighting_factors | radiation_weighting_factors | med | 7 |
| med_scatter_air_ratio | scatter_air_ratio | med | 11 |
| med_tissue_weighting_factors | tissue_weighting_factors | med | 14 |
| med_wedge_angle_from_profile | wedge_angle_from_profile | med | 11 |
| mhd_alfven_transit_fn | alfven_transit_fn | mhd | 5 |
| mhd_alfven_transit_time | alfven_transit_time | mhd | 5 |
| mhd_alfven_wave_frequency | alfven_wave_frequency | mhd | 10 |
| mhd_anomalous_resistivity_estimate | anomalous_resistivity_estimate | mhd | 8 |
| mhd_beta_limit_tokamak | beta_limit_tokamak | mhd | 10 |
| mhd_braginskii_viscosity_parallel | braginskii_viscosity_parallel | mhd | 5 |
| mhd_cfl_mhd | cfl_mhd | mhd | 5 |
| mhd_current_from_curl | current_from_curl | mhd | 7 |
| mhd_electron_cyclotron_heating | electron_cyclotron_heating | mhd | 1 |
| mhd_elsasser_energy | elsasser_energy | mhd | 3 |
| mhd_force_free_field | force_free_field | mhd | 5 |
| mhd_frozen_flux_theorem | frozen_flux_theorem | mhd | 5 |
| mhd_gj_fn | gj_fn | mhd | 2 |
| mhd_grad_shafranov_simplified | grad_shafranov_simplified | mhd | 6 |
| mhd_grad_shafranov_solovev_solve | grad_shafranov_solovev_solve | mhd | 5 |
| mhd_greenwald_density_fn | greenwald_density_fn | mhd | 10 |
| mhd_induction_equation_ideal | induction_equation_ideal | mhd | 5 |
| mhd_induction_resistive | induction_resistive | mhd | 5 |
| mhd_ion_cyclotron_heating | ion_cyclotron_heating | mhd | 1 |
| mhd_jxb_force | jxb_force | mhd | 7 |
| mhd_kink_stable | kink_stable | mhd | 8 |
| mhd_magnetic_diffusion_time | magnetic_diffusion_time | mhd | 5 |
| mhd_magnetic_energy_fn | magnetic_energy_fn | mhd | 9 |
| mhd_magnetic_flux_fn | magnetic_flux_fn | mhd | 2 |
| mhd_magnetic_island_o_point_width | magnetic_island_o_point_width | mhd | 5 |
| mhd_mri_wavelength | mri_wavelength | mhd | 3 |
| mhd_plasma_confinement_time | plasma_confinement_time | mhd | 3 |
| mhd_rankine_hugoniot_normal_B | rankine_hugoniot_normal_B | mhd | 4 |
| mhd_reconnection_E | reconnection_E | mhd | 8 |
| mhd_resistive_mhd_timescale | resistive_mhd_timescale | mhd | 5 |
| mhd_resistive_timescale | resistive_timescale | mhd | 5 |
| mhd_safety_factor_fn | safety_factor_fn | mhd | 12 |
| mhd_sp_sheet_thickness | sp_sheet_thickness | mhd | 8 |
| mhd_spindown_fn | spindown_fn | mhd | 3 |
| mhd_wave_alfven_damping_resistive | wave_alfven_damping_resistive | mhd | 7 |
| mhd_wave_alfven_damping_viscous | wave_alfven_damping_viscous | mhd | 5 |
| other_beta_function_euler | beta_function_euler | other | 2 |
| other_character_orthogonality | character_orthogonality | other | 4 |
| other_christoffel_from_metric | christoffel_from_metric | other | 2 |
| other_delta_function_sifting | delta_function_sifting | other | 2 |
| other_divergence_theorem | divergence_theorem | other | 4 |
| other_dna_persistence | dna_persistence | other | 8 |
| other_exterior_derivative_1form | exterior_derivative_1form | other | 2 |
| other_fourier_convolution | fourier_convolution | other | 4 |
| other_fresnel_integral_c | fresnel_integral_c | other | 2 |
| other_fresnel_integral_s | fresnel_integral_s | other | 2 |
| other_green_function_heat_1d | green_function_heat_1d | other | 6 |
| other_green_function_wave_3d | green_function_wave_3d | other | 4 |
| other_heaviside_step | heaviside_step | other | 2 |
| other_laplace_transform_step | laplace_transform_step | other | 6 |
| other_laplacian_spherical | laplacian_spherical | other | 2 |
| other_lie_algebra_su2_structure_constants | lie_algebra_su2_structure_constants | other | 7 |
| other_lie_bracket_so3 | lie_bracket_so3 | other | 6 |
| other_logistic_fn | logistic_fn | other | 13 |
| other_lorenz_fn | lorenz_fn | other | 9 |
| other_lotka_volterra_fn | lotka_volterra_fn | other | 3 |
| other_metric_determinant_spherical | metric_determinant_spherical | other | 2 |
| other_michaelis_menten_fn | michaelis_menten_fn | other | 3 |
| other_peter_weyl_completeness | peter_weyl_completeness | other | 3 |
| other_schur_lemma | schur_lemma | other | 3 |
| other_separation_of_variables_eigenvalue | separation_of_variables_eigenvalue | other | 6 |
| other_sir_basic_R0 | sir_basic_R0 | other | 3 |
| other_stokes_theorem_integral | stokes_theorem_integral | other | 4 |
| other_wigner_3j_symbol | wigner_3j_symbol | other | 4 |
| other_wigner_6j_symbol | wigner_6j_symbol | other | 3 |
| other_young_tableaux_dim_su3 | young_tableaux_dim_su3 | other | 6 |
| qcd_alpha_s_flavor_threshold_running | alpha_s_flavor_threshold_running | qcd | 10 |
| qcd_alpha_s_three_loop_rg_ode | alpha_s_three_loop_rg_ode | qcd | 10 |
| qcd_alpha_s_two_loop_ode | alpha_s_two_loop_ode | qcd | 10 |
| qcd_banks_zaks_fixed_point | banks_zaks_fixed_point | qcd | 3 |
| qcd_lambda_msbar_2loop_rootfind | lambda_msbar_2loop_rootfind | qcd | 5 |
| qcd_lambda_msbar_two_loop | lambda_msbar_two_loop | qcd | 5 |
| qcd_lambda_qcd_from_rg_ode | lambda_qcd_from_rg_ode | qcd | 13 |
| qcd_wilson_loop_string_tension_lattice | wilson_loop_string_tension_lattice | qcd | 3 |
| qed_g2_two_loop_coefficient | g2_two_loop_coefficient | qed | 3 |
| qed_klein_nishina_total_cross_section | klein_nishina_total_cross_section | qed | 3 |
| qed_passarino_veltman_b0 | passarino_veltman_b0 | qed | 7 |
| qed_vacuum_polarization_oneloop | vacuum_polarization_oneloop | qed | 12 |
| qed_vacuum_polarization_pi_complex | vacuum_polarization_pi_complex | qed | 9 |
| qed_vacuum_polarization_scalar_dimreg | vacuum_polarization_scalar_dimreg | qed | 15 |
| qft_dimreg_bubble_epsilon_expansion | dimreg_bubble_epsilon_expansion | qft | 7 |
| qft_scalar_bubble_b0_finite | scalar_bubble_b0_finite | qft | 7 |
| qft_scalar_vacuum_polarization_finite | scalar_vacuum_polarization_finite | qft | 9 |
| qft_sunset_master_integral | sunset_master_integral | qft | 5 |
| qft_sunset_selfenergy_feynman | sunset_selfenergy_feynman | qft | 5 |
| qft_sunset_two_loop_d2_external_momentum | sunset_two_loop_d2_external_momentum | qft | 5 |
| qft_sunset_two_loop_d2_zero_momentum | sunset_two_loop_d2_zero_momentum | qft | 6 |
| qft_sunset_twoloop_equalmass | sunset_twoloop_equalmass | qft | 5 |
| qft_vacuum_polarization_pi_finite | vacuum_polarization_pi_finite | qft | 8 |
| qm_angular_momentum_addition_j_range | angular_momentum_addition_j_range | qm | 11 |
| qm_antibunching_criterion | antibunching_criterion | qm | 4 |
| qm_balmer_series | balmer_series | qm | 10 |
| qm_bell_inequality_chsh | bell_inequality_chsh | qm | 4 |
| qm_coherent_state_displacement | coherent_state_displacement | qm | 6 |
| qm_commutator | commutator | qm | 14 |
| qm_completeness_relation | completeness_relation | qm | 2 |
| qm_controlled_u_gate | controlled_u_gate | qm | 10 |
| qm_decoherence_t1_t2 | decoherence_t1_t2 | qm | 7 |
| qm_density_matrix_thermal | density_matrix_thermal | qm | 7 |
| qm_dephasing_channel_rho | dephasing_channel_rho | qm | 7 |
| qm_dressed_states_energy | dressed_states_energy | qm | 11 |
| qm_ehrenfest_rate | ehrenfest_rate | qm | 13 |
| qm_electron_spin_magnetic_moment | electron_spin_magnetic_moment | qm | 16 |
| qm_entanglement_witness | entanglement_witness | qm | 6 |
| qm_expectation_position_well | expectation_position_well | qm | 6 |
| qm_expectation_value | expectation_value | qm | 7 |
| qm_expectation_x_squared_well | expectation_x_squared_well | qm | 6 |
| qm_free_particle_dispersion | free_particle_dispersion | qm | 9 |
| qm_heisenberg_equation_of_motion | heisenberg_equation_of_motion | qm | 12 |
| qm_heisenberg_operator_evolution | heisenberg_operator_evolution | qm | 7 |
| qm_hydrogen_radial_probability_max | hydrogen_radial_probability_max | qm | 5 |
| qm_hydrogen_transition_wavelength | hydrogen_transition_wavelength | qm | 11 |
| qm_hyperfine_hydrogen_ground | hyperfine_hydrogen_ground | qm | 3 |
| qm_larmor_spin_precession | larmor_spin_precession | qm | 6 |
| qm_lyman_series | lyman_series | qm | 10 |
| qm_no_signaling_theorem | no_signaling_theorem | qm | 4 |
| qm_number_operator | number_operator | qm | 11 |
| qm_optical_bloch_steady_state_inversion | optical_bloch_steady_state_inversion | qm | 5 |
| qm_orbital_degeneracy | orbital_degeneracy | qm | 9 |
| qm_photoelectric_threshold_frequency | photoelectric_threshold_frequency | qm | 3 |
| qm_position_momentum_commutator | position_momentum_commutator | qm | 5 |
| qm_potential_anharmonic_quartic | potential_anharmonic_quartic | qm | 14 |
| qm_potential_double_well | potential_double_well | qm | 10 |
| qm_potential_finite_square_well | potential_finite_square_well | qm | 15 |
| qm_potential_harmonic | potential_harmonic | qm | 18 |
| qm_potential_poschl_teller | potential_poschl_teller | qm | 8 |
| qm_potential_softened_coulomb | potential_softened_coulomb | qm | 11 |
| qm_potential_triangular | potential_triangular | qm | 14 |
| qm_potential_yukawa | potential_yukawa | qm | 16 |
| qm_quantum_error_correction_distance | quantum_error_correction_distance | qm | 4 |
| qm_quantum_fourier_transform_circuit | quantum_fourier_transform_circuit | qm | 4 |
| qm_quantum_key_rate_decoy | quantum_key_rate_decoy | qm | 3 |
| qm_quantum_teleportation_protocol | quantum_teleportation_protocol | qm | 5 |
| qm_quantum_volume | quantum_volume | qm | 0 |
| qm_quantum_zeno_survival | quantum_zeno_survival | qm | 2 |
| qm_reduced_matrix_element_dipole | reduced_matrix_element_dipole | qm | 9 |
| qm_reflection_coefficient_step | reflection_coefficient_step | qm | 7 |
| qm_schrodinger_1d_fd_eigensolver | schrodinger_1d_fd_eigensolver | qm | 9 |
| qm_schrodinger_numerov_eigenstate | schrodinger_numerov_eigenstate | qm | 11 |
| qm_schrodinger_rk4_shoot | schrodinger_rk4_shoot | qm | 7 |
| qm_schrodinger_td_crank_nicolson | schrodinger_td_crank_nicolson | qm | 10 |
| qm_schrodinger_td_split_step | schrodinger_td_split_step | qm | 10 |
| qm_selection_rule_magnetic | selection_rule_magnetic | qm | 6 |
| qm_spin_half_zeeman_hamiltonian | spin_half_zeeman_hamiltonian | qm | 9 |
| qm_spin_one_matrices | spin_one_matrices | qm | 8 |
| qm_spin_orbit_coupling_hydrogen | spin_orbit_coupling_hydrogen | qm | 8 |
| qm_squeezed_vacuum_mean_photon | squeezed_vacuum_mean_photon | qm | 4 |
| qm_stern_gerlach_force | stern_gerlach_force | qm | 5 |
| qm_superdense_coding_protocol | superdense_coding_protocol | qm | 5 |
| qm_superradiance_threshold | superradiance_threshold | qm | 6 |
| qm_surface_code_threshold | surface_code_threshold | qm | 4 |
| qm_tensor_operator_rank | tensor_operator_rank | qm | 8 |
| qm_thermal_photon_number | thermal_photon_number | qm | 3 |
| qm_transmission_coefficient_step | transmission_coefficient_step | qm | 9 |
| qm_wave_packet_group_velocity | wave_packet_group_velocity | qm | 7 |
| qm_wavepacket_gaussian | wavepacket_gaussian | qm | 14 |
| qm_wigner_d_matrix_half | wigner_d_matrix_half | qm | 14 |
| qm_wkb_bound_state_count | wkb_bound_state_count | qm | 10 |
| qm_zeeman_anomalous_splitting | zeeman_anomalous_splitting | qm | 5 |
| sm_anharmonic_partition_phasespace | anharmonic_partition_phasespace | sm | 4 |
| sm_bjerrum_fn | bjerrum_fn | sm | 4 |
| sm_boltzmann_h_theorem | boltzmann_h_theorem | sm | 3 |
| sm_bose_einstein_specific_heat_above_tc | bose_einstein_specific_heat_above_tc | sm | 6 |
| sm_critical_micelle_concentration_typical | critical_micelle_concentration_typical | sm | 4 |
| sm_critical_opalescence | critical_opalescence | sm | 6 |
| sm_deborah_fn | deborah_fn | sm | 5 |
| sm_debye_length_fn | debye_length_fn | sm | 14 |
| sm_edwards_anderson_energy | edwards_anderson_energy | sm | 10 |
| sm_edwards_anderson_order_parameter | edwards_anderson_order_parameter | sm | 12 |
| sm_einstein_solid_energy | einstein_solid_energy | sm | 4 |
| sm_entropy_production_minimum | entropy_production_minimum | sm | 5 |
| sm_fermi_energy_1d | fermi_energy_1d | sm | 2 |
| sm_fermi_energy_2d | fermi_energy_2d | sm | 3 |
| sm_fjc_end_to_end | fjc_end_to_end | sm | 9 |
| sm_fjc_rg | fjc_rg | sm | 9 |
| sm_flory_exponent | flory_exponent | sm | 11 |
| sm_flory_huggins_chi_critical | flory_huggins_chi_critical | sm | 3 |
| sm_fluctuation_dissipation_classical | fluctuation_dissipation_classical | sm | 5 |
| sm_free_energy_qho | free_energy_qho | sm | 4 |
| sm_gel_modulus | gel_modulus | sm | 7 |
| sm_hamaker_constant_water | hamaker_constant_water | sm | 5 |
| sm_hard_sphere_freezing | hard_sphere_freezing | sm | 3 |
| sm_helfrich_fn | helfrich_fn | sm | 6 |
| sm_ising_critical_exponent_2d_exact | ising_critical_exponent_2d_exact | sm | 10 |
| sm_lower_critical_dimension_ising | lower_critical_dimension_ising | sm | 7 |
| sm_onsager_coefficient_symmetry | onsager_coefficient_symmetry | sm | 5 |
| sm_osmotic_pressure_dilute | osmotic_pressure_dilute | sm | 5 |
| sm_partition_harmonic | partition_harmonic | sm | 4 |
| sm_peclet_active | peclet_active | sm | 7 |
| sm_percolation_exponents_2d | percolation_exponents_2d | sm | 8 |
| sm_persistence_length_actin | persistence_length_actin | sm | 5 |
| sm_persistence_length_microtubule | persistence_length_microtubule | sm | 5 |
| sm_plaquette_frustration | plaquette_frustration | sm | 8 |
| sm_random_bond_matrix_sk | random_bond_matrix_sk | sm | 11 |
| sm_random_close_packing | random_close_packing | sm | 3 |
| sm_random_walk_diffusion_relation | random_walk_diffusion_relation | sm | 4 |
| sm_reptation_fn | reptation_fn | sm | 6 |
| sm_rg_relevant_irrelevant | rg_relevant_irrelevant | sm | 6 |
| sm_rouse_time_fn | rouse_time_fn | sm | 9 |
| sm_rubber_shear_modulus | rubber_shear_modulus | sm | 4 |
| sm_sherrington_kirkpatrick_energy | sherrington_kirkpatrick_energy | sm | 11 |
| sm_sk_freezing_temperature | sk_freezing_temperature | sm | 10 |
| sm_sk_metropolis | sk_metropolis | sm | 13 |
| sm_spin_glass_susceptibility | spin_glass_susceptibility | sm | 9 |
| sm_spreading_coeff | spreading_coeff | sm | 3 |
| sm_stokes_einstein_fn | stokes_einstein_fn | sm | 14 |
| sm_upper_critical_dimension_ising | upper_critical_dimension_ising | sm | 4 |
| sm_weissenberg_fn | weissenberg_fn | sm | 5 |
| sm_young_dupre_adhesion | young_dupre_adhesion | sm | 6 |
| soft_matter_anchoring_extrapolation_length | anchoring_extrapolation_length | soft_matter | 4 |
| soft_matter_colloidal_crystal_fcc_spacing | colloidal_crystal_fcc_spacing | soft_matter | 3 |
| soft_matter_colloidal_glass_transition | colloidal_glass_transition | soft_matter | 6 |
| soft_matter_debye_huckel_potential | debye_huckel_potential | soft_matter | 14 |
| soft_matter_electrophoretic_mobility_huckel | electrophoretic_mobility_huckel | soft_matter | 4 |
| soft_matter_maier_saupe_nematic_ordering | maier_saupe_nematic_ordering | soft_matter | 3 |
| soft_matter_optical_trapping_stiffness_gradient | optical_trapping_stiffness_gradient | soft_matter | 3 |
| soft_matter_steric_repulsion | steric_repulsion | soft_matter | 9 |
| soft_matter_stokes_drag_correction_wall | stokes_drag_correction_wall | soft_matter | 4 |
| soft_matter_vesicle_osmotic_swelling | vesicle_osmotic_swelling | soft_matter | 2 |
| soft_matter_zeta_potential_definition | zeta_potential_definition | soft_matter | 4 |
| stat_mech_adiabatic_compressibility | adiabatic_compressibility | stat_mech | 3 |
| stat_mech_chapman_enskog_fn | chapman_enskog_fn | stat_mech | 5 |
| stat_mech_chemical_potential_ideal_fermi | chemical_potential_ideal_fermi | stat_mech | 5 |
| stat_mech_correlation_length_from_ornstein | correlation_length_from_ornstein | stat_mech | 6 |
| stat_mech_entropy_microcanonical | entropy_microcanonical | stat_mech | 4 |
| stat_mech_entropy_mixing_ideal_gas | entropy_mixing_ideal_gas | stat_mech | 4 |
| stat_mech_equipartition_fn | equipartition_fn | stat_mech | 1 |
| stat_mech_heat_capacity_two_level | heat_capacity_two_level | stat_mech | 3 |
| stat_mech_helmholtz_ig | helmholtz_ig | stat_mech | 4 |
| stat_mech_ideal_bose_pressure | ideal_bose_pressure | stat_mech | 6 |
| stat_mech_ising_1d_correlation | ising_1d_correlation | stat_mech | 1 |
| stat_mech_isothermal_compressibility | isothermal_compressibility | stat_mech | 3 |
| stat_mech_k_core_decomposition_threshold | k_core_decomposition_threshold | stat_mech | 1 |
| stat_mech_landau_free_energy_6th_order | landau_free_energy_6th_order | stat_mech | 2 |
| stat_mech_mb_energy_fn | mb_energy_fn | stat_mech | 3 |
| stat_mech_mean_field_equation_state | mean_field_equation_state | stat_mech | 6 |
| stat_mech_mf_tc_fn | mf_tc_fn | stat_mech | 6 |
| stat_mech_neutron_degeneracy_P | neutron_degeneracy_P | stat_mech | 3 |
| stat_mech_pressure_kinetic | pressure_kinetic | stat_mech | 4 |
| stat_mech_replica_trick | replica_trick | stat_mech | 8 |
| stat_mech_sackur_tetrode_fn | sackur_tetrode_fn | stat_mech | 4 |
| stat_mech_schottky_peak_temp | schottky_peak_temp | stat_mech | 4 |
| stat_mech_slowing_fn | slowing_fn | stat_mech | 6 |
| stat_mech_sound_velocity_from_compressibility | sound_velocity_from_compressibility | stat_mech | 3 |
| stat_mech_susceptibility_from_correlation | susceptibility_from_correlation | stat_mech | 6 |
| stat_mech_thermal_wavelength_fn | thermal_wavelength_fn | stat_mech | 3 |
| stat_mech_universality_class | universality_class | stat_mech | 7 |

## Machine-readable record

`prefix_removal_audit.csv` (this folder; git-ignored by `*.csv`, force-added) lists all 662 prefixed functions with action (REMOVED/KEPT), old→new name, category, confidence, and reason.