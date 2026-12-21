<!--
Red-team report v2 (post-rewrite re-audit). Sources:
  - Two adversarial ultracode workflows: "red-team-physics-eval-v2" (153 agents, 16 audit lenses + 2-skeptic refutation)
    and "red-team-physics-first" (89 agents, 7 physics-correctness lenses + 2-skeptic refutation).
  - First-hand verification by the lead reviewer (DKG measurements, code reads, deterministic reproductions).
Framing correction applied (per project owner, 2026-06-14): there is NO "<15% LLM-judge" cap; LLM judging is an
ACCEPTED and PREFERRED mechanism wherever genuine judgement is needed (physics judgement is harder/more diverse than
finance). "Uses an LLM instead of a deterministic check" is NOT, by itself, a defect. A judge lane SHOULD exist
wherever finance has one. Findings are about CORRECTNESS, and the primary target is PHYSICS-FIRST errors (regime /
units / coordinate system / frame of reference) plus "is every part checked correctly".
-->

# TRACER III — Physics RLVR Eval Factory: Red-Team Report **v2** (post-rewrite re-audit)

**Scope.** The three files named for review — `tracer_process/evaluation_cases_creation/orchestrate_evaluation_physics.py`, `scripts/generate_rlvr_cases_physics.py`, `scripts/rlvr_eval_harness_physics.py` — and, following dependencies, the engine package `python/tracer_kb/rlvr_physics/` (graph, ground_truth, rubric, pipeline, types, physics_eval_bridge, slicer, feasibility, fabricator, figure_render, world), the config `config_evaluation_physics.json`, the live DKG `data/graph/dkg_enriched_physics.json`, and the corpus `data/File/physics_functions_01-06-2026.py`. Finance originals were diffed for transformation correctness.

**What this report answers.** (1) Status of every finding in `red_team_report.md` after the rewrite that followed it. (2) New defects the rewrite introduced. (3) **Physics-first** correctness: are physical **regime (QM/classical/GR)**, **units**, **preferred coordinate system**, and **frame of reference** kept consistent end-to-end, and is **every part checked correctly**.

---

## 0. The one-paragraph story

The post-report rewrite **genuinely fixed the scoring-mechanics criticals**: the harness's "closest-number-anywhere" pool, the `true/false` substring grader, the identifier-digit regex, and the categorical keyword-overlap are gone — replaced by an all-LLM, context-bound, per-item scorer (a legitimate design, mirroring finance) — and the whole Galilean-boost machinery that produced wrong frame GT was deleted. The `GTValue` per-leaf data contract that plan2 demanded was actually built in `types.py`. **But three classes of problem remain or were newly introduced, and they are exactly the physics-first ones:** (A) **the pipeline does not run end-to-end** — the orchestrator invokes the generator with a `--physics-corpus` flag the generator never defined, crashing step 1 on every run; (B) **there is no physical-regime awareness anywhere** — inputs are drawn up to ±c and fed into Newtonian formulas, frame is ignored for 531 non-lab equations, the coordinate machinery is dead code, and DKG units disagree with the corpus's own `@enforce_units`, so **wrong-regime / wrong-frame / wrong-unit ground truth is enshrined**; and (C) **the data contract is silently stripped at the file boundary** — `build_rubric_json`/`build_gt_json` drop `unit`, `tol_abs`, `compare_kind`, `output_gt`, so the grader is never told the expected unit or an absolute tolerance, which breaks unit checking and mis-grades tiny- and zero-valued GT in both directions. The data-layer criticals from report 1 (FEEDS_INTO=0, judge-lane dropped, never_stated=0) are **untouched**, and the **KB judge lane is an outright regression vs finance** (5911 authored judge constraints discarded).

---

## 1. Executive summary

**Severity counts (deduplicated, adversarially upheld):**

| Severity | Count | Notes |
| -------- | ----- | ----- |
| **Critical** | **12** | corrupts ground truth/reward, or blocks the run end-to-end |
| **Major** | **24** | corrupts a sub-lane, a claimed capability, or a metric |
| **Minor / Nit** | **18** | hygiene, dead code, finance residue, mislabels |
| Correctly **FIXED** vs report 1 | 7 | + 5 made MOOT by feature deletion |
| Refuted (false positives killed) | 4 | incl. the "all-LLM violates the thesis" claim — correctly dismissed |

> The two workflows raised ~146 raw findings; adversarial 2-skeptic refutation upheld 105 + 40 and consolidated here into ~54 distinct root-cause issues. Counts above are after consolidation.

### The most important issues (physics-first first)

