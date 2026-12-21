<!-- Auto-generated red-team report. Source: ultracode workflow red-team-physics-eval (76 agents, skeptic-verified findings). -->

# TRACER III — Physics RLVR Eval Factory: Red-Team Report

## 1. Executive Summary

This review covers the physics fork of the TRACER RLVR training-data generator: the case generator (`scripts/generate_rlvr_cases_physics.py`), the deterministic GT/rubric spine (`python/tracer_kb/rlvr_physics/`), the scoring harness (`scripts/rlvr_eval_harness_physics.py`), the orchestrator (`tracer_process/.../orchestrate_evaluation_physics.py`), the driver (`select_random_nodes_in_domain_run_evaluation_process_physics.py`), the physics DKG (`data/graph/dkg_enriched_physics.json`), and the corpus (`data/File/physics_functions_01-06-2026.py`).

**Severity counts (after grouping duplicates):**

| Severity | Distinct root-cause issues |
| -------- | -------------------------- |
| Critical | 8 |
| Major | 19 (consolidated from ~30 raw findings) |
| Minor | 7 |
| Nit | 1 |

The raw finding list contains heavy duplication: the **closest-number scoring** defect appears in ~6 findings, **temperature=1 GT non-determinism** in ~6, **bool/enum substring grading** in ~4, **unit-blind grading** in ~4, **LLM-value feasibility skip** in ~5, **Galilean-boost misapplication** in ~6, and **no-cap cross-domain union** in ~3. These are consolidated below.

**The 5 most important issues (one line each):**

1. **The deterministic scorer does not measure per-step correctness at all** — it grades each rubric item against the *closest number anywhere in the whole response*, so the central "per-step verifiable reward" claim is numerically incoherent (false PASS/FAIL, one number satisfies many items).
2. **The grader is unit-blind despite promising the model otherwise** — `_CONVERT` is hard-set to `None`; correct answers in the question's idiomatic units (eV, Å, MeV) are mass-FAILed against SI-canonical GT, poisoning the bulk of the reward signal.
3. **Boolean / implicit-constraint items (2551 of them, tagged `formula`) are graded by substring presence of the literal word "true"/"false"** — anti-correlated with physics correctness, trivially gamed, and counted in the headline score.
4. **Cross-equation data flow is dead** — `feeds_in_from`/`feeds_out_to` carry func-names but the loader matches node_ids, so **all FEEDS_INTO edges are dropped**; "compound-sequential" cases degrade into bags of independent computations while the prompt claims dependency.
5. **Zero-valued ground truth crashes the harness** (uncaught `ZeroDivisionError`), silently dropping every case whose correct answer is exactly zero (equilibrium force, CM-frame momentum, t=0 displacement).

Cross-cutting theme: **the deterministic "~85% formula-verified" reward spine — the project's entire reason for existing — is broken in five independent ways** (closest-number matching, unit-blindness, bool-substring, ZeroDivision crash, number-extraction from identifiers). Separately, the **frame-change feature** enshrines physically wrong Galilean GT for non-translational velocities, and the **LLM-value path** is both non-deterministic and unguarded against unphysical inputs.

---

## 2. Critical & Major Findings (in full)

### CRITICAL

---

#### C-1. Per-step scoring uses a global "closest number anywhere" pool — the verifiable-reward claim is numerically incoherent

- **Scope:** whole-process · **Severity:** Critical · **Confidence:** High
- **File:** `scripts/rlvr_eval_harness_physics.py`
- **Consolidates:** the duplicate major findings on "closest number in whole response," "restated inputs/hedged numbers cause false PASS," "input-echo and number-spam game GT/boost items," "no positional binding," and "phantom numbers from identifiers" — all are facets of this one defect plus C-9 below.

**Evidence:**
```
L188  nums = _extract_numbers(response)        # every number in the entire response, once
L191  results = [_score_item(it, nums, resp_low) for it in items]   # same pool to every item
L95   mv = _closest(nums, float(expected))     # closest number ANYWHERE, per item
```
Reproduced: response `'kinetic energy is 4.50e3 J. I did not compute the momentum'` → `nums=[4500.0]`; `_closest(nums, 4521.7)` returns `4500.0` (the KE answer) as the model value for the *momentum* component. Also: `'momentum p = 4521.7. KE = 4520.0'` with a KE item expecting `4525.0` → `_closest` picks `4521.7` (the stated momentum) over the stated KE.

**Why it matters:** The system's core thesis (CLAUDE.md, invariant 8) is per-step / per-component verifiable reward. The scorer never binds a number to the quantity it answers: any response number can satisfy any rubric item, a closer distractor can fail a correct one, and a model that answers only the final step can "pass" intermediate items by coincidence. For a training-data generator this silently emits **mislabeled SFT/DPO/GRPO reward**. The relative-distance metric masks the bug in easy, well-separated cases — but that is coincidental correctness, not the contract.

**Concrete fix:** Bind each item to its own answer slot. (1) Require a structured answer block keyed by `item_id` (or `equation_id` + `GTComponent.path` — the schema already carries these, `types.py:109,140,207-211`) and score `item_id → value` directly. (2) Prose fallback: locate the number adjacent to the item's quantity label/equation within a local window, not min-over-global-pool. (3) Consume matched numbers (greedy, in order) so one token cannot satisfy multiple distinct components. (4) Keep the existing scale-aware tolerance compare once slotted.

---

#### C-2. Grader never converts units — correct non-SI answers scored FAIL; the system prompt promises conversion that does not exist

- **Scope:** whole-process · **Severity:** Critical · **Confidence:** High
- **File:** `scripts/rlvr_eval_harness_physics.py`
- **Consolidates:** the major-severity duplicates "Harness claims SI-unit-aware comparison but `_CONVERT` is None" and the unit-blind facets of several other findings.

**Evidence:**
```
L8    docstring: "SI-unit awareness via the corpus convert_units when a unit is given"
L35-40 try: from ...physics_eval_bridge import load_physics_corpus; _CONVERT = None
       except: load_physics_corpus = None; _CONVERT = None      # _CONVERT permanently None
L94-105 mv = _closest(nums, float(expected)); ok,_ = _scale_ok(mv, float(expected), ...)  # item['unit'] never read
```
`load_physics_corpus` is imported but never called; grep for `unit` in the scoring path returns only the docstring/comment. Reproduced: GT band gap `1.12 eV` stored as `expected=1.7944e-19 J`; model answers `"1.12 eV"`; `_closest` picks `1.12`; `_scale_ok(1.12, 1.79e-19)` → FAIL (rel error 6.2e20%).

The system prompt actively induces the failure: `config/rcgs_v2_system_prompt_physics.md` §4 L54 instructs the model to *"Report each answer in the units of the question … not forced to SI"* and falsely promises *"the grader converts the model's stated-unit answer before comparing, so a correct value expressed in the question's units scores correct."* §6 L84 forbids parenthetical conversions, so the SI value never coincidentally appears. `units_mix=auto/aggressive` (the orchestrator default) guarantees the model's natural answer units are non-SI.

**Why it matters:** This corrupts the formula-verified portion (~85% of checks) for **every case whose idiomatic answer unit differs from SI** (eV vs J, Å vs m, MeV vs J, bar vs Pa) — the common case, not an edge case. Correct answers are systematically FAILed. Tellingly, the *separate* LLM poison-analysis prompt (`orchestrate_evaluation_physics.py:581-582`) documents the intended-but-absent behavior ("compare the PHYSICAL quantity, not the printed digits, when the units differ"); the deterministic grader omits exactly this.

**Concrete fix:** (1) Wire the converter the docstring advertises: add `--corpus-path`, set `_CONVERT = getattr(load_physics_corpus(corpus_path), "convert_units", None)` (mirror `generate_rlvr_cases_physics.py:277-284`). (2) In the numeric branch, when `item.get("unit")` is set, parse the unit token adjacent to each candidate number, convert from stated unit → `item['unit']` via `_CONVERT`, then run `_closest`/`_scale_ok` in canonical units (dimension-locked; catch incompatible-dimension raises). (3) When a unit is declared but no conversion is possible, mark the item **UNVERIFIED** (excluded from PASS/FAIL) and warn — never silently FAIL. (4) Fix the false promise in §4 L54 / §6 L82-84. Until (1)–(3) land, do not export units_mix PASS/FAIL as reward.

---

#### C-3. Boolean / implicit-constraint items (`expected=True`) graded by literal substring "true"/"false" — physically meaningless, tagged `formula`

- **Scope:** whole-process · **Severity:** Critical · **Confidence:** High
- **File:** `scripts/rlvr_eval_harness_physics.py`
- **Consolidates:** the major duplicates "Boolean rubric items pass on substring presence" and "Bool/enum graded by raw substring" (the bool half; enum half → C-12).

**Evidence:**
```
rubric.py:186-208  emits IC items with check_type="formula", expected=True, description=<NL physics claim>
harness L88-93     if isinstance(expected, bool): want = "true" if expected else "false"
                   res["result"] = "PASS" if want in resp_low else "FAIL"
```
Reproduced with the real Bragg IC (`"Arcsine argument must lie in [-1,1]: n*wavelength <= 2*d_spacing or no real Bragg angle exists."`): a WRONG answer *"It is not true that the Bragg condition holds; no reflection is possible."* → PASS (contains "true" inside "not true"); a CORRECT answer *"Bragg condition satisfied; a real reflection exists"* → FAIL. The DKG contains exactly **2551** formula-verified ICs, all of which become `formula`-tagged `expected=True` items.

**Why it matters:** Grading a physics constraint by whether the word "true" appears is anti-correlated with correctness and trivially gamed. These items flow into `summary.n_pass/n_fail` → `overall_pct` and `d_c_weighted_pct` (the headline and reward metrics). A physically perfect 5-item rubric solution scored 2/5 because 3 IC items lacked the literal "true". The `compare_kind="bool_exact"` the typed contract carries (`types.py:212-215`) is **never read** by the harness.

