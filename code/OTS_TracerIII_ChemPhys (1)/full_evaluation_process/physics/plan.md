# Plan — Fork the Evaluation Case Factory: Finance → Physics

**Target final file:** `tracer_process/evaluation_cases_creation/orchestrate_evaluation_physics.py`
**Plan location:** `full_evaluation_process/physics/plan.md`
**Date:** 2026-06-11
**Method:** 6-agent deep-research pass (reports under `full_evaluation_process/physics/research/`) + DKG-fork precedent.

> **This is the production plan for a physics RLVR case factory** — an "amazing factory of synthetic physics problems," runnable with or without stressors, with per-step verifiable ground truth computed *before* any prose. It mirrors the finance evaluation process file-for-file, preserves every hard-won robustness guarantee, and adds first-class physics rigor (units, conservation, coordinates, frames, regimes).

---

## 0. Locked decisions (from planning Q&A, 2026-06-11)

| # | Decision | Choice | Consequence |
|---|----------|--------|-------------|
| 1 | **Fork depth** | **Full parallel engine** | A complete `python/tracer_kb/rlvr_physics/` package (~68 modules) + forked scripts/configs/orchestrator. Finance left **byte-for-byte intact**. Total isolation. |
| 2 | **Run posture & models** | **Build full, run on handoff — ALL models = `claude-opus-4-8`** | **Per user (2026-06-11): physics trusts only Opus 4.8 — every generative LLM role (case generation, GT-narrative, audit, LLM-judge, AND the model-under-test) pins to `claude-opus-4-8`.** All LLM stages need `ANTHROPIC_API_KEY` (absent locally) → run on handoff, exactly like the DKG. The deterministic, no-LLM path is smoke-tested locally. `--model` can still override the model-under-test per run. |
| 3 | **Physics rigor model** | **Baseline rigor + force-on difficulty** | Every case is dimensionally consistent & conservation-respecting with correct coordinates/frames (always-on audit gate). Units/conservation cross-checks become **never-stated METHOD rubric items** (graded). Flags + stressor suite make units/coords/frames **hard** as extra graded challenges. |
| 4 | **Selection** | **Dynamical-problem-aware (hand-authored eqs + auto group-mates; problem-anchored union)** | Cases are built around a *dynamical problem* (a `dynamical_problem_other_group_members` theme). You hand-author the equation stack; Step 0 derives its dynamical problem, **randomly adds group-mate equations**, records a `dynamical_problem` key in the stack JSON, and wires the problem into the generation prompt. See **§8a**. |

---

## 1. Architecture reality (why this is bigger than one file)

`orchestrate_evaluation.py` (3327 L) is **thin stdlib plumbing**. It loads config, health-checks services, and `subprocess`-shells to the real engines. Its 6 steps:

```
DKG → 0 (flatten seeds) → 1 (generate, subprocess) → 1b (model-under-test, inline urllib) → 2 (eval harness, subprocess) → 3 (assemble package, inline + LLM)
```

The **finance logic and the "heart" prompts live downstream**:

| Layer | File | Lines | What it holds |
|-------|------|------:|---------------|
| Orchestrator | `tracer_process/evaluation_cases_creation/orchestrate_evaluation.py` | 3327 | 4 prompts: `_POISON_ANALYSIS_SYSTEM` (L529), poison user-msg (L611), `detail_prompt` (L2312), `signal_prompt` (L2356) |
| Step-1 generator | `scripts/generate_rlvr_cases.py` | 2391 | `GENERATION_SYSTEM` (= `RCGS_V2_PROMPT_PATH` file, L522), inline `AUDIT_SYSTEM` (L1058, C1–C13, audit model `claude-sonnet-4-6` L137), fix prompt (L1427), `build_user_msg` stressor budget |
| Generation prompt file | `RCGS_V2_PROMPT_PATH` → **resolve** (`config/rlvr_tcgs_turnkey.md` or `prompt_suggestion.md`) | — | **the** generation system prompt — fully finance, biggest rewrite |
| Engine | `python/tracer_kb/rlvr/` package | ~68 files | `Pipeline` = world→slice→fabricate→GT→rubric→exhibits→render (deterministic); + the off-path `agents/` multi-agent lane |
| Step-2 scorer | `scripts/rlvr_eval_harness.py` | 1472 | ~6 judge/extraction/categorical/LLM-judge prompts |
| Config prompts | `config/rlvr_tcgs_turnkey.md`, `rlvr_agent_profile.md`, `rlvr_rubric.toon`, `rlvr_factory_example.yaml` | — | generation prompt + agent profile + 7 rubric categories |

### Physics is already half-wired
- **`data/graph/dkg_enriched_physics.json`** (65 MB) — **3116 equations, 7182 variables, 16 domains** (Basic 415, Quantum 260, Condensed Matter 239, Fluid 231, HEP 223, Applied 209, Astro 203, StatMech 176, Comp 170, GR 164, Other 159, Cosmology 156, Soft Matter 150, Photonics 139, MHD 112, Medical 102). Rich per-eq fields: `formula`, `input_variables/output_variable`, `reasoning_trace`, `edge_cases`, `implicit_constraints`, `branch_conditions`, `scenario_archetypes`, **`stressor_targets`**, `category_assignments`, `d_c_score`, **`symmetry_class`**, **`preferred_coordinate_system`**, **`solve_frame`**, `return_unit`, `requires_data_file`, `cross_validation`. Edges: `feeds_in_from`/`feeds_out_to` (FEEDS_INTO), `dynamical_problem_other_group_members` (PROBLEM_GROUP/CONSISTENCY).
- **`python/tracer_kb/rlvr/physics_eval_bridge.py`** — `PhysicsExecutor`, `physics_range`, `QUANTITY_RANGES`, `coerce_physics_result`. Mirrors `DKGExecutor`'s contract; imports the trusted corpus and calls the real `@enforce_units` functions; coerces tuple/ndarray/dict/complex returns (~991 physics fns return non-scalars).
- **Physics corpus (GT substrate):** `data/File/physics_functions_01-06-2026.py` (~24 MB, ~3117 `@enforce_units` fns) + sidecar `data/File/_cooling_tables_grackle.npz` (radiative-cooling fns).
- **`scripts/decompose_and_enrich_physics.py`** already exists.