1. **No physical-regime gate anywhere (QM / classical / GR).** Nothing computes `v/c`, `GM/rc²`, action`/ℏ`, or thermal-de-Broglie to keep inputs, formula, GT, and units in one regime. **Reproduced:** `var:v--velocity` carries `valid_range = ±c`, and `kinetic_energy_classical` (docstring *"valid in the regime v≪c"*) draws from it → at `v=0.999c` the enshrined classical GT is `4.48e16 J` vs the true `1.92e18 J` (**~43× wrong**); 60 classical equations share that range. The keyless `--gt-only` GT spine has **no** regime mechanism at all; even on the keyed path the LLM value-chooser is optional and feasibility is then skipped. *(CR-1)*
2. **Frame of reference is ignored.** `solve_frame ≠ lab` on **531/3116** equations but the GT engine computes everything in the lab frame, and when `--require-frame-change` asks for the S′ value the rubric's `expected` is still the **lab** value — so a correct frame-transformed answer is graded **FAIL** and the wrong lab value is rewarded. *(CR-5)*
3. **The pipeline cannot run end-to-end.** The orchestrator builds the step-1 command with `--physics-corpus`, which `generate_rlvr_cases_physics.py` does not define → strict `parse_args()` crashes **every** generation run, including keyless `--gt-only`. *(CR-2)*
4. **The data contract is stripped at the JSON boundary.** `build_rubric_json`/`build_gt_json` drop `unit`, `tol_abs`, `compare_kind`, `output_gt`, `solve_method`. Consequence: the harness is told `expected_unit = "(SI/canonical)"` for every item (unit checking can't work) and `tol_abs` is structurally `0` (the absolute-tolerance branch is dead) → tiny-magnitude GT accepts 5× wrong answers and exactly-zero GT fails correct answers. *(CR-3, CR-4)*
5. **The KB judge lane is a regression vs finance.** `rubric.py` discards all **5911** `llm_judge` implicit constraints (and overlays = 0), so the KB judge lane emits **0 items/case**, even though the physics DKG authored *more* judge content than finance. This is the lane the owner says must exist where finance has one. *(CR-7)*

**Cross-cutting theme.** The rewrite repaired *how a number is matched* but not *whether the number is physically right*: regime, frame, coordinate system, and units — the things that make physics GT correct — are unguarded, and the unit/tolerance metadata that the (correctly designed) data contract carries is thrown away before the grader sees it.

---

## 2. Status of every prior (report-1) finding

7 FIXED · 5 MOOT (feature deleted) · 4 PARTIAL · 2 TRANSFORMED · **17 STILL-PRESENT**.

### Fixed / made moot by the rewrite (verified)

| ID | Prior sev | Status | Evidence (current code) |
| -- | --------- | ------ | ----------------------- |
| **C-1** closest-number pool | Critical | **FIXED** | Harness fully rewritten to per-item LLM extraction bound to `equation_id`+`inputs_used` (`rlvr_eval_harness_physics.py:175-216`); no `_extract_numbers/_closest/_NUM_RE`. |
| **C-3** bool substring `true/false` | Critical | **PARTIAL→FIXED-mechanism** | Bool items now routed to the Pass-2 LLM judge (`_criterion`, harness `:235-242`), not substring. *Residual:* they are still tagged `check_type="formula"` (lane mislabel) — see Major. |
| **C-6** Galilean boost on non-translational v | Critical | **MOOT** | `_galilean_boost`/`_choose_boost_velocity` deleted from the generator; no fabricated boosted GT exists. |
| **C-7** abs band in relative-tol field | Critical | **MOOT** | The boost rubric item that did this no longer exists. *(No `0<tolerance≤1` validator was added — nothing prevents recurrence.)* |
| **M-1** name-only relativ/lorentz filter | Major | **MOOT** | Boost feature removed. |
| **M-2** `needs_parameter` asks mass/velocity | Major | **MOOT** | Boost feature removed. |
| **M-11** categorical keyword overlap | Major | **FIXED** | Categorical → Pass-2 LLM judge. |
| **M-13** digits from identifiers | Major | **FIXED** | No regex extraction on the active path. |
| **M-17** KE boost name/arity proxy | Major | **FIXED (MOOT)** | Boost feature removed. |
| **m-1 / m-8 / Nit-1** boost metadata/tol | Minor/Nit | **MOOT** | Boost feature removed. |
| **m-3** audit degrades open | Minor | **FIXED** | `_audit` no longer returns `{"passed":True}` on exception (verified by the audit cluster). |
| **C-5** ZeroDivision on `expected==0` | Critical | **PARTIAL** | Crash fixed (`_scale_ok` denom floor `1e-12`, `:108-114`); **but** a correct near-zero answer still FAILs (tol_abs=0). See **CR-4**. |
| **M-14** value-chooser temp=1 | Major | **PARTIAL** | `thinking_budget`/temp=1 removed; **but** no record/replay of chosen inputs, inputs not folded into `case_id` → keyed runs still not reproducible. |
| **C-2** unit-blind grader (`_CONVERT=None`) | Critical | **TRANSFORMED** | Unit handling moved into the Pass-1 LLM (acceptable per owner). **But** the expected unit is never delivered to it (CR-3) → unit checking is broken anyway. |
| **M-4** coord-transform pull-in | Minor | **TRANSFORMED** | Now in `pipeline._ensure_coordinate_transform`; still bolts on an unrelated conversion + never reaches `generate_gt_only`. See Major (P3). |

### Still present (verified against current code + live DKG)

| ID | Sev | Evidence |
| -- | --- | -------- |
| **C-4** FEEDS_INTO dropped | **Critical** | `graph.py:123-128,171-176` match node_ids; DKG `feeds_in_from` = **0/2044** node-id match, **2044/2044** func-name → **0 FEEDS_INTO edges loaded** (finance: 555/555). |
| **C-8** feasibility skipped on LLM path; finance-keyed `_MUST_BE_POSITIVE` | **Critical** | `pipeline.py:305` `if not llm_used:` skips feasibility; `feasibility.py` keys are `{rate,volatility,…}`; only `gv.finite` gates GT. |
| **M-5** dict GT double-graded | Major | Same scalars emitted as `gt_` (w=1.0) and `int_` (w=0.3). |
| **M-6** no realized output→input chaining | Major | All outputs `var:out--*`; output∩input var-ids = **0**; propagation fires 4/2044. |
| **M-7** step_1b key gate vs subject model | Major | `config: required_env_vars.step_1b=[ANTHROPIC]` but `response_generation.model=gemini-3.1-pro-preview`; `model_roles.subject=opus` contradicts both. |
| **M-8** never_stated coverage = 0 | Major | DKG `never_stated=True` on **0/8462** ICs; overlays=0; confusable_with=0. |
| **M-9** 5911 judge ICs dropped | Major → **CR-7** | `rubric.py:159-162` keeps only `verification=="formula"`. |
| **M-10** per-step intermediates only for dict-returning fns | Major | `physics_eval_bridge.execute_with_intermediates` returns `{}` for scalar returns. |
| **M-12** stressor/poison attribution finance word-matching | Major | step_3 ignores manifest `target_equation_id`/`target_param_key`. |
| **M-15** partial LLM value → mixed-regime inputs | Major | `pipeline.py:287-304` merges only chosen keys; omitted keys keep generic fabricator draws. |
| **M-16** no-cap transitive `y_as_x` union | Minor | Driver `_downstream_chain` unbounded. |
| **M-19** circularity + unimplemented isolation gate | Major → **CR-12** | `release_gates.py` has no subject≠judge check. |
| **m-4** driver never passes `--gt-only` | Minor | keyless box burns retries at the key gate. |
| **m-5** WorldState frame/coord/units hardcoded | Minor | `types.py:61-63` `lab/cartesian/SI` defaults; still has **required finance fields** `currency/jurisdiction/accounting_basis/fx_source_currency` (`:49-55`). |
| **m-6** no `source_constraint_id` provenance | Minor | ICs carry none. |
| **m-7** `build_all` exit-code ignores 1b/2/3 failures | Minor | success if step-1 produced a folder. |
| **DOWNSTREAM** compound-sequential prose vs flat reality | Major | prompt R6 + renderer "using your result from Q(i-1)" over edgeless slices → **CR-6**. |

---

## 3. Critical findings (full)

> Severity here means *corrupts ground truth / reward* or *blocks the run*. Each is adversarially upheld and, where deterministic, reproduced. LLM-vs-deterministic is **not** a basis for any finding below — only correctness.

### CR-1 — No physical-regime gate (QM / classical / GR); wrong-regime ground truth is enshrined  *(PHYSICS-FIRST; the owner's cited bug, reproduced)*
**Files:** `physics_eval_bridge.py:45-84`, `fabricator.py:372-396`, `feasibility.py:43-106`, `pipeline.py:285-315`, `ground_truth.py:104-136`.
**Evidence.** The entire input-range/feasibility/GT path has **no** dimensionless-ratio gate. `physics_range()` returns the DKG `valid_range` (or a per-kind SI table) verbatim; `fabricator._get_range` adds only an `appears_in.threshold` fallback; `feasibility.validate` checks only NaN/Inf, range membership, sign (`_MUST_BE_POSITIVE`), and zero-denominator. A package-wide grep for `regime|compactness|schwarzschild|de_broglie|compton|hbar|v/c` finds **zero** gate. `ground_truth.compute_ground_truth` enshrines any **finite** result as `status="ok"` (`gv.finite` is the only guard) without reading any regime/validity field. **Reproduced (no API key):** `var:v--velocity.valid_range = {min:-299792458, max:299792458}`; `kinetic_energy_classical` (`0.5*m*v²`, docstring *"valid in the regime v≪c"*) maps `v` to that same node → at `v=0.999c`, GT = `4.4848e16 J` (finite) vs true relativistic `1.9203e18 J` (**~43×** too small). **60 classical equations share that ±c range.** Worse, the regime "mechanism" that does exist — the opus value-chooser (`generate_rlvr_cases_physics.py:341-382`) — is attached **only** when `not gt_only and have_key` (`:2419-2420`), so the **keyless deterministic GT spine has no regime awareness whatsoever**, and on the keyed path feasibility is then **skipped** for LLM values (`pipeline.py:305`).
**Why it matters.** This is the worst RLVR defect: the per-step ground truth the rubric grades against is *physically wrong*, training the wrong physics. Violates Key Invariant 1.
**Fix.** Add a deterministic regime-gate between fabrication and GT execution, driven by the equation's own declared regime/validity (see CR-1b): compute `v/c` for any velocity input, `GM/(rc²)` for gravity, action`/ℏ`/thermal-de-Broglie for quantum, and reject-or-rebin when the ratio crosses the formula's validity band (e.g. require `v/c ≲ 0.1` for `kinetic_energy_classical`/`momentum_classical`/Galilean fns). Drive the velocity draw cap off this rather than the raw ±c node range. Regime-scope `var:v--velocity` per consuming equation (split into regime-tagged variants) so a classical and a relativistic function do not share one ±c range.

### CR-1b — 2554 machine-checkable preconditions (549 *hard* regime/domain-of-validity) are never evaluated at GT time
**File:** `ground_truth.py:104-136` (and `feasibility.py`).
**Evidence (live DKG).** `implicit_constraints` total = 8462; **2554** carry a `condition_evaluable` predicate; filtering `binding=="hard"` → **549** executable regime/validity gates (118 `regime` + 431 `domain_of_validity`). Examples: `bragg_angle → "n*wavelength <= 2*d_spacing"`; `born_lande_lattice_energy → "born_exponent > 1"`; `scherrer_equation → "0 < theta < 1.5707963"`. None are evaluated; `condition_evaluable`/`domain_of_validity` appear **zero** times in `ground_truth.py` or anywhere in `rlvr_physics/`. The rubric even keeps these as `expected=True` "formula" items (asserting the precondition holds) **while the inputs may violate it** → self-contradictory case (P2-5/P6-5).
**Why it matters.** These predicates *are* the project's "state space specifies what correct means." Ignoring 549 hard gates means GT is routinely computed outside the formula's stated domain (e.g. `arcsin` argument > 1 → NaN, or a degenerate branch returned as a finite number).
**Fix.** Add a deterministic precondition evaluator (reuse the `_safety.py` AST whitelist): for each slice equation, eval its hard `condition_evaluable` predicates against `inputs_used` (`variables_bound → param_keys`); on `False`, fail/skip the step and rejection-sample inputs that satisfy it. Stop emitting an `expected=True` "precondition holds" item unless it was actually checked.

### CR-2 — The orchestrator cannot invoke the generator (`--physics-corpus`) → step 1 crashes on every run  *(PIPELINE INTEGRITY; verified first-hand)*
**Files:** `orchestrate_evaluation_physics.py:1093-1104`, `generate_rlvr_cases_physics.py:2322-2362`.
**Evidence.** Step 1 builds the subprocess command and unconditionally appends `"--physics-corpus", str(_p(self.cfg, self.cfg["physics_corpus_path"]))` (`orchestrate:1104`). The generator's `main()` ends with a strict `args = parser.parse_args()` (`:2362`); its parser defines `--seeds/--seed-file/--n-per-seed/--max-depth/--dkg/--config-dir/--output-dir/--model/--max-workers/--case-prefix/--combined/--verbose/--format/--enable-charts/--enable-temporal-disruption/--use-stressors/--units-mix/--require-coordinate-transform/--require-frame-change/--use-image/--gt-only/--use-real-data-source/--db-path` — **no `--physics-corpus`** (the corpus is loaded internally via the bridge). So every orchestrator-driven run exits with `unrecognized arguments: --physics-corpus`. Because `--physics-corpus` is appended *before* the conditional flags, it fires even for `--gt-only`, and the gt-only path skips the API preflight (`orchestrate:~1077`) so it reaches the crashing subprocess directly.
**Why it matters.** The end-to-end pipeline has never run through the orchestrator. The generator works *standalone* (no `--physics-corpus`); the integration boundary between the two rewritten files is broken.
**Fix.** Either add `parser.add_argument("--physics-corpus", default=str(PHYSICS_CORPUS))` to the generator and use it, or remove line 1104 from the orchestrator. Add a smoke test that runs the exact orchestrator command with `--gt-only`.

### CR-3 — The data contract is stripped at the JSON boundary (unit / tol_abs / compare_kind / output_gt / solve_method dropped)
**Files:** `generate_rlvr_cases_physics.py:443-455` (`build_rubric_json`), `:395-405` (`build_gt_json`); consumed `rlvr_eval_harness_physics.py:189-197`.
**Evidence.** `types.py` correctly carries `RubricItem.unit/tol_abs/compare_kind` (`:212-218`) and `StepResult.input_units/output_gt/solve_method` (`:143-146`); the compiler sets them (`rubric.py:126-128,148-149`; `ground_truth.py:119-124`). But `build_rubric_json` serializes a **hand-maintained key whitelist** = `item_id, equation_id, check_type, description, expected, tolerance, visibility, d_c_weight, categories, source_constraint_id, capability_ids` — **omitting `unit`, `tol_abs`, `compare_kind`** — and `build_gt_json` omits `output_gt`, `solve_method`, `input_units`. Reproduced: a compiled item with `unit="J"` persists to `rubric.json` with **no `unit` key**.
**Why it matters.** (1) **Unit checking is broken:** the harness builds the Pass-1 prompt as `expected_unit: {it.get('unit') or '(SI/canonical)'}` (`:194`), so it is **always "(SI/canonical)"** — the grader is told to convert the model's answer to a unit it is never given. (2) **Absolute tolerance is dead:** the harness reads `tol_abs` (`:190`) as `0.0` always → the `(tol_abs>0 and abs_err<=tol_abs)` branch in `_scale_ok` can never fire (drives CR-4). The unit-aware design (whether by LLM or `convert_units`) is sound *in principle* — it simply never receives its inputs.
**Fix.** Serialize rubric items via the Pydantic `model_dump()` instead of a key whitelist (CLAUDE convention: derived/serialized fields must not be hand-maintained), or explicitly copy `unit`, `tol_abs`, `compare_kind`; copy `output_gt`/`solve_method`/`input_units` in `build_gt_json`. Then pass the resolved `expected_unit` into the Pass-1 prompt.

### CR-4 — Tolerance is mis-graded in both directions for tiny and zero ground truth
**File:** `rlvr_eval_harness_physics.py:108-114` (`_scale_ok`); inputs from CR-3 (`tol_abs` always 0).
**Evidence (reproduced first-hand and by the workflow).** `denom = max(abs(expected), tol_abs, 1e-12)`. With `tol_abs=0` always:
- **Tiny GT (false PASS):** for `|expected| < 1e-12` the denom is pinned to `1e-12`, so the band is `abs_err ≤ 1e-12·1e-3 = 1e-15` regardless of magnitude. GT = `3.2e-19 J` (2 eV photon), model **5× wrong** (`1.6e-18`) → **PASS**; electron mass `9.109e-31 kg`, cross-section `1e-28 m²` (barn), all accept 5× wrong. This hits *most* SI-stored quantum/particle quantities.
- **Zero GT (false FAIL):** `_scale_ok(2e-9, 0.0, 1e-3, 0.0) = (False, rel 2e11%)`; only an *exactly* `0.0` answer passes. Equilibrium net force, CM-frame momentum, `t=0` displacement, balanced torque → a correct tiny residual is graded **FAIL**.
**Why it matters.** Both directions corrupt the deterministic reward; the tiny-GT case silently rewards order-of-magnitude-wrong answers.
**Fix.** Carry a per-quantity, physically-meaningful `tol_abs` from the `GTComponent` through `build_rubric_json` to the harness (CR-3); for `expected==0` treat as absolute-only with that floor; do **not** floor the *denominator* with a flat `1e-12` constant — scale the absolute floor to the quantity's unit/magnitude.

### CR-5 — Frame of reference ignored; frame-changed answers graded against lab-frame GT  *(PHYSICS-FIRST)*
**Files:** `ground_truth.py:80-144`, `physics_eval_bridge.py:235-257`, `rubric.py:114-153`, `rlvr_eval_harness_physics.py:152-216`, `slicer.py` (`is_frame_dependent`).
**Evidence (live DKG + end-to-end repro).** `solve_frame ≠ "lab"` on **531/3116** equations (center_of_mass=203, co_rotating=163, comoving=93, rest=55, freely_falling=17); `report_frame == "lab"` on **all** 3116. Neither `compute_ground_truth` nor `PhysicsExecutor.execute` reads `solve_frame`/`report_frame`. End-to-end on `eq:momentum-classical` (`is_frame_dependent==True`): inputs `m=2,v=3` → GT = `6.0` (lab). The harness `_FORMULA_SYSTEM` item 4 tells the LLM to *"report the model's value for [the requested] frame S′"*, then compares it to `expected=6.0` (the **lab** value). So under `--require-frame-change`, a correct S′ answer is graded **FAIL** and the lab value rewarded. `is_frame_dependent()` is otherwise **dead code** — `--require-frame-change` is never an admissibility gate, and no frame-declaration rubric item is ever emitted.
**Why it matters.** Exactly the owner's point: some problems are only clean/solvable in the correct frame (CM for collisions, comoving for cosmology, rest for proper quantities, rotating for Coriolis). The pipeline produces a lab-frame number with no frame awareness and grades the asked quantity against the wrong-frame GT.
**Fix.** Read `solve_frame`/`report_frame` in `compute_ground_truth` and record the GT's frame on `StepResult`/`GTValue`. For frame-change items, tie `expected` to the frame the prompt asks for — compute the boosted GT (the corpus has `galilean_momentum_transformation`, `galilean_kinetic_energy_transformation`, `relativistic_velocity_addition`) — or keep the item in its native frame and grade the declaration via the judge. Make `--require-frame-change` an admissibility gate (only frame-dependent outputs with a code-implementable transform).

### CR-6 — "Compound-sequential" is asserted everywhere but unrealized: FEEDS_INTO loads 0 edges; propagation fires 4/2044  *(= report-1 C-4 + M-6, STILL PRESENT)*
**Files:** `graph.py:123-128,171-176,304-329`, `ground_truth.py:61-78,129-135`, `config/rcgs_v2_system_prompt_physics.md` (R6, §3), `renderer.py:152-156`.
**Evidence.** `feeds_in_from` = 2044 refs, **0** match node_ids, **2044** match func_names; the loader keeps an edge only `if upstream in self._equations` (node-id keyed) → **0 FEEDS_INTO edges** (live-verified). `chain_from(...,depth=6)` returns the seed only; `topological_order` has no ordering edges. GT propagation route A (`out_var==iv_var_id`, `ground_truth.py:77`) fires 0× (all outputs `var:out--*`, output∩input var-ids = 0); route B (func_name alias) matches 4/2044. Meanwhile the prompt (R6: *"each sub-question depends on the previous answer"*) and renderer (*"Using your result from Q(i-1), compute …"*) assert a dependency chain.
**Why it matters.** The product's central differentiator — a sequence where each answer unlocks the next, every intermediate graded — is **prose only**. Cases are flat parallel problems scored/exported as compound-sequential chains; a model that correctly chains is not rewarded for it, and a model that ignores the (non-existent) dependency is not penalized.
**Fix.** Build `fn2id = {func_name: node_id}` (trivially 1:1 for all 3116) and resolve `feeds_in_from`/`feeds_out_to` through it before adding FEEDS_INTO edges; route an upstream output to the specific downstream `param_key` the `feeds_out_to` edge intends. **Or** honestly relabel slices with no real data flow as "parallel / shared-input" and relax R6/§3 so the prompt does not claim dependency. Add a regression assertion `FEEDS_INTO > 0`.

### CR-7 — KB judge lane is an outright regression vs finance: 5911 authored judge constraints discarded → 0 judge items/case  *(owner-elevated)*
**File:** `rubric.py:159-162` (filter), `:214-238` (overlay-only judge path).
**Evidence (live DKG).** `rubric.py:159-162` builds the IC pool as `[ic for ic if ic.get("verification")=="formula" and ic.get("constraint")]` — every `verification=="llm_judge"` IC is dropped *before* relevance filtering. DKG: 8462 ICs = `{llm_judge:5911, formula:2551}`; **6702** carry a non-empty `judge_rubric`; **3098/3116** equations (99.4%) have ≥1 judge IC. The only other judge path is the overlay block, and overlays = **0**. So the KB judge lane emits **0 items per case**. Finance ships 1-2 KB-sourced `llm_judge` items per single-equation case; **physics ships zero** despite authoring *more* judge content.
**Why it matters.** Per the owner's directive, a judge lane should exist wherever finance has one — and physics judgement (regime assumptions, frame/coordinate declaration, approximation validity, domain-of-validity) is exactly what these 5911 ICs encode. Discarding them removes the qualitative-physics surface entirely. (Compounded by `never_stated=0` and `overlays=0`, so the hidden-constraint surface is also empty — report-1 M-8.)
**Fix.** Split the IC pool: keep formula ICs as today, **and** for `verification=="llm_judge"` with a `judge_rubric`, emit `RubricItem(check_type="llm_judge", description=ic["judge_rubric"], expected=True, visibility=…)` routed through relevance filtering → they reach the harness Pass-2 judge. Log emitted-vs-dropped judge counts; assert the lane is non-empty for cases that should have it.

### CR-8 — Feasibility skipped on the LLM-value path; finance-keyed positivity → unphysical-but-finite GT enshrined  *(= report-1 C-8, STILL PRESENT)*
**Files:** `pipeline.py:287-313`, `feasibility.py:22-106`, `ground_truth.py:104-125`.
**Evidence.** `pipeline.py:305` runs feasibility **only** `if not llm_used` (comment: *"LLM-chosen values are TRUSTED"*); `feasibility._MUST_BE_POSITIVE = {rate,volatility,weight,count,time}` is finance-keyed (mass/energy/temperature never positivity-checked); the only GT gate is `gv.finite`. So `kinetic_energy_classical(m=-5,v=10) = -250` and `momentum_classical(m=-5,v=10) = -50` pass as GT, and a regime-wrong-but-finite value (CR-1) has no backstop on the keyed path.
**Why it matters.** Negative mass/energy/absolute-temperature, probability ∉ [0,1], or |v|≥c are never rejected; the rubric locks to them.
**Fix.** A hard physical-invariant gate keyed on `quantity_kind` that runs **regardless of value source** (only the soft `valid_range` *clamp* may be skipped for LLM values): mass>0, absolute T>0, 0≤p≤1, |v|<c-margin, energies≥0 where required — on inputs *and* GT leaves. Replace `_MUST_BE_POSITIVE` with a `quantity_kind`-keyed map (reuse `QUANTITY_RANGES`).

### CR-9 — DKG variable units disagree with the corpus's `@enforce_units` → wrong-magnitude / wrong-dimension GT  *(PHYSICS-FIRST)*
**Files:** `fabricator.py:155-164` (`describe()` uses DKG var `unit`), `physics_eval_bridge.py:235-241` (`fn(**inputs)` with no `units=`).
**Evidence.** Comparing the DKG variable node `unit` against the corpus `.input_units[param_key]` across 3356 mapped params: **81 string mismatches, 30 dimension mismatches.** Examples: `cp` = DKG `J/K` vs corpus `J/(kg·K)` (off by mass) for thermal_diffusivity/prandtl/stanton/lumped-capacitance; `k` = DKG `N/m` vs corpus `W/m/K`; recombination `p` = DKG `C/m²` vs corpus `m⁻³`; Mandelstam `s` = DKG `V/K` vs corpus `GeV²`. The value-chooser (and any units_mix author) is told the DKG unit and picks a magnitude for it; the corpus consumes the *other* unit → GT wrong by the mass scale, or simply wrong-dimension.
**Why it matters.** The unit the pipeline assumes for an input must equal what the function consumes; for 30+ params it does not, so the enshrined GT is numerically wrong.
**Fix.** Source input units from the corpus `.input_units[param_key]` (via the corpus-derived `unit_metadata.json`) rather than the DKG variable node, **or** pass `units={pk: dkg_unit}` into the function so `@enforce_units` converts/raises. Add a startup invariant that DKG var-unit dimension == corpus input-unit dimension for every mapped param.

### CR-10 — `use_image=true` (default ON) renders no figure: required-on-figure givens are unobtainable → GT-verified items always FAIL
**Files:** `figure_render.py:124` (`render_case_figure`, the only renderer), `generate_rlvr_cases_physics.py:1012-1015,1089`, `config_evaluation_physics.json:59`.
**Evidence.** `config.use_image=true` by default. `render_case_figure()` is referenced **0 times** by the generator and orchestrator (whole-repo grep + reproduction); no `figures/` directory is ever written. Under `--use-image` the generator **only appends prompt text** ("include ≥1 figure-bearing sub-question where a REQUIRED given is read from a labeled figure … not stated in text" + "emit `figure_spec` entries"). So a required leaf input is placed on a figure that does not exist in `prompt_md` and is not attached as an image; the downstream `figure_extraction`/formula item then necessarily **FAILs** for a reason unrelated to physics.
**Why it matters.** With the default config, every case asserts an unobtainable given and corrupts that item's reward.
**Fix.** Wire `render_case_figure(spec, …)` into `post_process_enrichment` so a PNG lands in `figures/` (which `_collect_chart_images` already scans), **or** make `--use-image` a hard no-op (default `false`, strip the figure instructions) until rendering is wired. Add the figure-label GT-leakage pre-pass (plan2 §180) once figures render.

### CR-11 — Complex GT enshrines numerically-zero imaginary quadrature noise as a full-weight graded leaf
**Files:** `physics_eval_bridge.py:107-110,175-179`, `rubric.py:133-153`, `rlvr_eval_harness_physics.py:108-114`.
**Evidence (reproduced).** `lindhard_dielectric_function(q=2e9, omega=0, …)` = `40.6848 − 6.87e-19j`; `coerce_physics_result` → `{real:40.6848, imag:-6.87e-19}`; the compiler emits `gt_001 (expected=40.6848)` **and** `gt_002 (expected=-6.87e-19)`, both `check_type=formula`, `d_c_weight=1.0`, `tol_abs=0.0`. The imaginary part is pure QUADPACK round-off (the function comment says it is ~0 at ω=0), yet it is graded with equal weight; a model that correctly reports a real result (`imag=0`) **FAILs** `gt_002` (and the `1e-12` denom floor makes the band absurd, CR-4).
**Why it matters.** Promotes numerical garbage to a reward signal (plan2 RC1 wanted `|z|` & `arg(z)`).
**Fix.** Grade complex GT by magnitude+phase (`compare_kind=complex_magphase`) with an absolute floor on the phase/imag leaf, or drop near-zero leaves (`|leaf| <` abs floor relative to the dominant component) rather than enshrining them.

### CR-12 — Advertised subject≠judge isolation gate is unimplemented; config self-contradicts on the subject model
**Files:** `release_gates.py` (no gate), `rlvr_eval_harness_physics.py:37,295`, `config_evaluation_physics.json:42-43,93,151`.
**Evidence.** `config._isolation_note` promises *"Release gate FAILS if subject_instance == judge_instance"* and `model_roles` lists `author=audit=judge=subject=opus`; `release_gates.release_check` implements **no** subject/judge check (grep finds none in `rlvr_physics/`). Separately, `response_generation.model = gemini-3.1-pro-preview` (the actual answer model) contradicts `model_roles.subject = claude-opus-4-8`, and `required_env_vars.step_1b = [ANTHROPIC_API_KEY]` while the step-1b call uses Gemini (needs `GEMINI_API_KEY`) — so step 1b either aborts (only Gemini key) or calls Gemini with an empty key (only Anthropic key) (= report-1 M-7).
**Why it matters (reframed).** LLM judging is fine; the defect is that the **advertised integrity gate does not exist** and the config's declared roles are mutually inconsistent, so no one can tell which model actually answered vs graded. Construct-validity + a real key/provider bug.
**Fix.** Implement the gate (record `author/judge/subject` + instance ids in `case_metadata`; fail the run if subject instance == judge instance for any scored `llm_judge` item). Reconcile the subject: either make Gemini the subject intentionally (update `model_roles.subject`, derive `required_env_vars.step_1b` from the response model's provider) or revert step-1b to Opus.

---

## 4. Major findings (grouped)

**Scoring / metrics contract (harness ↔ orchestrator).**
- **Per-lane scores are dead.** The harness emits a single `passes:[{pass_name:"llm_per_item"}]` with no per-pass `n_pass/n_fail`; the orchestrator `_PASS_NAME_MAP` (`:1409-1416`) recognizes only `formula/extraction/categorical/judge/structural`, so `formula_pct/extraction_pct/categorical_pct` are computed `0/0=0` in the exported package (`:1437-1457`). (`d_c_weighted` survives because it is recomputed from per-item data; `overall_pct` survives via `summary.n_pass`.)
- **Provenance mislabel.** `verification_note` (`:2687-2689`) labels `formula+extraction+categorical` as **"deterministic"** and the record as `verification_lane="two_lane"`, but **all** scoring is LLM-mediated. Honesty defect (fix the label; the LLM design itself is acceptable).
- **`compare_kind` is read by nothing** even once serialized — non-scalar items rely entirely on the rubric pre-flattening to scalar leaves; there is no `vector_norm`/`complex_magphase`/`dict_keys` path in the harness.
- **`AUDIT_MODEL` hardcoded `claude-sonnet-4-6`** (`generate:141`), the `model` arg ignored (`:1388` `_ = model`), comment falsely says "(Opus)" — contradicts `config.audit_model=opus` and "physics trusts only Opus" (plan2 said make it config-driven; not done).

**Ground-truth correctness (beyond the criticals).**
- **Dict-returning GT double-counted** (M-5): each key emitted as a `gt_` (w=1.0) and an `int_` (w=0.3) item.
- **`str`-fallback enshrines an un-coercible object as a graded GT leaf** instead of `status="failed"` (plan2 wanted hard-fail).
- **Conditional-return functions:** the GT value's dimension can differ from the declared `return_unit` (branch-dependent returns).
- **Log/affine units (dB, dBm, °C)** break the scale-relative tolerance (a 3 dB error is not a 0.3% error).
- **Regime constraints dropped at rubric time:** 1720 regime constraints (489 hard) discarded because only `verification=="formula"` ICs are kept (overlaps CR-1b/CR-7).

**Coordinate system (PHYSICS-FIRST).**
- `--require-coordinate-transform` never reaches `generate_gt_only`; `_ensure_coordinate_transform` bolts an **unrelated** coordinate conversion onto any slice with no data-flow link (= report-1 M-4 transformed).
- `is_coordinate_dependent`/`is_frame_dependent` are **dead code**; vector coordinate-transform outputs get a single scalar `return_unit` applied to all components; components are labeled only `[0]/[1]/[2]` with no coordinate identity; `symmetry_class` is a 1:1 relabel of `preferred_coordinate_system` (3 values, mislabels cubic→spherical).

**Judge correctness & frame method.**
- The Pass-2 judge receives only the response text + a one-line criterion — **no inputs, regime, frame, units, or GT context** — so it cannot reliably judge physics method items.
- No frame-declaration / frame-method rubric item is ever emitted (the judge lane that *should* grade "declared the reference frame" is empty — overlaps CR-5/CR-7).

**Robustness / run integrity.**
- Malformed Gemini/OpenRouter responses raise `KeyError/IndexError/JSONDecodeError` that `_EXC_TYPES` (`:87-93`) does not catch → a single bad response crashes the whole `build_all` batch (most common trigger: truncation at the 32768-token cap, parsed before the `finish_reason` retry check). *(CONTESTED on exact severity; the parse is genuinely undefensive.)*
- `build_all` exits 0 when step-1 produced folders but every 1b/2/3 failed (= report-1 m-7): silent dropped coverage.
- No deterministic GT-output **leak guard** (R2) anywhere — the finance leak machinery was dropped; nothing checks that a GT value (or its unit-variant) does not appear verbatim in `prompt_md`, including on the keyless spine.
- **Value-chooser non-determinism** persists (M-14 partial): no record/replay of chosen inputs; inputs not folded into `case_id`.
- **Stressor/poison attribution** still finance word-matching (M-12); **no-cap transitive union** (M-16); **partial-LLM mixed-regime inputs** (M-15).

---

## 5. Minor / Nit

| Theme | Detail |
| ----- | ------ |
| Shipped dead grader | `EVAL_HARNESS_TEMPLATE` (regex "closest-number-in-pool") is written to every case dir as `eval_harness.py` and the README tells users to run it (`generate:76-119,1689-1697`); the active orchestrator path runs the real all-LLM harness, so this is a **misleading shipped artifact**, not the active scorer (downgrades N1-5 from Critical). README also hardcodes a **finance** path. |
| Finance vocabulary leaks | `_detect_domains` is the finance keyword map; `_CHART_KEYWORDS`, dead FX machinery, `enable_fx` param, finance personas in `_FORMULA`/judge prompts; `WorldState` still has **required** `currency/jurisdiction/accounting_basis/fx_source_currency` (`types.py:49-55`). |
| Reporting cosmetics | `summary.skipped == summary.skipped_llm_judge` (byte-identical duplicate); `step_by_step.model_value_closest` meaningless for non-scalars; `step_verdict` all-or-nothing across a step's components; synthetic FEEDS_INTO edges injected into the assembled package; `step_1b` comment over-claims "verifies API key and connectivity". |
| Coverage honesty | per-step intermediate coverage exists only for the ~3.4% dict-returning fns (M-10); judge-control config keys (`method_item_judge`, `skip_llm_judge`, `run_stressor_analysis`) are partially unwired; `overlays=0`/`confusable_with=0`/`never_stated=0` make those D_C terms structurally 0. |
| Provenance | rubric items carry no `source_constraint_id` (m-6). |
| Driver UX | never passes `--gt-only` on a keyless box → burns retries (m-4). |

---

## 6. Transformation-correctness assessment (finance → physics)

**Done well.** The hard part of plan2 — the **data contract** (`GTValue`/`GTComponent` tagged union over scalar/vector/tensor/complex/dict/bool/enum, per-leaf scalar decomposition, `finite` flag, widened `RubricItem.expected`, `StepResult.output_gt/solve_method/input_units`) — **was genuinely built** in `types.py` and the engine populates it correctly (non-scalar GT *is* decomposed into per-leaf scalar items, which is the right shape for binary/value grading). The harness rewrite to context-bound per-item LLM scoring is a faithful, sound mirror of the finance harness and correctly eliminated the report-1 scoring criticals.

**Done wrong / incompletely.** The transformation broke at three seams:
1. **Integration seam:** the orchestrator and generator disagree on the CLI contract (`--physics-corpus`, CR-2) — the two files were rewritten independently and never run together.
2. **Serialization seam:** the finance-shaped `build_rubric_json`/`build_gt_json` whitelists were carried over and **strip the new physics contract** back to finance scalar shape (CR-3) — the engine speaks `GTValue`, the files speak finance.
3. **Domain seam:** finance plumbing that has no physics meaning was kept (FX, currency, finance keyword maps, finance personas) while physics-specific obligations (regime, frame, coordinate, corpus-true units, judge ICs) were **not** wired — the fork copied finance structure faster than it added physics semantics.

Net: a competent mechanical fork with a correct new contract, undermined by (a) one fatal wiring bug, (b) a serializer that discards the contract, and (c) absent physics-domain logic.

---

## 7. Whole-process assessment

**Does it run?** No — not end-to-end through the orchestrator (CR-2). The generator runs standalone for `--gt-only`.

**Is the ground truth physically correct?** Not reliably. With no regime gate (CR-1, CR-1b), no frame awareness (CR-5), DKG↔corpus unit disagreement (CR-9), and feasibility bypassed (CR-8), the deterministic GT spine can enshrine numbers that are wrong by tens of × (reproduced) or wrong-dimension — the most damaging RLVR failure, because it trains the wrong physics.

**Is every part checked correctly?** No. Even where GT is right, the grader is starved of the metadata it needs: the expected **unit** never arrives (CR-3), the absolute **tolerance** is always 0 so tiny/zero GT mis-grades both ways (CR-4), the **frame** asked for and the GT compared against differ (CR-5), complex quadrature noise is graded full-weight (CR-11), and the **judge lane is empty** (CR-7) so qualitative physics (regime/frame/coordinate declaration, domain-of-validity) is not checked at all.

**Is the "compound-sequential" claim real?** No — it is prose over edgeless slices (CR-6).

**Soundness of the loop.** The *design* is sound and the *data contract* is right; the *implementation* is broken at the regime/frame/units layer, at the serialization boundary, and at the orchestrator↔generator boundary. Run today (with a key and the CR-2 crash patched), it would emit confidently-mislabeled SFT/DPO/GRPO reward.

---

## 8. What is SOUND / correctly fixed (positive confirmations)

- **Report-1 scoring criticals are genuinely fixed on the active path:** C-1 (closest-number), C-3 (bool substring), M-11 (categorical), M-13 (regex phantoms) — replaced by per-item, context-bound LLM extraction/judgement.
- **The wrong-frame-GT machinery was deleted, not patched:** C-6/C-7/M-1/M-2/M-17/m-1/m-8/Nit-1 are MOOT — no fabricated Galilean-boost GT exists, so that class of wrong numeric GT is gone.
- **C-5 no longer crashes** the case (denom floor); m-3 audit no longer degrades open.
- **The plan2 data contract (M1a) is implemented:** `GTValue`/`GTComponent` exist and non-scalar GT is correctly decomposed into per-leaf scalar rubric items — the right foundation for binary/value grading. (This is why most fixes below are *wiring*, not redesign.)
- **The all-LLM scorer is an acceptable design** (owner-confirmed): the findings against it are correctness/wiring (units never delivered, judge starved of context, isolation gate missing), not "it uses an LLM."
- **Adversarially refuted (correctly dismissed):** "all-LLM deletes the ~85% deterministic spine = thesis violation" (no such mandate); "chart-only-input split uses finance keywords"; "economic_type 31% unknown undermines deterministic units"; "momentum quantum-scale range is itself a bug."

---

## 9. Prioritized remediation

**P0 — make the ground truth physically correct (blocks any valid training data).**
1. **Regime gate** (CR-1 + CR-1b + CR-8): deterministic dimensionless-ratio gate (`v/c`, `GM/rc²`, action/ℏ) + evaluate the 549 hard `condition_evaluable` predicates against inputs at GT time, on **both** the keyless and keyed paths; replace finance-keyed feasibility with `quantity_kind` invariants that never skip. Regime-scope `var:v--velocity` per consuming equation.
2. **Units truth** (CR-9 + CR-3): source input units from the corpus `.input_units` (or pass `units=` so `@enforce_units` converts/raises); add a DKG↔corpus dimension invariant; **serialize `unit`/`tol_abs`/`compare_kind`** (switch `build_rubric_json` to `model_dump()`).
3. **Frame** (CR-5): record the GT frame; tie the frame-change `expected` to the asked frame (compute the boost) or grade the declaration via the judge; gate `--require-frame-change` on admissibility.
4. **Fix the run** (CR-2): reconcile the `--physics-corpus` CLI contract; add an orchestrator→generator smoke test.

**P1 — make every part checked correctly.**
5. **Tolerance** (CR-4): carry per-quantity `tol_abs`; treat `expected==0` as absolute-only; drop the flat `1e-12` denominator floor.
6. **Restore the judge lane** (CR-7 + M-8): emit the 5911 `llm_judge` ICs as judge items; add frame/coordinate/regime declaration method items; feed the judge inputs/regime/frame/units/GT context; populate or derive `never_stated`/overlays.
7. **Complex & dict GT** (CR-11, M-5): grade complex by `|z|`+phase with a floor; stop double-counting dict leaves; `str`-fallback → `status="failed"`.

**P2 — restore structure & figures.**
8. **FEEDS_INTO chaining** (CR-6): `fn2id` resolution + real output→input routing, or honestly relabel parallel/shared-input cases and relax R6/§3.
9. **Figures** (CR-10): wire `render_case_figure` (or make `--use-image` a true no-op) + figure-label leakage pre-pass.
10. **Coordinate system** (Major): honor `--require-coordinate-transform` only for genuine vector/tensor outputs; per-component units + coordinate identity; stop trusting `symmetry_class`.

**P3 — metrics, robustness, hygiene.**
11. Map the harness pass name so per-lane scores live again; fix the "deterministic" mislabel; make `AUDIT_MODEL` config-driven; reconcile subject/provider + implement the isolation gate (CR-12, M-7).
12. Defensive provider parsing + broaden `_EXC_TYPES`; `build_all` exit-code on 1b/2/3 failures; value-chooser record/replay + inputs in `case_id`; deterministic leak guard on the gt-only spine; remove the shipped regex `eval_harness.py` template; purge finance residue (FX/currency/keyword maps/personas; drop required finance fields from `WorldState`); stressor attribution from manifest fields; cap the transitive union.

---

## 10. Provenance

| Workflow | Agents | Tokens | Lenses | Upheld / Refuted |
| -------- | -----: | -----: | ------ | ---------------- |
| `red-team-physics-eval-v2` (general re-audit) | 153 | 10.7M | 8 prior-finding clusters + 8 new-issue lenses, 2-skeptic refutation | 65 / 3 |
| `red-team-physics-first` (regime/units/coord/frame/check/judge) | 89 | 7.1M | 7 physics-correctness lenses, 2-skeptic refutation | 40 / 1 |
| Lead reviewer (first-hand) | — | — | DKG measurements; `graph.py`/`types.py`/orchestrator reads; `_scale_ok` & `--physics-corpus` reproductions | anchors for CR-1..CR-7 |

All file:line references are against the **current** files (post-rewrite); report-1's line numbers are stale. Findings rated by impact on ground-truth/reward correctness, with LLM-vs-deterministic explicitly **excluded** as a basis per the project owner's framing.

---

## 11. Fix suggestions (concrete, dependency-ordered)

These are concrete, code-level fixes for the §3–§5 findings: §9's P0–P3 buckets gave the *why* and the ordering; this section gives the *how*, authored against the current post-rewrite code and then adversarially reviewed for implementability and physics-correctness. Per the owner, "uses an LLM instead of a deterministic check" is **not** a basis for any fix — every fix targets correctness (deliver the expected unit, give the judge enough physics context, bind to the right quantity, use a physically-meaningful tolerance, keep one regime/frame/coordinate end-to-end); a judge lane SHOULD exist wherever finance has one. Where a reviewer flagged a suggestion as physics-wrong or self-breaking, the correction is folded in inline and the item is marked **CONTESTED** with the caveat.

### 11.1 Implementation-order DAG

Land foundations first. Two are load-bearing for almost everything else: **C2-1** (serialize the data contract — without it `unit`/`tol_abs`/`compare_kind`/`output_gt` never cross the JSON boundary, so every units/tolerance/frame/complex fix is inert) and **C5-1** (`fn2id` resolution — without it FEEDS_INTO loads 0 edges, so all chaining is dead). The regime gate is built as a standalone module (**FIX-R1/R2**) then *wired* (**FIX-R3/R6**).

| FIX | Title (short) | depends_on |
| --- | ------------- | ---------- |
| **C4-1** | `--physics-corpus` CLI (unblocks every run) | — |
| **C4-3 / C9-k** | `AUDIT_MODEL` config-driven (Opus) | — (C9-k lists C9-h; treat as independent) |
| **C9-b** | honest `verification_note` label | — |
| **C9-h** | remove shipped regex `eval_harness.py` template | — |
| **C2-1** | **serialize full data contract** (`unit`/`tol_abs`/`compare_kind`/`output_gt`/`solve_method`/`input_units`) | — |
| **C2-3** | `_scale_ok`: drop flat `1e-12` denom floor; zero-GT → abs-only | — |
| **C5-1** | **`fn2id` resolution → FEEDS_INTO edges load** | — |
| **C3-1** | record `solve_frame`/`report_frame` on `StepResult`/`GTValue` | — |
| **FIX-R1** | `regime_gate.py`: dimensionless-ratio caps (`v/c`, `GM/rc²`, `S/ℏ`, λ_th) | — |
| **FIX-R2** | `regime_gate.py`: safe hard-precondition evaluator (2199 predicates) | — |
| **C8-1** | wire `render_case_figure` → `figures/<id>.png` | C8-2 |
| **C8-2** | figure-label GT-leakage pre-pass | C8-1 *(see note: read `step['output']`, not `output_gt`, until C2-1)* |
| **C2-2** | deliver real `expected_unit` to Pass-1 (rubric→GT→DKG fallback) | C2-1 |
| **C2-4** | per-quantity `tol_abs` floor (`ABS_FLOOR` by `economic_type`) | C2-1, C2-3 |
| **C2-5** | bind input units to corpus `@enforce_units` (`units=` kwarg) | — (+ guard non-Physics executors) |
| **C2-6** | startup invariant: DKG unit-dim == corpus unit-dim | — |
| **C2-7** | log/affine units (dB/dBm/°C) → abs-only tolerance | C2-1, C2-3 (+ extend `compare_kind` Literal) |
| **C3-2** | serialize frame fields through `build_gt_json`/`build_rubric_json` | C3-1, C3-3 |
| **C3-3** | compute boosted GT / judge-declaration for frame-change | C3-1 |
| **C3-4** | harness: grade frame-tagged items vs asked frame; give judge frame context | C3-1, C3-2, C3-3 |
| **C3-5** | `--require-frame-change` admissibility gate + declaration item | C3-1, C3-3 |
| **FIX-R3** | wire regime + precondition gates into `compute_ground_truth` | FIX-R1, FIX-R2 |
| **FIX-R4** | quantity-kind sign/bound map; stop skipping HARD invariants on LLM path | FIX-R1 |
| **FIX-R5** | regime-scope `var:v--velocity` (per-eq velocity cap) | FIX-R1 |
| **FIX-R6** | rejection-sampling loop at fabrication | FIX-R1, FIX-R2, FIX-R3 |
| **C5-2** | route upstream output → downstream `param_key` by quantity-kind | C5-1 |
| **C5-3** | honest chain-vs-parallel labeling (RCGS + descriptions) | C5-2 |
| **C5-4** | orchestrator: emit FEEDS_INTO from real routed graph | C5-2, C5-3 |
| **C5-5** | real per-step intermediates (settrace) OR stop claiming it | — |
| **C6-1** | **restore judge lane** (emit 5911 `llm_judge` ICs) | — *(inline visibility, or C6-3)* |
| **C6-2** | de-finance the IC relevance-filter prompt | C6-1 |
| **C6-3** | derive `never_stated` visibility by IC type | C6-1 |
| **C6-4** | frame/coordinate/regime declaration judge items | C6-1 (+ C6-5 for context) |
| **C6-5** | feed Pass-2 judge full physics context | C6-1, C6-4 (+ serialize `world.regime`) |
| **C6-6** | log emitted-vs-dropped judge counts | C6-1 (+ accumulate `total_judge_ics_seen` here) |
| **C7-1** | grade complex GT by magnitude+phase | C7-3 (+ extend `compare_kind` Literal; tag leaves) |
| **C7-2** | stop double-grading dict-return GT | — |
| **C7-3** | serialize per-leaf `unit`/`tol_abs`/`compare_kind` (= C2-1 scope, frame subset) | — |
| **C7-4** | `str`-fallback → `status='failed'` (sentinel, not stringify) | — |
| **C7-5** | void physical `return_unit` on categorical GT | — |
| **C7-6** | human-readable `|z|`/`arg(z)` leaf descriptions | C7-1 |
| **C8-3** | figure_extraction grading: give grader the figure value | C8-1 (+ a producer of `figure_extraction` items) |
| **C8-4** | make `--use-image` a hard no-op (alternative to C8-1) | — *(mutually exclusive with C8-1)* |
| **C8-5** | thread `--require-coordinate-transform`/`--require-frame-change` to pipeline | — |
| **C8-6** | honor `--require-coordinate-transform` only for vector/tensor GT | C8-5 (+ delete pre-GT append) |
| **C8-7** | per-component units + coordinate-axis labels (CONTESTED) | — |
| **C8-8** | derive coordinate identity from `preferred_coordinate_system`, not `symmetry_class` | C8-6 *(predicate is dead code; wire or note)* |
| **C4-2** | orchestrator→generator `--gt-only` smoke test | C4-1 (+ fix generator `__main__` exit code) |
| **C4-4** | derive `required_env_vars.step_1b` from response-model provider | — |
| **C4-5** | implement subject≠judge isolation gate | C4-4, C6-1 |
| **C4-6** | defensive provider parse + broaden `_EXC_TYPES` | — (+ C4-7 to make safe) |
| **C4-7** | `build_all` exit non-zero on incomplete cases | — (+ C4-8 to avoid keyless retry loop) |
| **C4-8** | driver auto `--gt-only` when no LLM key | C4-1 |
| **C9-a** | per-lane scores live (tally per `check_type`) | — |
| **C9-c** | honor or document `compare_kind` (CONTESTED) | C2-1 (+ rubric.py leaf change) |
| **C9-d** | stressor attribution from manifest (CONTESTED — dead code) | — |
| **C9-e** | record chosen inputs + hash; fold into `case_id`; freeze GT | — |
| **C9-f** | deterministic GT-leak guard (CONTESTED — wrong path) | C2-1 |
| **C9-g** | cap/domain-filter transitive `y_as_x` union (CONTESTED — drop domain filter) | — |
| **C9-i** | purge finance residue; drop required finance `WorldState` fields | C9-h |
| **C9-j** | cosmetics (duplicate `skipped`, non-scalar `model_value_closest`, partial `step_verdict`) | — |

### 11.2 Per-fix detail

*Generated from the authored + 2-skeptic-reviewed fixes. Accept: = the check that proves the fix. [CONTESTED] = a reviewer flagged a physics/regression caveat, folded in.*

#### Regime integrity (CR-1, CR-1b, CR-8, M-15)

| FIX | files | fix -- _Accept:_ test | eff |
| --- | --- | --- | --- |
| **FIX-R1** | regime_gate.py | Create a NEW module python/tracer_kb/rlvr_physics/regime_gate.py (physics-fork only, no finance file touched). It exposes (1) a per-function/per-quantity validity-band table and (2) a pure checker `check_regime(func_name, inputs_u... -- _Accept:_ pytest: `from tracer_kb.rlvr_physics.regime_gate import check_regime; assert check_regime('kinetic_energy_classical', {'v':0.999*2.99792458e8,'m':1.0}... | M |
| **FIX-R2** | regime_gate.py | Add to regime_gate.py a function `eval_preconditions(eq_data, inputs_used) -> list[str]` that evaluates every implicit_constraint whose binding=='hard' and condition_evaluable is non-empty, against inputs_used mapped by variables_... -- _Accept:_ pytest: build eq_data for eq:bragg-angle (predicate 'n*wavelength<=2*d_spacing') and assert eval_preconditions returns non-empty for {n:3,wavelength:5... | M |
| **FIX-R3** | ground_truth.py | In compute_ground_truth, after building eq_inputs and BEFORE/AFTER executing fn but BEFORE appending the status=='ok' StepResult (current L104-136), run the two gates from FIX-R1/R2. compute_ground_truth is the SINGLE chokepoint b... -- _Accept:_ Integration (no API key): build a SliceBundle of [eq:kinetic-energy-classical] with inputs v=0.999c,m=1 forced via a stub fabricator/value_chooser, ca... | S |
| **FIX-R4** | feasibility.py, pipeline.py | Two surgical edits. (A) feasibility.py: replace the finance _MUST_BE_POSITIVE={rate,volatility,weight,count,time} (L22-24) with a physics quantity_kind-keyed invariant map and apply it in validate() (L74-91 region) using economic_... -- _Accept:_ pytest: DKGFeasibilityCompiler().validate on a slice with a mass param set to -5 (economic_type 'mass') returns feasible=False (today it returns True... **[CONTESTED]** feasibility.py validate()/validate_hard(): change the per-var loop to skip the sign check when the variable legitimately admits negatives. Concretely, before appending a violation: rng=inputs.source_r... | M |
| **FIX-R5** | fabricator.py, dkg_enriched_physics.json | The single var:v--velocity node carries valid_range={min:-c,max:+c} and is consumed by 60 eqs (verified) spanning classical (kinetic_energy_classical, galilean_*, centripetal_*) and relativistic (lorentz_factor, relativistic_*) --... -- _Accept:_ pytest: fabricate a single-equation slice over eq:kinetic-energy-classical 200x with varying seeds; assert every drawn v satisfies abs(v) <= 0.1*c. Re... | M |
| **FIX-R6** | pipeline.py | FIX-R3 fails a regime-violating step (so wrong GT is never enshrined), but on the keyless single-seed spine that turns into a hard reject + re-seed, wasting good slices. Add a bounded rejection-sampling loop in Pipeline.generate_g... -- _Accept:_ pytest: monkeypatch fabricator to first return v=0.999c then v=0.05c for kinetic_energy_classical; assert generate_gt_only converges to a finite ok GT... | M |

#### Units & tolerance contract (CR-3, CR-4, CR-9)

| FIX | files | fix -- _Accept:_ test | eff |
| --- | --- | --- | --- |
| **C2-1** | generate_rlvr_cases_physics.py | In build_rubric_json (scripts/generate_rlvr_cases_physics.py:443-455) the hand-maintained key whitelist drops the three physics contract fields the compiler set (RubricItem.unit/tol_abs/compare_kind, types.py:212-218). Add them to... -- _Accept:_ From repo root generate one gt-only case (python scripts/generate_rlvr_cases_physics.py --gt-only --seeds eq:bragg-law-wavelength --output-dir <tmp>);... | S |
| **C2-2** | rlvr_eval_harness_physics.py | The Pass-1 prompt at scripts/rlvr_eval_harness_physics.py:194 builds expected_unit as it.get('unit') or '(SI/canonical)'. Once C2-1 lands it.get('unit') is populated for most items; harden it with a fallback so an item still missi... -- _Accept:_ Build item {check_type:'formula', equation_id:'eq:photon-energy', expected:1.7944378300800001e-19, unit:'J', tolerance:1e-3, tol_abs:0.0} + response s... | S |
| **C2-3** | rlvr_eval_harness_physics.py | scripts/rlvr_eval_harness_physics.py:108-114 computes denom = max(abs(expected), tol_abs, 1e-12). For /expected/<1e-12 (most SI quantum/particle quantities: photon energy 1.79e-19 J, electron mass 9.1e-31 kg, barn 1e-28 m^2) denom... -- _Accept:_ Unit test (no API): exp=1.12*1.602176634e-19; assert _scale_ok(exp,exp,1e-3,0.0)[0] is True; _scale_ok(5*exp,exp,1e-3,0.0)[0] is False (was True); _sc... | S |
| **C2-4** | physics_eval_bridge.py, ground_truth.py,... | Every GTComponent.tol_abs is currently 0.0 (physics_eval_bridge.py:157 default; ground_truth.py:107 passes none; rubric.py:128 hardcodes 0.0 on the scalar branch). With C2-3 that is fine for O(1) GT but leaves expected==0 graded e... -- _Accept:_ Offline: build_gt_value(0.0, unit='N', quantity_kind='force').components[0].tol_abs == 1e-22 (balanced net force now grades to a physical band, not ex... **[CONTESTED]** FATAL no-op in the ground_truth.py sketch: it reads qk = (eq_data.get('return') or {}).get('quantity_kind'). VERIFIED against data/graph/dkg_enriched_physics.json: the equation node has NO 'return' ke... | M |
| **C2-5** | physics_eval_bridge.py, ground_truth.py | The fabricator/value-chooser pick a magnitude for the DKG variable node unit (fabricator.py:157 var_data.get('unit')), but PhysicsExecutor.execute*/_sig_filter (physics_eval_bridge.py:235-257,185-207) call fn(**inputs) with NO uni... -- _Accept:_ Pick a CR-9 param (eq consuming cp). With units= path: GT for that eq differs from the no-units baseline by the kg scale (assert numerically different... | M |
| **C2-6** | physics_eval_bridge.py, generate_rlvr_ca... | Add a one-shot validator: for every (equation, input_variable) where both a DKG var unit and a corpus .input_units[pk] exist, parse both with the corpus's own _unit_parse and assert _unit_dim_close. Report all mismatches (the 30 d... -- _Accept:_ Run validate_unit_dimensions over the live DKG+corpus; assert ~30 dimension-mismatch tuples returned and that cp / k(N/m vs W/m/K) / Mandelstam-s are... | M |
| **C2-7** | physics_eval_bridge.py, rlvr_eval_harnes... | 7 corpus functions return logarithmic/affine-offset units (verified: 5 dB-family via link_budget_db / photonics_* / ultrasound_attenuation, 2 degC via wet_bulb_temperature_estimate / dna_melting_temperature). A relative tolerance... -- _Accept:_ Offline: build_gt_value(-42.0, unit='dBm').components[0] has tol_rel==0.0, tol_abs==0.1, compare_kind=='scalar_abs'. Harness: GT=-42.0 dBm, model -42.... | M |

#### Frame of reference (CR-5)

| FIX | files | fix -- _Accept:_ test | eff |
| --- | --- | --- | --- |
| **C3-1** | types.py, ground_truth.py, physics_eval_... | PHYSICS: a GT scalar is meaningless without the frame it was computed in. The DKG already carries solve_frame (the frame in which the equation is naturally solved: lab/center_of_mass/rest/co_rotating/comoving/freely_falling -- 531... -- _Accept:_ cd python && python -c "import sys; sys.path.insert(0,'.'); from tracer_kb.rlvr_physics.graph import DKGGraph; from tracer_kb.rlvr_physics.ground_trut... | S |
| **C3-2** | generate_rlvr_cases_physics.py | The serialization seam (CR-3 family) drops the new contract. For the frame cluster specifically: build_gt_json's per-step whitelist (L395-405) must copy solve_frame/report_frame/solve_method/output_gt, and build_rubric_json's per-... -- _Accept:_ After C3-1+C3-3, run scripts/generate_rlvr_cases_physics.py --gt-only --seed-file <momentum seed> --output-dir /tmp/c3 then: python -c "import json,gl... | S |
| **C3-3** | rubric.py, frame_transform.py, pipeline.... | PHYSICS CORE: never grade an asked-S' answer against the lab GT. New module frame_transform.py holds the transform laws using the CORPUS's OWN verified functions (so we do not re-derive physics). For a frame-dependent output (is_f... -- _Accept:_ cd python && python -c "import sys; sys.path.insert(0,'.'); from tracer_kb.rlvr_physics.frame_transform import boosted_gt; v,law=boosted_gt('momentum'... **[CONTESTED]** PHYSICS LAWS ARE CORRECT (all four verified bit-exact against the corpus: galilean_momentum_transformation(6,2,1)=4.0=p-m*u; galilean_kinetic_energy_transformation(3,2,1)=4.0=0.5*m*(u-v)^2; galilean_r... | L |
| **C3-4** | rlvr_eval_harness_physics.py | PHYSICS: the Pass-1 prompt currently tells the LLM to report the model's value 'for THAT requested condition' (frame S') but then _scale_ok compares it to expected -- which is the lab value for a native item. After C3-3 the rubric... -- _Accept:_ End-to-end: generate a momentum case with --require-frame-change (u=1.0 -> boosted expected=4.0), write a model response computing p'=4.0 kg*m/s in S'... | M |
| **C3-5** | pipeline.py, generate_rlvr_cases_physics... | PHYSICS: --require-frame-change is currently best-effort/no-op (pipeline.py:348 `_ = require_frame_change`) and is_frame_dependent is dead. (a) Admissibility GATE: in generate_gt_only, when require_frame_change is True, after slic... -- _Accept:_ cd python && python -c "import sys; sys.path.insert(0,'.'); from tracer_kb.rlvr_physics.pipeline import Pipeline; p=Pipeline(dkg_path='../data/graph/d... **[CONTESTED]** PHYSICS ERROR in the predicate this fix leans on. I ran is_frame_dependent over the live DKG (data/graph/dkg_enriched_physics.json; 3116 eqs; economic_type populated on all 7182 vars). It admits 318 e... | M |

#### Pipeline integrity / wiring (CR-2, CR-12, M-7)

| FIX | files | fix -- _Accept:_ test | eff |
| --- | --- | --- | --- |
| **C4-1-physics-cor...** | generate_rlvr_cases_physics.py, orchestr... | ROOT CAUSE: orchestrate_evaluation_physics.py:1104 unconditionally appends '--physics-corpus <path>' to the step-1 subprocess argv, but generate_rlvr_cases_physics.py's argparse (ends at :2362 `args = parser.parse_args()`) defines... -- _Accept:_ From repo root with NO api keys set: `python tracer_process/evaluation_cases_creation/orchestrate_evaluation_physics.py --config tracer_process/evalua... | S |
| **C4-2-gtonly-smok...** | smoke_gt_only_physics.py | There is no integration test exercising the orchestrator->generator boundary; the two files were rewritten independently and CR-2 proves they never ran together. Add a tiny self-contained smoke script (NEW physics-fork file; allow... -- _Accept:_ `python tracer_process/processes/physics/smoke_gt_only_physics.py` prints OK and exits 0 with all three provider keys unset. It FAILS (non-zero) if C4... | M |
| **C4-3-audit-model...** | generate_rlvr_cases_physics.py | AUDIT_MODEL is hardcoded 'claude-sonnet-4-6' (generate:141); audit_case ignores its model param (`_ = model` at :1388, comment falsely says 'Always uses AUDIT_MODEL (Opus)') and calls `_call_llm(..., model=AUDIT_MODEL, ...)` at :1... -- _Accept:_ (1) `python -c "import ast,inspect,scripts.generate_rlvr_cases_physics as g; src=inspect.getsource(g.audit_case); assert '_ = model' not in src; asser... | S |
| **C4-4-step1b-env-...** | orchestrate_evaluation_physics.py, confi... | config_evaluation_physics.json self-contradicts: response_generation.model='gemini-3.1-pro-preview' + provider='gemini' (so step 1b actually needs GEMINI_API_KEY — see _get_response_from_prompt:363-364), but required_env_vars.step... -- _Accept:_ (1) `python -c "from tracer_process.evaluation_cases_creation.orchestrate_evaluation_physics import _provider_env_for_model as f; assert f('gemini-3.1... | M |
| **C4-5-isolation-g...** | release_gates.py, orchestrate_evaluation... | config _isolation_note promises 'Release gate FAILS if subject_instance == judge_instance ... Record author/judge/subject in case_metadata' but no such gate exists (grep finds none in rlvr_physics/). FIX in 3 parts: (A) RECORD rol... -- _Accept:_ (1) Unit: `python -c "from tracer_kb.rlvr_physics.release_gates import isolation_check as ic; assert ic('opus','A','opus','A',3) is not None; assert i... | M |
| **C4-6-defensive-p...** | orchestrate_evaluation_physics.py | PART A (parse, :476-497): the Claude branch is already safe (.get with defaults), but the gemini branch does `candidates[0]['content']['parts'][0]['text']` (:486) and the openrouter branch does `choices[0]['message']['content']` (... -- _Accept:_ (1) Parse-robustness unit (extract the branch into a helper or test inline): feed `{'candidates':[{'finishReason':'SAFETY'}]}` and `{'candidates':[{'c... | S |
| **C4-7-build-all-e...** | orchestrate_evaluation_physics.py | Today build_all (:2970-3048) returns a results dict and the CLI (:3329-3331) treats the run as success whenever '1' in res (step 1 produced a folder) — so a run where every 1b/2/3 failed still exits 0, silently dropping coverage (... -- _Accept:_ (1) Force step_2 to fail for the only case (e.g. remove ANTHROPIC key so harness SKIPs but still writes eval_report — then instead delete eval_report... | M |
| **C4-8-driver-auto...** | select_random_nodes_in_domain_run_evalua... | The driver builds `argv = [... 'build', '--stacks-file', ..., '--combined']` (:146) and never passes --gt-only; on a box with no ANTHROPIC/OPENROUTER/GEMINI key, step 1 (prose path) hits the required-key preflight (orchestrate:108... -- _Accept:_ (1) With all three keys unset, run the driver for one iteration: the printed `Run:` line includes `--gt-only`, the build exits 0, and ground_truth.jso... | S |

#### Compound-sequential / FEEDS_INTO (CR-6)

| FIX | files | fix -- _Accept:_ test | eff |
| --- | --- | --- | --- |
| **C5-1** | graph.py | ROOT CAUSE (reproduced first-hand against data/graph/dkg_enriched_physics.json): every `feeds_in_from`/`feeds_out_to` entry is a CORPUS FUNC_NAME (e.g. 'd_spacing_cubic'), not a node_id (e.g. 'eq:d-spacing-cubic'). Measured: 2044... -- _Accept:_ New tests/python/test_physics_feeds_into.py: load DKGGraph().load('data/graph/dkg_enriched_physics.json'); assert sum(1 for *_ ,d in g.graph.edges(dat... | S |
| **C5-2** | ground_truth.py | ROOT CAUSE (reproduced): route A at ground_truth.py:77 (`iv_var_id == out_var`) can NEVER fire — every equation output is `var:out--<eq-slug>` and downstream inputs are `var:<name>--<kind>`, so out_vars INTERSECT in_vars (by varia... -- _Accept:_ Extend tests/python/test_physics_feeds_into.py: build graph; assert _route_targets(g, eq('eq:d-spacing-cubic'), eq('eq:bragg-law-wavelength'), set())... **[CONTESTED]** REQUIRED unit-strictness fix: routing by economic_type equality WITHOUT a unit check accepts 81/369 (22%) physically-WRONG routes that bind quantities with mismatched units -- exactly the GT corruptio... | M |
| **C5-3** | generate_rlvr_cases_physics.py, rcgs_v2_... | RECOMMENDATION (with rationale): adopt the HYBRID, not pure true-chaining and not pure relabel. Pure true-chaining via DKG y_as_x normalization is impossible to do correctly for 82% of edges: measured, only 369/2044 FEEDS_INTO edg... -- _Accept:_ Unit: synthetic gt_json where step2.routed_to=['d_spacing'] and step2 consumes it -> _build_equation_descriptions marks step2 input source=='prior_ste... | M |
| **C5-4** | orchestrate_evaluation_physics.py | At orchestrate_evaluation_physics.py:2543-2552 the assembled evaluation package SYNTHESIZES a FEEDS_INTO edge for every adjacent pair `execution_order[i-1] -> execution_order[i]` (cascade_discount 0.5), unconditionally. After C5-1... -- _Accept:_ Build the package dict for a parallel slice (steps with consumes_prior_step all False) and assert the emitted edges list is empty (no fabricated FEEDS... | S |
| **C5-5** | physics_eval_bridge.py, rubric.py, rcgs_... | physics_eval_bridge.execute_with_intermediates (:243-257) only surfaces intermediates when the function RETURNS a dict (~3.4% of fns); for the ~96% scalar/vector/complex returns it yields {}, yet rubric.py:155-176 emits int_ items... -- _Accept:_ Add a test fixture eq with graded_intermediates=['<name>'] and assert execute_with_intermediates returns that named local with the correct value; for... | L |

#### Judge lane & never-stated (CR-7, M-8, M-9)

| FIX | files | fix -- _Accept:_ test | eff |
| --- | --- | --- | --- |
| **C6-1** | rubric.py | In DKGRubricCompiler.compile(), the IC pool at L179-182 keeps only verification=='formula', silently discarding all 5911 verification=='llm_judge' ICs (the cause of 0 judge items/case). Build TWO pools from eq_data['implicit_const... -- _Accept:_ From a temp dir: load DKGGraph(dkg_enriched_physics.json), run generate_gt_only(seed_eq_id='eq:bragg-law-wavelength') with NO API key (forces _filter_... | M |
| **C6-2** | rubric.py | _filter_relevant_implicit_constraints routes through _llm_filter_implicit_constraints, whose system prompt (L443-461) is hard-coded finance ('You are a financial test-case rubric expert', payer-receiver-parity example). Once C6-1... -- _Accept:_ Grep rubric.py: 'financial test-case rubric expert' returns 0 hits inside _llm_filter_implicit_constraints. With ANTHROPIC_API_KEY set, run the bragg... | S |
| **C6-3** | rubric.py | DKG has never_stated=True on 0/8462 ICs (verified), so the existing 'never_stated if ic.get(\'never_stated\') else implicit' logic (L188) can NEVER produce a hidden item — M-8. The hidden-physics surface is exactly the method/assu... -- _Accept:_ On bragg, assert the 2 judge ICs (regime, domain_of_validity) both get visibility=='never_stated'; on an eq with a precondition formula IC assert visi... | S |
| **C6-4** | rubric.py | The judge lane that should grade 'declared the reference frame / chose the correct coordinate system / used/verified the conservation law' is empty (overlaps CR-5 and the Major 'no frame-declaration item is ever emitted'). After t... -- _Accept:_ Pick a non-lab eq (solve_frame=='center_of_mass'): assert exactly one item with source_constraint_id endswith '#decl#frame', check_type=='llm_judge',... **[CONTESTED]** PHYSICS: The frame/coordinate/conservation declaration obligations are the right physics-first checks and the tolerance semantics (0.0, compare_kind='bool_exact', never_stated) are correct — no wrong... | M |
| **C6-5** | rlvr_eval_harness_physics.py, generate_r... | pass2_judge(items,response,model) (harness L245) passes the judge ONLY the response + _criterion(it) (one line) — it cannot reliably judge a regime/frame/coordinate/conservation criterion without inputs, working frame, coordinate... -- _Accept:_ Unit-test pass2_judge context assembly: fake gt with one step (solve_frame='center_of_mass', inputs_used={'m':2,'v':3}) + a frame-declaration item; as... **[CONTESTED]** (1) NOT IMPLEMENTABLE AS WRITTEN: the offline sketch `eqd = graph.node_data(s['equation_id'])` runs inside build_gt_json, but build_gt_json(case_dict, case_id, data_origin, inputs_provenance, real_dat... | M |
| **C6-6** | rubric.py, rlvr_eval_harness_physics.py | The task requires counts logged and an assertion the lane is non-empty where it should be. (a) RUBRIC: accumulate emitted_judge / dropped_judge / eqs_with_judge_ics across the compile() loop; log them; if any slice equation had >=... -- _Accept:_ Compile a battery of 30 random single-eq slices with logging captured; assert at least one 'rubric judge lane:' line with total_judge_items>0 and that... | S |

#### GT-value correctness (CR-11, M-5)

| FIX | files | fix -- _Accept:_ test | eff |
| --- | --- | --- | --- |
| **C7-1** | physics_eval_bridge.py | In build_gt_value (physics_eval_bridge.py:156-182) replace the complex branch so a {real,imag} dict is NOT flattened into two independent scalar leaves (the current code at :166-167 sets compare_kind='complex_magphase' but then _g... -- _Accept:_ python -c "import sys; sys.path.insert(0,'python'); from tracer_kb.rlvr_physics.physics_eval_bridge import PhysicsExecutor, coerce_physics_result, bui... | S |
| **C7-2** | ground_truth.py | In compute_ground_truth (ground_truth.py:104-125), when the executed result is a dict its keys are ALREADY flattened into per-leaf gt_ rubric items by build_gt_value->rubric.py (gt component paths e.g. net[0],net[1],net[2],magnitu... -- _Accept:_ python -c "import sys; sys.path.insert(0,'python'); from tracer_kb.rlvr_physics.physics_eval_bridge import PhysicsExecutor, build_gt_value; ex=Physics... | S |
| **C7-3** | generate_rlvr_cases_physics.py | build_rubric_json (generate_rlvr_cases_physics.py:443-455) serializes a hand-maintained key whitelist that DROPS unit, tol_abs and compare_kind; build_gt_json (:395-405) drops output_gt/solve_method/input_units. Without this, the... -- _Accept:_ After a --gt-only generation of a Lindhard (or any complex-output) case, grep the emitted rubric.json: the arg(z) gt_ item must carry "tol_abs": 1e-06... | S |
| **C7-4** | physics_eval_bridge.py, ground_truth.py | coerce_physics_result (physics_eval_bridge.py:123-127) currently does `try: return float(result) except (TypeError,ValueError): return str(result)` -- an un-coercible object (e.g. a sympy/object return that is neither numeric, lis... -- _Accept:_ python -c "import sys; sys.path.insert(0,'python'); from tracer_kb.rlvr_physics.physics_eval_bridge import coerce_physics_result, build_gt_value, _UNC... | S |
| **C7-5** | physics_eval_bridge.py | Some corpus functions return different KINDS by branch (a number on one path, a category/flag on another), but ground_truth.py:107 applies the single declared return_unit (eq_data['return_unit']) to every leaf via build_gt_value.... -- _Accept:_ python -c "import sys; sys.path.insert(0,'python'); from tracer_kb.rlvr_physics.physics_eval_bridge import build_gt_value; gv=build_gt_value('stable',... | S |
| **C7-6** | rubric.py | After C7-1, complex GT emits leaves with paths '/z/' and 'arg(z)'. rubric.py:138 builds the item description as 'Correct output component /z/ for <name>'. To give the Pass-1 LLM (which only sees the description + expected_unit) en... -- _Accept:_ Compile a rubric for a genuine-complex case and assert the two complex items' descriptions contain 'magnitude (modulus)' and 'phase (argument) ... rad... | S |

### 11.3 Quick wins and do-first

**Quick wins** -- S-effort, dependency-free, high value:

- **C2-1** -- Serialize the full data contract in build_rubric_json / build_gt_json (stop the whitelist from stripping unit...
- **C2-3** -- Fix _scale_ok: drop the flat 1e-12 denominator floor (which collapses the relative band for tiny GT) and treat...
- **C3-1** -- Record the GT's frame (solve_frame/report_frame) on every StepResult and GTValue
- **C4-1-physics-cor...** -- Add --physics-corpus to the generator parser and route it to the Pipeline (so orchestrate:1104 no longer crash...
- **C4-3-audit-model...** -- Make the audit model config-driven (eval_harness_config.audit_model), stop ignoring the model arg, fix the fal...
- **C4-6-defensive-p...** -- Make gemini/openrouter response parsing defensive and broaden _EXC_TYPES so one malformed response cannot cras...
- **C5-1** -- graph.py: resolve feeds_in_from through fn2id (func_name -> node_id) so FEEDS_INTO edges actually load
- **C7-2** -- Stop double-grading dict-return GT (each scalar contributes once as a gt_ item, never again as int_)
- **C7-3** -- Serialize per-leaf unit / tol_abs / compare_kind so the phase floor and complex/dict metadata reach the harnes...
- **C7-4** -- str-fallback must mark the step status='failed' (never enshrine a stringified object as graded GT)
- **C7-5** -- Conditional-return functions: void/flag a physical return_unit that cannot apply to a categorical (string/bool...
- **C8-2** -- Figure-label GT-leakage pre-pass: a figure may carry INPUT givens only, never any GT output/component/magnitud...
- **C8-4** -- Fallback: make --use-image a hard no-op until C8-1/C8-3 land (default false, strip figure prompt instructions)
- **C8-5** -- Thread --require-coordinate-transform / --require-frame-change from opts through to pipeline.generate_gt_only...

**Do-first physics-correctness** (land after the two foundations C2-1 + C5-1):

- **FIX-R1** (C1) -- New regime_gate.py: deterministic dimensionless-ratio caps (v/c, GM/rc^2, action/hbar, thermal-de-Br...
- **FIX-R2** (C1) -- Safe precondition evaluator for the 2199 hard condition_evaluable predicates (handles the 14 __impor...
- **FIX-R3** (C1) -- Call regime + precondition gates in ground_truth.compute_ground_truth BEFORE enshrining GT, on BOTH...
- **FIX-R4** (C1) -- Replace finance-keyed feasibility._MUST_BE_POSITIVE with a quantity_kind-keyed hard-invariant sign/b...
- **FIX-R5** (C1) -- Regime-scope var:v--velocity so a classical and a relativistic fn don't share a +-c range: per-equat...
- **FIX-R6** (C1) -- Rejection-sampling loop at fabrication: re-draw inputs that fail regime/precondition gates before GT...
- **C2-1** (C2) -- Serialize the full data contract in build_rubric_json / build_gt_json (stop the whitelist from strip...
- **C2-2** (C2) -- Deliver the real expected_unit to the harness Pass-1 prompt with a fallback chain (rubric.unit -> GT...
- **C2-3** (C2) -- Fix _scale_ok: drop the flat 1e-12 denominator floor (which collapses the relative band for tiny GT)...
- **C2-4** (C2) -- Derive a physically-scaled per-component tol_abs in build_gt_value (quantity-kind floor) and carry i...
- **C2-5** (C2) -- Bind input units to the CORPUS @enforce_units (.input_units) and pass units={pk: dkg_unit} into the...
- **C2-6** (C2) -- Startup invariant: DKG variable-unit dimension must equal the corpus input-unit dimension for every...
- **C2-7** (C2) -- Handle log/affine return units (dB, dBm, dBi, dB/km, dB/cm, degC, degF) so the scale-relative tolera...
- **C3-1** (C3) -- Record the GT's frame (solve_frame/report_frame) on every StepResult and GTValue
- **C3-2** (C3) -- Serialize frame fields through build_gt_json / build_rubric_json so the harness is not blind to fram...
- **C3-3** (C3) -- Bind frame-change rubric expected to the asked frame: compute the boosted GT via corpus transforms,...
- **C3-4** (C3) -- Harness: grade frame-tagged items against the asked frame, never the lab GT; give the judge frame co...
- **C3-5** (C3) -- Make --require-frame-change an admissibility gate via the (revived) correct is_frame_dependent, and...


---

## 12. Post-report fixes -- cross-input coherence (value coupling) and the finance-leak

Authored after the report, answering the owner's question: *"where are the inputs cross-validated that they do not break each other? because some inputs can force a smaller range on other inputs, otherwise the dynamics of the question might break. where is it examined with an LLM opus 4.8 at max effort?"* The audit confirmed a real gap; it is now closed.

### 12.1 Finding (pre-fix state)

Cross-input **coupling** -- one input forcing a tighter range on another so the dynamics do not break (`n*wavelength <= 2*d_spacing` couples n / wavelength / d_spacing; `T < Tc` couples T / Tc) -- was verified **only deterministically**:

- `regime_gate.eval_preconditions` (the DKG hard `condition_evaluable` predicates) + `check_regime` (v/c, GM/rc^2), run in `ground_truth` on both paths (FIX-R3), with rejection sampling (FIX-R6) on the deterministic path.

The LLM `value_chooser`, which **selects** inputs on the keyed path, was:

- **NOT max effort** -- `_call_llm` had no extended-thinking support; the chooser ran at `temperature=0.0`, one-shot;
- **coupling-BLIND** -- `describe()` handed it only per-input `valid_range`, never the cross-equation coupling predicates;
- **self-uncorrecting** -- no feedback loop; if its values violated a coupling the step simply failed (the rejection re-draw is deterministic-path-only).

And `fabricator._enforce_coherence` -- the one function literally named "enforce coherence", run on every fabricated set -- was still the inherited **finance** body (revenue>expenses, assets>liabilities, integer shares, enterprise-value ~ entity-scale): a no-op for physics, and a latent finance-key leak (**H6**).

So: nothing examined cross-input *dynamical coherence* with an LLM at max effort. Confirmed.

### 12.2 Fix (implemented + verified)

| Fix | files | what changed |
| --- | ----- | ------------ |
| **X1** | regime_gate.py | Factored the predicate evaluator into `eval_predicates(predicates, inputs)` (+ `hard_predicates(eq_data)`); `eval_preconditions` now delegates to it. This is the shared, deterministic cross-input coupling check, reused by the GT gate AND the value-chooser. |
| **X2** | fabricator.py `describe()` | Collect the slice's hard `condition_evaluable` coupling predicates and attach them to the chooser spec under reserved key `__coupling_constraints__`. The selector now SEES the couplings. |
| **X3** | generate_rlvr_cases_physics.py `_make_value_chooser` | The chooser is now (a) **coupling-aware** (couplings go into the prompt + `_VALUE_SYSTEM`), (b) **MAX EFFORT** (extended thinking, `thinking_budget=12000`), and (c) **self-correcting**: a bounded verify-and-repair loop -- pick -> `eval_predicates` -> on any violation re-ask with the specific failed couplings as feedback (<=3 tries). |
| **X4** | generate_rlvr_cases_physics.py `_call_llm` | Added `thinking_budget` kwarg -> Anthropic extended-thinking payload (temperature=1, max_tokens>budget) + text-block extraction for the thinking response. `thinking_budget=0` (every other caller) is unchanged. |
| **X5** | pipeline.py `generate_gt_only` | **LLM-path fallback**: if the chosen values still hit the regime/precondition gate after the chooser's retries, fall back to deterministic fabrication + rejection sampling so the case still yields with regime-correct GT. The deterministic GT gate stays the authority -- no incoherent enshrine. |
| **X6** | fabricator.py `_enforce_coherence` | Replaced the finance body with a documented **no-op** (physics has no name-based scalar identity), removing the finance-key leak (H6). Orphaned `_ENTITY_SCALE` constant deleted. Physics coherence is enforced where the couplings are known: the GT gate, rejection sampling, and the max-effort chooser. |

**Determinism note:** the chooser's max-effort path uses temperature=1 (required by extended thinking), so input *selection* is no longer bit-reproducible across runs -- but the chosen inputs are **recorded** in ground_truth.json (`inputs_used` + `input_units`), so each case stays replayable, and the keyless deterministic path (rejection sampling) is untouched. This is the owner's accepted trade (correctness/coherence > selection reproducibility; the deterministic GT gate remains the final authority).

### 12.3 Verification

- **Offline unit test (no API key):** `eval_predicates` flags both Bragg + BCS couplings, passes coherent inputs, skips unevaluable predicates (no false reject); `hard_predicates` extracts only non-empty hard predicates; the chooser (mock LLM) SHOWS the constraints, calls at `thinking_budget>0` (max effort), RE-ASKS once after a planted coupling violation, returns the coherent set, and a no-coupling slice makes a single call. All green.
- **Real keyless gt-only smoke** on `eq:bragg-law-wavelength` (+ bragg-angle, d-spacing-cubic): 0 failures; GT chains via FEEDS_INTO; units travel (`input_units {d_spacing:m, theta:rad}`; every `output_gt.unit` populated). The same run shows the keyless path still picks regime-blind magnitudes (d_spacing=75.85 m, n=8.321 non-integer order) for **unencoded** couplings -- exactly what the max-effort chooser is there to fix on the keyed path.
- All four edited files compile; no dangling `_ENTITY_SCALE` references.


---

## 13. Cross-equation coherence: derive-from-anchors + runtime web search (post-report)

Built in response to web-validating a live GRB-synchrotron-afterglow slice (the §12 chooser, now with a real key). The validation (8-agent workflow, Sari-Piran-Narayan 1998 / Granot-Sari 2002 / Piran review cited) found the GT **numerically airtight but physically incoherent as one scenario**:

- All 5 formulas are the canonical literature forms; all 5 outputs reproduce (max 0.045% on the single-electron power, a rounded-sigma_T artifact in the GT generator, not a formula bug).
- BUT the shared field **B = 0.012 T = 120 G is ~200x too high** for a forward-shock afterglow -- the slice's *own* breaks (nu_m=3.7e11, nu_c=2.4e16) invert through Granot-Sari to eps_B~3-4e-3 => B'~0.5 G ~ 5e-5 T.
- The two electron Lorentz factors (**gamma_e=31000** cooling-side, **gamma_lorentz=47** injection-side) match NEITHER break: at B=0.012 T the breaks demand gamma_m~27 and gamma_c~6900.
- **Epoch/frame mixing:** gamma=31000 cools in 1.73 s (prompt-age, not a day-old afterglow); eq1's breaks are observer-frame (Doppler-boosted) while eq4/eq5 use bare comoving single-electron formulas.

**Root cause:** the §12 chooser enforced the ENCODED couplings (`nu_m<nu_c`, `gamma>=1`) and per-input realism, but the couplings that actually break here are **cross-equation and unencoded** (`B <-> breaks <-> gamma`, one epoch / one frame) -- they are not DKG `condition_evaluable` predicates and span equations.

### 13.1 Fix (implemented + verified)

| Fix | files | what changed |
| --- | ----- | ------------ |
| **Y1** | fabricator.py `describe()` | Attaches `__slice_context__` = per-equation {func_name, computes, formula, inputs, output_unit/kind}, so the chooser sees the whole data-flow picture (which inputs are shared / which outputs are breaks). Verified on the real synchrotron slice: 5 equations, 10 scalar inputs, 2 encoded couplings. |
| **Y2** | generate `_call_llm` | New `web_search` kwarg -> Anthropic server-side `web_search_20250305` tool (the model looks up relations/normalizations like Granot-Sari AT RUNTIME, within one call). Retry-plain broadened to thinking/tool/beta rejections; all text blocks concatenated (thinking + search blocks interleave). |
| **Y3** | generate `_VALUE_SYSTEM` | Rewritten around cross-equation coherence: MAP couplings (anchors vs derived + the relation) -> SEARCH the web when unsure -> CHOOSE anchors realistically + DERIVE coupled inputs from them (not independent sampling) -> SELF-VERIFY one-system / one-epoch / one-frame. Returns {values, anchors, derived, coherence_notes, web_sources}. |
| **Y4** | generate `_make_value_chooser` | Pops `__slice_context__` + `__coupling_constraints__`; calls at `thinking_budget=16000` + `web_search=6` (HIGHEST effort); logs anchors / derived-relations / web_sources for the provenance trail; keeps the `eval_predicates` verify-and-repair loop for ENCODED couplings (the cross-equation derived couplings are LLM-self-verified; the deterministic GT gate remains the final backstop). |

### 13.2 Verification

- Unit test (mock LLM): chooser SHOWS the slice context + coupling constraints, calls at `thinking_budget>0` AND `web_search>0`, does not leak reserved keys into the inputs block, re-asks once after a planted coupling violation, returns the coherent values dict; no-coupling slice = single call.
- `describe()` exercised on the REAL GRB synchrotron slice: `__slice_context__` lists all 5 equations with inputs + output units; `__coupling_constraints__` = [nu_m<nu_c, gamma_lorentz>=1.0].
- All 4 edited files compile. Determinism unchanged (inputs recorded for replay; keyless deterministic path untouched).

### 13.3 Residual / to-confirm-on-a-keyed-run

- The Anthropic web-search tool spec (`web_search_20250305`) and the extended-thinking `output_config.effort:"high"` enum are NOT live-verified (no API key in the dev shell). The code degrades gracefully: on any thinking/tool/beta rejection it retries once as a plain strong call, so the chooser still runs. Watch the run for `NOTE: max-effort/web-search rejected ... retrying plain` -- if it fires, the tool-type string or effort enum needs the exact current value.
- The chooser's coherence reasoning is currently LOGGED (stdout/session log), not yet persisted into `case_metadata` -- a small follow-up for the full provenance chain.
- The slice-generator's sigma_T (the 0.045% single-electron-power offset) should be standardized / pulled from scipy.constants so regenerated GT is bit-stable.