> Correction carried from verification: the corruption lands on `overall_pct`/`d_c_weighted_pct`, **not** `formula_pct` — the physics harness emits a single `deterministic` pass that the orchestrator's `_PASS_NAME_MAP` does not match to "formula", so `formula_pct` computes 0/0 (a separate dead-metric bug, see remediation). Severity is unchanged because the affected metrics *are* the reward.

**Concrete fix:** Remove the `isinstance(expected, bool)` substring branch (harness L89-93) for physics-claim ICs. Then either (a) compile each IC into a real numeric/inequality predicate evaluated against the model's extracted values (true deterministic verification — e.g. parse `n*wavelength <= 2*d_spacing`), or (b) route IC items to `check_type="llm_judge"` (gated on a judge key; accepts they count as judge-lane not formula-lane), or (c) drop them. Separately fix the disconnected `formula_pct` so per-check-type metrics are not silently 0/0.

---

#### C-4. `feeds_in_from`/`feeds_out_to` are func-names but the loader matches node_ids → ALL FEEDS_INTO edges dropped (chain slicing, topo order, cross-step GT propagation dead)

- **Scope:** both · **Severity:** Critical · **Confidence:** High
- **File:** `python/tracer_kb/rlvr_physics/graph.py`
- **Consolidates:** the major finding "Combined cases have no realized output→input chaining" (the edge-layer half) is the same root cause surfaced downstream.

**Evidence:**
```
graph.py:123-128  for upstream in eq.get("feeds_in_from") or []:
                      if upstream not in self._equations: continue   # _equations keyed by node_id
                      self._g.add_edge(upstream, eid, type="FEEDS_INTO")
```
Measured on `dkg_enriched_physics.json` (3116 eqs): `feeds_in_from` unique=1481, **match node_id=0, match func_name=1481**; `feeds_out_to` unique=1154, match node_id=0, match func_name=1154; `y_as_x` present on 1481 eqs (func-names). Finance `dkg_enriched.json`: match node_id=257/257. Loaded physics graph: **`FEEDS_INTO edges = 0`** (finance: 555). `chain_from('eq:bragg-law-wavelength', depth=6)` returns only `['eq:bragg-law-wavelength']`. For the combined slice `[bragg, structure-factor-fcc, debye-waller]`, `topological_order` returns them with **0 internal FEEDS_INTO edges** — in this case the *reverse* of true data flow. The Go builder serializes the edge as `y_as_x` (func-names; `physicsgraph/document.go:57`, `parse_test.go:99`).

**Why it matters:** Three consequences on the live combined path: (a) `chain_from`/ChainStrategy collapse non-combined cases to a single equation; (b) `compute_ground_truth`'s downstream alias propagation (`ground_truth.py:52-56`, filtered by `if downstream in set(order)`) never fires — no upstream output flows to a downstream input; (c) `topological_order` over a combined slice is edgeless → arbitrary order. Compounded by C-8: physics outputs are synthetic `var:out--<funcslug>` stubs that never equal any downstream input variable_id, so even the var-id bridge cannot connect steps. The `CompoundSequentialRenderer` presents the case as a dependent sequence (the prompt says *"using your result from Q2…"*), but sub-question N's GT bears no relation to N−1's answer. **A model that correctly chains a→b is graded WRONG; one that ignores part (a) is graded right.** This is silent corruption of the headline compound-sequential training signal — plausible-looking bad data with no error.