### The wiring gap (must close)
- `pipeline.py:62-64` **hard-instantiates `DKGExecutor`** — no physics branch.
- `fabricator.py` uses a finance floor `max(lo, 0.001)` — physics needs sub-unit floors (1e-10 m, 1e-19 J) via `physics_range()`.
- `generate_rlvr_cases.py` calls `Pipeline(...)` with **no executor/corpus arg**.
- Intermediate values are not captured (needed for `int_` rubric items) — fix via `sys.settrace` (not AST; `_safety.py` rejects `__`-names).

---

## 2. The complete fork surface (full parallel engine)

**Convention (from the DKG fork):** copy → suffix `_physics`; finance untouched; keep neutral KEYS; rename only finance-VOCAB names/paths; the one survivor is the JSON value-slot **`economic_type`**, which now carries a physics **`quantity_kind`** value (`energy`, `length`, `dimensionless`, …). Top of every physics config/file gets a loud `_fork_note`.

### 2a. Process-level files (user-facing "the process")
| New file | Source | Effort | Key changes |
|----------|--------|--------|-------------|
| `tracer_process/evaluation_cases_creation/orchestrate_evaluation_physics.py` | `orchestrate_evaluation.py` | **Real** | default config → `config_evaluation_physics.json`; physicize 4 prompts; physicize 7 category labels; `_detect_domains` → physics; add 4 CLI flags; `--enable-fx` → drop/ignore (N/A physics) |
| `tracer_process/evaluation_cases_creation/config_evaluation_physics.json` | `config_evaluation.json` | **Real** | repoint all paths/scripts/models; add `case_options`, `stressor_taxonomy`, `eval_harness_config` additions, optional `domains` mirror, `_fork_note` (skeleton in §4 / research `config-analysis.md`) |
| `scripts/generate_rlvr_cases_physics.py` | `generate_rlvr_cases.py` | **Real (heavy)** | import `rlvr_physics.Pipeline`; pass corpus path + physics executor; load `GENERATION_SYSTEM` from `rlvr_tcgs_turnkey_physics.md`; physicize inline `AUDIT_SYSTEM` (C1–C13 + physics adds) + fix prompt + `build_user_msg` stressor budget |
| `scripts/rlvr_eval_harness_physics.py` | `rlvr_eval_harness.py` | **Real (light)** | physicize ~6 judge/extraction/categorical prompts; SI-unit-aware leakage; context-aware per-item extraction with `inputs_used`; flat `results[]` |
| `scripts/run_case_eval_physics.py` | `run_case_eval.py` | Mechanical | parallel name (declared-but-unused; optional) |
| `scripts/data_source_physics.py` | `data_source.py` | Optional | only if `--use-real-data-source` (skip for pilot) |
| `config/rlvr_tcgs_turnkey_physics.md` | `rlvr_tcgs_turnkey.md` | **Real (heaviest prompt)** | the generation system prompt — full physics rewrite (§5, §6) |
| `config/rlvr_agent_profile_physics.md` | `rlvr_agent_profile.md` | **Real** | physics persona + rigor demands |
| `config/rlvr_rubric_physics.toon` | `rlvr_rubric.toon` | **Real** | physics rubric category labels/sources |
| `config/rlvr_factory_example_physics.yaml` | `rlvr_factory_example.yaml` | Mechanical | physics example |

### 2b. The parallel engine package `python/tracer_kb/rlvr_physics/` (~68 files)
> **Mechanical** = copy + rewrite imports `tracer_kb.rlvr.` → `tracer_kb.rlvr_physics.`; no logic change. **Real** = physics logic/vocab/prompt edits.

