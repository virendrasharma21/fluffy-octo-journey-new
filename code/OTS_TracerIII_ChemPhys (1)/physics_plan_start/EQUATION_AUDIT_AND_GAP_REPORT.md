# Physics Equation File — Audit & Gap Report

**File:** `data/File/physics_functions_01-06-2026.py`
**Date:** 2026-06-02
**Reviewer:** 16 parallel domain-expert (PhD-level) audits + numeric verification

---

## 1. Summary

| Metric | Before | After |
|---|---|---|
| Functions | 2,694 | **2,846** (2,711 audited + 135 gap-fill, appended 2026-06-02) |
| Structural issues (missing docstring fields) | 0 | **0** |
| NumPy 2.x / SciPy 1.17 compatibility bugs | 16 | **0** |
| Physics correctness errors | 18 (found) | **0** (all fixed + verified) |
| Dangling `y_as_x` references | 46 | **0** |
| Executable with scalar inputs | 2,511 | 2,563 (rest legitimately need arrays) |

The file was already very healthy (≈0.6% genuine error rate). All identified issues are now fixed and numerically spot-checked. The file meets the plan's count target (~2,730) and exceeds the post-dedup target (2,400–2,500).

**Update 2026-06-02 — gap closed:** the ~134 "representative" equations from §5 have been implemented (135 functions, including `phonon_mean_free_path` added to resolve a dangling reference). Each was generated per-domain with mandatory numerical self-verification, expert-reviewed, and appended to the master file via `physics_plan_start/_gen/` → `_append_and_validate.py`. Final master: **2,846 functions, 0 structural issues, 0 dangling `y_as_x`, 0 duplicate names, imports cleanly** (verified by `_validate_master.py`). See §5.

---

## 2. Compatibility bugs fixed (NumPy 2.x / SciPy 1.17)

- **`np.trapz` → `np.trapezoid`** (20 call sites) — `np.trapz` was removed in NumPy 2.0. A back-compat shim was added.
- **`scipy.special.sph_harm` → `sph_harm_y`** (1 site) — removed in SciPy 1.17; corrected for the swapped `(n,m,θ,φ)` argument/angle convention. A back-compat shim was added.

## 3. Physics correctness errors fixed (18) — all numerically verified

| # | Function | Error | Fix |
|---|---|---|---|
| 1 | `sommerfeld_electronic_heat_capacity` | coeff π²/3 with density n (g(E_F)=3n/2E_F) → 2/3 too small | π²/2 |
| 2 | `variational_helium_energy` | double-negative gave **+77.5 eV** | −77.49 eV |
| 3 | `oscillator_strength` | missing /e² (d_fi is dipole moment, C·m) | ÷ e² |
| 4 | `muon_lifetime_from_fermi` | SI bridging dimensionally broken (~10⁻¹⁰⁹ s) | natural units → 2.19 µs |
| 5 | `qcd_lambda_from_alpha` | exponent −2π/(b₀α_s) (wrong convention) | −1/(2b₀α_s) → 87 MeV |
| 6 | `vacuum_polarization_uehling` | α² (one α too many) | α |
| 7 | `normal_shock_entropy_jump` | missing 1/(γ−1) → Δs/c_v not Δs/R | ÷(γ−1) |
| 8 | `photon_gas_entropy` | used pressure coeff π²/45 | energy coeff π²/15 |
| 9 | `stratonovich_correction` | sign (Itô = Strat **+** ½gg′) | +½gg′ |
| 10 | `ostwald_ripening_rate` | LSW uses V_m² (dimensionally) | V_m² |
| 11 | `tube_diameter_entanglement` | √(k_BT/G) has units m^1.5 | (k_BT/G)^(1/3) |
| 12 | `micelle_aggregation_number_estimate` | code≠docstring (area vs volume) | volume-based (uses v_tail) |
| 13 | `kerr_newman_charge_limit` | Q* term off by G²/c⁴ (~5×10⁻⁵⁵) | Q²/(4πε₀GM²) |
| 14 | `mhd_anomalous_resistivity_estimate` | spurious extra m_e | ν/(ε₀ω_pe²) |
| 15 | `other_laplacian_spherical` | used f_rr in (2/r) term | added f_r param; f_rr+2f_r/r |
| 16 | `conformal_time_matter` | √a in denominator | 2√a/(H₀√Ω_m) |
| 17 | `transverse_comoving_distance_curved` | missing c/H₀ (D_H) factors | restored D_H |
| 18 | `mond_acceleration` | code≠docstring interpolation | a_N/(1+a₀/a_N) |

## 4. Dependency-graph repairs

- **30 `y_as_x` rename rules** applied (35 token replacements) — repointed references to the correct existing function names (e.g. `bohr_radius`→`bohr_radius_value`, `nuclear_binding_energy`→`semi_empirical_mass_formula`, `accretion_disk_temperature`→`shakura_sunyaev_temperature`).
- **17 referenced-but-missing equations implemented** (verified) — `angular_momentum_particle`, `torque_from_force`, `lorentz_force_magnitude`, `diffraction_peak_intensity`, `mean_free_path_electron`, `alpha_decay_lifetime_gamow`, `fusion_cross_section_parameterized`, `alfven_wave_dispersion`, `ising_model_monte_carlo`, `molecular_dynamics_step`, `soft_matter_colloidal_glass_transition`, `geodesic_equation_schwarzschild`, `age_of_universe_approx`, `lane_emden_equation`, `spherical_harmonics_real`, `fugacity_coefficient`, `solar_cell_iv`.

