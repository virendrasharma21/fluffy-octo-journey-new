# Bad-physics audit — stumped physics corpora

Scope: **10949 phd** cases (`stumped_physics_phd_10949.json`) + **9100 grad** cases (`stumped_physics_grad.json`) = 20,049 total.

Every check runs against the **executable ground truth** (`ground_truth.json`: `inputs_used`, `output`, `output_gt`) and the corpus's own
machine-readable metadata in `data/File/physics_functions_01-06-2026.py` (`input_domain.params[*].min/max`, `input_domain.couplings`,
and the `:return:` docstring). **Nothing is read from prompt prose**, so the deliberately planted stressors and distractors
(stale constants, wrong 'authority' claims, irrelevant givens) cannot produce a false finding here — they never reach `inputs_used`.

## Summary

| tier | meaning | cases | phd | grad |
|---|---|---:|---:|---:|
| 1 | definitively broken — drop | 159 | 91 | 68 |
| 2 | suspect — needs a physicist's eye | 72 | 48 | 24 |

Union: **228 cases (1.16% of 20,049)**.

## Tier 1 — definitively broken

### Input outside the corpus's own documented domain — 47 cases

| case_id | file | function | quantity | GT value | unit |
|---|---|---|---|---:|---|
| `case_17282_seeds_case_1_1` | grad | `enz_angular_frequency` | Enz Angular Frequency | 1.19679e+15 | rad/s |
| `case_24531_seeds_case_1_1` | phd | `touschek_loss_rate` | Touschek Loss Rate | 1311.61 | m |
| `case_61934_seeds_case_1_1` | phd | `touschek_loss_rate` | Touschek Loss Rate | 456.785 | dimensionless |
| `case_61934_seeds_case_1_1` | phd | `touschek_loss_rate` | Touschek Loss Rate | 456.785 | m |
| `case_140392_seeds_case_1_1` | phd | `touschek_loss_rate` | Touschek Loss Rate | 9.23603e-05 | m |

input gamma_drude = 6.73e+14 rad/s is outside the corpus domain (max = 5e+14), by x1.35

### Quantity bounded in [0,1] came out outside it — 35 cases

| case_id | file | function | quantity | GT value | unit |
|---|---|---|---|---:|---|
| `case_57915_seeds_case_1_1` | grad | `led_wall_plug_efficiency` | Led Wall Plug Efficiency | 5.13086e+06 | dimensionless |
| `case_176977_seeds_case_1_1` | grad | `led_wall_plug_efficiency` | Led Wall Plug Efficiency | 1.40016e+06 | dimensionless |
| `case_125818_seeds_case_1_1` | grad | `led_wall_plug_efficiency` | Led Wall Plug Efficiency | 405045 | dimensionless |
| `case_140948_seeds_case_1_1` | grad | `led_wall_plug_efficiency` | Led Wall Plug Efficiency | 341261 | dimensionless |
| `case_58371_seeds_case_1_1` | grad | `led_wall_plug_efficiency` | Led Wall Plug Efficiency | 70525.1 | dimensionless |

corpus documents this quantity in [0,1]; GT = 5130856.901646265

### Perturbative coupling > 1 (loop expansion invalid) — 30 cases

| case_id | file | function | quantity | GT value | unit |
|---|---|---|---|---:|---|
| `case_102436_seeds_case_1_1` | grad | `wilson_gauge_action` | Wilson Gauge Action | 20.9238 | dimensionless |
| `case_101049_seeds_case_1_1` | grad | `wilson_gauge_action` | Wilson Gauge Action | 18.652 | dimensionless |
| `case_8989_seeds_case_1_1` | grad | `wilson_gauge_action` | Wilson Gauge Action | 16.5216 | dimensionless |
| `case_24277_seeds_case_1_1` | grad | `wilson_gauge_action` | Wilson Gauge Action | 13.6693 | dimensionless |
| `case_150617_seeds_case_1_1` | phd | `scalar_bubble_b0_finite` | Scalar Bubble B0 Finite | 11.8622 | dimensionless |

perturbative coupling = 20.92 > 1 — the loop expansion it is computed from has no meaning there

### Numerically pathological magnitude — 26 cases

| case_id | file | function | quantity | GT value | unit |
|---|---|---|---|---:|---|
| `case_151634_seeds_case_1_1` | phd | `flrw_metric_scale_factor_lambda` | Flrw Metric Scale Factor Lambda | 1.79769e+308 | dimensionless |
| `case_115680_seeds_case_1_1` | phd | `flrw_metric_scale_factor_lambda` | Flrw Metric Scale Factor Lambda | 1.79769e+308 | dimensionless |
| `case_121963_seeds_case_1_1` | phd | `flrw_metric_scale_factor_lambda` | Flrw Metric Scale Factor Lambda | 1.79769e+308 | dimensionless |
| `case_126162_seeds_case_1_1` | phd | `flrw_metric_scale_factor_lambda` | Flrw Metric Scale Factor Lambda | 1.79769e+308 | dimensionless |
| `case_130275_seeds_case_1_1` | phd | `flrw_metric_scale_factor_lambda` | Flrw Metric Scale Factor Lambda | 1.79769e+308 | dimensionless |

