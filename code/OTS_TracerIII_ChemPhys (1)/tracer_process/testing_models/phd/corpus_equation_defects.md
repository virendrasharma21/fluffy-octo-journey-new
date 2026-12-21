CORPUS-attributed defects so far: 32

[CORPUS-DOC] roche_limit  (case_10454_seeds_case_1_1)
  wrong: The case's `input_text` sentence is a verbatim transfer of that docstring — the author did exactly what C43 demands — so the mislabel, not the prompt, created the 93.7% fork. The function's number is fine for a fluid satellite; only its documentation is wrong.
  fix  : In `roche_limit`'s docstring, relabel the returned quantity as the FLUID/deformable Roche limit, delete "rigid-body approximation" and "2.456 for a spherical rigid satellite", and note that the rigid case is d = R_p*(2*rho_p/rho_s)^(1/3) (coefficient 1.26) — o

[CORPUS-DOC] troyon_beta_limit  (case_11569_seeds_case_1_1)
  wrong: the docstring/units metadata is what misled the case builder — the value is a percent, the declared unit says dimensionless, and the parenthetical "(dimensionless)" in the prompt is downstream of that declaration. No gate can catch it: C46 compares SI base dim
  fix  : in `troyon_beta_limit`, set `'return_unit': '%'` (or divide the return by 100 and keep 'dimensionless', updating `:return:` to match); add a new gate asserting that when a function's `function:`/`:return:` text contains "percent"/"per cent"/"[%]" the exported 

[CORPUS-DOC] tensor_power_spectrum_inflation  (case_12654_seeds_case_1_1)
  wrong: the `'Hz'` tag on an angular rate is precisely what licensed Step 1 to write f = E/2πħ = 4.066e34 Hz instead of H = E/ħ = 2.5545e35 s⁻¹; the resulting (2π)² = 39.45× loss is the whole defect, and the golden's own Step-3 formula is correct. C45(b) is the gate t
  fix  : retag the parameter as `rad/s` in both `@enforce_units` and `input_domain` for `tensor_power_spectrum_inflation` (and `scalar_power_spectrum_inflation`, L53813, which carries the identical `H_inf='Hz'`); separately, lower C45(b)'s threshold from "order of magn

[CORPUS-DOC] synchrotron_emission_mhd  (case_12712_seeds_case_1_1)
  wrong: the case's "dimensionless" label is a direct transcription of the corpus's `_return`/`return_unit` tag, and it is exactly what steers a competent solver to normalised ratios (θ², n_eB²θ²) instead of the raw SI product. The corpus manufactured the ambiguity, so
  fix  : set `_return`/`return_unit` to `m^-3 T^2 K^2` (or divide by declared fiducials n_0, B_0, m_ec²/k_B inside the function so the return really is dimensionless) and rewrite the `:return:` accordingly; add a deterministic gate that symbolically composes each funct

[CORPUS-DOC] moller_scattering_cross_section  (case_13150_seeds_case_1_1)
  wrong: the author followed the documentation exactly — fed √s = 1.123e-3 GeV, and correctly narrated "each electron carries a kinetic energy of roughly 50 keV" (which follows only from 1.123 MeV being the total) — so the prose and the substitution disagree by constru
  fix  : rename/redocument the parameter as the CM KINETIC energy (`E_kin_cm_GeV`, ":param … total kinetic energy in the CM frame, T = sqrt(s) - 2*m_e*c^2"), lower the `input_domain` floor off the 1.022 MeV rest-mass threshold, and audit every caller/`y_as_x` sibling f

[CORPUS-DOC] reheating_temperature  (case_13635_seeds_case_1_1)
  wrong: the corpus's own unit label is what created the h/ħ ambiguity the golden then resolved the wrong way; C46 cannot see it (that gate compares only the ASK's unit to the sink's unit, both K here), so C9 was the only remaining net.
  fix  : retype the parameter `Gamma_inflaton='rad/s'` (and say "Γ_E/ħ, an angular rate — NOT Γ_E/h" in the `:param:`), so the energy→rate conversion has one admissible factor; add the Hz-vs-rad/s pair to C9's conversion discipline as a named trap.