**Concrete fix:** In `graph.py` `load()` / `_rebuild_from_maps()`: build `fn2id = {eq['func_name']: eid for eid, eq in self._equations.items() if eq.get('func_name')}`; when adding FEEDS_INTO, read **both** `y_as_x` (the Go builder's actual field) and `feeds_in_from`/`feeds_out_to`, resolving each through `fn2id` (accept direct `eq:`-prefixed ids) before the `in self._equations` check. Apply identical resolution in `ground_truth.py` where `feeds_out_to` is intersected with `order`. Add a regression assertion mirroring finance: loaded physics graph has FEEDS_INTO > 0 and `chain_from('eq:bragg-law-wavelength')` returns > 1 node. Best long-term: normalize these fields to node_ids at DKG-build time in the Go pipeline, plus a CI invariant that they resolve to known node_ids (the build silently tolerated 1481 unresolvable refs).

---

#### C-5. Zero-valued ground truth crashes the scoring harness (uncaught `ZeroDivisionError`) — kills the whole case's eval

- **Scope:** whole-process · **Severity:** Critical · **Confidence:** High
- **File:** `scripts/rlvr_eval_harness_physics.py`

**Evidence:**
```
L61-65 _scale_ok: floor = max(tol_abs, abs(expected) * 1e-12)
                  rel_err = abs_err / max(abs(expected), floor)
```
When `expected==0.0` and `tol_abs==0.0`, `floor=0` and the denominator `max(0,0)=0` → ZeroDivisionError. `tol_abs` is `0.0` everywhere it is set (`physics_eval_bridge.py:157` default; `rubric.py:128,149`; boost item `generate_rlvr_cases_physics.py:719`; intermediate items pass no `tol_abs` → harness defaults `0.0`). Reproduced through the real `_score_item`: item `{expected:0.0, tolerance:1e-3, tol_abs:0.0}` with a response containing `'0'` → "CONFIRMED ZeroDivisionError." Even a **correct** zero answer crashes. There is no try/except around `_score_item` in `main` (L191); `eval_report.json` is written only at L252, after the crash.

**Why it matters:** Exactly-zero is a routine correct GT in physics — net force at equilibrium, Galilean boost `v'=v-u` when `v=u` (an explicit feature of the frame generator), total momentum in the CM frame, displacement/velocity at t=0, vanishing field components. `0.0` is a reachable non-filtered GT leaf (`_leaf_is_finite(0.0)` is True). Blast radius: in the batch path the resulting `CalledProcessError`/`RuntimeError` are in `_EXC_TYPES` and caught → the case is **silently dropped** (a WARNING); in the standalone `--step 2` path it aborts. Either way the datum is silently lost.

**Concrete fix:** Make the denominator unconditionally non-zero and treat `expected==0` as absolute-only:
```python
abs_err = abs(model_v - expected)
denom = max(abs(expected), tol_abs, 1e-300)
rel_err = abs_err / denom
abs_floor = max(tol_abs, 1e-12)
ok = (rel_err <= tol_rel) or (abs_err <= abs_floor)
```
Additionally set a sensible non-zero default `tol_abs` for zero/near-zero GT leaves at rubric-compile time (derive from the scale of `inputs_used` or a small dimensioned epsilon). Defense-in-depth: wrap per-item scoring in `try/except` so a single bad item degrades to ERROR rather than dropping the whole case, ensuring `eval_report.json` is always written.

---

#### C-6. Galilean `v'=v-u` boost applied to non-translational velocities (phase/group/RMS/Fermi/sound/drift/Hubble) — physically wrong GT enshrined as a formula rubric item

- **Scope:** both · **Severity:** Critical · **Confidence:** High
- **File:** `scripts/generate_rlvr_cases_physics.py`
- **Consolidates:** the related major findings "name-only relativ/lorentz filter misses GR/cosmology," "one boost u applied to every covariant step / median of non-translational speeds," and the velocity facets of the adversarial frame-boost findings. (The relativistic-name-filter and single-u facets are also reported separately as Major M-1/M-3 because they have distinct fixes.)

**Evidence:**
```
generate_rlvr_cases_physics.py:212-213  if qkind == "velocity": return base - u, "Galilean velocity boost: v' = v - u"
slicer.py:257-260  _FRAME_COVARIANT_KINDS = {"velocity", "momentum", "force", "acceleration", ...}
slicer.py:286-298  is_frame_dependent(...) returns True whenever _output_quantity_kind == "velocity"  # no name filter
generate_rlvr_cases_physics.py:713-721  emit RubricItem(check_type="formula", expected=boosted, visibility="stated", d_c_weight=1.0)
```
The only name exclusion is L669 `if "relativ" in fn or "lorentz" in fn: continue`. DKG has **247** distinct `economic_type=="velocity"` variables; of 115 velocity-output equations, **all 115 have executable implementations** and flow through the boost. Named offenders confirmed present and reachable: `fermi_velocity`, `phonon_group_velocity`, `rms_speed`, `thermal_velocity_electron/ion`, `carrier_drift_velocity`, `speed_of_sound_ideal_gas/liquid/solid_rod`, `escape_velocity`, `hubble_flow_velocity`, `waveguide_phase_velocity`, plus `four_velocity` (slips past the relativistic filter). Boost magnitude is non-degenerate (`_choose_boost_velocity`: median |v| × {0.3,0.5,0.7}), so the result materially differs from truth.

**Why it matters:** `v − u` is the Galilean boost law **only for the translational velocity of a body**. A sound speed is frame-invariant relative to its medium; RMS/thermal/Fermi speeds are statistical (the distribution shifts, not `v_rms − u`); group/phase/wave speeds are medium properties; drift is a transport quantity; Hubble flow is cosmological recession (can exceed c). None transform as `v−u`. The boosted values are emitted as `d_c_weight=1.0` formula checks → corrupt RLVR reward, violating the core invariant that GT is correct and machine-verifiable. >90% of the 115 velocity outputs are non-translational, so a frame-change case is **far more likely wrong than right**. Fires only under `--require-frame-change` (default off, but the driver appends it on request).

**Concrete fix:** Do not key boost-admissibility on the coarse `economic_type=="velocity"`. (1) Add a curated translational-velocity func-name allowlist (e.g. `kinematic_equations_velocity`, `projectile_*`, `free_fall_velocity`, `escape_velocity`, `orbital_velocity_circular`, `tsiolkovsky_rocket_equation`) OR an explicit DKG `is_translational_velocity` flag, and gate `_galilean_boost`'s velocity branch and `is_frame_dependent` on it. (2) For all other velocity-kind outputs, mark frame-change `not_possible` (emit no formula GT) or route to LLM-judge with a note that the naive boost does not apply. (3) Broaden the L669 relativistic exclusion to also catch `four_velocity`/proper-velocity quantities. (See M-1 for the GR/cosmology domain gate and M-3 for the per-scenario `u`.)

---

#### C-7. Frame-boost rubric tolerance: absolute value stored in the RELATIVE-tolerance field → frame-change items effectively ungraded for any |value|>1

- **Scope:** both · **Severity:** Critical · **Confidence:** High
- **File:** `scripts/generate_rlvr_cases_physics.py`

**Evidence:**
```
generate_rlvr_cases_physics.py:718-720  RubricItem(expected=boosted, compare_kind="scalar_tol",
                                          tolerance=max(abs(boosted) * 1e-3, 1e-9), tol_abs=0.0)
rlvr_eval_harness_physics.py:71          tol_rel = float(item.get("tolerance", 1e-3) or 1e-3)   # read as RELATIVE
```
Normal GT items correctly set `tolerance=comp.tol_rel` (=1e-3, `rubric.py:149`). The boost item instead puts an **absolute** band `abs(boosted)*1e-3` into the field the harness treats as a fraction. Reproduced with the real `_scale_ok`: for `boosted=5000`, `tolerance=5.0`, so the test is `rel_err <= 5.0` = a **±500% acceptance band**; model answers of 100, 1000, 30000, 0, and −5000 m/s all PASS. The band magnitude scales with the value (larger value → looser).

**Why it matters:** The `{eq}__frame_Sprime` item is the **only** rubric check grading the boosted frame-S′ value — the entire reward for the `--require-frame-change` capability. With `tol_abs=0.0`, only the broken relative branch can pass, so the feature that exists to grade frame transforms accepts almost any number → RLVR rewards wrong frame answers.

**Concrete fix:** Store a relative tolerance in the relative field: `tolerance=1e-3, tol_abs=max(abs(boosted)*1e-9, 1e-12)` (or, for a genuine absolute band, `tolerance=1e-3, tol_abs=abs(boosted)*1e-3`). Add a Pydantic validator on `RubricItem` (`types.py:204`) asserting `0 < tolerance <= 1` for `scalar_tol` items so this class of bug fails loudly. Re-run any already-generated frame-change cases.

---

#### C-8. Feasibility validate/repair skipped on the LLM-value path; finiteness is the only backstop → negative mass / negative energy / unphysical-but-finite values enshrined as GT

- **Scope:** both · **Severity:** Critical · **Confidence:** High
- **File:** `python/tracer_kb/rlvr_physics/pipeline.py`
- **Consolidates:** the multiple major-severity duplicates ("feasibility uses finance economic-types," "LLM path skips feasibility," "finite-but-unphysical GT enshrined") that all reduce to: GT leaves have no robust physical-sanity gate.

**Evidence:**
```
pipeline.py:305-313  if not llm_used:  <feasibility validate/repair>   # skipped when LLM chose values
                     # comment: "LLM-chosen physical values are TRUSTED ... GT finiteness ... is the backstop"
ground_truth.py:109  if not gv.finite:   # the ONLY gate that fails a GT step
feasibility.py:22-24 _MUST_BE_POSITIVE = {"rate","volatility","weight","count","time"}   # finance-keyed
```
Demonstrated with real corpus functions: `kinetic_energy_classical(m=-5,v=10) = -250.0` (finite, negative energy) and `momentum_classical(m=-5,v=10) = -50` (finite) both pass `gv.finite` and become GT. `@enforce_units` only tags/converts units — no sign validation. `_MUST_BE_POSITIVE` is finance-keyed, so mass/energy/temperature are never positivity-checked even on the deterministic path; on the LLM path the whole feasibility step is bypassed. The C11 LLM "physical sanity" audit runs only inside `_generate_prose`, **after** GT is frozen, and degrades open (`{"passed": True}` on exception) — it cannot reject a bad GT leaf. Independent regime-mismatch case fires even deterministically: signed velocity range is `(-3e8, 3e8)`, so a fabricated speed near c fed into a *classical* KE/momentum yields a finite, regime-wrong GT.

**Why it matters:** A finite-but-unphysical value (negative mass, negative absolute temperature, speed ≥ c, regime mismatch) is never rejected; the rubric locks to it and the harness rewards a model that reproduces, e.g., a negative kinetic energy. Wrong GT enshrined as training reward defeats the system's central guarantee (invariant 1).

**Concrete fix:** Add a hard physical-invariant gate on **inputs** and on **GT leaves** that runs regardless of value source (only the `valid_range` *clamp* may be skipped for LLM values; hard invariants must never be skipped). (1) In `ground_truth.py`, after `build_gt_value`+finiteness, add a per-leaf sanity check keyed on the output variable's `quantity_kind`: mass>0, absolute T>0, energies≥0 where the kind requires, 0≤prob≤1, |v|<c with margin; on violation `status="failed"`. (2) In `pipeline.py:287-304`, validate LLM-chosen inputs against the same invariants before accepting (reject → fall back to fabricated, or drop). (3) Replace/augment `feasibility._MUST_BE_POSITIVE` with a `quantity_kind`-keyed map (reuse the sign info already in `physics_eval_bridge.QUANTITY_RANGES`). (4) Tighten `QUANTITY_RANGES` so classical-regime functions cannot be fed a near-c speed. (5) Do not rely on C11 for GT sanity.

---

### MAJOR

---

#### M-1. Name-only `relativ`/`lorentz` filter misses GR/cosmology quantities → Galilean boost mislabels Hubble velocity, geodesic velocity, Schwarzschild surface gravity

- **Scope:** both · **Severity:** Major · **Confidence:** High
- **File:** `scripts/generate_rlvr_cases_physics.py`

**Evidence:** The only regime guard is the substring test L669-670; `pipeline.py:257` hardcodes `regime="lab"` and it is never consulted. Verified offenders whose func-name lacks both tokens: `hubble_flow_velocity` (base 7000 km/s → boosted 6950 — and `u` is m/s while output is km/s, also a unit mix), `hubble_parameter_lcdm` (80→30), `geodesic_circular_velocity` (1e8→99999950). These produce **new, physically-invalid `v−u` values** as graded GT. (Acceleration offenders like `surface_gravity_schwarzschild` are returned numerically unchanged but with a physically false "Galilean invariant" rationale; `four_momentum` returns a 4-vector and is skipped by the scalar gate, so the flagship momentum example does not actually fire.)

**Why it matters:** Hubble flow is metric expansion (can exceed c, not a Galilean boost); geodesic circular velocity is GR with no global inertial frame. The substring filter is a fragile, incomplete regime classifier over 3116 equations and is the sole guard. Real but narrower than the velocity-kind defect (C-6): 3 of the 7 cited fire, under the opt-in flag.

**Concrete fix:** Replace the name-substring guard with a domain/regime gate from the DKG: read `node_data(eq).get("domain")` and refuse the Galilean boost for any equation in a non-Galilean regime — domains containing "Relativity," "Cosmology," "Quantum," or GR-astrophysics. Record `status="not_possible_relativistic_regime"` (→ LLM-judge, no fabricated GT) or apply a Lorentz-aware transform. Also gate the acceleration "Galilean invariant" rationale on the same check, and convert units before any velocity boost.

---

#### M-2. `needs_parameter` path asks for "the mass and velocity" of quantities that have neither (canonical/generalized/photon momentum, angular_velocity, power, angular_momentum)

- **Scope:** both · **Severity:** Major · **Confidence:** High
- **File:** `scripts/generate_rlvr_cases_physics.py`

**Evidence:**
```
L694  need = "mass" if qk == "momentum" else "mass and velocity"
L697  law = 'needs_parameter: state the {need} that produced this quantity; LLM-judge verifies the transform'
```
`_galilean_boost` returns `None` for power/angular_velocity/angular_momentum (only velocity/momentum/energy/force/acceleration handled), so these always hit this path. After the relativistic skip, **46 power + 38 angular_velocity + 1 angular_momentum = 85 equations** reach the wrong instruction. Momentum funcs with zero mass inputs (`photon_momentum`, `generalized_momentum`, `canonical_transformation_generating_function`, `cyclic_coordinate_conservation` — 7 of 11 momentum eqs) get *"state the mass that produced this quantity."* Printed absurdities include `stefan_boltzmann_power`, `cyclotron_frequency`, `plasma_frequency_metal` → *"state the mass and velocity."*

**Why it matters:** `angular_velocity` ω is invariant under a translational boost (asking for a transform is wrong); power transforms as `P'=F·(v−u)` (needs F and v); photon/canonical/generalized momentum are not `m·v`. The instruction handed to both the authoring LLM and the LLM-judge is physically incorrect → the judge grades an ill-posed transform. Bounded to `--require-frame-change`; does not enshrine wrong numeric GT (boosted value stays `None`), hence Major not Critical.

**Concrete fix:** Make the emitter quantity-kind-aware: (1) angular_velocity/angular_momentum under a translational boost → "unchanged (invariant)" with a formula-checkable item, no parameter request. (2) Mechanical power → "state F and v; P'=F·(v−u)"; radiative/thermal power (Stefan-Boltzmann, Fourier, Larmor, Newton cooling) → `not_possible`. (3) Momentum with no identifiable mass input → `not_possible`/skip, never "state the mass." Replace the generic L694 fallback with a per-qk dispatch; consider narrowing `_FRAME_COVARIANT_KINDS` so angular_velocity is not blanket-flagged for translational boosts.

---

#### M-3. One boost `u` chosen per case and applied to every covariant step; `u` scaled by non-translational speeds; combined cases span ~46 eqs across 5 domains

- **Scope:** both · **Severity:** Major · **Confidence:** High
- **File:** `scripts/generate_rlvr_cases_physics.py`

**Evidence:** `u = _choose_boost_velocity(gt, ...)` (L664) once, then applied to every frame-dependent step. `_choose_boost_velocity` (L188-203) medians **all** velocity-kind step outputs — including `speed_of_sound_ideal_gas`, `rms_speed`, `alfven_velocity`, `waveguide_phase_velocity`, `fermi_velocity` — to scale `u`. The driver adds each chosen eq's full transitive `feeds_out_to` chain with no cap; seed `taylor_sedov_blast_wave` mixes detonation velocity + Rankine-Hugoniot + magnetosonic + Alfvén speeds across 3 domains, all boosted by one median-derived `u`. 104 dynamical-problem slices contain ≥3 boostable non-relativistic velocity outputs.

**Why it matters:** A single inertial boost is a property of one physical scenario. Applying one `u` to unrelated bodies in unrelated equations is incoherent; `u`'s magnitude is the arbitrary median of physically irrelevant characteristic speeds. The case is tagged with one domain/`dynamical_problem` while spanning many, so the "compound dynamical problem" framing is false. Fires ~15% of runs.

**Concrete fix:** (1) Make `u` scenario-local: derive it from the translational velocity of the actual boosted body (the specific equation's velocity input/output), never a median mixing sound/Alfvén/phase/thermal speeds; in `_choose_boost_velocity` exclude non-translational kinds; refuse boosted GT (use `needs_parameter`/judge) when no genuine translational velocity exists. (2) Cap and domain-filter the `feeds_out_to` union in the driver so a dynamical problem stays within one domain/scenario, then apply one boost only to equations sharing the boosted body/frame.

---

#### M-4. Coordinate-transform pull-in bolts an unrelated spherical/cartesian conversion onto any slice, breaking compound-sequential coherence

- **Scope:** both · **Severity:** Major · **Confidence:** High
- **File:** `python/tracer_kb/rlvr_physics/pipeline.py`

**Evidence:** `_ensure_coordinate_transform` (L62-76) appends a hardcoded `eq:{spherical,cartesian,cylindrical}-to-*` (all four present, executable) to `eq_ids` when `--require-coordinate-transform` and the slice lacks one. Reproduced on the production corpus path: `generate_gt_only(eq_ids=['eq:bragg-law-wavelength'], require_coordinate_transform=True)` → slice `('eq:spherical-to-cartesian','eq:bragg-law-wavelength')`; the converter executes as a vector and emits graded `gt_001/002/003` + `ic_004` items. Its inputs are fresh fabricated `r/θ/φ` leaves; its output feeds nothing in the slice. (The keyless DKGExecutor path instead *drops* it — tuple rejected — so the flag silently no-ops there.)

**Why it matters:** The converter is selected for existence, not relevance, so a Bragg/thermodynamics case acquires an isolated "convert these coordinates" sub-question with zero data-flow connection — violating the compound-sequential principle, and prompt C12 surfaces it as a STATED sub-question so the incoherence reaches the rendered prose. Opt-in; the dynamical problem's own GT stays correct, hence Major.

**Concrete fix:** Honor the flag only when the slice already contains a vector/tensor output (use `slicer.is_coordinate_dependent` / `GTValue.kind in {vector,tensor}`); otherwise record `status="not_possible_with_these_equations"` exactly like `--require-frame-change`, and do not call `_ensure_coordinate_transform`. If pull-in is genuinely desired, wire the converter's inputs to an existing slice vector so it joins the chain. Report unsatisfiable rather than masking it on the keyless path.

---

#### M-5. Dict-returning functions are double-graded: same values emitted as both `gt_` components (stated, w=1.0) and `int_` intermediates (implicit, w=0.3)

- **Scope:** both · **Severity:** Major · **Confidence:** High
- **File:** `python/tracer_kb/rlvr_physics/physics_eval_bridge.py`

**Evidence:** `execute_with_intermediates` (L253-257) sets `intermediates = dict(out)` for any non-`{real,imag}` dict return; `ground_truth.py:106-107` then flattens that **same** dict into components. `rubric.py:133-153` emits a `gt_` item per component (`visibility="stated"`, `d_c_weight=1.0`); `rubric.py:156-176` emits an `int_` item per intermediate key (`visibility="implicit"`, `d_c_weight=0.3`). For a flat dict the paths are byte-identical, so the same scalar contributes `1.0 + 0.3 = 1.3` to `total_d_c` (`rubric.py:313`, no dedup), and `_score_item` gives both the same PASS/FAIL. AST scan: **108** corpus functions return a dict (e.g. `kubo_hall_conductivity_bloch`, `topo_berry_curvature_chern_dvector`).

**Why it matters:** Identical scalars graded twice with conflicting visibility (simultaneously "stated" and "implicit") and double-counted weight skews the d_c-weighted reward toward dict-returning equations (~3.4% of corpus). Does not enshrine wrong GT, hence Major.

**Concrete fix:** When the GT return is a dict (already flattened into `gt_` components), set `raw_intermediates=None` for that step in `ground_truth.py`/`execute_with_intermediates` so no `int_` items are produced. Alternatively, in `rubric.py:156-176` skip any intermediate whose key matches an existing component path for the same step.

---

#### M-6. Combined "dynamical problem" cases have no realized output→input chaining (generic `var:out--<func>` outputs match no downstream input var)

- **Scope:** whole-process · **Severity:** Major · **Confidence:** High
- **File:** `python/tracer_kb/rlvr_physics/ground_truth.py`

**Evidence:** `ground_truth.py:77` routes upstream→downstream only when `iv_var_id == out_var`. Over the DKG, of 2044 resolvable `feeds_out_to` edges, **0** have the upstream `output_variable.variable_id` equal to any downstream input variable_id; all 3116 outputs use `var:out--<func>`. Bragg out=`var:out--bragg-law-wavelength`; downstream `eq:structure-factor-fcc` inputs=[f_atom,h,k,l], `eq:debye-waller-factor`=[b_factor, var:d-spacing--length] — only a shared *leaf* (`d_spacing`) links them. Live run: every step fed solely by fabricated leaves. Only 4/2044 edges accidentally chain via the unrelated `working[func_name]` key (coincidental param naming).

**Why it matters:** Even after fixing the edge bug (C-4), the alias bridge cannot connect steps. A "combined dynamical-problem case" is a set of independent computations sharing some inputs, not a sequence where answer N unlocks N+1, yet `R6`/`C3` assert and the prose claims a multi-hop dependency that the GT never has. Per-step GT values are individually correct (no wrong GT), so Major.

**Concrete fix:** Two coordinated fixes. (1) Edge layer per C-4. (2) Data-flow layer: either author/normalize the DKG so an upstream output variable_id equals the downstream input variable_id it feeds (true `y_as_x`), enabling real propagation; OR detect when a slice has no real data-flow chain and **label/render it "parallel / shared-input" rather than "compound-sequential,"** relaxing R6/C3 so the prompt does not say "using your result from Q2." Remove or formalize the accidental `working[func_name]` propagation.

---

#### M-7. step_1b key gate requires `ANTHROPIC_API_KEY` but the configured response model is Gemini; subject model contradicts `model_roles.subject=claude-opus-4-8`

- **Scope:** both · **Severity:** Major · **Confidence:** High
- **File:** `tracer_process/evaluation_cases_creation/config_evaluation_physics.json`

**Evidence:** `response_generation: {model:"gemini-3.1-pro-preview", provider:"gemini"}` (L42-44) but `required_env_vars.step_1b: ["ANTHROPIC_API_KEY"]` (L149-154). `step_1b_respond` raises if `ANTHROPIC_API_KEY` missing, then calls the Gemini model which reads `GEMINI_API_KEY` (`orchestrate:364`). `model_roles.subject="claude-opus-4-8"` (L88-94). The git diff (commit 930151b) shows `response_generation` was changed from opus→gemini and the `_model_note` deleted, but `required_env_vars`, `model_roles.subject`, and `api._note` were not updated — an unintentional half-edit.

**Why it matters:** With only `GEMINI_API_KEY`, step_1b aborts ("requires ANTHROPIC_API_KEY"); with only `ANTHROPIC_API_KEY`, the gate passes but the Gemini call runs with an empty key and fails. Separately, running Gemini as subject contradicts the documented "subject=opus" contract — the eval measures a different model than the metadata claims.

**Concrete fix:** Derive `required_env_vars.step_1b` from the response model's provider (compute from the same model-string dispatch `_get_response_from_prompt` uses, so gate and call never diverge). Then reconcile the subject: either intentionally make Gemini the subject (update `model_roles.subject`, restore `_model_note`, fix `api._note`, record true subject in `run_meta`) or revert to opus. (Note: the `subject_instance==judge_instance` isolation gate referenced by `_isolation_note` is not implemented in `release_gates.py`; see M-19.)

---

#### M-8. NEVER_STATED rubric coverage is structurally zero in the physics fork — a claimed core invariant is never exercised

- **Scope:** whole-process · **Severity:** Major · **Confidence:** High
- **File:** `python/tracer_kb/rlvr_physics/rubric.py`

**Evidence:** `rubric.py:188` `vis = "never_stated" if ic.get("never_stated") else "implicit"`. Across 3116 equations / 8462 implicit_constraints, **0** have `never_stated=True` (the field is absent on every IC). Overlays (the other llm_judge source) = 0. `confusable_with` = 0 across all 7182 variables, so the alternate never_stated source (`trap_designer.py:54`) is also zero. The slicer's `n_hidden` and `n_confusable` D_C terms (`slicer.py:195-208`) are pinned to 0.

**Why it matters:** CLAUDE.md invariant 3 ("hidden difficulty," NEVER_STATED constraints) is a headline capability. With 0 flags and 0 overlays, the eval emits **no never_stated items and no KB-sourced llm_judge items** — the hidden-constraint surface and the judgment/communication ~10-15% surface are nominal, not real, and two D_C components are dead. Compounded by M-9 (5911 judge ICs discarded).

**Concrete fix:** (1) Honesty: log per-case counts of emitted never_stated and llm_judge items; assert/warn when both are 0; stop any report implying those surfaces are exercised. (2) Coverage: enrich the DKG so ICs carry a real `never_stated` flag and add overlays/`confusable_with` pairs, OR derive never-stated method items programmatically ("declare the reference frame," "verify the conserved quantity," "choose the correct regime/coordinate system") and stop discarding the 5911 `verification=="llm_judge"` ICs (route them to `ov_`/llm_judge items — they already carry `judge_rubric`). Apply the same fix to the examiner path (`constraint_miner.py:50/65`).

---

#### M-9. 5911 llm_judge implicit constraints silently dropped; with 0 overlays the entire judge lane is empty

- **Scope:** whole-process · **Severity:** Major · **Confidence:** High
- **File:** `python/tracer_kb/rlvr_physics/rubric.py`

**Evidence:** `rubric.py:179-181` keeps only `ic.get("verification") == "formula"`; DKG distribution is `{"llm_judge": 5911, "formula": 2551}` (8462 total). All 5911 llm_judge ICs carry a non-empty `judge_rubric` and are never emitted in any lane. The only llm_judge items come from overlays (L240-258), of which there are 0. Harness `to_judge` is therefore always empty and `llm_judge_run` stays False. Example dropped rubrics on Bragg: *"Did the answer assume kinematical single-scattering elastic diffraction? yes/no"*, *"Is the resulting wavelength ≤ 2·d_spacing? yes/no"* — exactly the domain-of-validity checks the design wants.

**Why it matters:** The judge-covered quality dimension (~10-15% per the thesis) produces **nothing** for physics; rich regime/domain-of-validity constraints authored as judge rubrics are discarded. The eval claims a formula+judge split (CLAUDE.md L7) it does not deliver.

**Concrete fix:** In `rubric.py`, add a third IC pass that emits `verification=="llm_judge"` ICs as `RubricItem(check_type="llm_judge", description=ic["judge_rubric"], expected=True, visibility per ic.get("never_stated"))`, routed through `_filter_relevant_implicit_constraints`. These then reach the harness `to_judge` lane and are scored when a judge key is present (and correctly remain SKIP on the keyless path). Surface per-case counts of judge ICs emitted vs dropped. Also fix `constraint_miner.py:48-64` (it mislabels llm_judge ICs as `formula`) if that path is ever activated.

---

#### M-10. Per-step verifiability collapses to one output number/step — intermediates exist only for dict-returning functions

- **Scope:** whole-process · **Severity:** Major · **Confidence:** High
- **File:** `python/tracer_kb/rlvr_physics/physics_eval_bridge.py`

**Evidence:** `execute_with_intermediates` (L243-257) returns `intermediates={}` unless the return is a non-`{real,imag}` dict; the docstring concedes *"settrace yields little for the scipy-backed calculus-first corpus."* AST scan: of 3151 top-level functions only **108 (3.4%)** return a dict; ~96.6% are scalar/other → no `int_` rows. The fork **regressed** vs finance, whose `DKGExecutor` captures intermediate locals via `sys.settrace` for any function. The only generated rubrics with `int_` items are finance equations run through the finance executor.

**Why it matters:** The "compound sequential, every intermediate graded" principle is unrealized: the typical scalar step's only check is its single output number, which is then matched against a global pool (C-1). There is no verification of the reasoning path. Degrades coverage, does not corrupt GT, hence Major.

**Concrete fix:** (a) Restore per-step intermediates: re-enable settrace local capture (already implemented in `DKGExecutor`, `executor.py:116-135`) inside `PhysicsExecutor`, or have the DKG declare named sub-expressions per equation and grade them in `int_` slots. (b) Tighten output matching so a step's number is not satisfied by an unrelated number (C-1). If neither, stop describing physics cases as per-intermediate/compound-sequential verified.

---

#### M-11. Edge-case "categorical" items scored by lexical keyword overlap, not physics, yet count toward pass rates

- **Scope:** whole-process · **Severity:** Major · **Confidence:** High
- **File:** `scripts/rlvr_eval_harness_physics.py`

**Evidence:** L113-121: for `check_type=='categorical'` it takes ≤8 four-letter words from the description and `ratio = hit/len(kws)`, PASS if `ratio>=0.5`, `expected=None`. Real production data: the literal first edge case in the DKG is `'theta=0 gives lambda=0 (no path difference)'` → keywords `[theta,gives,lambda,path,difference]`; response *"the path difference and lambda were considered"* scores 3/5=0.6 → **PASS without any correct physics**. These items enter `_overall`, `by_category`, and d_c-weighted totals. A duplicate scorer exists at `evaluator.py:114-121`.

**Why it matters:** Rewarding word-echo as a verified edge-case judgment inflates scores and trains vocabulary-parroting, violating invariant 8. Confined to low-weight (0.2) edge-case items, hence Major.

**Concrete fix:** (a) Compile each edge case into a triggered numeric/boolean check at GT time — execute the corpus function at the boundary input and assert the limit within tolerance, emitting `check_type="formula"` with a real `expected`; only emit when the boundary is actually exercised. (b) If irreducible, route to the binary llm_judge path. (c) Until then, make categorical items SKIP (excluded from totals). Apply the same change to `evaluator.py`.

---

#### M-12. step_3 stressor/poison attribution is finance-shaped word-matching; physics stressors are largely unmeasured

- **Scope:** whole-process · **Severity:** Major · **Confidence:** High
- **File:** `tracer_process/evaluation_cases_creation/orchestrate_evaluation_physics.py`

**Evidence:** The physics manifest already carries `target_equation_id`/`target_param_key`/`what_it_tests`/`where_planted` per entry (system prompt L116-117), and the generator's `_check_confusers` already consumes `target_equation_id` (L443). But step_3 (L1582-1716) reads only `stressor_id`, `reinforcement_sources`, `type`, `description` — fields physics entries **do not have** — and re-derives attribution by word overlap over (empty) finance exhibit fields. Simulated with the real physics schema: `desc_words` is empty → score 0 → `_best_score_nne > 0` fails → the stressor is **dropped**, never attributed, never sent to the gated `_llm_poison_analysis`, while the correct `target_equation_id` sits unused.

**Why it matters:** `distractor_resistance` is a claimed capability/category, but for physics the tricked/resisted counts in `poison_analysis` are systematically wrong (stressors silently dropped or mis-mapped). No physics cases have shipped yet, so no bad data has gone out, hence Major.

**Concrete fix:** In step_3, attribute stressors from the manifest's own fields: read `target_equation_id`/`target_param_key` directly and build `_stressor_by_eq[target_equation_id] = {stressor_id, type, target_param_key, correct_value: gt_inputs.get(target_param_key), description: what_it_tests, where: where_planted}`. Keep word-overlap only as a legacy-finance fallback. Optionally validate at authoring time that each `target_equation_id` is in the GT step set.

---

#### M-13. Harness number extraction pulls digits out of identifiers/subscripts, creating phantom "model values"

- **Scope:** whole-process · **Severity:** Major · **Confidence:** High
- **File:** `scripts/rlvr_eval_harness_physics.py`

**Evidence:** `_NUM_RE = r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?"` (L32). Verified: `'x_2 = 3.0'` → `['2','3.0']`; `'Figure 2'` → `['2']`; `'m^2'` → `['2']`; `'g_10 = 9.81'` → `['10','9.81']`. These enter the global `nums` pool. Both bias directions demonstrated: a subscript `2` becomes the matched value for a GT of 2.0 (false PASS); subscript `10` for `g_10` is rel 1.9% vs the model's true 9.2 (skewed model_value=10.0). Phantoms propagate to `model_value`/`relative_error` consumed in `orchestrate` (L1735, L1790-1803) and into the training package. The finance parent kept its equivalent regex "for structural check only"; the physics fork promoted it to the primary numeric grader.

**Why it matters:** Silently corrupts `model_value`/`relative_error` and flips verdicts both ways. Concentrates on O(1)/small-integer GTs (exponents, counts, quantum numbers, g≈9.81), which are common; physics prose is heavily subscripted. Magnitude-conditional, hence Major.

**Concrete fix:** (1) Prefer a structured/labeled answer slot (fenced JSON keyed by `item_id`, or `\boxed{}`/"Final answer:") and parse from it first. (2) When scraping, drop digits glued to letters/underscores: `(?<![\w.])[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?(?![\w])` plus pre-strip `_\d+` subscripts and `\^\d+`/`**\d+` exponents, and skip integers inside "Figure/Eq/Table N." (3) Scope numbers to the sub-question naming the item's quantity. (4) Orchestrator guard: flag `extraction_uncertain` when the selected `model_value` is order-of-magnitude off both expected and sibling numbers.

---

#### M-14. LLM value-chooser uses temperature=1 (extended thinking) → GT inputs (and "deterministic" GT) are non-reproducible run-to-run

- **Scope:** both/whole-process · **Severity:** Major · **Confidence:** High
- **File:** `scripts/generate_rlvr_cases_physics.py`
- **Consolidates:** the ~6 duplicate temperature=1 findings across lenses.

**Evidence:**
```
L80-84  if thinking_budget and thinking_budget > 0: payload["thinking"]={...}; payload["temperature"] = 1.0
L263    _call_opus(_VALUE_SYSTEM, msg, model, max_tokens=8192, thinking_budget=6000)   # value chooser
pipeline.py:297-315  merged[k]=float(v); inputs = InputSet(...); gt = compute_ground_truth(...)
L750-752  case_id = sha256(f"{seed_label}:{':'.join(slc.eq_ids)}")   # inputs NOT in hash
```
No `seed`/`top_p` pinned (Anthropic has no seed param). This is the **default** path: `do_llm_values = (not args.gt_only) and ANTHROPIC_API_KEY`; the driver runs `build --combined` without `--gt-only`. The combined seed is otherwise a pure hash and the fabricator fallback is seeded, so the temperature=1 call is the **sole** source of run-to-run nondeterminism.

**Why it matters:** CLAUDE.md invariants 1/4 and the project thesis ("ground truth is pre-computable … eliminates reward model drift") require GT reproducible for a fixed (slice, seed). With temperature=1, re-running the same stack yields different inputs → different GT outputs → different rubric `expected`. The keyless gt-only spine stays deterministic; the actual authoring path does not. Distinct GTs share a `case_id`. (Honest scope: a completed case is internally consistent and auditable from its own `ground_truth.json`'s `inputs_used`; what breaks is seed-reproducibility/provenance and cross-run comparison. The incomplete-prose orchestrator path can re-invoke the generator and silently re-roll GT.)

**Concrete fix:** (A) Determinism: call the chooser with `thinking_budget=0` so the temperature=0 branch is taken (the chooser needs a regime-appropriate point estimate, not max-effort reasoning). Note temperature=0 is incompatible with extended thinking, so this is the available lever; even so, combine with (B). (B) Record-and-replay: persist the merged `inputs` (and a content hash) into `case_metadata.json` and emit a `ReplayManifest` pinning `dkg_snapshot_hash` + inputs hash; "regenerate" = re-execute `compute_ground_truth` over recorded inputs. Make `emit`/`generate_gt_only` not overwrite a frozen `ground_truth.json` unless force-recompute; regenerate prose-only on the incomplete-prose path. (C) Fold the inputs hash into `case_id`.

---

#### M-15. Partial LLM value response yields a mixed-regime input set (some inputs astro-scaled, others left at generic fabricator defaults); GT computed on the incoherent mix

- **Scope:** both · **Severity:** Major · **Confidence:** High
- **File:** `python/tracer_kb/rlvr_physics/pipeline.py`

**Evidence:** L297-304 iterates only over `chosen.items()`, so keys the LLM omits keep their `RangeFabricator` value; the comment confirms *"Any param the chooser omits … keeps its fabricated value."* No completeness check exists (`_make_value_chooser` returns `vals` with no `set(vals) >= set(spec)` validation). Fabricator defaults are generic per-kind `QUANTITY_RANGES` (mass `(1e-30,1e6)`, length `(1e-12,1e6)`) sampled independently — mass and radius are never coupled. Empirically only 2282/7182 vars (31.8%) have a populated `valid_range`. So an LLM that supplies `mass=2e30` (star) but omits radius leaves radius at a lab-scale draw → a finite-but-nonsensical GT, which finiteness does not catch.

**Why it matters:** `_VALUE_SYSTEM` explicitly demands mutual consistency ("a planetary mass WITH a planetary radius — never a microgram mass with an astrophysical radius"), but the merge silently defeats it on partial responses. Defeats the stated purpose of the LLM value stage; requires an actual omission, hence Major.

**Concrete fix:** Enforce completeness before trusting the LLM path. After `chosen = value_chooser(spec)`, require a numeric value for every offered scalar param. On any missing key, do **not** silently fall back per-param; instead (a) re-ask once with missing keys called out, (b) reject/skip the case, or (c) re-fabricate **all** inputs together in a regime consistent with the supplied subset. Minimal: `if chosen and set(chosen) >= set(spec):`, treating a partial response as chooser failure → deterministic fabricator (which samples all inputs coherently).

---

#### M-16. No-cap transitive `y_as_x` union builds combined cases up to ~46 equations spanning multiple domains, then the LLM is told to write ONE coherent scenario

- **Scope:** whole-process · **Severity:** Major · **Confidence:** High
- **File:** `tracer_process/processes/physics/select_random_nodes_in_domain_run_evaluation_process_physics.py`

**Evidence:** `_downstream_chain` (L46-60) is transitive BFS over `feeds_out_to` with explicit "no cap"; `main` L109 unions seed + 1-5 group-mates each with their own chain. Measured: max single-seed chain = 46 (`rapidity` → 47 across 5 domains; 36 seeds ≥20); 351 functions span >1 domain. The effective `domain_label` fed to the prose author is the seed's single domain, while the union is GR/Cosmology/SR-dominated. No size or domain-coherence gate before `emit()`; one boost `u` and one units_mix manifest span the whole union.

**Why it matters:** A 46-equation cross-domain union handed to the author as "ONE coherent physical scenario" (system prompt §1 L15) is not one scenario; the author must fabricate an artificial frame or produce an incoherent prompt, and D_C/capability tags are computed over the incoherent mix. GT stays deterministic/finite (combined path drops non-executable steps), so Major on the tail.

**Concrete fix:** In the driver/`slice_from_equations`: (1) cap `_downstream_chain` by depth (≤2) and/or union size (≤8-10); (2) restrict the union to equations intersecting the seed's domain, dropping cross-domain successors; (3) backstop guard that rejects/splits unions spanning >2 domains. Tag the case and instruct the prose author with **all** domains actually present. Optionally add audit C13 failing a case whose equation set spans more domains than plausible.

---

#### M-17. Frame-boost KE/momentum recomputed from the equation's own inputs without checking the step's actual output form — S and S′ rubric items can use inconsistent physics

- **Scope:** session-change · **Severity:** Major · **Confidence:** High
- **File:** `scripts/generate_rlvr_cases_physics.py`

**Evidence:** `_galilean_boost` L218-220 energy branch returns `0.5*mass*(velocity-u)**2` unconditionally; `emit()` L683-688 admits the step on only `'kinetic' in fn` + exactly one mass and one velocity input + the L669 name skip. The base S-frame value is the step's **real** GT output (could be rotational, relativistic, or multi-term); the S′ value is forced Newtonian. On the current corpus the existing guards happen to catch every dangerous case (rotational KE types inertia as `'other'`; relativistic caught by name; photoelectric/already-boosted defer), so the bug is currently **latent** — but it is a name-token/arity proxy for what should be a value check.

**Why it matters:** The moment the corpus gains a 'kinetic'-named energy output with one mass + one velocity input whose formula is not plain ½mv² (a relativistic KE expressed via m,v without the token; a translating+rotating composite typing its inertia as a mass), S and S′ describe the energy with two different physics models → a model correctly transforming the real output mismatches the fabricated `0.5M(v−u)²`. High confidence on the code facts; latent impact, hence Major.

**Concrete fix:** Replace the name/arity admission with a value verification: before emitting the boosted KE item, compute `candidate = 0.5*mass*velocity**2` and require `abs(candidate - base) <= max(abs(base)*1e-3, 1e-9)` (`base` = the step's real GT output). Only on match is the output confirmed plain ½mv² and the boost law valid; otherwise take the `needs_parameter`/judge path (`boosted_value=None`). This makes correctness data-driven rather than naming-dependent.

---

#### M-18. Deterministic R2 leak guard is short-value-blind, unit-blind, and absent on the GT-only spine

- **Scope:** both/session-change · **Severity:** Major · **Confidence:** High
- **File:** `scripts/generate_rlvr_cases_physics.py`
- **Consolidates:** the four duplicate R2-leak findings ("misses short/round outputs," "not unit-aware," "SI-only," "units_mix display can coincide with a GT output / GT-only spine has no leak check").

**Evidence:**
```
L330-340  for fmt in (f"{v:.4g}", f"{v:.3g}", ...): if len(fmt) >= 4 and fmt in prompt_md: leaks.append(...)
L419-420  # Audit is enrichment; the deterministic R2 leak guard is load-bearing. Degrade open.  -> _audit returns {"passed": True}
```
Three gaps: (1) **Short values**: `1.5→'1.5'`, `9.8`, `100`, `42`, `0.5`, `2` all yield `len<4` and are never flagged even when verbatim in the prompt (100% of integers 1–99 and one-decimal 0.0–9.9 escape). (2) **Unit-blind**: an energy GT `4.14e-21 J` scanned as `'4.14e-21'` is not flagged when the prompt states the equivalent `300 K` (R2 explicitly warns about this; `convert_units` bridges energy↔temperature via k_B). (3) **GT-only spine**: `_leak_check` runs only inside `_generate_prose` (gated on a key); the keyless `emit()` path persists a units_mix manifest with **no leak scan at all**. The author LLM is given every answer (`_gt_summary`, `_rubric_summary` in the payload). The only non-SI coverage is the C1 LLM audit, which degrades open.

**Why it matters:** A GT output that rounds to ≤3 chars (huge fraction of physics results) or is stated in a non-SI display family (eV/Å/G — exactly what `units_mix` introduces) can be leaked verbatim while the load-bearing deterministic guard stays silent → the model reads the answer off the prompt and the case ships "clean," violating invariant 3 ("never downstream of content"). Requires the author to actually emit the answer / disobey R2 + the audit to be unavailable, hence Major.

**Concrete fix:** Make the guard catch short and unit-variant GT outputs, run it unconditionally (including the gt-only spine), and stop trusting the degrade-open audit for leakage. (1) Drop/lower `len>=4`; use word-boundary matching `(?<![\d.])` + value + `(?![\d.])` so "2" doesn't match inside "12". (2) Exclude values equal to a stated **input** (collect from `gt.steps[*].inputs_used`) so inputs aren't false-flagged. (3) Thread each output's `economic_type`/quantity-kind into the scan and, for kinds in `_UNITS_MIX_TARGETS`, also scan the value converted to the idiomatic unit(s) via `convert_units` (energy: eV/keV/MeV; length: Å/nm; B-field: G/T; temperature: K/eV). (4) Reuse the existing magnitude-aware `_check_confusers` band logic to vet each units_mix `display_value` against every GT output leaf. (5) On audit exception, quarantine the case rather than `{"passed": True}`.

---

#### M-19. Model circularity: opus authors the case, chooses GT inputs, audits, and judges never-stated method items

- **Scope:** whole-process · **Severity:** Major · **Confidence:** High
- **File:** `tracer_process/evaluation_cases_creation/config_evaluation_physics.json`

**Evidence:** `case_generation.model`, `audit_model`, `judge_model` all `claude-opus-4-8`; the value chooser, `_audit`, `_fix`, prose author all use `args.model` (opus); the harness `_judge_items` and the orchestrator `_llm_poison_analysis` use opus. The documented mitigation — `_isolation_note` "Release gate FAILS if `subject_instance == judge_instance`" — is **not implemented**: `release_gates.release_check` checks only GT NaN/Inf, orphaned inputs, leakage_scan, diversity; grep for `subject_instance`/`judge_instance`/`model_roles` over `rlvr_physics` returns matches only in config prose/plan2.md. (As currently wired the **subject** is Gemini per M-7, so the live circularity is author=audit=judge with a cross-family subject.)

**Why it matters:** The non-formula reward (never-stated method items, declaration, conservation cross-checks, stressor resistance) is decided by the same model family that produced the case. Shared blind spots are not independent: a regime the author/value-chooser deems reasonable also passes its own audit (C11) and its own judge, masking the very capability gap the eval claims to measure. The leakage/coherence auditor shares the author's blind spots and degrades open. Bounded because ~85% of reward is intended deterministic, hence Major. Structural construct-validity threat.

**Concrete fix:** (1) Implement the advertised isolation gate: startup assertion + release-gate check failing when judge/audit family == subject family for any scored llm_judge item. (2) Use an independent model family for the auditor, method judge, and poison classifier; treat same-family verdicts as advisory. (3) Stop the auditor degrading open (M-20). (4) Reconcile the subject contradiction (M-7).

---

## 3. Minor & Nit Findings

| # | Sev · Conf | Title | File | One-line fix |
| - | ---------- | ----- | ---- | ------------ |
| m-1 | Minor · Med | `is_frame_dependent` marks `work`/`orbital_energy` as motion-energy covariant, contradicting the boost code (only `kinetic` proceeds) → mislabeled `frame_change.equations` metadata for thermodynamic work / orbital energy (which mixes KE+PE). No wrong GT. | `slicer.py:263` | Remove `"work"`/`"orbital_energy"` (and likely `"total_energy"`) from `_MOTION_ENERGY_STEMS`; gate the rotational-KE `needs_parameter` message on having one translational mass+velocity. |
| m-2 | Minor · Med | Config subject = `gemini-3.1-pro-preview` while `model_roles.subject`/plan assert `claude-opus-4-8`; the `subject_instance==judge_instance` gate is moot (no code reads `model_roles`). Doc/config inconsistency, not behavioral. | `config_evaluation_physics.json` | Make `model_roles.subject` reflect reality (Gemini) and update `_note`/`_isolation_note`, or revert `response_generation.model` to opus; record author/judge/subject in `case_metadata`. (See M-7/M-19.) |
| m-3 | Minor · High | LLM audit and rubric/edge-case filters degrade **open** (`_audit` returns `{"passed":True}` on any exception; `audit_error` not even persisted). C11 physical-sanity and C1 unit-leak have no deterministic counterpart, yet the case ships `audit_passed=True`. | `generate_rlvr_cases_physics.py:416-420` | Fail closed: on exception return `passed:False` (or retry with backoff); gate `audit_passed` on absence of `audit_error`; add `audit_error` to the metadata allowlist; add a deterministic physical-sanity guard. |
| m-4 | Minor · High | Driver never passes `--gt-only`, so on a keyless box every iteration fails at step_1's `ANTHROPIC_API_KEY` gate; all 3 retries burn doing nothing. The keyless deterministic spine is reachable via other commands (`generate --gt-only`), so this is a driver-UX/efficiency defect, not a spine outage. | `select_random_nodes_in_domain_run_evaluation_process_physics.py` | Auto-append `--gt-only` when no key, or `break` (not `continue`) on a missing-key RuntimeError since re-seeding cannot help; print a one-line handoff note. |
| m-5 | Minor · High | `WorldState.reference_frame`/`coordinate_system`/`unit_system` hard-coded to lab/cartesian/SI and forwarded to the author even under `--require-frame-change`. (The `unit_system=SI` label is actually correct for GT storage — units_mix only changes *given-input display*; the real smell is `reference_frame=lab` while a boost is requested.) Descriptive-only; doesn't drive the declaration grade. | `pipeline.py:255-261` | Either derive these fields from the active flags/slice, or stop forwarding `reference_frame`/`coordinate_system` while they are placeholders (the author already gets the authoritative `frame_change`/`coordinate_transform` manifests). |
| m-6 | Minor · High | Provenance broken at constraint granularity: formula-verified IC items carry no `source_constraint_id` (0/8462 ICs have a `constraint_id`); GT/intermediate items also `None`. **Mitigation:** every item carries `equation_id` (the DKG node_id) + the constraint text, so per-equation provenance holds. Auditability gap, no GT impact. | `rubric.py:205` | Synthesize a stable id `f"{equation_id}#ic:{slug(constraint)}"`; longer-term assign persistent `constraint_id`/`case_id` at DKG-enrich time; assert every `formula` item has a non-null provenance handle. |
| m-7 | Minor · High | `build_all` does not propagate per-case 1b/2/3 failures to the exit code (only step-0/1 "reaching" is checked; the function's own TODO admits it). A case that generated GT but failed at respond/evaluate/assemble still leaves `"1"` in results → exit 0 → driver treats it as success, no retry. Silent dropped coverage, no wrong GT. | `orchestrate_evaluation_physics.py:3018-3047, 3329-3331` | Treat a case done only if `full_evaluation_package.json` (and `eval_report.json`) exist; record `incomplete_cases` and exit non-zero so the driver's cleanup/retry fires; quarantine (don't delete) stacks that generated GT but failed scoring. |
| m-8 | Minor · High | `is_frame_dependent` flags relativistic KE as frame-eligible; the boost then skips it (name filter) but `frame_change.status` is still `"applied"` and the eq is listed in `frame_change.equations` — an asked S′ quantity with no graded answer / metadata over-claiming coverage. Systematic for relativistic-dynamics cases under the flag. | `slicer.py:296-297` + `generate_rlvr_cases_physics.py:669-670,724` | On the relativistic skip, append a `needs_parameter`/judge transform record (correct relativistic law) instead of bare `continue`; set `status="applied"` only when ≥1 graded item/explicit transform was emitted; compute `equations` from realized transforms. |
| m-9 | Minor · High | Circularity (duplicate of M-19 at minor severity) — value-chooser/author/auditor/judge all opus; subject differs (Gemini). | `config_evaluation_physics.json` | See M-19. |
| **Nit-1** | Nit · High | Frame-boost rubric reconstruction keeps the **old** `total_d_c` after appending boost items (`tuple(rub.items)+tuple(boost_items)` but `total_d_c=rub.total_d_c`), contradicting its own definition `sum(d_c_weight)`. **No consumer reads `total_d_c`** (scorer recomputes weights itself), so impact is cosmetic. The companion NaN/Infinity-JSON claim does **not** reproduce on the physics path (non-finite intermediates are a subset of leaves and dropped by `gv.finite`). | `generate_rlvr_cases_physics.py:733` | Recompute: `total_d_c = round(sum(it.d_c_weight for it in items), 3)` (or derive it in a `Rubric` validator). Optionally pass `allow_nan=False` on the `json.dumps` calls as defensive hardening. |

---

## 4. Whole-Process Assessment

**Does the eval measure what it claims?** Not currently, on the dimensions that define the product. The headline claim is *per-step, formula-verified, machine-checkable reward computed before the question is asked.* In the physics fork:

- **Per-step binding does not exist.** Scoring is "closest number anywhere in the response" (C-1), so a number for quantity A can satisfy the rubric item for quantity B, and a model answering only the final step can pass intermediate items by coincidence. This is the single most damaging defect: the per-component reward — the entire thesis — is numerically incoherent.
- **The "formula-verified" lane is broken in five independent ways.** Closest-number matching (C-1), unit-blindness (C-2), bool/IC substring grading (C-3), the ZeroDivision crash on `expected=0` (C-5), and phantom numbers from identifiers (M-13) each independently corrupt the deterministic reward. Two more — categorical keyword overlap (M-11) and the frame-boost relative/absolute tolerance swap (C-7) — corrupt specific item families. The deterministic numeric PASS/FAIL **should not be exported as RLVR reward** until C-1, C-2, C-3, C-5, and M-13 are fixed.
- **"Compound sequential" is not realized.** FEEDS_INTO edges are entirely dead (C-4) *and* the var-id alias bridge can never fire because outputs are synthetic `var:out--*` stubs (C-6/M-6). Combined cases are bags of independent computations sharing some leaf inputs, while the prompt asserts dependency. A model that correctly chains steps is graded wrong.

**Soundness of the RLVR loop.** The loop's integrity chain (Math → GT → rubric → score) is sound in *design* and partly sound in *implementation*: the GT computation engine produces individually-correct per-step values, GT is computed before prose (invariant 1 holds in ordering), and the keyless deterministic spine is genuinely reproducible. But the chain is broken at three links: (1) **GT correctness** is not enforced for the LLM-value path or for non-translational frame boosts (C-6, C-8, M-1) — finite-but-unphysical GT and physically-wrong boosted GT can be enshrined; (2) **GT reproducibility** fails on the default authoring path (temperature=1, M-14) — "pre-computable" holds from recorded inputs but not from the seed; (3) **scoring** does not faithfully compare the model's answer to GT (Section 4 above). The hidden-difficulty and judge-quality surfaces the design counts on (NEVER_STATED constraints, the ~10-15% judge lane) are **structurally empty** in the physics data (M-8, M-9): 0 never_stated flags, 0 overlays, 5911 authored judge rubrics discarded.

**What is real vs handoff/stubbed.**
- **Real and working:** the deterministic GT computation engine (`compute_ground_truth`, `PhysicsExecutor`, `build_gt_value`) produces correct per-step scalar/vector values from inputs; the keyless `--gt-only` spine is deterministic and reproducible; the fabricator floors are physical for fabricated inputs; finiteness backstop drops NaN/Inf; the physics DKG loads and GT-executes. Individual step GT values are trustworthy.
- **Real but broken:** the entire scoring harness (Section 4); FEEDS_INTO chaining (C-4); the frame-change feature (C-6, C-7, M-1, M-2, M-3); the LLM-value path's reproducibility and physical-sanity gating (C-8, M-14, M-15).
- **Stubbed / nominal-only:** NEVER_STATED coverage (M-8); the KB-sourced judge lane (M-9); per-intermediate verification for the calculus-first corpus (M-10); stressor attribution for physics (M-12); the documented model-isolation release gate (M-19); the `formula_pct`/per-check-type metrics (dead, C-3).
- **Handoff:** the LLM-mediated stages (value choice, prose, audit, judge, model-under-test) require keys absent on the dev box, so **no physics case has been generated end-to-end yet** — which is the only reason the bool/enum/categorical/closest-number defects have not yet shipped mislabeled training data. They will the moment a real run executes.

**Net judgment:** The GT *engine* is a solid foundation. The *scoring* layer and the *frame-change* and *LLM-value* layers are not yet trustworthy, and two headline capabilities (hidden constraints, judge quality) are absent in the data. The system would currently produce confidently-mislabeled SFT/DPO/GRPO reward if run end-to-end.

---

## 5. What Is SOUND (positive confirmations)

From the dismissed list (skeptic-verified as *not* defects) and from positive confirmations encountered during verification:

- **The KE/momentum boost is not as fragile as alleged for the named flagships.** `four_momentum` returns a length-4 numpy array; `_step_scalar` returns `None` for non-scalars, so the Galilean `p−M·u` / `0.5M(v−u)²` path is **never** applied to it — the four-vector is correctly skipped. The dismissed "negative/reduced/composite mass" momentum-boost and "single arbitrary velocity KE" findings do not reproduce against the real corpus; on the current corpus every dangerous KE case is caught by the existing guards (rotational inertia typed `'other'`, relativistic caught by name, photoelectric/already-boosted defer). (The latent risk is correctly captured by M-17.)
- **The `_VALUE_SYSTEM` transform-parameter "self-confirmation" concern is blocked.** The dismissed finding's claimed harm (author states `u/M/v` inconsistent with the GT inputs) is not reachable — the boosted GT is computed from the corpus inputs via `_input_values_of_kind`, not from author-stated parameters.
- **The no-cap union does not produce internally-wrong cross-regime GT.** The dismissed "cross-regime GT" finding's *structural* fact (uncapped union) is real and is captured at M-16, but its *physical* consequence (incoherent GT) is false: each step's GT is computed and finite in isolation. The defect is case coherence/labeling, not GT correctness.
- **The never-stated/llm_judge "silently SKIPped when no judge configured" dismissal holds:** `config_evaluation_physics.json:78` sets `judge_model="claude-opus-4-8"`, so the judge is configured (the problem is upstream — M-9 — that no judge items are *emitted*).
- **Confirmed-sound by construction:** GT is genuinely computed before prose (invariant 1 ordering); the keyless `--gt-only` spine is deterministic and seeded (fabricator `random.Random(world.seed)`, pure-hash combined seed); `gv.finite` correctly drops NaN/Inf GT leaves and covers dict-return intermediates; a completed case is internally self-consistent and auditable from its own `ground_truth.json` `inputs_used`; finance byte-compatibility is preserved (the finance DKG matches node_ids 257/257, FEEDS_INTO=555 — the physics fork's edge bug is isolated to the func-name serialization, not a regression of the shared loader for finance); the typed contract (`RubricItem.compare_kind`, `GTComponent.path`, `GTValue.kind`) is rich enough to support every proposed scoring fix without schema changes.

---

## 6. Prioritized Remediation Plan

**P0 — Make the deterministic reward trustworthy (blocks any end-to-end run from producing valid training data).** Do not export PASS/FAIL as RLVR reward until all of these land.

1. **Per-slot binding** (C-1, subsumes M-10's matching half, M-13's scope half): require a structured answer block keyed by `item_id`; score each item against its own slot; consume matched numbers. *This is the highest-leverage fix — it repairs C-1, the closest-number facets of M-13, and the matching half of M-10 at once.*
2. **Unit-aware grading** (C-2): wire `_CONVERT`; convert candidate→`item['unit']` before compare; UNVERIFIED (not FAIL) when no conversion possible; fix the false system-prompt promise.
3. **Stop boolean/IC substring grading** (C-3): remove the `isinstance(expected, bool)` branch; compile ICs into numeric predicates or route to the judge lane; fix the dead `formula_pct`.
4. **Fix the ZeroDivision crash** (C-5): non-zero denom + absolute-only path for `expected==0`; sensible default `tol_abs`; wrap per-item scoring in try/except so `eval_report.json` is always written.
5. **Number-extraction word-boundaries** (M-13): drop digits glued to identifiers/subscripts/exponents.
6. **Categorical items → real checks or SKIP** (M-11), and **frame-boost tolerance into the relative field + validator** (C-7).

**P1 — Make ground truth correct and reproducible.**

7. **Hard physical-sanity gate on inputs and GT leaves** (C-8, subsumes M-15's regime concern): quantity-kind-keyed sign/bound invariants that run regardless of value source; replace finance-keyed `_MUST_BE_POSITIVE`; tighten `QUANTITY_RANGES` for classical regimes.
8. **Frame-boost admissibility** (C-6 + M-1 + M-2 + M-17): translational-velocity allowlist/flag; DKG domain gate for relativistic/GR/cosmology; quantity-kind-aware `needs_parameter` dispatch; value-verify KE before fabricating S′. Mark non-admissible as `not_possible`.
9. **Value-chooser determinism + record-and-replay** (M-14): `thinking_budget=0`/temperature=0 for value selection; persist inputs + content hash; freeze `ground_truth.json` unless force-recompute; fold inputs into `case_id`. Enforce chooser completeness (M-15).

**P2 — Restore compound-sequential structure and missing surfaces.**

10. **Repair FEEDS_INTO chaining** (C-4): func_name→node_id index in `graph.py`/`ground_truth.py`; regression assertion FEEDS_INTO>0. Then resolve the var-id data-flow gap (M-6): real `y_as_x` variable_ids, or honestly relabel parallel/shared-input cases and relax R6/C3.
11. **Restore the judge lane and NEVER_STATED coverage** (M-9 + M-8): emit the 5911 `llm_judge` ICs as judge items; add/derive `never_stated` flags and overlays; log emitted counts; assert non-empty surfaces.
12. **Cap and domain-filter the union** (M-16 + M-3's union half): depth/size cap, domain restriction, multi-domain reject/split; tag the author with all domains present; scope `u`/units_mix per coherent sub-slice.
13. **Coordinate-transform pull-in** (M-4): satisfy only when a vector/tensor output already exists; otherwise `not_possible`.

**P3 — Hygiene, robustness, and integrity guarantees.**

14. **Leak guard** (M-18): short-value word-boundary matching, input exclusion, unit-aware scanning, run on the gt-only spine, fail-closed audit.
15. **Config/provider reconciliation** (M-7 + m-2): derive step keys from provider; pick and document the subject model.
16. **Model isolation + fail-closed audit** (M-19 + m-3): implement the advertised release gate; independent judge/audit family; stop degrading open; persist `audit_error`.
17. **Provider response parsing** (engineering-robustness, KeyError/IndexError): make the Gemini/OpenRouter parse defensive (mirror the Claude branch) and broaden `_EXC_TYPES`; wrap the driver in a broad cleanup handler. *(This finding was in the confirmed set as a Major engineering-robustness item — a single malformed provider response crashes the whole batch and orphans state; fold into P3 alongside M-7 since it shares the Gemini-subject path.)*
18. **Stressor attribution** (M-12), **build_all completeness exit code** (m-7), **double-grading dedup** (M-5), **driver `--gt-only`/keyless UX** (m-4), **WorldState flags** (m-5), **provenance ids** (m-6), **dead-metric `total_d_c`** (Nit-1), **`_MOTION_ENERGY_STEMS` cleanup** (m-1), **relativistic-skip metadata** (m-8).

**Sequencing note:** P0 items are independent and parallelizable; ship them together as one "scoring is trustworthy" milestone with regression fixtures (GT=(3,4,5) with y/z omitted must FAIL; GT=0.0 must not crash; 1.12 eV vs 1.7944e-19 J must PASS; a "not true" response must FAIL an `expected=True` IC). P1 item 8 depends on the DKG `domain` field already present. P2 item 10's second half (M-6) is a data-model decision (true chaining vs honest relabeling) and should be made before investing in renderer changes.