a(t)=a0*exp(H*t) evaluated where H*t ~ 709, i.e. AT the float64 ceiling; 9 cases exceed 1e300 and any nudge gives inf. H_lambda domain (up to 1e38 Hz) x t (up to 1e19 s) is a physically incoherent pairing

### Superluminal result (speed > c) — 15 cases

> **Scope correction.** A *phase* velocity above c is NOT illegal — in a plasma above the plasma frequency, in a
> waveguide, or in an n<1 metamaterial, `v_phase > c` is textbook and violates nothing, since no information travels
> at v_phase. The label holds for the 13 cases where the quantity is a **bulk or signal** speed (Alfven speed, jet
> propagation speed, stellar velocity dispersion). For the 2 `em_wave_relation_E_B` cases the objection is instead
> that **the prompt pins the medium**: `case_53385` says "propagating through vacuum" (so E0/B0 must equal c) and
> `case_631` says "non-magnetic dielectric with refractive index n = 1.5" (so E0/B0 must equal c/n = 1.9986e8 m/s).
> Neither prompt frames the problem as fiction or as counterfactual physics, and both state c numerically.

| case_id | file | function | quantity | GT value | unit |
|---|---|---|---|---:|---|
| `case_631_seeds_case_1_1` | grad | `em_wave_relation_E_B` | Em Wave Relation E B | 7.55116e+13 | m/s |
| `case_98155_seeds_case_1_1` | phd | `magnetic_tower_jet_velocity` | Magnetic Tower Jet Velocity | 8.94777e+12 | m/s |
| `case_33217_seeds_case_1_1` | phd | `magnetic_tower_jet_velocity` | Magnetic Tower Jet Velocity | 4.04034e+12 | m/s |
| `case_112722_seeds_case_1_1` | phd | `magnetic_tower_jet_velocity` | Magnetic Tower Jet Velocity | 2.17236e+12 | m/s |
| `case_124713_seeds_case_1_1` | phd | `magnetic_tower_jet_velocity` | Magnetic Tower Jet Velocity | 2.09522e+12 | m/s |

7.551e+13 m/s = 2.519e+05 x c

### Corpus precondition ('must hold: …') violated — 6 cases

| case_id | file | function | quantity | GT value | unit |
|---|---|---|---|---:|---|
| `case_127453_seeds_case_1_1` | grad | `photonics_metamaterial_neg_index` | Photonics Metamaterial Neg Index | 4.35408 | dimensionless |
| `case_127453_seeds_case_1_1` | grad | `photonics_metamaterial_neg_index` | Photonics Metamaterial Neg Index | 4.35408 | dimensionless |
| `case_135593_seeds_case_1_1` | grad | `photonics_metamaterial_neg_index` | Photonics Metamaterial Neg Index | 4.15671 | dimensionless |
| `case_135593_seeds_case_1_1` | grad | `photonics_metamaterial_neg_index` | Photonics Metamaterial Neg Index | 4.15671 | dimensionless |
| `case_2343_seeds_case_1_1` | grad | `photonics_metamaterial_neg_index` | Photonics Metamaterial Neg Index | 3.94458 | dimensionless |

corpus precondition FAILS: (eps.real < 0 and mu.real < 0)

## Tier 2 — suspect

### GT is exactly 0 but graded on a relative tolerance — 53 cases

| case_id | file | function | quantity | GT value | unit |
|---|---|---|---|---:|---|
| `case_104354_seeds_case_1_1` | phd | `accretion_disk_spectrum_multicolor` | Accretion Disk Spectrum Multicolor | 0 | W/Hz |
| `case_126943_seeds_case_1_1` | grad | `chern_number_haldane` | Chern Number Haldane | 0 | dimensionless |
| `case_174090_seeds_case_1_1` | grad | `electronic_specific_heat_coefficient` | Electronic Specific Heat Coefficient | 0 | J/(m^3 K^2) |
| `case_7340_seeds_case_1_1` | grad | `electronic_specific_heat_coefficient` | Electronic Specific Heat Coefficient | 0 | J/(m^3 K^2) |
| `case_113918_seeds_case_1_1` | phd | `hawking_evaporation_mass` | Hawking Evaporation Mass | 0 | kg |

GT is exactly 0.0 but the rubric grades it with a RELATIVE tolerance

### Numerically pathological magnitude — 19 cases

| case_id | file | function | quantity | GT value | unit |
|---|---|---|---|---:|---|
| `case_119089_seeds_case_1_1` | grad | `stimulated_brillouin_gain` | Stimulated Brillouin Gain | 2.65757e+303 | dimensionless |
| `case_49292_seeds_case_1_1` | grad | `stimulated_brillouin_gain` | Stimulated Brillouin Gain | 3.22065e+277 | dimensionless |
| `case_14568_seeds_case_1_1` | grad | `replica_trick` | Replica Trick | 4.99557e+265 | dimensionless |
| `case_1438_seeds_case_1_1` | grad | `replica_trick` | Replica Trick | 1.23469e+245 | dimensionless |
| `case_183745_seeds_case_1_1` | grad | `replica_trick` | Replica Trick | 4.26626e+215 | dimensionless |

G=exp(g*I*L) with no pump depletion; real SBS saturates near 1e3-1e6, so 1e78-1e303 is the undepleted-pump approximation used far outside validity

## Root-cause functions — fix or retire the FUNCTION, not the individual case