[CORPUS-DOC] bremsstrahlung_cooling_time  (case_13770_seeds_case_1_1)
  wrong: the prompt asserts u = (3/2)n_e k_B T in its own voice because that is what the docstring told the author the function computes; the code's silent 3.0 is the 100% fork, and the golden's Steps 6→8 (3/2 → 3, unjustified) is the docstring/code disagreement surfac
  fix  : correct the docstring to `u = (3/2)(n_e + n_i) k_B T = 3 n_e k_B T` (fully ionised hydrogen) in `function:`, `:param n_e:` and `:return:` so the authored prompt and the executed GT agree; C32's recompute must be run on stated relations that are definitions of 

[CORPUS-DOC] reheating_temperature  (case_14263_seeds_case_1_1)
  wrong: Labelling an ħ-normalised decay rate as "Hz"/"a frequency" is what licensed the ν = Γ_J/h conversion; under that label the wrong number even ROUND-TRIPS through C9 (5740 eV → 1.388e18 "Hz" via E=hν), so the unit-consistency gate certifies the 2π-low input. C29
  fix  : In `reheating_temperature`, change `Gamma_inflaton`'s `input_domain` unit from `Hz` to `rad/s` and rewrite the param doc to state "angular decay rate Γ = E/ħ; an eV width converts as Γ = E/ħ, NOT E/h"; then extend the deterministic C46/C9 unit machinery to tre

[CORPUS-DOC] friedmann_equation_flat  (case_1583_seeds_case_1_1)
  wrong: the machine-readable domain contract the fabricator/regime gate reads omits the very flatness closure the function's own prose declares mandatory, so a density set with Ω_tot = 0.8750 passed as in-domain and the flat-only E(z) was applied to a curved universe.
  fix  : add `'must hold: abs(Omega_m + Omega_r + Omega_Lambda - 1) < 1e-06'` to `friedmann_equation_flat`'s `input_domain.couplings` (matching `comoving_distance`), so non-flat Ω sets are rejected at sampling; anything genuinely curved must route to a function carryin

[CORPUS-DOC] tensor_power_spectrum_inflation  (case_17041_seeds_case_1_1)
  wrong: the code-true unit declaration is what told the author the input was a frequency in hertz; that mislabel is the entire defect, and it is the artefact the packet's own fix names. C43 carries the matching hard trigger ("'angular frequency' / 'rad/s' / 'ordinary 
  fix  : change the decorator to `@enforce_units(H_inf='rad/s', ...)` (or 's^-1' with an explicit ":param H_inf: angular expansion rate ȧ/a, NOT ν in hertz — H = E/ħ, never E/h") and audit every `enforce_units` entry that stamps 'Hz' on a quantity documented as a rate;