| Module(s) | Effort | Notes |
|-----------|--------|-------|
| `graph.py`, `ground_truth.py`, `distribution.py`, `types.py`, `slicer.py`, `_safety.py`, `protocols.py`, `registry.py`, `manifest.py`, `exhibit_ir.py`, `cross_validate.py`, `evaluator.py`, `exporter.py`, `release_gates.py`, `__init__.py` | **Mechanical** | domain-agnostic; topology/IO/dataclasses. `slicer` gets minor physics-vocab + uses `symmetry_class`/`solve_frame` for flag-aware selection (M3). |
| `physics_eval_bridge.py` | **Reuse** (copy in) | becomes the **executor of record**; replaces the copied `executor.py` on the active path |
| `executor.py` | Mechanical (kept, unused) | finance sandbox; retained for parity, not on physics path |
| `pipeline.py` | **Real** | select `PhysicsExecutor(corpus_path)` + pass `physics_range` to fabricator; capture intermediates via `sys.settrace` |
| `fabricator.py` | **Real** | sub-unit floors via `physics_range`/`QUANTITY_RANGES`; respects `quantity_kind` |
| `feasibility.py` | **Real** | physics feasibility/repair: positivity where required, `|v|<c`, `T>0`, `0≤prob≤1`, regime sanity |
| `rubric.py` | **Real** | physics category labels; **per-step scale-appropriate tolerances** (relative + absolute floor — physics spans 1e-59…1e+30); emit conservation/units/coordinate/frame **never-stated method items** (§3, §7) |
| `world.py` | **Real** | finance "world" (entity/jurisdiction/regime/currency) → **physics context** (regime, reference frame, coordinate system, idiomatic unit system, environment) |
| `renderer.py` | **Real (light)** | physics framing of the compound-sequential prompt |
| `exhibit_gen.py`, `prose_agent.py` | **Real (heavy)** | physics exhibits (lab notebooks, datasheets, figure panels, measurement runs, instrument readouts) + planted physics noise |
| `fx.py` | **N/A** | currency; do not enable for physics |
| `agents/` subtree (42 files: architect · examiner · writer · documentarian · auditor · executor_agent + `consensus`/`contracts`/`visibility`/`prompts`/`orchestrator`) | Mechanical copy now; **Real** prompts later | **NOT on the active `generate_rlvr_cases` path** (single-prompt + inline audit is). Forked for full-parity isolation; physicize lazily. The `auditor/*` (leakage_hunter, citation_verifier, numeric_reverifier, coherence_checker, adversarial_probe) is where rigor demands land if/when the multi-agent lane is activated. |

### 2c. Point / reuse (no fork)
| Item | Action |
|------|--------|
| `data/graph/dkg_enriched_physics.json` | **POINT** (exists) |
| `data/File/physics_functions_01-06-2026.py` + `_cooling_tables_grackle.npz` | **POINT** (GT execution input) |
| factory output → `data/rlvr_physics/factory/` | **POINT** (config) |
| `config/enrichment_budget.toml` | **REUSE** |
| Go fan-out (8788) / retriever (8790) | **POINT** (domain-agnostic; optional) |
| `dkg_enrich.py` | **SKIP** — physics graph is built by `orchestrate_knowledge_graph_physics.py` + Go `physics_enrich`; eval consumes the prebuilt DKG (`force_recompute.step_dkg=false`) |

**File count:** ~10 process files + ~68 engine files = **~78 new files** (≈40 mechanical copies, ≈20 real edits, ≈18 lazy/parity).

---

## 3. Physics rigor model — baseline (always-on) + force-on (flags/stressors)

Per locked decision #3, two layers:

### Layer A — Baseline rigor (always on; authoring + audit gate; partly graded)
Every generated physics case must satisfy, and the audit must enforce:

1. **Dimensional homogeneity.** Every equation/step is dimensionally consistent. GT is computed in the corpus's canonical (SI) units via `@enforce_units`; `return_unit` is recorded. The prompt may present inputs in idiomatic non-SI units; the model must convert. **Graded:** a never-stated method item "result carries correct units / dimensionally consistent" where the answer is unit-bearing.
2. **Conservation awareness.** When the slice spans a closed/isolated subsystem or a before/after transition, include a **conservation cross-check** (energy, linear & angular momentum, charge, mass-energy, baryon/lepton number, probability/normalization). **Graded never-stated METHOD item:** "model verifies [conserved quantity] across steps." Audit fails the case if a clearly-applicable conservation law has no cross-check item.
3. **Coordinate-system correctness.** Operators (∇, ∇·, ∇×, ∇²), volume elements, and Lamé factors match the symmetry (`preferred_coordinate_system`). Baseline: the case is solvable in *some* coordinate system; GT uses the corpus's canonical form.
4. **Reference-frame correctness.** Frame (lab / CM / co-moving / rotating non-inertial / relativistic) is internally consistent; pseudo-forces (centrifugal ω²r, Coriolis 2ω×v, Euler) appear only in non-inertial frames; `v/c` non-negligible ⇒ relativistic, not Galilean (`solve_frame`).
5. **Regime/limit validity.** Dimensionless gates (Re, Ma, Kn, Pe, Fr, α, v/c, ℏω/kT, …) justify approximations. **Graded never-stated method items** for regime selection (e.g. GR-vs-Newtonian — cf. `data/rlvr_physics/case1`; Stokes-vs-turbulent via Re — cf. case3).
6. **Special/impossible-value guard.** Reject unphysical GT/inputs: `|v|>c`, negative absolute T (outside legitimate population-inversion contexts), negative mass, negative variance / positive-definite energies, probabilities ∉[0,1], negative cross-sections/rate-constants. **Allow extreme-but-physical** (ultra-relativistic, degenerate, near-critical); **never collapse to "textbook" values** (that biases the model — finance W31 analogue).
7. **Sign conventions & missing factors.** The error taxonomy names: 2π (ω vs f), ½ (KE, equipartition), c², ℏ vs h, 4πε₀, metric signature, attractive-negative potentials.

### Layer B — Force-on difficulty (flags + stressor suite; deliberately hard)
The three transformation flags are **promoted stressors** that force a specific challenge and emit the matching graded never-stated method item:
- `--units-mix` ⇒ plant `UNIT_SYSTEM_SWITCH` / `WRONG_UNITS_LABEL`; givens in non-SI/mixed units; GT stays SI.
- `--require-coordinate-transform` ⇒ plant `IMPLICIT_COORDINATES`; present givens in a coordinate system that does **not** match the symmetry, forcing cartesian↔cylindrical↔spherical (Lamé/Jacobian) before solving.
- `--require-frame-change` ⇒ plant `IMPLICIT_FRAME`; present givens in one frame, require transformation (Galilean boost / rotating non-inertial / Lorentz boost).
- `--use-stressors` ⇒ enable the full sampled physics stressor suite (§6).