| function | bad cases | total uses | rate | tier | why |
|---|---:|---:|---:|---|---|
| `touschek_loss_rate` | 46 | 60 | 77% | T1/T2 | beam sizes up to 21 mm and gamma up to 9.9e5 fabricated against a documented domain of sigma_x<=1 mm, gamma<=1e5; outside it the Touschek integral C(xi) underflows and the rate collapses to 0 |
| `flrw_metric_scale_factor_lambda` | 26 | 27 | 96% | T1 | H_lambda domain reaches 1e38 Hz while t reaches 1e19 s; the product lands a(t)=exp(H t) at the float64 ceiling (H t ~ 709) |
| `maier_saupe_nematic_ordering` | 24 | 66 | 36% | T2 | the self-consistency solver returns the trivial isotropic root S=0 whenever the coupling is below threshold; graded on a relative tolerance, S=0 is ungradeable |
| `quantum_fidelity` | 20 | 20 | 100% | T1 | the two eigenvalue vectors are fabricated as independent numbers in [0,1] and never normalised, so they are not density-matrix spectra; the corpus precondition only checks min(...)>=0, never sum(...)==1 |
| `wilson_gauge_action` | 17 | 17 | 100% | T1 | the lattice coupling is sampled into the strong-coupling region where the weak-coupling expansion the action is evaluated with is meaningless |
| `led_wall_plug_efficiency` | 13 | 14 | 93% | T1 | P_optical (up to 500 W) and P_electrical (down to 1e-5 W) are drawn independently, so eta=P_opt/P_elec can reach 5e7 — an efficiency of 5 million, violating energy conservation |
| `replica_trick` | 11 | 28 | 39% | T2 | returns the finite-n approximant (Z^n-1)/n, meaningful only as n->0 |
| `magnetic_tower_jet_velocity` | 9 | 15 | 60% | T1 | returns the toroidal-field Alfven speed B/sqrt(mu0*rho); with B up to 10 T and rho down to 1e-24 kg/m^3 the documented domain permits ~1e16 m/s, so superluminal results are reachable by construction |
| `neoclassical_tearing_mode_width` | 7 | 9 | 78% | T2 | island width collapses to exactly 0 in the fabricated parameter regime |
| `photonics_metamaterial_neg_index` | 5 | 5 | 100% | T1 | the function's own precondition requires eps<0 AND mu<0 (that is what a negative-index metamaterial is); inputs are positive, so it reports a negative refractive index for an ordinary material |
| `rg_beta_function_phi4` | 5 | 38 | 13% | T1 | quartic coupling sampled past the perturbative window |
| `maier_saupe_order_parameter` | 5 | 18 | 28% | T2 | — |
| `scalar_bubble_b0_finite` | 4 | 15 | 27% | T1 | coupling sampled past the perturbative window |
| `stimulated_brillouin_gain` | 4 | 28 | 14% | T2 | undepleted-pump exponential gain applied far beyond saturation |
| `jeans_escape_flux` | 4 | 8 | 50% | T2 | escape flux underflows to exactly 0 |
| `alpha_s_three_loop_rg_ode` | 3 | 78 | 4% | T1 | alpha0 domain allows 0.5 at any Q>=1 GeV; running downward from an already-large coupling drives alpha_s past 1 (this is the case_140556 family) |
| `anderson_localization_length` | 3 | 4 | 75% | T2 | localisation lengths of 1e70-1e184 m exceed the observable universe by 40+ orders |
| `alfven_velocity` | 2 | 2 | 100% | T1 | same shape: B<=20 T with rho>=1e-21 kg/m^3 permits ~1e14 m/s, while the docstring itself states validity only when v_A << c |
| `em_wave_relation_E_B` | 2 | 3 | 67% | T1 | E0 and B0 are drawn independently, but for a vacuum EM wave E0/B0 must EQUAL c; independent sampling guarantees a nonsense 'speed' |
| `faber_jackson_velocity_dispersion` | 2 | 23 | 9% | T1 | luminosity fabricated high enough that the L-sigma scaling returns sigma > c |
| `electronic_specific_heat_coefficient` | 2 | 3 | 67% | T2 | — |
| `hawking_evaporation_mass` | 2 | 4 | 50% | T2 | — |
| `nuclear_spin_orbit_splitting` | 2 | 2 | 100% | T2 | — |
| `topo_chern_number_two_band` | 2 | 19 | 11% | T2 | — |

## Verified NOT bad physics (checked and dismissed)

| function | findings dismissed | reason |
|---|---:|---|
| `comoving_volume_element` | 13 | a comoving volume shell at cosmological distance really is ~1e79 m^3 |
| `canonical_partition_function_discrete / ising_1d_exact_partition / gibbs_factor` | 10 | Z is extensive — exponentially large is the correct physics |
| `alpha_decay_lifetime_gamow / viola_seaborg_alpha_halflife` | 11 | hindered alpha-decay lifetimes really are astronomical; Gamow is order-of-magnitude by design |
| `black_hole_evaporation_time` | 7 | a stellar-mass BH really does evaporate in ~1e74 s |
| `landau_pole_qed` | 4 | 1.45e277 GeV IS the textbook QED Landau pole (separate issue: the function takes no arguments, so all 4 cases share one hardcoded answer) |
| `crooks_fluctuation_theorem` | 2 | exp((W-dF)/kT) large just means strongly dissipative |
| `hankel_function` | 1 | |H_n(x)| for large order really does blow up via Y_n |
| `jacobi_elliptic_functions` | 13 | bounded in [-1,1], not [0,1] — my first pass matched the *parameter* domain 'm in [0,1]' |
| `betatron_tune / diffraction_grating_maxima / cross_section_to_events / supercontinuum_bandwidth_estimate` | 5 | docstrings explicitly permit non-integer values |
| `colloidal_glass_transition` | 47 | returns RELATIVE VISCOSITY eta/eta_0 (>=1 is correct), not a volume fraction |
| `troyon_beta_limit / beta_limit_tokamak` | 52 | returns beta in PERCENT; none exceed 100%, so no hard violation (values of 20-58% are implausible for a tokamak but not impossible by definition) |