[CORPUS-DOC] free_streaming_length  (case_9962_seeds_case_1_1)
  wrong: per the rubric's carve-out, the ambiguity was created by the corpus docstring: it attaches the thermal-relic label (which fixes m^(-4/3) and requires Ω_X h²) to a Viel-family 0.1 Mpc prefactor carrying an m^(-1) exponent, so the number is unreachable by any ci
  fix  : corpus — either rename to `free_streaming_length_order_of_magnitude` and drop the "thermal-relic" claim, or promote the implementation to the citable Viel form `0.11*(Omega_X h^2/0.15)^(1/3)*(m/keV)^(-4/3)` Mpc with `Omega_X_h2` as a real input (which also mak

[CORPUS-EQ] delbruck_scattering_cross_section  (case_10019_seeds_case_1_1)
  wrong: The low-energy Delbrück Born prefactor (order 1e-2 in this normalisation) is simply missing from the source expression, so the frozen GT of 7.385e-34 m^2 is wrong by 1e2–1e3 at the point of computation; the prompt's silence about the formula is downstream of t
  fix  : In `delbruck_scattering_cross_section`, multiply `forward` by the published low-energy Delbrück Born coefficient (and state it in the docstring next to the |f(0)|^2 sentence) so the returned cross section matches the literature normalisation; keep the `(3+cos^

[CORPUS-EQ] touschek_loss_rate  (case_10223_seeds_case_1_1)
  wrong: The GT is wrong at the source by 9.08%; every downstream artefact (prompt, worked steps, C0/C(xi) values) faithfully reproduces the corpus error, so this is a manufactured stump with a single-token origin.
  fix  : In `touschek_loss_rate`, change the kernel to `(1.0/u - 0.5*np.log(1.0/u) - 1.0)`, correct the same expression in the docstring `function:` field, and recompute the `# check:` vector. New gate to add alongside it: for any corpus function whose docstring cites 

[CORPUS-EQ] transition_radiation_photons  (case_10277_seeds_case_1_1)
  wrong: The yield law itself is not the soft-photon result (which is quadratic in the log and requires a detection threshold), so no threshold stated in `input_text` could have made the graded value reachable; the deepest cause is the corpus expression.
  fix  : Replace the body with the PDG/Garibian form `(alpha/pi) * N_int * ([ln(gamma*hbar*omega_p/hbar*omega_0) - 1]^2 + pi^2/12)`, add `omega_p` and the threshold `omega_0` to the signature, and add a validity guard for the saturation regime gamma > gamma_sat = omega

[CORPUS-EQ] kramers_kronig_optical  (case_10741_seeds_case_1_1)
  wrong: The frozen 3.06195 is produced by a spurious node deletion, so a solver who integrates the regular integrand correctly cannot reach it; the fallback branch is a source-level defect independent of any prompt wording.
  fix  : In `kramers_kronig_optical`, make the excision conditional — drop the `if not np.any(near): near[idx] = True` fallback (or gate it on `omega_target` lying within `[omega_array.min(), omega_array.max()]`) so a target outside the sampled band integrates every no

[CORPUS-EQ] kelvin_helmholtz_mhd_growth  (case_11055_seeds_case_1_1)
  wrong: the graded number is wrong at the source for the scenario the function's own cited dispersion relation describes; the prompt's "uniform magnetic field B" is the standard reading, not an authoring slip. C43 could have caught the mismatch as a counting/normalisa
  fix  : in `kelvin_helmholtz_mhd_growth`, return `2.0*(k_wave*B_parallel)**2/mu_0 - ...` (or add an explicit `n_fields`/`B_perp_side` argument), and rewrite the `function:` text to state which side(s) the field threads; extend C43's scan to the `function:` field for c

[CORPUS-EQ] sunset_two_loop_d2_zero_momentum  (case_11242_seeds_case_1_1)
  wrong: two corpus functions claim to compute the same master integral and disagree by (4*pi)^2; the one this case executed is the non-standard one, so the graded number is wrong at the source rather than merely under-pinned in prose.
  fix  : multiply the return of `sunset_two_loop_d2_zero_momentum` by `1.0/(4*np.pi)**2` (and correct the `function:` sentence that claims the alpha representation "reduces exactly" to the bare simplex integral), or rename it to advertise the stripped normalisation; ad

[CORPUS-EQ] stress_energy_em  (case_12543_seeds_case_1_1)
  wrong: the rubric's "wrong branch / missing factor" case verbatim — the GT is wrong at the source by exactly the factor 2 the graded number shows, and no metric signature or unit reading recovers it. The prompt asked for "the energy density measured by a local observ
  fix  : change the scalar fallback to `return float(F) ** 2 / (2 * mu_0)` (or delete the legacy scalar branch entirely and force the 4×4 tensor path), and correct the `:return:` sentence "a legacy scalar input instead returns the scalar F^2/mu_0" to name the quantity 

[CORPUS-EQ] compton_y_parameter  (case_13287_seeds_case_1_1)
  wrong: the GT is wrong at the source by exactly the missing 4 (0.131857 vs 0.527407), which is why no convention reproduces the golden; the prompt's own printed "older textbook" relation carries the 4, so substituting it fails to reproduce the frozen GT and C32 shoul
  fix  : `compton_y_parameter` → `return 4.0 * (k_B*T_e/(m_e*c**2)) * max(tau_es, tau_es**2)` and correct the `function:`/`:return:` text to y = 4θ_e·max(τ,τ²); separately C32's recompute must be applied to relations introduced as hearsay/"older textbook" prose, which 

[CORPUS-EQ] touschek_loss_rate  (case_1334_seeds_case_1_1)
  wrong: the 6.3% fork between the frozen GT and every textbook Touschek evaluation is precisely the dropped `-1`; the docstring cannot rescue the case-builder because it states the same defective kernel.
  fix  : `(1.0/u - 0.5*np.log(1.0/u) - 1.0)` in the lambda and in the docstring's C(xi); GATE-ABSENT arm — add a build-time gate asserting that any corpus step whose `source_ref` contains a `quad`/`trapezoid` kernel agrees with an independent closed-form/series evaluat

[CORPUS-EQ] kramers_kronig_optical  (case_13365_seeds_case_1_1)
  wrong: the frozen GT is a quadrature artefact produced by the corpus function itself (ω_t = 2.11e16 sits an order of magnitude below the lowest node 2.53e17, so no node should have been excised); and because the spec has no pin type for the integration rule, the 11% 
  fix  : in `kramers_kronig_optical` replace the unconditional fallback with `if not np.any(near) and abs(omega_array[idx]-omega_target) <= eps_pole: near[idx] = True` (drop nothing when the pole is outside the grid); in the spec §5d add a `numerical_method` pin type (

[CORPUS-EQ] kramers_kronig_optical  (case_13586_seeds_case_1_1)
  wrong: the graded Δn is a quadrature artefact of the corpus function, not a defensible Maclaurin PV — Maclaurin node-dropping is only defined when the pole is inside the grid — and the discarded node carries 49.3% of the trapezoidal area.
  fix  : guard the fallback (`only when abs(omega_array[idx] - omega_target) <= eps_pole`); GATE-ABSENT arm — add a deterministic gate asserting that a graded step which zeroes or discards a supplied datum can justify it: fail when the step's source drops a node while 

[CORPUS-EQ] spindown_fn  (case_13754_seeds_case_1_1)
  wrong: the graded value is 1/8π of the Spitkovsky law the prompt pins, and no reading of B (polar or equatorial) closes a factor 2π, so the defect is the moment normalisation inside the corpus function.
  fix  : `m0 = 4.0*np.pi*B*R**3/mu_0`, and restate the vacuum branch in the genuinely-SI form `L = 4π B²R⁶Ω⁴ sin²α/(3 μ₀c³)` so both branches share one moment; GATE-ABSENT arm — require every boolean-branch-selected corpus function to carry a `# check:` limit test per 

[CORPUS-EQ] lambda_msbar_2loop_rootfind  (case_14105_seeds_case_1_1)
  wrong: The integration to the Landau pole u→0 bakes in the non-canonical integration constant (the `b1 α` numerator instead of `b0² α`), so the executed GT is Λ larger by e^{0.1377}=1.1477 than the standard definition — the wrong branch at the source, and the docstri
  fix  : In `lambda_msbar_2loop_rootfind`, re-anchor the integration constant to the canonical Λ definition (or return the PDG-expansion value) so it agrees with `lambda_msbar_two_loop` for identical inputs, and add a `# check:` line asserting ~0.21 GeV at α_s(M_Z)=0.1

[CORPUS-EQ] compton_y_parameter  (case_14272_seeds_case_1_1)
  wrong: The `max(τ, τ²)` structure is uniquely R&L's, so the GT is a truncated R&L formula, wrong at the source by exactly 4x for every case built on this equation. No gate can catch it: C19/C43 are told function_reference "is AUTHORITATIVE for what each function can 
  fix  : Restore `4 * (k_B*T_e/(m_e*c**2)) * max(tau_es, tau_es**2)` in the corpus function, fix the formula quoted in the `function:` docstring, mirror into the DKG and downstream artefacts, and add a new gate asserting a machine-checkable condition: every corpus func

[CORPUS-EQ] compton_y_parameter  (case_14361_seeds_case_1_1)
  wrong: The prompt's "average fractional energy change of a photon traversing the medium" is a faithful transfer of the docstring's own words (so C43 passes by construction), but under the truncated code that gloss is false by 4x, and the prompt's stated definition th
  fix  : With the factor-4 restoration in the code, also correct the docstring gloss to "4*theta_e is the mean fractional energy gain per scattering; theta_e is the dimensionless electron temperature" in both the `function:` and `:return:` clauses, so C43's definition 

[CORPUS-EQ] sound_horizon_at_decoupling  (case_15849_seeds_case_1_1)
  wrong: r_s is computed from a photon density the caller never sees and that contradicts the Ω_r the same call uses for H(z) — the GT is internally incoherent at the source, and no stated-data route reaches it. C25 exists to force exactly this ("values that are NOT in
  fix  : make `sound_horizon_at_decoupling` take `T_cmb` (or `Omega_gamma`) as an explicit parameter and add the coupling `Omega_r ≈ Omega_gamma * (1 + 0.2271 * N_eff)`; narrow C25's constant exemption so a recalled constant that enters through an H0-dependent derived 

[CORPUS-EQ] sound_horizon_at_decoupling  (case_15971_seeds_case_1_1)
  wrong: this case's synthetic cosmology (h = 0.7999) makes the hidden Ω_γ = 3.87e-5 sharply inconsistent with the passed Ω_r = 9.2e-5, and the D_C the golden quotes is the no-radiation integral because the corpus function it called physically cannot carry Ω_r to z ≈ 1
  fix  : same `sound_horizon_at_decoupling` change as case_15849; additionally cap `comoving_distance`'s `input_domain` z at the late-universe regime its docstring claims (z ≲ 10) and route last-scattering distances to a radiation-carrying integrator.

[CORPUS-EQ] sound_horizon_at_decoupling  (case_16107_seeds_case_1_1)
  wrong: the graded chain consumes a photon density that is neither stated nor consistent with the prompt's Ω_r, and the distance it is divided into comes from a fixed-N trapezoid whose discretisation error is a fixed fraction of the grading band. Both are corpus-side.
  fix  : as case_15849 for Ω_γ; and replace `comoving_distance`'s fixed-N `np.trapezoid` with adaptive quadrature (`scipy.integrate.quad`) so `num_points` stops being an accuracy lever on GT.

[CORPUS-EQ] energy_generation_cno  (case_16176_seeds_case_1_1)
  wrong: a fit coefficient and its exponent are a matched pair; splicing 8.24e-24 onto T_6^16 makes the GT the physics of neither published form, which is why an independently derived ν = 16.58 lands 6.6× off and only ν = 16.000±0.05% reproduces 111.952. C25 should hav
  fix  : in the corpus, restore the published pair — either use ν = 19.9 with 8.24e-24, or swap in the coefficient that belongs with ν ≈ 16 — and record the source in the docstring; at the gate, make C25/C47 treat a power-law EXPONENT and its T-normalisation as case-sp

[CORPUS-EQ] touschek_loss_rate  (case_16318_seeds_case_1_1)
  wrong: the library computes the wrong special function, so the GT is wrong at the source and a model that knows the textbook Touschek formula is graded wrong. No gate covers it: C44 only requires the graded number to COME FROM the corpus function, and C8/C30 verify t
  fix  : restore the `-1` in `touschek_loss_rate`'s kernel (`(1.0/u - 0.5*np.log(1.0/u) - 1.0)`) and update the docstring/check comment to the corrected C(ξ); new gate to assert: any function whose comment names a published special function or fit must reproduce that r

[CORPUS-EQ] stress_energy_em  (case_95_seeds_case_1_1)
  wrong: the graded 5.42e23 Pa is the legacy branch's F²/μ₀ = 2u_B — exactly the +100% fork the audit measured against the energy density 2.7114e23 — a quantity that is neither the trace (identically 0) nor u; and because that branch discards `g_munu`, the golden prova
  fix  : corpus — delete the `F.ndim == 0` branch (raise instead), or split it out as a separately named/united function (`em_invariant_F2_over_mu0`) so a scalar can never be graded as "the stress-energy tensor"; and replace the `g_munu` input_domain with a constraint 