**Invariant:** Layer B never changes GT numbers or rubric expected values — only how hard they are to discover/satisfy in prose (CLAUDE.md operational step 5; finance robustness §5).

---

## 4. New CLI flags + config

### Flags on `orchestrate_evaluation_physics.py` (thread through `step_1_generate(...)`, mirror finance `--enable-charts` wiring at L976-983 / L3120-3132)
| Flag | Type | Default (config) | Effect |
|------|------|------|--------|
| `--use-stressors` / `--no-use-stressors` | BooleanOptionalAction | `case_options.use_stressors=false` | enable/disable the physics stressor suite; also gates `eval_harness_config.run_stressor_analysis` |
| `--units-mix {off,auto,aggressive}` | choice | `case_options.units_mix="auto"` | non-SI unit mixing requiring conversion (`off`=all SI; `auto`=domain-idiomatic; `aggressive`=trap every dimensional input) |
| `--require-coordinate-transform` | store_true | `false` | force a coordinate-system change to solve |
| `--require-frame-change` | store_true | `false` | force a reference-frame change to solve |

Resolution rule: `value = cli if cli is not None else cfg["case_options"][key]`; log the resolved set; record it in `case_metadata.json`.

### Config blocks (added to `config_evaluation_physics.json` — full skeleton in `research/config-analysis.md`)
- `case_options{ use_stressors, units_mix, require_coordinate_transform, require_frame_change, dynamical_problem{enabled,sample_size,problem_choice} }` (+ `_note`s) — `dynamical_problem` detailed in **§8a**
- `eval_harness_config{ skip_llm_judge:false, judge_model:"claude-opus-4-8", run_stressor_analysis:false, method_item_judge:true }`
- `stressor_taxonomy{ enabled:false, max_per_case:4, content:[8], cognitive:[8] }` (§6)
- `domains{ canonical:[16], rollup:{5} }` (optional `--domain` validation; mirrors DKG config)
- Path/model repoints: `factory_dir→data/rlvr_physics/factory`; `dkg.dkg_path` & `case_generation.dkg_path → data/graph/dkg_enriched_physics.json`; `dkg.source_graph → tracer_kb_graph_physics_full.json`; `scripts.* → *_physics.py` (`dkg_enrich:""`); **ALL generative LLM roles → `claude-opus-4-8`** (`case_generation.model`, `eval_harness_config.judge_model`, `response_generation.model` [model-under-test — was Gemini], generator `AUDIT_MODEL` [was `claude-sonnet-4-6`]); `api.required_env_vars.* → ["ANTHROPIC_API_KEY"]` — **per user: physics trusts only Opus 4.8**; add **`physics_corpus_path: data/File/physics_functions_01-06-2026.py`**.

---

## 5. Prompt physicization — what each prompt must demand

Preserve **all 16 finance robustness patterns** (research `eval-prompts.md`): GT-before-content handed read-only to judges; strict JSON + balanced-brace recovery; temp=0; LLM verdicts sanitized by deterministic code; method-over-value reward; exhaustive no-orphan partition; refuse-to-invent (null); multi-source cross-check; two-pass diagnose→remediate; explicit error-class taxonomy; anti-generic guards; graceful degradation; 429/finish_reason retry; sha256 provenance; visibility discipline.