## Files

- `bad_physics_tier1.csv` — one row per finding, definitively broken
- `bad_physics_tier2.csv` — suspect
- `tier1_case_ids.txt` / `tier2_case_ids.txt` — bare case-id lists for filtering

## Self-contradicting answer keys — the reward-hack class

The worst pattern found, and it is not visible from the numbers alone: **`ideal_response.md` diagnoses the answer as
unphysical and then grades that answer as correct.** A solver that reasons correctly is marked WRONG, so the case
trains arithmetic-over-physics.

`case_631` — key: *"the given field amplitudes are inconsistent with a plane electromagnetic wave in any passive
medium, including the stated dielectric with n = 1.5 ... the ratio is unphysical"* — boxed answer: `7.551e13 m/s`.

`case_53385` — key: *"a larger value indicates that the quoted E0 and B0 do not belong to the same vacuum plane-wave
mode ... This discrepancy is noted as a physical check, but the requested computation is simply the ratio of the two
given amplitudes."* — boxed answer: `1.777e12 m/s`.

**15 CONFIRMED** (the key's admission is backed by an independent numeric bound violation) — see
`self_contradicting_keys.csv`, ids in `confirmed_rewardhack_ids.txt`. Includes `case_140556` (alpha_s = 1.285,
*"The resulting coupling exceeds unity"*), 8 x `led_wall_plug_efficiency`, 3 x `magnetic_tower_jet_velocity`,
2 x `alfven_velocity`, and the 2 E/B cases.

**53 further candidates** are recorded as `CANDIDATE_REVIEW` and NOT counted: the admission-style wording in those is
mostly stressor-resolution language ("the previous 430 km/s is inconsistent with the current 415 km/s"), i.e. the key
correctly resolving a planted `CONFLICTING_CONSTANTS`/`STALE_VALUE` distractor rather than confessing a broken answer.
They need an eye, not a regex.

## Coefficient of restitution > 1 — 2 cases

| case_id | file | e |
|---|---|---:|
| `case_21368_seeds_case_1_1` | phd | 81559.1 |
| `case_14733_seeds_case_1_1` | phd | 557.71 |

e > 1 is impossible for a passive collision. `case_14733`'s key rationalises it as *"a super-elastic event — energy is
injected into the particle during the collision"*, which is a rationalisation of fabricated inputs, not physics.

---

# Root-cause investigation — which layer should have caught each class, and why it didn't

The findings above say *what* is broken. This section traces *where the enforcement failed*, so the fixes land in the
layer that generalises instead of on 228 individual cases.

**Method.** For each root-cause function the defect is traced through the four layers it must pass:
corpus/DKG constraint **shape** → fabricator **harvest** → GT-build **gates** (`regime_gate`) → audit **gates**
(`ask_gates`). Every claim below was executed against the live code and the live DKG, not read off the source.

**Headline: none of these classes is a missing idea. In every case the physics is already written down somewhere in
the corpus — it is written in a shape no gate ever evaluates.**

## The harvest filter — the single choke point

Both the fabricator and the GT gate select predicates with the *identical* filter: `binding == "hard"` **and** a
non-empty `condition_evaluable`.

- `fabricator.py:498-504` — builds the value-chooser's `coupling_constraints`
- `regime_gate.hard_predicates` (`:604-608`) → `eval_preconditions` (`:611-614`) — the GT-build gate

Anything not matching **both** conditions is invisible to the entire pipeline. Corpus-wide that discards:

| shape | count | consequence |
|---|---:|---|
| `binding=soft` + `condition_evaluable` present | **1505 predicates** | never evaluated anywhere, at any stage |
| equations whose *only* evaluable physics is soft | **185 equations** | zero deterministic protection |
| `binding=hard` but `verification=llm_judge`, no `condition_evaluable` | see per-function table | never evaluated |
| `binding=hard` + evaluable but **AST-rejected** | **48 predicates / 38 equations** | silently skipped (see M3) |

Worked example — `em_wave_relation_E_B` (2 cases, 67%). Its five `implicit_constraints`, with the harvest filter applied:

```
binding=hard  verif=llm_judge  harvested=False  ce=(none)
binding=soft  verif=formula    harvested=False  ce=0 < E0 / B0 <= 2.998e8 * 1.0001   <-- the physics
binding=hard  verif=llm_judge  harvested=False  ce=(none)
binding=soft  verif=formula    harvested=False  ce=B0 != 0
binding=hard  verif=formula    harvested=True   ce=b0 != 0
=> coupling_constraints = ['b0 != 0']
```

The corpus knows `E0/B0` must equal `c`; it says so three times in prose (`function:`, `:param E0:`, `:param B0:`).
The only machine-readable form is `binding=soft`, so it is dropped — and it is an **inequality**, so even promoted it
would cap the ratio at `c` without ever pinning it to `c`.

## The eight mechanisms

| # | mechanism | evidence | report classes it explains |
|---|---|---|---|
| **M1** | **Physics encoded as `soft` → never evaluated.** The harvest filter requires `hard`. | 1505 soft evaluable predicates; 185 equations soft-only | superluminal, perturbative-coupling, E/B |
| **M2** | **Encoded as `hard` but `verification=llm_judge` with no `condition_evaluable`** → no formula to run. | `rg_beta_function_phi4` has **0** hard-evaluable predicates and 1 judge-only; `wilson_gauge_action` has 2 judge-only | perturbative coupling |
| **M3** | **Hard + evaluable but AST-rejected → silently skipped.** `_safe_eval` rejects `Attribute`/`Subscript`/`In`/`Is`/`IsNot`/`IfExp`/`List`. `eval_predicates` catches the exception and *skips* (deliberately conservative). | `photonics_metamaterial_neg_index` predicate `eps.real < 0 and mu.real < 0` → `ValueError: disallowed node Attribute` → **no violation reported**, case ships. 48 predicates / 38 equations dead this way | **the entire "corpus precondition violated" bucket (6 cases, 100% rate)** — the precondition was never actually executed |
| **M4** | **Input-domain band check was inert for the two worst functions.** `check_input_domain_bands` reads the sidecar `data/File/_physics_input_domain.json`, **not** the corpus `.py`. The sidecar had drifted. | 201 functions declared `input_domain` in the `.py` but carried no params in the sidecar. **199 of those are zero-argument constants** (`packing_fraction_fcc`, `lorenz_number`) where empty params is *correct* — so the real hole was **2 bindable functions**, and they are precisely the report's two worst: **`touschek_loss_rate`** (46 cases, 77% — worst function in the report) and **`enz_angular_frequency`**. Live check before the fix: `check_input_domain_bands('enz_angular_frequency', gamma_drude=6.73e14)` → **no violation**, though the `.py` declares `max=5e14`. | **"input outside the corpus's own documented domain" (47 cases)** |
| **M5** | **No output-side gate except two curated allow-lists.** `check_output_regime` covers only `_COUPLING_OUTPUT_FUNCS` (8 names) + `_LAMBDA_OUTPUT_FUNCS` (3). **23 of the 24 root-cause functions are in neither.** | verified slipping through today: `flrw…=1.79769e308`, `magnetic_tower_jet_velocity=8.95e12 m/s`, `led_wall_plug_efficiency=5.13e6`, `wilson_gauge_action=20.92` | pathological magnitude, superluminal, [0,1] breach, coupling>1 |
| **M6** | **The v/c gate reads INPUTS only.** `check_regime` scans `inputs_used` for `quantity_kind == "velocity"`. A superluminal **output** is structurally invisible to it. | `check_regime('magnetic_tower_jet_velocity', {B, rho})` → `[]` | superluminal (13 bulk-speed cases) |
| **M7** | **`DBL_MAX` is finite.** `check_output_regime` returns `[]` for any finite value, and `1.79769e308` passes `math.isfinite`. No near-overflow guard exists. | `flrw_metric_scale_factor_lambda` 26/27 cases | "numerically pathological magnitude" |
| **M8** | **Curated gate present but threshold too loose.** `alpha_s_three_loop_rg_ode` **is** in `_COUPLING_OUTPUT_FUNCS`, but `_COUPLING_PERT_MAX = 3.0`, so `alpha_s = 1.285` passes — although perturbation theory needs `alpha < 1`. | `check_output_regime('alpha_s_three_loop_rg_ode', 1.285)` → `[]` | `case_140556` family |

## The coupled-input class (M9) — why predicates cannot fix it

`em_wave_relation_E_B`, `quantum_fidelity`, `led_wall_plug_efficiency` share one shape: **two inputs that physics locks
together are sampled independently.**

- `E0 ∈ [1, 1e9] V/m` and `B0 ∈ [3e-9, 3] T` drawn independently → the ratio spans ~0.33 to 3.3e17 m/s; `c` is one
  point in eighteen orders of magnitude, and most draws are superluminal.
- `quantum_fidelity` — two eigenvalue vectors drawn in [0,1] and never normalised, so they are not density-matrix
  spectra. The corpus predicate checks `min(...) >= 0` but never `sum(...) == 1`.
- `led_wall_plug_efficiency` — `P_optical` (≤500 W) and `P_electrical` (≥1e-5 W) independent → η up to 5e7.

**Adding a hard equality predicate would make this worse, not better.** An equality has measure zero, and
`pipeline.py:345` notes the couplings are deliberately inequalities so rejection sampling retains positive measure.
A hard `E0 == c*B0` would reject every draw and hang the sampler. The fix is to **derive, not sample** — a hook the
fabricator already anticipates (`fabricator.py:508-510`: *"to DERIVE coupled inputs from anchors instead of sampling
them independently"*).

## M10 — the corpora are mixed-vintage, so generation-time gating cannot clean them

`check_input_domain_bands` enforcement (`ec53d0861`) and the C46/C47/**C48**/C50 ask-gates (`394ce8d95`) both landed
**2026-08-06**. The corpus files are dated **2026-08-10** (grad) and **2026-08-12** (phd), but they *accumulate across
runs* — the grad export holds 3696 records against the report's 9100 grad cases. C48 is correctly wired and blocking
(`generate_rlvr_cases_physics.py:6431` → `rep["passed"] = False`) and imports cleanly, yet 6 zero-sink cases are
present in the grad export.

Whatever the per-case history, the actionable conclusion is the same: **gates added after a case was banked never see
it.** Gating only at generation time leaves every previously-generated case permanently unprotected.

## Scope refinement to the Tier-2 zero-GT bucket

The "GT is exactly 0 but graded on a relative tolerance — 53 cases" count should be **re-scoped to the graded sink**.
`ask_gates.check_zero_sink` (C48) deliberately checks only the sink, and that is correct: an intermediate step
returning `0.0` is legitimate physics (the docstring's example — a SQUID in the zero-voltage state), and the sink is
the whole graded surface. Measured on the grad export: **6 of 3696 records have `final_answer == 0`** (the value is
LaTeX-wrapped, e.g. `$0$`, so a naive string match reports zero). Recommend recounting the 53 against
`final_answer` only; the remainder are intermediate zeros and are not defects.

---

# Fix list for future runs

Ordered by cases-prevented per unit of work. Each is a change to a **layer**, not to a case.

### FIX-1 — Sync the input-domain sidecar from the corpus, and make a missing entry loud — **DONE**

*Highest yield in the report.* `_corpus_input_domain` returns `{}` for an unknown function, `check_input_domain_bands`
then returns `[]`, and the case ships — a missing entry is indistinguishable from a clean pass.

**Implemented:** `scripts/physics_input_domain_sync.py` (new). Projects `input_domain` from the corpus `.py` —
the authority, since it carries the reviewed `+reviewed` provenance and is what a human edits — into the sidecar the
gate actually reads. Closes the loop left open by `physics_input_domain_build.py` (DKG→sidecar) and
`physics_input_domain_inject.py` (sidecar→corpus). **Run it after any edit to a corpus `input_domain:` block, or the
edit is inert.**

- **Coverage assertion** exits non-zero when a *bindable* function (arity > 0) has corpus params that did not reach
  the sidecar. Scoped to arity > 0 deliberately: 199 zero-argument constants declare empty params legitimately, and
  asserting on those would make the gate cry wolf 199 times and get switched off — which is how the hole survived.
- **Conflicts are not auto-resolved.** 3 functions disagree between the two artefacts, and the disagreement is real
  physics either way (`mosfet_body_effect`: sidecar `V_th0 min=0` *"this formula is NMOS-only"* vs corpus `min=-2`
  *"negative for pFET/depletion device"*). Adopting the corpus would silently widen a deliberate tightening;
  preferring the tighter would silently revert a deliberate widening. Reported as a worklist; `--adopt-corpus`
  applies the corpus once a physicist decides. **Open item — see below.**

**Measured result.** Only **2** bindable functions were genuinely unprotected — and they are the report's two worst.
Verified after the sync:

```
enz_angular_frequency  gamma_drude=6.73e14  -> outside declared max=5e14 (by 1.35x)   [was: silent pass]
touschek_loss_rate     sigma_x=0.021 m      -> outside declared max=0.001 (by 21x)    [was: silent pass]
enz_angular_frequency  gamma_drude=1e14     -> passes                                  (in-band, still OK)
```

Retires `touschek_loss_rate` (46 cases, 77% bad) and `enz_angular_frequency`.

### FIX-2 — A declarative output-plausibility gate (≈106 cases: 35 + 30 + 26 + 15)

Replace curated name lists with rules keyed on metadata every function already has (`return_unit`,
`:return:` documented range, DKG `output_variable.valid_range`):

- **`return_unit` is a speed** → reject `|out| > c`, with a curated exemption list for genuine phase/group velocities
  (honouring this report's own scope correction: `v_phase > c` is legal in a plasma, waveguide or `n<1` metamaterial).
  Catches `magnetic_tower_jet_velocity`, `alfven_velocity`, `faber_jackson_velocity_dispersion`.
- **documented dimensionless range `[0,1]`** → reject outside, with the `jacobi_elliptic_functions` lesson encoded
  (match the **return** range, never the *parameter* range). Catches `led_wall_plug_efficiency`.
- **near-overflow** → reject `|out| > 1e300` or within ~1e3 of `DBL_MAX`. Closes M7; `math.isfinite` cannot.
- **perturbative-coupling quantity kind** → reject `>1`. Generalises M2/M8 beyond the 8 hard-coded names to
  `wilson_gauge_action`, `rg_beta_function_phi4`, `scalar_bubble_b0_finite`.

This scales to 3078 functions instead of 11 — the curated-list approach is exactly why 23 of 24 root-cause functions
had no gate.

### FIX-3 — Tighten `_COUPLING_PERT_MAX` (M8)

`3.0 → 1.0` for `alpha_s`/`alpha_em`. A coupling above 1 is already non-perturbative; the current threshold admits
`alpha_s = 1.285` while its own answer key calls it *"exceeds unity"*.

### FIX-4 — Never skip a HARD predicate silently (≈6 cases, 48 predicates, 38 equations)

`eval_predicates` skips unevaluable predicates by design ("conservative — never over-reject"). That is right for
*soft* hints and wrong for a **hard precondition**: `photonics_metamaterial_neg_index` has a correct, explicit
precondition that has never once executed.

1. Extend `_safe_eval`'s whitelist to cover the measured 48: `Attribute` limited to `.real`/`.imag`, `Subscript`,
   `In`/`Is`/`IsNot`, `IfExp`, `List`.
2. For any residue: a **hard** predicate that cannot be evaluated must fail the case, not pass it.
3. `skip_report()` already records every skip and nothing reads it — surface it per batch.

### FIX-5 — Triage the 1505 soft evaluable predicates (≈185 equations)

Promote to `hard` those that encode a genuine domain-of-validity. **Safe only for inequality-shaped predicates**
(`v <= c`, `0 < x < 1`, `T < Tc`) — these keep positive measure for rejection sampling. Never promote an equality
(see M9). Start with the 185 equations whose only evaluable physics is soft.

### FIX-6 — Derive coupled inputs instead of sampling them (M9)

Per function, replace independent sampling with an anchor + derivation:

| function | fix |
|---|---|
| `em_wave_relation_E_B` | sample `B0`, set `E0 := c * B0` (or `c/n * B0` when the prompt pins a medium) |
| `quantum_fidelity` | sample the eigenvalue vectors, then **normalise each to sum 1** before use |
| `led_wall_plug_efficiency` | sample `η ∈ (0,1]` and `P_electrical`, set `P_optical := η * P_electrical` |
| `flrw_metric_scale_factor_lambda` | sample the **product** `H·t` in a physical band, then split — the current `H≤1e38 Hz × t≤1e19 s` pairing is incoherent by construction |

### FIX-7 — A retroactive corpus sweep (applies FIX-1…6 to the 20,049 already banked)

Add a standalone script that runs the full gate battery — `check_input_domain_bands`, `check_regime`,
`eval_preconditions`, `check_output_regime`, `check_scale_plausibility`, `check_gt_integrity`, `check_zero_sink` —
over an **existing** stumped corpus and emits a drop-list. Without this, every gate above protects only future runs
and M10 guarantees the banked corpora stay dirty. This is also the cheapest way to re-validate the 228 findings here
against the fixed gates.

### FIX-8 — Make silent gate degradation impossible

`generate_rlvr_cases_physics.py:102-104` — any import error in `ask_gates` sets **all five** gates (C29-DET, C46, C47,
C48, C50) to `None` and the run proceeds with no warning; the call sites then no-op via `if _zero_sink else []`. Same
shape as a provider returning HTTP 200 with an error body: the failure is indistinguishable from success. Log loudly
and fail the run, or record a per-case `gates_unavailable` flag so the corpus records that it was generated ungated.

### FIX-9 — An RCGS/audit rule for GT plausibility in its own right

Every existing C-rule governs *consistency between artefacts* (prompt ↔ GT ↔ response ↔ intent). **None asserts that
the computed GT is itself physically possible.** That gap is why an answer key can state *"the ratio is unphysical"*
and still box `7.551e13 m/s` — the reward-hack class in this report. Add an audit item (next free C-number) requiring
the computed GT to satisfy its function's documented output range and the universal physical bounds of FIX-2, with the
deterministic check as the backstop and the LLM auditor as the second arm — the same two-arm pattern used for C29.

**Note on ordering:** FIX-9 is a backstop, not a substitute for FIX-1/2. The self-contradicting keys are a *symptom*
of unphysical GT reaching the authoring stage; fixing the sampler and the gates removes the input to that failure,
while FIX-9 catches whatever still gets through.

---

# Implementation record

**FIX-1 through FIX-6, FIX-8 and FIX-9 are implemented and verified. FIX-7 (retroactive sweep) was explicitly
descoped by the owner — no retrospective pass over the banked 20,049 cases.** Every gate below therefore protects
future runs only; the existing corpora keep whatever defects they already carry.

29-check regression, all green: every defect class in this report is now rejected, and every "verified NOT bad
physics" control above still passes (phase velocity > c, four-velocity, `jacobi_elliptic_functions` in [-1,1],
`elliptic_integral_e` in [1, π/2], extensive partition functions at 1e79, comoving volumes at 1e79 m³).

| fix | status | where |
|---|---|---|
| FIX-1 sidecar sync + coverage assertion | done | `scripts/physics_input_domain_sync.py` (new) |
| FIX-2 declarative output gate | done | `regime_gate.check_output_plausibility` + `data/File/_physics_output_bounds.json` (new) |
| FIX-3 coupling threshold 3.0 → 1.0 | done | `regime_gate._COUPLING_PERT_MAX` |
| FIX-4 no silent hard-predicate skip | done | `regime_gate._ALLOWED_NODES` / `is_structurally_unevaluable` / `unevaluable_hard_predicates` |
| FIX-5 promote soft → hard | done | `scripts/physics_promote_soft_predicates.py` (new) → corpus couplings |
| FIX-6 derive coupled inputs | done | `fabricator.apply_input_derivations`, wired into both input paths |
| FIX-7 retroactive sweep | **descoped** | — |
| FIX-8 no silent gate degradation | done | `generate_rlvr_cases_physics.py` import guard + per-case `gates_unavailable` |
| FIX-9 GT-plausibility audit rule | done | **C51** — `ask_gates.check_gt_plausibility` + RCGS §audit |

## Measured effect

| metric | before | after |
|---|---:|---:|
| structurally-dead hard predicates | 48 (38 eqs) | **2** (2 eqs) |
| hard evaluable predicates corpus-wide | 3922 | **4068** |
| equations with ≥1 hard evaluable predicate | 2233 | **2277** |
| equations whose only evaluable physics is soft | 185 | **140** |
| root-cause functions with an output gate | 1 of 24 | **all 24** (metadata-keyed, covers the corpus) |

The 2 surviving dead predicates are genuine method calls (`spins.min()`, a user-supplied `v_func(phi0)`) that the
sandbox correctly still refuses — but they are now *reported* rather than silently skipped.

## Corrections to this report found during implementation

- **The "201 unprotected functions" figure was wrong.** 199 of them are zero-argument constants
  (`packing_fraction_fcc`, `lorenz_number`) whose empty `params` is correct. The real hole was **2 bindable
  functions** — and they happen to be the two worst in the report, `touschek_loss_rate` (77% bad) and
  `enz_angular_frequency`. M4 above has been corrected.
- **The Tier-2 zero-GT count (53) should be re-scoped to the graded sink** — see the scope refinement above.

## Defects found and fixed en route (not in the original findings)

1. **A duplicate `scalar_bubble_b0_finite`** existed in the corpus (lines 30340 and 30387) with *different
   signatures*: `(p2, m1, m2, mu)` — the general two-mass Passarino–Veltman B₀ — and `(q2_GeV2, m_GeV, mu_GeV)`, the
   equal-mass special case. Python keeps the second; the DKG, `input_domain`, `unit_metadata` and
   `symmetry_frame_metadata` all described the first. The mismatch meant **no input band was enforceable** on it.
   The general form was verified numerically against its own documented checks
   (`B₀(0,2,2,μ=1) = −ln 4`, `B₀(0,2,1,μ=1) = −0.84839`, both exact to machine precision) and kept; the duplicate
   and its mirrored DKG node were removed. This is one of the report's own root-cause functions.
2. **A second stale-signature entry**, `tracking_resolution_mcs` (sidecar declared 7 params against a live 4), was
   silently disabling its band gate the same way. `physics_input_domain_sync.py` now classifies a param-name
   mismatch as *stale → corpus wins* automatically, rather than as an ambiguous bounds dispute.
3. **`unit_metadata.json` and `symmetry_frame_metadata.json` were stale**: missing the same 2 functions and carrying
   52 entries for equations deleted from the corpus. Both regenerated (0 regressions — all 52 confirmed absent from
   the corpus).

## Artefact-sync rule (enforced by this work)

A corpus function change must be mirrored into **four** artefacts keyed on `func_name`. The run order is:

```
scripts/physics_input_domain_sync.py            # corpus .py -> _physics_input_domain.json (+ _physics_output_bounds.json)
scripts/dkg_physics_input_domain_apply.py       # corpus     -> dkg_enriched_physics.json (hard predicates)
scripts/extract_unit_metadata.py                # corpus     -> data/physics/unit_metadata.json
scripts/build_symmetry_coordinate_tags.py       # corpus     -> data/physics/symmetry_frame_metadata.json
```

Verified after this work: corpus 3101 module-level defs, DKG 3077 equations, **0 orphans in any direction, 0
duplicate `func_name`s, 0 DKG equations missing unit metadata.**

## Open worklist — needs a physicist, not a script

1. **29 soft predicates contradict their own declared bands** at the band centre, so promoting them would reject the
   middle of the documented domain rather than outliers. Either the predicate or the band is wrong in each case.
   Listed by `python scripts/physics_promote_soft_predicates.py --check`; includes
   `em_wave_relation_E_B: 0 < E0/B0 <= c` (here the *bands* are wrong — FIX-6 fixes it by derivation),
   `ion_acoustic_wave_dispersion: T_e > T_i`, `beta_decay_q_value_electron: M_parent > M_daughter`.
2. **1 genuine bounds disagreement** between corpus and sidecar: `mosfet_body_effect` `V_th0` — sidecar `min=0`
   ("this formula is NMOS-only") vs corpus `min=-2` ("negative for pFET/depletion device"). Reported by
   `physics_input_domain_sync.py`; `--adopt-corpus` applies the corpus once decided.
3. **`em_wave_relation_E_B` in a pinned dielectric.** FIX-6 derives `E0 = c·B0` (vacuum). No corpus parameter carries
   the refractive index, so a prompt pinning `n = 1.5` (the report's `case_631`) cannot have `E/B = c/n` derived —
   it needs an `n` parameter added to the function, or such prompts must stop pinning a medium.
4. **`_SUPERLUMINAL_OK` is a judgement list.** 12 functions are exempt from the `|v| ≤ c` cap as phase/group/four
   velocities. Worth a physicist's eye before the next large run — an over-exemption silently restores the hole,
   an under-exemption rejects legitimate cases.

Backups of every mutated artefact are alongside the originals (`*.dupbak`, `*.promotebak`, `*.bak`).