---

## 5. GAP — plan "representative" equations NOT implemented (~134)

The plan's per-domain tables list *representative* equations. Domain function **counts** already meet target, but these specific named equations had no implementation (the file covered an overlapping-but-different set).

**✅ RESOLVED 2026-06-02.** All equations in the table below are now implemented (135 functions total — the list plus `phonon_mean_free_path`), validated, and appended. Master file is now **2,846 functions**. The per-domain drafts live in `physics_plan_start/_gen/NN_domain.py`; each function carries an inline `# check:` numerical validation. The list below is retained as the record of what was added.

| Domain | Count | Missing equations |
|---|---|---|
| Condensed Matter | 13 | laue_condition, coordination_number, wigner_seitz_cell_volume, bravais_lattice_volume, interplanar_angle, atomic_form_factor, christoffel_equation_elastic, anharmonic_phonon_lifetime, two_phonon_density_of_states, squid_voltage, kondo_resistivity, hall_angle, residual_resistivity_ratio |
| Quantum | 6 | baker_campbell_hausdorff, zassenhaus_formula, wick_theorem, normal_ordering, lippmann_schwinger_equation, s_matrix_unitarity |
| Basic | 11 | euler_lagrange_equation, generalized_momentum, cyclic_coordinate_conservation, hamiltons_equations, hamilton_jacobi_equation, hamiltons_principle_action, canonical_transformation_generating_function, euler_angles_kinetic_energy, rigid_body_euler_equations, symmetric_top_precession, small_oscillation_matrix |
| Applied | 5 | spitzer_conductivity, classical_diffusion_collisional, plasma_dispersion_function, led_internal_quantum_efficiency, led_external_quantum_efficiency |
| High Energy & Particle | 12 | qcd_running_coupling_two_loop, moller_scattering_cross_section, bethe_heitler_bremsstrahlung, euler_heisenberg_photon_photon, delbruck_scattering_cross_section, electron_self_energy_one_loop, asymptotic_freedom_condition, constituent_quark_hadron_mass, meson_mass_gell_mann_okubo, viola_seaborg_alpha_halflife, beta_decay_spectrum_fermi, structure_function_sum_rule |
| Computational | 11 | metropolis_hastings_ratio, hamming_window, fft_cooley_tukey, adi_method, ftcs_scheme, l_bfgs, hohenberg_kohn_functional, pulay_force_correction, correlation_energy_lda, domain_wall_fermion_mass, iterative_refinement |
| Fluid Dynamics | 14 | brinkman_equation_porous, lighthill_acoustic_analogy, jet_noise_scaling, sonic_boom_overpressure, taylor_sedov_blast_wave, fanno_flow_friction, rayleigh_flow_heat_addition, turbulent_prandtl_number, eddy_diffusivity, damkohler_number, turbulent_flame_speed, drag_divergence_mach_number, radiation_view_factor_parallel_plates, stokes_kirchhoff_attenuation |
| Statistical Mechanics | 6 | multinomial_coefficient, gibbs_factor, lennard_jones_second_virial, law_of_corresponding_states, burnett_equations, zubarev_nonequilibrium_operator |
| Soft Matter | 19 | freely_rotating_chain, kratky_porod_wlc, leslie_ericksen_viscosity, miesowicz_viscosities, landau_de_gennes_free_energy, nematic_defect_core_energy, nematic_escape_radius, nematic_isotropic_transition_temperature, membrane_spontaneous_curvature, budding_transition, tubulation_force, self_propulsion_velocity_janus, run_and_tumble_msd, toner_tu_equations, active_nematic_defect_velocity, swimmer_flow_field, active_stress, zisman_critical_surface_tension, granular_segregation_brazil_nut |
| General Relativity | 7 | einstein_field_equation, kerr_metric, geodesic_equation, riemann_curvature_tensor, ricci_tensor, dominant_energy_condition, kerr_isco_retrograde |
| Cosmology | 6 | friedmann_acceleration_equation, curvature_density_parameter_omega_k, integrated_sachs_wolfe_effect, running_of_spectral_index, mukhanov_sasaki_equation, d_factor_decay |
| Magnetohydrodynamics | 0 | (complete) |
| Photonics & Laser | 9 | cross_phase_modulation, difference_frequency_generation, fiber_dispersion_slope, transfer_matrix_multilayer, photonic_crystal_bloch_dispersion, perfect_lens_pendry_condition, cloaking_shell_condition, metamaterial_effective_permittivity, ultrafast_spectral_phase_taylor |
| Medical Physics | 5 | tissue_phantom_ratio, mass_attenuation_coefficient, mass_energy_absorption_coefficient, spatial_pulse_length, use_factor_shielding |
| Astrophysics | 4 | bow_shock_standoff, maser_condition, photoionization_cross_section, plummer_model_potential |
| Other Physics | 6 | bessel_function_cylindrical, hankel_function, associated_legendre_function, laguerre_polynomial, hermite_polynomial, jacobi_elliptic_functions |

**Notably fundamental omissions** worth implementing if we proceed: Euler-Lagrange & Hamilton's equations, the Einstein field equation, Riemann/Ricci tensors, and the standard special functions (Bessel/Hankel/Legendre/Hermite/Laguerre).