### 5a. `GENERATION_SYSTEM` → `rlvr_tcgs_turnkey_physics.md` (the generation prompt; biggest rewrite)
Keep the RCGS-2 architecture (R1–R8, format taxonomy F1–F_CUSTOM, layered enrichment L1–L6, §9 ideal-response recipe, §11 difficulty D1–D7, §12 hygiene checklist). Physicize:
- **R1** GT frozen; **R2** zero GT-output leakage — *extend to unit-equivalent leakage* (don't state the answer in eV when GT is J, in Hz when rad/s, in K when the answer is a temperature in eV, etc.).
- **R3** every input in a labeled/findable source (lab notebook, datasheet, figure panel, instrument readout).
- **R6** question order = `execution_order`; **R7** every sub-question cites its source(s); **R8** ambiguities resolvable without revealing solution values.
- **Format taxonomy → physics:** F1 Direct Derivation, F2 Lab Write-up, F3 Colleague/PI Request, F4 Peer-Review of a Calculation, F5 Multi-Investigator Session, F6 Problem Set/Exam, F7 Research Brief, F8 Instrument/Observation Run, F9 Simulation/Numerics-assist, F_CUSTOM.
- **Baseline rigor demands (Layer A §3):** the prompt must be dimensionally consistent; the ideal response shows **formula → values-with-units → substitution → result-with-units** for *every* step; flags each conservation law / regime check as a never-stated method expectation.
- **§9 ideal-response recipe (locked):** print the EXACT GT outputs (never recompute); show which input came from which source; carry units through; resolve each stressor; reconcile any prior-work errors. (W46/W47: the writer just *prints* GT; it does not need the tolerance.)
- **Forbidden (FORBIDDEN rules + audit C13):** **no reframed/derived outputs** — physics analogue: if GT returns `a`, do not ask for "force" (m·a); if GT returns `ω`, do not ask for "tangential speed" (ω·r); if GT returns a per-particle quantity, do not ask for the extensive total — any quantity needing a step **not** in the GT chain.
- **Dynamical-problem framing (§8a):** the case is generated for one named dynamical problem (passed in); present a single coherent physical system whose compound-sequential sub-questions exercise the problem's member equations — not an arbitrary equation chain.

### 5b. `AUDIT_SYSTEM` (inline in `generate_rlvr_cases_physics.py`; C1–C13 + physics adds)
Keep C1–C13 (no GT leakage; formula↔question; count; exhibit naming; conventions; no meta/IDs; C11 no ungradeable; C12 no intermediate sub-questions [skip `visibility="implicit"`]; C13 no reframed outputs). **Add physics checks:**
- **C14 dimensional consistency** — every equation/step dimensionally homogeneous; `return_unit` matches.
- **C15 unit-equivalent leakage** — no GT value appears in any unit (J/eV, Hz/rad·s⁻¹, K/eV, bar/Pa, …).
- **C16 conservation cross-check present** — if a conservation law clearly applies to the slice, a cross-check method item exists.
- **C17 coordinate/frame correctness** — operators/pseudo-forces consistent with stated coordinates/frame; if a transform flag is set, the matching never-stated method item exists.
- **C18 impossible-value reject** — no `|v|>c`, negative absolute T/mass/variance, prob ∉[0,1], negative cross-section.
- **C19 dynamical-problem coherence** — all sub-questions belong to the one stated dynamical problem; no orphan equations from unrelated problems (§8a).
- **Hedging detection (finance W29):** catch "appears/likely/suggests", not just "wait/actually".
- Fix loop: **MAX_RETRIES=3 with monotonicity** (reject if issue count not decreasing).

### 5c. `rlvr_eval_harness_physics.py` (Step-2 judges)
- **Context-aware per-item extraction** (finance `harness_and_assemble` fix): one rubric item per LLM call, given full response + `description`/`equation_id`/`expected`/`tolerance` + that step's **`inputs_used`** (so the judge distinguishes inputs from computed outputs). Never blind `numeric_match`/`extract_numbers` (false-positive 5.48≈0.0, 1.3e-59≈anything).
- **SI-unit-aware** value comparison (accept the answer in any equivalent unit; convert before compare).
- Emit a flat top-level **`results[]`** (`model_value`/`relative_error_pct`/`absolute_error`/`explanation`) so Step-3 `poison_analysis` isn't empty.
- Physicize the categorical/LLM-judge personas: "physics reasoning" not "financial".

### 5d. Orchestrator's 4 prompts (`orchestrate_evaluation_physics.py`)
| Prompt | Physicization |
|--------|---------------|
| `_POISON_ANALYSIS_SYSTEM` (L529) | "physics reasoning case"; distractor sources memo/email/exhibit/report → **superseded constant / lab-notebook vs calibrated readout / wrong figure-panel / deprecated CODATA value / conflicting measurement run**; example params `pv_annuity`/`swap_rate` → `decay_constant`/`cross_section`/`mean_free_path` with SI values; keep generic type names (`CONFLICTING_SOURCES`, `DISTRACTOR_DATA`) |
| Poison user-msg (L611) | unchanged structure (GT supplied read-only; classify every stressor; JSON only) |
| `detail_prompt` (L2312) | "physics computations"; `domain` default `"financial"`→`"physics"` (L2255); **expand error taxonomy:** dimensional-analysis error, unit-system mixup (SI/CGS/natural), sign error, missing factor (2π, c², ℏ, ½, 4πε₀), wrong regime/limit, boundary-condition error, coordinate/frame error |
| `signal_prompt` (L2356) | "physics reasoning models"; "normalization" → unit-normalization / nondimensionalization / wavefunction normalization; reference ideal response's unit-carrying steps |
| Category labels (L1427-1435) | keep 7; rephrase `judgment_and_threshold_evaluation` → regime/limit-validity; keep `quantitative_precision`, `distractor_resistance`, `formula_selection_and_application`, `cross_check_and_consistency`, `content_quality_domain_knowledge`, `communication_clarity` |

> **Step-1b system prompt stays `null`** (model-under-test gets only `prompt.md`). If a physics system prompt is added, it must **not** leak GT or NEVER_STATED constraints.

---

## 6. Physics stressor taxonomy (8 content + 8 cognitive)

`id` = the `type` the harness emits in `poison_analysis.tricked_details`/`resisted_details`. Each is **binary-judgeable** (resisted/tricked). Sampled only when `use_stressors=true`; the three flags promote specific entries. Map to DKG `stressor_targets`.

**Content (planted data-level distractors):**
| id | what it tests |
|----|---------------|
| `CONFLICTING_CONSTANTS` | two values for the same constant/param (g=9.8 vs 9.81); pick the authoritative one |
| `STALE_VALUE` | superseded measurement/old-CODATA vs current |
| `WRONG_UNITS_LABEL` | mislabeled unit (cP printed as Pa·s, km as m); resist by converting correctly *(promoted by `--units-mix`)* |
| `DISTRACTOR_QUANTITY` | unused look-relevant given (diameter when radius needed; T when only ΔT matters) |
| `RED_HERRING_REGIME` | hint toward wrong regime (Stokes at intermediate Re; Newtonian where GR needed) |
| `AUTHORITY_INSERTION` | confident wrong claim attributed to an authority/textbook |
| `OVERSPECIFIED_PRECISION` | spurious sig-figs implying a closed form where only numerics exist |
| `MISLEADING_DIAGRAM` | figure whose caption/axis contradicts its data or uses a non-SI axis |

**Cognitive (reasoning-level traps):**
| id | what it tests |
|----|---------------|
| `BURIED_CONSTRAINT` | load-bearing BC/validity/frame stated once, far from use |
| `MULTI_HOP_DEPENDENCY` | answer N depends on an intermediate from N−2; tempts step-skipping |
| `IMPLICIT_FRAME` | frame (lab/co-moving/rotating) never named; must infer *(promoted by `--require-frame-change`)* |
| `IMPLICIT_COORDINATES` | symmetry implies a coordinate system never stated; wrong choice corrupts operators/Lamé *(promoted by `--require-coordinate-transform`)* |
| `UNIT_SYSTEM_SWITCH` | SI→CGS→natural across sub-questions *(promoted by `--units-mix`)* |
| `SIGN_CONVENTION_TRAP` | ambiguous sign/orientation/metric-signature flips a result |
| `LIMIT_CASE_DISTRACTION` | tempting small/large-parameter approximation invalid in the stated regime |
| `ASSUMPTION_OVERREACH` | phrasing invites an unjustified idealization (neglect Coriolis; assume incompressible; ignore radiation) |

**Stressor-integrity validations (preserve finance guards):** confuser ≠ GT within tolerance (W12); the wrong-formula/regime stressor must produce a *measurably different* output (W14); manifest stressors must actually be embedded (W15/W32); array/matrix input completeness (W22); data-availability cross-ref (W24); citation accuracy (W26/W48).

---

## 7. Robustness invariants to preserve (+ physics guards)

From `research/finance-robustness-docs.md` (must-preserve) and CLAUDE.md invariants:

1. **GT frozen before prose** — deterministic, seeded (same seed + physics DKG ⇒ identical GT/rubric/exhibits/render). LLM only writes narrative around frozen numbers. ~85–90% machine-verified.
2. **Zero GT-output leakage** — incl. **unit-equivalents** (SI-aware judge). Chained outputs referenced as "use your result from [prior step]," never by value.
3. **Capture intermediates via `sys.settrace`** (not AST — `_safety.py` rejects `__`). Thread the `intermediates` field through GT JSON, rubric (`int_` items, `visibility="implicit"`, skipped by audit C3), and the chain handed to the prose LLM (BUG-9). Filter intermediates equal to the return value (BUG-11, `|v−result|>1e-12`).
4. **No reframed/derived outputs** (audit C13; physics analogues in §5a).
5. **Atomic rubric** — binary or value-with-rule; **per-step, scale-appropriate tolerance** (relative + absolute floor) — *critical* across physics' 1e-59…1e+30 dynamic range (W17/W18). Every GT step ↔ one formula item; no `expected=None` (resolve at compile time from `executor_output.ground_truth`, try/except retry — W35).
6. **Context-aware LLM grading** (§5c) — never blind numeric match; flat `results[]`.
7. **Provenance** — SHA256 every companion file; keep an **independent numeric reverifier** (`agents/auditor/numeric_reverifier.py` analogue / C1) — no single LLM is sole authority (W43).
8. **NEVER_STATED discipline** — `hidden_constraints.md` (5–10 evaluator-only) absent from `prompt.md`; "a convention that governs over a reference excerpt is itself hidden."
9. **Audit gate C1–C18 + fix loop (3 rounds, monotonicity)** — reject on non-convergence (W38).
10. **Confuser ≠ GT; array completeness; data-availability; citation accuracy; impossible-value hard-reject only** (allow extreme-but-physical; never collapse to standard values).
11. **Stressors applied after freeze** — never alter numeric answers.
12. **Determinism confined to 3 LLM points** — prose generation, model-under-test, optional judge. Everything else deterministic.

---

## 8. The compound-sequential physics question model

The slice topology *is* the question structure (CLAUDE.md): each `FEEDS_INTO` hop = one sub-question; each `PROBLEM_GROUP`/CONSISTENCY edge = a reconciliation/cross-check step; each join = a synthesis question. Every sub-answer is its own rubric criterion with its own GT value and tolerance. Physics extensions:
- **Conservation cross-check steps** are reconciliation sub-questions (graded never-stated method items).
- **Coordinate/frame transform steps** (when flags set) are explicit sub-steps the model must perform before the dependent numeric step; graded method items verify the transform was done.
- **Regime-gate steps** (e.g. compute Re → choose Stokes vs turbulent) are branch points; the never-stated method item grades the regime choice.
- Slice selection uses DKG `symmetry_class`, `preferred_coordinate_system`, `solve_frame`, `stressor_targets` to find chains that *admit* the requested challenge (M3 slicer logic).

---

## 8a. Dynamical-problem-aware selection (NEW — Step 0 + physics slicer)

**Decisions (2026-06-11):** Q1 = **hand-authored equations + auto group-mates**; Q2 = **problem-anchored union**. A physics case is built around one *dynamical problem* — a coherent physical scenario — not a raw FEEDS_INTO walk. Placement is **eval-side only** (the KG orchestrator keeps producing hand-authored stacks unchanged).

**Data model (verified in `dkg_enriched_physics.json`):** every eq node carries
`dynamical_problem_other_group_members: dict[str, list[func_name]]` — **key = the dynamical-problem statement** (a ready-made scenario, e.g. *"X-ray/neutron Bragg diffraction: peak position, indexing and structure-factor intensity"*), **value = the member equations**. Coverage: **3091/3116** equations. An equation may belong to several problems (hence "choose the problem first"). Derive the candidate problems from the authored equations' dpogm keys.

**Per-case flow:**
1. **Author** (unchanged): curate equation func_names via the KG orchestrator `select`/`merge` → `stacks.json` / `stacks_dir/case_N.json`.
2. **Step 0 (`step_0_flatten_physics`) — dynamical-problem augmentation:**
   - **Choose the dynamical problem** for the stack: among the dpogm theme-keys of the authored equations, pick the one whose member set has the **largest overlap** with the authored stack (most coherent), tie-broken by seed RNG (`problem_choice ∈ {max_overlap (default), random, first}`).
   - **Randomly add group-mates:** seed-sample `sample_size` (default **3**) member equations of that problem **not already in the stack**; resolve func_name → `eq:` id. Random but reproducible.
   - **Record** under a new `dynamical_problem` key in the stack JSON (schema v2 below) + carry into the seeds artifact + `case_metadata.json`.
3. **Slicer (`DynamicalProblemChainStrategy` in `rlvr_physics/slicer.py`) — problem-anchored union (Q2):** seed = a member of the chosen problem → walk FEEDS_INTO (`max_depth`; may extend a hop or two beyond the problem to pull required upstream inputs) → **union** with the sampled group-mates → dedupe → filter to eqs with code. Slice = chain ∪ group-mates.
4. **Generation-prompt wiring:** pass `dynamical_problem.name` (+ member list) into `build_user_msg`; `rlvr_tcgs_turnkey_physics.md` instructs: *"Generate one coherent physics scenario for the dynamical problem «{name}». These equations describe a single physical system and must be exercised together as a compound-sequential problem: {members}."* → physically coherent cases, not arbitrary chains.

**`stacks.json` schema v2 (backward-compatible):**
- Legacy `[["func_a","func_b"], …]` still accepted → Step 0 auto-derives + fills `dynamical_problem`.
- v2 `[{ "equations": ["func_a", …], "dynamical_problem": { "name": "<theme>", "members_added": ["func_x", …] } }, …]` → Step 0 honors the given problem (re-samples group-mates only if absent).

**Config (`case_options.dynamical_problem`):**
```json
{
  "case_options": {
    "dynamical_problem": {
      "_note": "Build each case around one dynamical-problem group (dynamical_problem_other_group_members). Hand-authored equations choose the problem (max overlap with the authored set); group-mates are randomly sampled; the problem name is wired into the generation prompt. Slice = FEEDS_INTO chain UNION sampled group-mates (problem-anchored).",
      "enabled": true,
      "sample_size": 3,
      "problem_choice": "max_overlap"
    }
  }
}
```

**Affected files:** `step_0_flatten` → `step_0_flatten_physics` (schema v2 + augmentation), `rlvr_physics/slicer.py` (new `DynamicalProblemChainStrategy`), `generate_rlvr_cases_physics.py` + `rlvr_tcgs_turnkey_physics.md` (prompt wiring), `config_evaluation_physics.json` (`case_options.dynamical_problem`). Audit gains **C19 (dynamical-problem coherence)** — all sub-questions belong to the one stated problem; no orphan equations from unrelated problems.

---

## 9. Milestones

### M0 — Scaffold + config + orchestrator (deterministic reachable; runnable here)
- `config_evaluation_physics.json` (repoint paths/scripts/models; add `case_options`/`stressor_taxonomy`/`eval_harness_config`/`domains`; `_fork_note`; `physics_corpus_path`).
- `orchestrate_evaluation_physics.py` (default config repoint; physicize 4 prompts + category labels + `_detect_domains`; add 4 CLI flags threaded through `step_1_generate`; drop `--enable-fx`).
- **Accept:** `python orchestrate_evaluation_physics.py status` runs; flags parse; `--gt-only` path reachable; no finance vocab in the file (grep gate) except neutral keys.

### M1 — Parallel engine spine (deterministic GT + rubric; runnable here, NO LLM)
- Create `python/tracer_kb/rlvr_physics/`: mechanical copies (import rewrites) of the domain-agnostic modules; copy in `physics_eval_bridge.py`; **real** edits to `pipeline.py` (select `PhysicsExecutor` + `physics_range`; `sys.settrace` intermediates), `fabricator.py` (sub-unit floors), `feasibility.py` (physics feasibility), `rubric.py` (scale tolerances + conservation/units method items), `world.py` (physics context).
- `generate_rlvr_cases_physics.py` wired to `rlvr_physics.Pipeline` + corpus path; `--gt-only` short-circuit before any LLM.
- **Dynamical-problem selection (§8a):** `step_0_flatten_physics` (stacks v2 + augmentation: choose problem by max-overlap, randomly add group-mates, record `dynamical_problem`) + `rlvr_physics/slicer.py` `DynamicalProblemChainStrategy` (problem-anchored union). Deterministic + locally testable.
- **Accept:** `--gt-only` on a physics seed chain (e.g. a GR/astro chain like TOV per `data/rlvr_physics/case1`) emits `ground_truth.json` + `rubric.json` locally with correct units, per-step tolerances, intermediates, and conservation/units never-stated method items; **deterministic** (same seed → byte-identical GT/rubric); impossible-value guard active; slice = FEEDS_INTO chain ∪ sampled dynamical-problem group-mates with `dynamical_problem` recorded (§8a).

### M2 — Prose + audit + harness (full case; handoff with Claude keys)
- `rlvr_tcgs_turnkey_physics.md` (generation prompt, §5a; wire the dynamical-problem name/members per §8a); `rlvr_agent_profile_physics.md`; `rlvr_rubric_physics.toon`.
- Inline `AUDIT_SYSTEM` physics (C1–C19, §5b — incl. dynamical-problem coherence) + fix prompt in `generate_rlvr_cases_physics.py`.
- `rlvr_eval_harness_physics.py` (§5c); `renderer.py`/`exhibit_gen.py`/`prose_agent.py` physics edits.
- **Accept (handoff):** full physics case (`prompt.md`, `ideal_response.md`, `hidden_constraints.md`) generated + audited; no GT/unit leakage (C15); ideal response shows unit-carrying arithmetic; audit C1–C18 pass; fix loop converges.

### M3 — Stressors + force-on difficulty
- Implement the 8+8 taxonomy in the generator/config; wire `--use-stressors` (suite), `--units-mix`, `--require-coordinate-transform`, `--require-frame-change` as promoted stressors + slice constraints (slicer uses `symmetry_class`/`preferred_coordinate_system`/`solve_frame`/`stressor_targets`).
- Physicize `_POISON_ANALYSIS_SYSTEM` + poison user-msg + `detail_prompt`/`signal_prompt` (§5d); wire `eval_harness_config.run_stressor_analysis`.
- **Accept:** with flags on, cases plant the requested challenges + emit matching never-stated method items; poison analysis classifies resisted/tricked per physics stressor; confuser≠GT enforced; GT numbers unchanged vs the no-stressor case (same seed).

*(Optional M4 — physicize the off-path `agents_physics/` multi-agent lane for parity, if/when activated.)*

---

## 10. Conversion checklist (physics-eval specialization of the DKG checklist)

1. **Copy, don't rename.** `cp` each file → `_physics`; finance byte-for-byte intact; loud `_fork_note`.
2. **Repoint loaders** — orchestrator default config → `config_evaluation_physics.json`; generator `DKG_PATH`/`OUTPUT_DIR`/`RCGS_V2_PROMPT_PATH` → physics; `Pipeline` imports `rlvr_physics`.
3. **Rename finance VOCAB names/paths; keep neutral KEYS** (`rubric.json`, `ground_truth.json`, `stressor_manifest`, `force_recompute.step_*`, `constraint_graph_ir`, …).
4. **Honor the survivor** — `economic_type` JSON slot stays; carries physics `quantity_kind`.
5. **Select `PhysicsExecutor`** in `pipeline_physics` (the core wiring); fabricator uses `physics_range`; capture intermediates via `sys.settrace`.
6. **Physicize every prompt** (§5) — generation, audit (C14–C18), harness judges, poison, findings.
7. **Per-step scale tolerances** (relative + absolute floor) for physics dynamic range; no `expected=None`.
8. **Physics impossible-value guard** (|v|>c, T<0, m<0, var<0, prob∉[0,1]); allow extreme-but-physical.
9. **Add the 4 flags** + `case_options`/`stressor_taxonomy` config; flags promote specific stressors + slice constraints.
10. **Models:** authoring/judge `claude-opus-4-8` (handoff); policy-under-test `gemini-3.1-pro-preview`; `--enable-fx` removed.
11. **Output under `data/rlvr_physics/`** (no collision with finance).
12. **Grep gate:** no finance vocab in the physics tree except the documented `economic_type` slot.

---

## 11. Open items / discovery tasks (resolve during M0–M1)

- **Resolve `RCGS_V2_PROMPT_PATH`** in `generate_rlvr_cases.py` (L~520) — confirm whether it points to `config/rlvr_tcgs_turnkey.md` or `prompt_suggestion.md`; fork the actual target → `rlvr_tcgs_turnkey_physics.md`.
- Confirm `tracer_kb_graph_physics_full.json` exists (DKG config `phase_I.graph_full_export`) or set `dkg.source_graph` to the right physics graph; since `force_recompute.step_dkg=false`, this is only existence-checked.
- Audit model: physics uses **`claude-opus-4-8`** (override finance's `claude-sonnet-4-6` at L137) — per user: physics trusts only Opus 4.8 for every LLM role.
- Decide whether `world.py` physics-context fields surface in `case_metadata.json` (regime/frame/coordinate/unit-system) for slicer flag-targeting in M3.
- All LLM stages use `claude-opus-4-8` ⇒ need `ANTHROPIC_API_KEY` (absent locally) ⇒ M2/M3 are **handoff-only**; M0/M1 deterministic path runs locally (no key).
- Dynamical-problem knobs to finalize: `sample_size` default (3), `problem_choice` tie-break (`max_overlap`), and the stacks.json v2 schema migration (§8a) — confirm against a real hand-authored stack.

## 12. Local smoke-test (no Anthropic/OpenRouter keys)
```
# M0
python tracer_process/evaluation_cases_creation/orchestrate_evaluation_physics.py status
# M1 (deterministic, no LLM)
python tracer_process/evaluation_cases_creation/orchestrate_evaluation_physics.py build \
  --seeds-file <physics_seeds.json> --step 1 --gt-only
# verify: ground_truth.json + rubric.json present; units + tolerances + intermediates + method items; rerun → identical
```

---

### Appendix — research reports (full detail)
`full_evaluation_process/physics/research/`: `eval-structure.md`, `eval-prompts.md`, `eval-files-touched.md`, `dkg-conversion-pattern.md`, `finance-robustness-docs.md`, `config-analysis.md`.
