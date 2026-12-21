# Corpus equation defects — grad audit

26 confirmed defects attributed to the equation library, across 18 functions.
**12 of them (46%) come from functions that failed more than once** —
fixing those first is the cheapest high-yield repair available.

| Function | Cases | Code | Fix at source |
| --- | ---: | --- | --- |
| `shape_anisotropy_energy`` | 6 | CORPUS-EQ | change the return to `0.5*mu_0*(N_b-N_a)*M_s**2*np.sin(theta)**2`, re-freeze every case built on it, and check the sibling `demagnetization_energy` (L2112) for the same inversion. |
| `hydrogen_radial_probability_max(n,` | 2 | CORPUS-EQ | in `hydrogen_radial_probability_max`, filter `cand` to genuine maxima before ranking — require `P(r)>0` and `P''(r)<0` (or evaluate P in mpmath / on the n−l lobe partition) — so a double root can never be returned; the same guard belongs on every extremum-finding corpus function. |
| `opo_threshold_pump_power(alpha_loss,` | 2 | CORPUS-EQ | correct the constant in `opo_threshold_pump_power` to `epsilon_0*c/(16*pi)` **and** make the docstring/return contract honest — either it is an absolute W value under a stated `A_eff = pi*w0^2/2` convention, or it is dimensionless and must never be exported with a unit. This single edit also fixes case_8496. |
| `zak_phase_ssh`` | 2 | CORPUS-EQ | fix the wrap in `zak_phase_ssh` to the documented half-open interval (map the -pi endpoint to +pi, e.g. `gamma = np.pi if np.isclose(abs(gamma), np.pi) else ((gamma+np.pi) % (2*np.pi) - np.pi)`) and, since the docstring already declares only \|gamma\| gauge-invariant, have the GT builder grade the magnitude for phase-like returns; extend C26 to recompute interval/representative pins, which it currently treats as prose. |
| `damped_oscillator_amplitude`` | 1 | CORPUS-EQ | Compute `damped_oscillator_amplitude` from the eigen/closed-form solution (exact and cheap for all three damping regimes), and raise the solver-dust floor in `check_cancellation_vs_intermediates` from 64·eps to ~1e3 ulp of the working scale for values produced by an iterative/quadrature routine, matching the `_CANCEL_FLOOR_ULP_NUMERIC = 4096` already used on the named-constant path. |
| `depth_of_field(N_fnum,` | 1 | CORPUS-DOC | amend the docstring's validity clause to "valid for d << H AND d >> f" (and say the exact form is 2Nc*d*(d-f)/f^2) and add `couplings: ['must hold: d_subject >= 20*f']` to `input_domain`, which simultaneously blocks the fabricator from drawing into the invalid window. |
| `depth_of_field`` | 1 | CORPUS-DOC | state the d ≫ f precondition in the docstring and encode it as a cross-parameter precondition (d ≳ 20f) in `input_domain`, or replace the return with the exact `2*N*c*d*(d-f)/f**2` so no regime caveat is load-bearing at all. |
| `electric_breakdown_field(E_g_eV)`` | 1 | CORPUS-EQ | re-anchor `electric_breakdown_field` to a cited fit (Hudgins E_c = 1.73e5·E_g^2.5 V/cm) and record the citation in the docstring; and fix C47's literal-rendering test to compare full mantissa+exponent renderings ("1e7", "10^7", "1e+07") instead of the stripped mantissa digits. |
| `electronic_specific_heat_coefficient(n_density,` | 1 | CORPUS-EQ | rewrite `electronic_specific_heat_coefficient` to integrate in the scaled variable u=(E−μ)/k_BT over ±40 (or return the closed-form π²nk_B²/(2E_F)) so the peak is always resolved, and extend `safe_integrate.classify_integrand` to seed its probe grid from any exponential/logistic scale present in the integrand's closure rather than sampling uniformly. |
| `giant_magnetoresistance`` | 1 | CORPUS-DOC | correct the `giant_magnetoresistance` docstring to label (R_AP−R_P)/R_AP pessimistic/conservative and (R_AP−R_P)/R_P optimistic, and sweep the corpus for other docstrings that attach a convention NAME to a ratio direction — a mislabelled name propagates into every prompt that names the convention. |
| `harmonic_oscillator_propagator`` | 1 | CORPUS-EQ | make `harmonic_oscillator_propagator` evaluate the exact Mehler / Van Vleck closed form (exact for a quadratic Lagrangian) instead of the truncated eigenstate sum — or raise when max(\|xi\|,\|xi0\|) > sqrt(2*n_max+1) — and drop n_max/regulator from the exposed inputs; alongside, unwrap the complex sink to its graded real leaf before C48/C40/C41 so a zero-valued complex GT is gated exactly like a scalar one. |
| `hydrogen_radial_probability_max` | 1 | CORPUS-EQ | in `hydrogen_radial_probability_max`, filter `crit` to genuine maxima (`P > 0` and `d2P/dx2 < 0`) and rank with `sp.N(P.subs(x, r), 50)` / mpmath instead of the lambdified float64 form — this fixes every high-n, l < n-1 case backed by this function. |
| `london_penetration_depth(n_s,` | 1 | CORPUS-DOC | give `london_penetration_depth` an explicit carrier-charge argument (default `2*e_charge`) or rename/redocument `n_s`/`m_eff` as single-electron superfluid density and electron effective mass and delete the "charge 2e" sentence the body contradicts; then sweep the superconductivity block for the same pair-vs-electron naming. Secondary blame is C24 (`:3854`), which lists exactly this as a load-bearing unpinned "CONVENTION FACTOR ... a degeneracy/multiplicity, per-mode vs total" choice and did no… |
| `nonlinear_lorenz_largest_lyapunov`` | 1 | CORPUS-EQ | evolve the tangent through the transient in `nonlinear_lorenz_largest_lyapunov` (mirror the `_benettin` sibling) so the result is seed-independent, and correct the `:param seed:` claim; then bar the value chooser from sampling rho < 1 (or rho < 24.74) for a chaos diagnostic whose GT is only converged in the chaotic regime. |
| `opo_threshold_pump_power`` | 1 | CORPUS-EQ | same single edit as case_7909 — correct the constant in `opo_threshold_pump_power` and force the return contract to be either an absolute watt value under a declared `A_eff = pi*w0^2/2`, or dimensionless and unexportable as a graded W answer. |
| `spdc_pair_rate`` | 1 | CORPUS-DOC | reconcile the three declarations on `spdc_pair_rate` (either make it an absolute pairs/s with the full prefactor, or mark it `dimensionless`/relative and exclude relative figures-of-merit from being graded sinks), and add the same reconciliation sweep to every corpus function whose `:return:` says "relative"/"arbitrary units" while its decorator stamps a dimensional unit. |
| `the` | 1 | CORPUS-EQ | make the transient discard explicit and identical in numerator and denominator in every Lyapunov routine (one shared helper), and add a convergence self-check that re-runs with 2x the burn-in and half the step and raises unless the exponent is stable to the grading band — plus a `# check:` vector in the non-chaotic (fixed-point) regime, where these routines are currently unvalidated. No gate re-executes a numerically-integrated GT under a perturbed integrator, so nothing downstream can catch th… |
| `zak_phase_ssh(v_hop,` | 1 | CORPUS-EQ | change the wrap in `zak_phase_ssh` to a true (-pi, pi] fold (e.g. `-((-gamma + pi) % (2pi) - pi)`), or return the convention-free `abs(gamma)` / winding number, and snap \|gamma\| to the chiral-symmetry-quantised value when it is within round-off of pi. No gate covers a GT whose *sign* is set by round-off: C28 (`:4002`) only fires when the worked arithmetic and the declared answer disagree via a precision bridge, and nothing checks that `final_answer` lies inside a numeric window the ask itself… |

## Cases per function

- `shape_anisotropy_energy`` — `case_10113_seeds_case_1_1`, `case_12745_seeds_case_1_1`, `case_1380_seeds_case_1_1`, `case_13999_seeds_case_1_1`, `case_22526_seeds_case_1_1`, `case_2528_seeds_case_1_1`
- `hydrogen_radial_probability_max(n,` — `case_19880_seeds_case_1_1`, `case_5980_seeds_case_1_1`
- `opo_threshold_pump_power(alpha_loss,` — `case_18932_seeds_case_1_1`, `case_7909_seeds_case_1_1`
- `zak_phase_ssh`` — `case_12647_seeds_case_1_1`, `case_15415_seeds_case_1_1`
- `damped_oscillator_amplitude`` — `case_9902_seeds_case_1_1`
- `depth_of_field(N_fnum,` — `case_4397_seeds_case_1_1`
- `depth_of_field`` — `case_24378_seeds_case_1_1`
- `electric_breakdown_field(E_g_eV)`` — `case_663_seeds_case_1_1`
- `electronic_specific_heat_coefficient(n_density,` — `case_7340_seeds_case_1_1`
- `giant_magnetoresistance`` — `case_21456_seeds_case_1_1`
- `harmonic_oscillator_propagator`` — `case_22489_seeds_case_1_1`
- `hydrogen_radial_probability_max` — `case_16976_seeds_case_1_1`
- `london_penetration_depth(n_s,` — `case_18850_seeds_case_1_1`
- `nonlinear_lorenz_largest_lyapunov`` — `case_12355_seeds_case_1_1`
- `opo_threshold_pump_power`` — `case_8496_seeds_case_1_1`
- `spdc_pair_rate`` — `case_18415_seeds_case_1_1`
- `the` — `case_18029_seeds_case_1_1`
- `zak_phase_ssh(v_hop,` — `case_18554_seeds_case_1_1`
