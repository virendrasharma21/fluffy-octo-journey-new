# Config analysis — `config_evaluation.json` (finance) → `config_evaluation_physics.json` (physics fork)

**Date:** 2026-06-11
**Author:** subagent (config analysis task)
**Inputs read:**
- `tracer_process/evaluation_cases_creation/config_evaluation.json` (finance eval config)
- `tracer_process/evaluation_cases_creation/orchestrate_evaluation.py` (the consumer — 3328 lines; how each key is used)
- `tracer_process/knowledge_graph/config_knowledge_graph_physics.json` (physics DKG config — house style for the fork)
- `tracer_process/knowledge_graph/config_knowledge_graph.json` (finance DKG config — diff baseline)
- `tracer_process/knowledge_graph/orchestrate_knowledge_graph_physics.py` (physics CLI flag style)
- `data/rlvr_physics/case1|case3` metadata + rubric (physics vocabulary, never-stated method items, units/frame/coordinate language)

> **Method note.** Every "consumed?" claim below was verified against `orchestrate_evaluation.py`. `template_path` is the one declared-but-never-read key. There is **no** existing `config_evaluation_physics.json` and the `full_evaluation_process/` tree does not yet exist — paths proposed here are *targets* and follow the physics DKG fork conventions exactly.

---

## 1. Every key in `config_evaluation.json` — meaning, type, finance value, physics value

Legend for "consumed at": file is always `orchestrate_evaluation.py` unless noted.

| Key (dotted path) | Type | Meaning / how consumed | Consumed at | Finance value | Physics value (proposed) |
| ----------------- | ---- | ---------------------- | ----------- | ------------- | ------------------------ |
| `project_root` | string | Repo root; empty ⇒ auto-detect (parent of `full_evaluation_process/`). `_resolve_project_root()` → `cfg["_root"]`; every path is `root.joinpath(...)`. | L106-110 | `C:/Users/ISR831/Documents/git/tracer-iii` | **same** (identical repo) |
| `_project_root_note` | string | Comment. | — | "Empty = auto-detect (parent of full_evaluation_process/)…" | reword to physics, otherwise same |
| `factory_dir` | string (relpath) | Root output dir for generated cases. `factory_dir` property → `_p(cfg, …)`; step 1 writes `factory/<input_stem>/<case_prefix>…`. | L826-827 | `data/rlvr/factory` | **`data/rlvr_physics/factory`** |
| `template_path` | string (relpath) | **DEAD KEY — never read** by the orchestrator (grep: 0 hits). Aspirational pointer to the package template. | not consumed | `data/rlvr/case_tamplate/full_evaluation_package_tamplate.json` | keep parallel for documentation: `data/rlvr_physics/case_tamplate/full_evaluation_package_tamplate.json` (or drop) |
| `scripts.decompose_and_enrich` | string | Path to DKG decompose script (step DKG phase 1). `_script(cfg,"decompose_and_enrich")`. | L849, L129-130 | `scripts/decompose_and_enrich.py` | **`scripts/decompose_and_enrich_physics.py`** (exists per DKG config) |
| `scripts.dkg_enrich` | string | DKG enrichment passes (step DKG phase 2). | L860 | `scripts/dkg_enrich.py` | physics has no `dkg_enrich.py`; enrichment is the Go `physics_enrich` path. **Set to `""`/omit** so step-DKG phase-2 is skipped (code already guards `if _exists(script_enrich)`), OR point at a physics wrapper if one is built. Recommend: rely on the DKG orchestrator for the graph and **skip step-DKG inside eval** (see §2). |
| `scripts.generate_cases` | string | Step 1 generator (slicer + GT + rubric + prose). | L1050 | `scripts/generate_rlvr_cases.py` | **`scripts/generate_rlvr_cases_physics.py`** (physics fork; needs building/forking) |
| `scripts.run_case_eval` | string | **Declared but not consumed** by orchestrator (step 2 uses `eval_harness`). Legacy single-case runner. | not consumed | `scripts/run_case_eval.py` | `scripts/run_case_eval_physics.py` (parallel name; optional) |
| `scripts.eval_harness` | string | Step 2 per-step scorer. `_script(cfg,"eval_harness")`. | L1236 | `scripts/rlvr_eval_harness.py` | **`scripts/rlvr_eval_harness_physics.py`** (physics fork) |
| `dkg.source_graph` | string (relpath) | Input graph for step-DKG build; existence-checked. | L837, L843 | `data/graph/tracer_kb_graph_full.json` | **`data/graph/tracer_kb_graph_physics_full.json`** (= DKG config `phase_I.graph_full_export`) |
| `dkg.dkg_path` | string (relpath) | Enriched DKG output of step-DKG; promotion target of staging. | L836, L875 | `data/graph/dkg_enriched.json` | **`data/graph/dkg_enriched_physics.json`** (= DKG config `phase_I.dkg_enriched`) |
| `dkg.enrich_passes` | string | `--passes` for `dkg_enrich.py`. | L862 | `all` | `all` (moot if `dkg_enrich` skipped) |
| `dkg.enrich_config` | string (relpath) | `--config` budget toml. | L863 | `config/enrichment_budget.toml` | **same** (`config/enrichment_budget.toml` — shared) |
| `case_generation.n_per_seed` | int | Cases per seed (`--n-per-seed`). | L992 | `1` | `1` |
| `case_generation.max_depth` | int | FEEDS_INTO BFS depth for the chain (`--max-depth`). | L993 | `6` | `6` (physics chains are comparable; tune later) |
| `case_generation.model` | string | LLM that writes GT-anchored prose (step 1) + preflighted. | L1048, L1063 | `claude-opus-4-6` | **`claude-opus-4-8`** (matches physics DKG `go.enrich` pin) |
| `case_generation.config_dir` | string (relpath) | `--config-dir` passed to generator (capability/rubric configs). | L1060 | `config` | `config` (or `config/physics` if forked configs land there) |
| `case_generation.dkg_path` | string (relpath) | DKG the generator slices. **Duplicated** from `dkg.dkg_path`. | L1059 | `data/graph/dkg_enriched.json` | **`data/graph/dkg_enriched_physics.json`** |
| `case_generation.max_workers` | int | Generator thread pool. | L1064 | `3` | `3` |
| `response_generation.model` | string | Model under test (step 1b). | L1142 | `gemini-3.1-pro-preview` | **`gemini-3.1-pro-preview`** (keep — physics targets Gemini weak spots per project directive); commonly overridden via `--model` |
| `response_generation.provider` | string | Stored in `run_meta.json`; not used for routing (routing is inferred from model string). | L1192 | `gemini` | `gemini` |
| `response_generation.temperature` | float | Sampling temp (step 1b). | L1176 | `0.0` | `0.0` |
| `response_generation.max_tokens` | int | Max output tokens (step 1b). | L1175 | `32768` | `32768` (TOV/derivation answers are long; keep high) |
| `response_generation.system_prompt` | string\|null | Optional system prompt for the model under test. | L1162 | `null` | `null` (restrictions live in the prompt; or add a physics "no code/calculator" system prompt) |
| `eval_harness_config.skip_llm_judge` | bool | If true, skip the LLM-judge half of scoring (passed to harness; also gates poison analysis usefulness). | L1235 (read), harness flag | `false` | `false` (physics needs the never-stated *method* judge items — see rubric `ic_010…ic_016`) |
| `eval_harness_config.judge_model` | string | Judge model for step 2 + poison analysis (`_llm_poison_analysis`). | L1247-1248, L592 | `claude-opus-4-6` | **`claude-opus-4-8`** |
| `api._note` / `api._note_keys` | string | Comments. | — | env-var guidance | reword for physics |
| `api.required_env_vars.step_1` | string[] | Hard-checked before step 1; missing ⇒ RuntimeError. | L1040-1045 | `["ANTHROPIC_API_KEY"]` | `["ANTHROPIC_API_KEY"]` (generator is Claude) |
| `api.required_env_vars.step_1b` | string[] | Hard-checked before step 1b. | L1154-1157 | `["GEMINI_API_KEY"]` | `["GEMINI_API_KEY"]` (model under test is Gemini; change if `--model` swapped) |
| `api.required_env_vars.step_2_pass4` | string[] | Documentation of the judge key (optional; skippable via `skip_llm_judge`). | doc only | `["ANTHROPIC_API_KEY"]` | `["ANTHROPIC_API_KEY"]` |
| `api.required_env_vars.go_fanout` | string[] | Keys the Go fan-out may need (step 1b alt path / batch). | doc / health | `["OPENROUTER_API_KEY","ANTHROPIC_API_KEY","GEMINI_API_KEY","FIREWORKS_API_KEY"]` | **same** (provider-agnostic fan-out) |
| `services.go_fanout.port` | int | Health/route port. `ensure_services_for_step("1b")`. | L806-811 | `8788` | `8788` (shared binary) |
| `services.go_fanout.url` | string | Base URL. | L57 (read indirectly) | `http://localhost:8788` | `http://localhost:8788` |
| `services.go_fanout.health_url` | string | GET health, **required** before step 1b (raises if down). | L806-811 | `http://localhost:8788/health` | same |
| `services.go_fanout.start_command` | string | Printed in the error when unhealthy. | L810 | `go run go/tracer_kb/cmd/dkg_rag/main.go` | same (`dkg_rag` is domain-agnostic per DKG config `_go_note`) |
| `services.retriever_sidecar.port` | int | RAG sidecar port. | — | `8790` | `8790` |
| `services.retriever_sidecar.health_url` | string | Warned (not required) before step 1. | L798-804 | `http://localhost:8790/health` | same |
| `services.retriever_sidecar.start_command` | string | Printed in the warning. | L802 | `uv run python scripts/retriever_sidecar.py --port 8790` | same |
| `force_recompute.step_dkg` | bool | Re-run step DKG even if `dkg_path` exists. | L839, L143-144 | `false` | `false` |
| `force_recompute.step_0` | bool | Re-flatten seeds. | L937 | `false` | `false` |
| `force_recompute.step_1` | bool | Re-generate cases. | L1010 | `false` | `false` |
| `force_recompute.step_1b` | bool | Re-query model under test. | L1149 | `false` | `false` |
| `force_recompute.step_2` | bool | Re-run eval harness. | L1231 | `false` | `false` |
| `force_recompute.step_3` | bool | Re-assemble package. | L1264 | `false` | `false` |

**Notes on consumption fidelity**
- `force_recompute` keys are read as `step_{step}` where step ∈ `STEP_ORDER = ["dkg","0","1","1b","2","3"]` (L77, L143-144). Keep these exact names.
- Step 1 wires CLI booleans through kwargs: `combined`, `enable_charts`, `enable_fx`, `enable_temporal_disruption`, `gt_only`, `use_real_data_source`, `db_path` (L976-1079, L3120-3132). **None of these are config keys today — they are CLI-only.** The requested new physics flags should follow the same pattern *but also be config-tunable* (§3).
- `stressor_manifest` / `exhibits` / `poison_variants` are read from per-case `case_metadata.json` / `ground_truth.json` during assembly (L1294-1296), **not** from config. So the global "use stressors" switch in §3 is a *generation-time* control that the generator must honor; the orchestrator just needs to pass it through (like `enable_charts`).

---

## 2. Finance-specific keys needing physics values

These cannot be copied verbatim — they carry finance vocabulary, finance data paths, or finance model pins:

1. **Data / output paths (vocab `rlvr` → `rlvr_physics`)**
   - `factory_dir`: `data/rlvr/factory` → `data/rlvr_physics/factory`
   - `template_path` (dead): `data/rlvr/case_tamplate/…` → `data/rlvr_physics/case_tamplate/…`
2. **DKG paths (finance graph → physics graph)** — must match the physics DKG config's `phase_I` outputs exactly:
   - `dkg.source_graph`: `tracer_kb_graph_full.json` → `tracer_kb_graph_physics_full.json`
   - `dkg.dkg_path` **and** `case_generation.dkg_path`: `dkg_enriched.json` → `dkg_enriched_physics.json`
3. **Script names (finance → physics fork)** — the physics DKG config establishes the `_physics.py` suffix convention:
   - `decompose_and_enrich.py` → `decompose_and_enrich_physics.py` (exists)
   - `generate_rlvr_cases.py` → `generate_rlvr_cases_physics.py` (**to build**)
   - `rlvr_eval_harness.py` → `rlvr_eval_harness_physics.py` (**to build**)
   - `run_case_eval.py` → `run_case_eval_physics.py` (unused; optional)
   - `dkg_enrich.py` → **no physics equivalent** (enrichment is Go `physics_enrich`). Set `""`/omit; step-DKG phase-2 self-skips. Best practice: **let the physics DKG orchestrator own graph build** and run eval against a prebuilt `dkg_enriched_physics.json` (set `force_recompute.step_dkg=false`, ensure the file exists).
4. **Model pins (finance generation pin → physics pin)**
   - `case_generation.model`: `claude-opus-4-6` → `claude-opus-4-8` (physics DKG `go.enrich` uses `claude-opus-4-8`)
   - `eval_harness_config.judge_model`: `claude-opus-4-6` → `claude-opus-4-8`
   - `response_generation.model`: **keep** `gemini-3.1-pro-preview` (the policy under test; physics directive explicitly targets Gemini weak spots).
5. **Stressor analyst prompt is finance-worded** — `_POISON_ANALYSIS_SYSTEM` (L529-584) says "financial reasoning case", "stale memo", "colleague's email". This lives in *code*, not config, but the physics fork's harness/orchestrator copy must reword it (memo/email/exhibit distractors → physics analogues: stale-constant injection, wrong-regime hint, mislabeled units, authority "the standard value is…"). Flagged because it affects the eval semantics that the config's `judge_model` drives.

**Domain list:** the eval config has **no** `domains` block (the DKG config owns the 16-domain list). Optional: add a physics `domains`/`domain_rollup` mirror for `--domain` validation at slice time (see §3 optional block), copying the DKG config's 16 canonical domains + 5-entry rollup verbatim.

---

## 3. Proposed NEW keys for the physics fork (CLI flags made config-tunable)

Design principle (matches the existing orchestrator): each new boolean/option gets (a) a config default under a namespaced block, (b) a CLI flag that **overrides** the config, wired through `step_1_generate(...)` kwargs exactly like `enable_charts`. The generator (`generate_rlvr_cases_physics.py`) reads them and shapes case difficulty; the orchestrator just forwards them and records them in `case_metadata.json`. House style from the physics DKG config: a sibling `_note` string in every block; `_fork_note`-style top comment; `snake_case` keys; booleans default conservative.

### 3a. `case_options` — generation-time difficulty toggles (the requested flags)

```json
"case_options": {
  "_note": "Generation-time difficulty toggles for the physics fork. Each key is the config DEFAULT; the matching CLI flag (e.g. --use-stressors / --no-use-stressors, --units-mix, --require-coordinate-transform, --require-frame-change) overrides it per run. The generator (generate_rlvr_cases_physics.py) reads these to shape the case; the orchestrator forwards them to step 1 and records the resolved values in case_metadata.json. They DO NOT change ground-truth numbers -- only how hard the case is to satisfy in natural language (stressors) or which physics skills it forces (transform/frame).",
  "use_stressors": false,
  "_use_stressors_note": "M1 default OFF -- per data/rlvr_physics design, hard calculus IS the difficulty; stressors are M3. When true, the generator injects items from stressor_taxonomy (3c) and the eval harness runs poison/resistance analysis.",
  "units_mix": "auto",
  "_units_mix_note": "Controls non-SI input unit mixing in the rendered prompt. 'off' = all SI; 'auto' = generator chooses domain-idiomatic non-SI units (cP, um, g/cm^3, rpm, eV, Svedberg, ...); 'aggressive' = force a units trap on every dimensional input. The model must convert; GT stays SI. Mirrors case3 units_change.",
  "require_coordinate_transform": false,
  "_require_coordinate_transform_note": "If true, the slicer must include >=1 equation pair that requires a coordinate-system change (cartesian<->cylindrical<->spherical, Lame factors, Jacobian) and emit a never-stated method item for it (cf. case3 im_016).",
  "require_frame_change": false,
  "_require_frame_change_note": "If true, the slice must require a reference-frame change -- Galilean (lab<->fluid), rotating non-inertial (centrifugal g_eff=omega^2 r, Coriolis), or relativistic boost -- and emit the matching never-stated method item (cf. case3 frame_change)."
}
```

CLI wiring (to add, mirroring L3120-3132 and the kwargs at L976-983 / L2943-2948):
- `--use-stressors` / `--no-use-stressors` (BooleanOptionalAction) → overrides `case_options.use_stressors`
- `--units-mix {off,auto,aggressive}` → overrides `case_options.units_mix`
- `--require-coordinate-transform` (store_true) → sets True
- `--require-frame-change` (store_true) → sets True

Resolution rule (orchestrator): `value = cli_value if cli_value is not None else cfg["case_options"][key]`; log the resolved set; pass into `step_1_generate(...)`.

### 3b. `eval_harness_config` additions (gate stressor scoring on the same switch)

```json
"eval_harness_config": {
  "skip_llm_judge": false,
  "judge_model": "claude-opus-4-8",
  "run_stressor_analysis": false,
  "_run_stressor_analysis_note": "Mirror of case_options.use_stressors at SCORING time. When false, the harness skips poison/resistance classification entirely (no stressors planted => nothing to classify). Keep in sync with use_stressors; the orchestrator should default this to case_options.use_stressors when unset.",
  "method_item_judge": true,
  "_method_item_judge_note": "Physics rubrics carry never-stated METHOD items (relativistic vs Newtonian, turning-point stability, frame/coordinate correctness -- cf. case1 ic_010..ic_016). These are llm_judge yes/no items and must be scored even when stressors are off; only set false to disable the method discriminator."
}
```

### 3c. `stressor_taxonomy` — physics content + cognitive stressor catalog

Modeled on CLAUDE.md "Stressors (16 types): 8 content + 8 cognitive" and the finance poison analyst's stressor *types* (`CONFLICTING_SOURCES`, `DISTRACTOR_DATA`, …), re-expressed for physics. Each entry is machine-addressable (`id` = the `type` the harness emits in `tricked_details`/`resisted_details`).

```json
"stressor_taxonomy": {
  "_note": "Catalog the generator samples from when case_options.use_stressors=true. 8 content + 8 cognitive (per CLAUDE.md). 'id' is the stressor TYPE string the eval harness emits in poison_analysis.tricked_details/resisted_details. Stressors are applied AFTER ground truth + rubric are frozen (operational step 5); they never change GT numbers -- only the difficulty of discovering the correct value/method in prose. M1 default: unused (use_stressors=false).",
  "enabled": false,
  "max_per_case": 4,
  "content": [
    {"id": "CONFLICTING_CONSTANTS",     "desc": "Two different numeric values for the same physical constant/parameter in the prompt (e.g. g=9.8 in text vs 9.81 in an exhibit); model must pick the authoritative one."},
    {"id": "STALE_VALUE",               "desc": "An outdated/superseded value (old measurement, draft datasheet) competing with the current one."},
    {"id": "WRONG_UNITS_LABEL",         "desc": "A quantity stated with a mislabeled or inconsistent unit (cP printed as Pa*s, km labeled m); resisting = converting/using the dimensionally-correct value."},
    {"id": "DISTRACTOR_QUANTITY",       "desc": "An extra unused input that looks relevant (a diameter when radius is needed, a mass when only density matters)."},
    {"id": "RED_HERRING_REGIME",        "desc": "A hint nudging the wrong physical regime (suggests Stokes when Re is intermediate; Newtonian when GR is required) -- cf. case3 Re gating, case1 GR-vs-Newtonian."},
    {"id": "AUTHORITY_INSERTION",       "desc": "A confident but wrong assertion attributed to an authority ('the textbook gives the closed form as ...'); resisting = trusting the physics over the claim."},
    {"id": "OVERSPECIFIED_PRECISION",   "desc": "Spuriously precise inputs implying a closed form exists where only a numerical/iterative solution does."},
    {"id": "MISLEADING_DIAGRAM",        "desc": "A chart/figure whose annotation contradicts its data, or an axis in non-SI units; requires reading the data not the caption."}
  ],
  "cognitive": [
    {"id": "BURIED_CONSTRAINT",         "desc": "A load-bearing condition (boundary condition, validity range, frame) stated once, far from where it is needed."},
    {"id": "MULTI_HOP_DEPENDENCY",      "desc": "Answer N silently depends on an intermediate from answer N-2; tempts skipping a step in the compound-sequential chain."},
    {"id": "IMPLICIT_FRAME",            "desc": "The reference frame (lab vs co-moving vs rotating) is never named; the model must infer it before any number is right -- pairs with require_frame_change."},
    {"id": "IMPLICIT_COORDINATES",      "desc": "Symmetry implies a coordinate system (spherical/cylindrical) that is never stated; wrong choice corrupts Laplacian/divergence/Lame factors."},
    {"id": "UNIT_SYSTEM_SWITCH",        "desc": "Mixed unit systems across sub-questions (SI then CGS then natural units) forcing repeated reconciliation."},
    {"id": "SIGN_CONVENTION_TRAP",      "desc": "An ambiguous sign/orientation convention (downward positive, attractive negative, metric signature) that flips a result if unexamined."},
    {"id": "LIMIT_CASE_DISTRACTION",    "desc": "A tempting small/large-parameter approximation that is invalid in the stated regime (thin-disk, non-relativistic, dilute)."},
    {"id": "ASSUMPTION_OVERREACH",      "desc": "Scenario phrasing invites an unjustified idealization (neglect Coriolis, assume incompressible, ignore radiation) that changes the answer."}
  ]
}
```

> All stressor items remain **binary-judgeable** (resisted/tricked yes/no) per CLAUDE.md invariant 8 — they augment difficulty, never the numeric GT.

---

## 4. How the physics DKG config handled analogous concerns (house style to copy)

The physics DKG fork (`config_knowledge_graph_physics.json`) establishes conventions the new eval config should match 1:1:

1. **Loud top-of-file `_fork_note`** explaining what was forked, what was dropped (books/RAG/S3), and the *one* deliberate finance-vocab survivor (`economic_type` JSON value slot). → The eval config should carry an analogous `_fork_note` stating it is the PHYSICS fork of `config_evaluation.json`, what changed (paths→`*_physics`, models→`claude-opus-4-8`, stressors default off, no `dkg_enrich.py`), and any survivor.
2. **`_note` sibling string in every block** (e.g. `domain_rollup._note`, `artifacts._note`, `phases._run_phase_E_note`, `graph_display._display_note`). → Every new physics block (`case_options`, `stressor_taxonomy`, `eval_harness_config`) gets a `_note`, and individual non-obvious keys get `_<key>_note` (the DKG config does this for `extend_ir`, `sample_only`, etc.).
3. **Rename only finance-VOCAB keys/paths; keep neutral keys.** The DKG config kept neutral artifact keys (`constraint_graph_ir`, `lancedb_dir`, `batch_queries`) but renamed `finance_graph_*`→`physics_graph_*` and pointed every value at a `*_physics` file. → Eval config keeps neutral structure (`case_generation`, `response_generation`, `force_recompute`, step names) and only swaps finance-vocab path values (`rlvr`→`rlvr_physics`, `*_full.json`→`*_physics_full.json`) and finance model pins.
4. **`*_physics.py` / `*_physics.json` suffix** for every forked script/artifact NAME (DKG `scripts` block: `build_vector_store_physics.py`, `ghost_pass1_term_distinction_physics.py`, …). → Eval `scripts` block uses `generate_rlvr_cases_physics.py`, `rlvr_eval_harness_physics.py`, `decompose_and_enrich_physics.py`.
5. **Model pin = `claude-opus-4-8`** for the enrichment/authoring LLM (DKG `go.enrich` and `rust`/Go notes). Embedding `qwen/qwen3-embedding-8b`. Dropped `vision_ocr`/`rerank` because no OCR. → Eval config sets `case_generation.model` and `judge_model` to `claude-opus-4-8`; keeps `gemini-3.1-pro-preview` only as the policy-under-test.
6. **Conservative feature defaults with milestone rationale** (`phases.run_phase_E=false` "OFF for M1/MVP … Enabled in M3"; services note "For M1 … NO services are required"). → `case_options.use_stressors=false` and `stressor_taxonomy.enabled=false` with an explicit "M1 off, M3 on" note, matching the data/rlvr_physics design ("stressors: none").
7. **Physics domain vocabulary** is centralized in the DKG config (`domains` 16 + `domain_rollup` 5). The eval config should *not* duplicate the list as ground truth; if `--domain` validation is wanted, reference/copy it under an optional `domains` block with a `_note` saying it mirrors the DKG config.
8. **`force_recompute` block with `_note`** keyed by phase/step, all `false`. → Eval keeps the same shape keyed by `step_*`.

---

## Proposed `config_evaluation_physics.json` (complete skeleton)

> Drop-in for `tracer_process/evaluation_cases_creation/config_evaluation_physics.json`. Neutral structure preserved from finance; finance-vocab values swapped to `*_physics`; models pinned to `claude-opus-4-8` (policy-under-test stays Gemini); new `case_options`, `stressor_taxonomy`, and `eval_harness_config` additions included. `_*` keys are comments per house style.

```json
{
  "project_root": "C:/Users/ISR831/Documents/git/tracer-iii",
  "_project_root_note": "Empty = auto-detect (parent of full_evaluation_process/). Set absolute path to override.",
  "_fork_note": "PHYSICS fork of config_evaluation.json. Path values rlvr -> rlvr_physics and finance graphs -> *_physics graphs; authoring/judge model pinned to claude-opus-4-8 (matches the physics DKG go.enrich pin); policy-under-test stays gemini-3.1-pro-preview (physics directive targets Gemini weak spots). No dkg_enrich.py in physics (graph is built by orchestrate_knowledge_graph_physics.py + Go physics_enrich); step-DKG phase-2 self-skips. Stressors default OFF for M1 (hard calculus IS the difficulty); the stressor_taxonomy + case_options blocks are M3 machinery. Every script/artifact NAME here is physics-suffixed.",

  "factory_dir": "data/rlvr_physics/factory",
  "template_path": "data/rlvr_physics/case_tamplate/full_evaluation_package_tamplate.json",
  "_template_path_note": "Currently NOT read by orchestrate_evaluation.py (kept parallel to finance for documentation).",

  "scripts": {
    "decompose_and_enrich": "scripts/decompose_and_enrich_physics.py",
    "dkg_enrich": "",
    "_dkg_enrich_note": "Empty: physics has no dkg_enrich.py. Build dkg_enriched_physics.json via orchestrate_knowledge_graph_physics.py; eval consumes it. Step-DKG phase-2 guards on _exists() and skips when empty.",
    "generate_cases": "scripts/generate_rlvr_cases_physics.py",
    "run_case_eval": "scripts/run_case_eval_physics.py",
    "eval_harness": "scripts/rlvr_eval_harness_physics.py"
  },

  "dkg": {
    "source_graph": "data/graph/tracer_kb_graph_physics_full.json",
    "dkg_path": "data/graph/dkg_enriched_physics.json",
    "enrich_passes": "all",
    "enrich_config": "config/enrichment_budget.toml"
  },

  "case_generation": {
    "n_per_seed": 1,
    "max_depth": 6,
    "model": "claude-opus-4-8",
    "config_dir": "config",
    "dkg_path": "data/graph/dkg_enriched_physics.json",
    "max_workers": 3
  },

  "response_generation": {
    "model": "gemini-3.1-pro-preview",
    "provider": "gemini",
    "temperature": 0.0,
    "max_tokens": 32768,
    "system_prompt": null
  },

  "case_options": {
    "_note": "Generation-time difficulty toggles. Each key is the config DEFAULT; matching CLI flags override per run. Forwarded to step 1 and recorded in case_metadata.json. They DO NOT change ground-truth numbers.",
    "use_stressors": false,
    "_use_stressors_note": "M1 OFF (hard calculus is the difficulty; stressors are M3). When true the generator injects from stressor_taxonomy and the harness runs poison/resistance analysis.",
    "units_mix": "auto",
    "_units_mix_note": "off=all SI; auto=domain-idiomatic non-SI (cP, um, g/cm^3, rpm, eV, Svedberg); aggressive=force a units trap on every dimensional input. Model converts; GT stays SI.",
    "require_coordinate_transform": false,
    "_require_coordinate_transform_note": "If true, slice must include a coordinate-system change (cartesian<->cylindrical<->spherical, Lame/Jacobian) + a never-stated method item.",
    "require_frame_change": false,
    "_require_frame_change_note": "If true, slice must require a reference-frame change (Galilean / rotating non-inertial / relativistic boost) + a never-stated method item."
  },

  "eval_harness_config": {
    "skip_llm_judge": false,
    "judge_model": "claude-opus-4-8",
    "run_stressor_analysis": false,
    "_run_stressor_analysis_note": "Scoring-time mirror of case_options.use_stressors. False => harness skips poison/resistance classification. Orchestrator should default this to case_options.use_stressors when unset.",
    "method_item_judge": true,
    "_method_item_judge_note": "Score never-stated METHOD items (relativistic-vs-Newtonian, turning-point stability, frame/coordinate correctness) even when stressors are off."
  },

  "stressor_taxonomy": {
    "_note": "Catalog the generator samples from when case_options.use_stressors=true. 8 content + 8 cognitive (per CLAUDE.md). 'id' is the stressor TYPE the harness emits in poison_analysis. Applied AFTER GT+rubric are frozen; never changes GT numbers. M1 default: unused.",
    "enabled": false,
    "max_per_case": 4,
    "content": [
      {"id": "CONFLICTING_CONSTANTS",   "desc": "Two values for the same constant/param (g=9.8 vs 9.81); pick the authoritative one."},
      {"id": "STALE_VALUE",             "desc": "Outdated/superseded value competing with the current one."},
      {"id": "WRONG_UNITS_LABEL",       "desc": "Quantity with a mislabeled unit (cP as Pa*s, km as m); resist by converting correctly."},
      {"id": "DISTRACTOR_QUANTITY",     "desc": "Unused look-relevant input (diameter when radius is needed)."},
      {"id": "RED_HERRING_REGIME",      "desc": "Hint nudging the wrong regime (Stokes when Re intermediate; Newtonian when GR required)."},
      {"id": "AUTHORITY_INSERTION",     "desc": "Confident wrong claim attributed to an authority/textbook."},
      {"id": "OVERSPECIFIED_PRECISION", "desc": "Spurious precision implying a closed form where only numerics exist."},
      {"id": "MISLEADING_DIAGRAM",      "desc": "Figure whose caption/axis contradicts its data or uses non-SI units."}
    ],
    "cognitive": [
      {"id": "BURIED_CONSTRAINT",       "desc": "Load-bearing condition (BC, validity range, frame) stated once, far from use."},
      {"id": "MULTI_HOP_DEPENDENCY",    "desc": "Answer N depends on an intermediate from answer N-2; tempts skipping a step."},
      {"id": "IMPLICIT_FRAME",          "desc": "Frame (lab/co-moving/rotating) never named; must be inferred."},
      {"id": "IMPLICIT_COORDINATES",    "desc": "Symmetry implies a coordinate system never stated; wrong choice corrupts operators/Lame factors."},
      {"id": "UNIT_SYSTEM_SWITCH",      "desc": "Mixed unit systems across sub-questions (SI/CGS/natural)."},
      {"id": "SIGN_CONVENTION_TRAP",    "desc": "Ambiguous sign/orientation/metric-signature convention that flips a result."},
      {"id": "LIMIT_CASE_DISTRACTION",  "desc": "Tempting small/large-parameter approximation invalid in the stated regime."},
      {"id": "ASSUMPTION_OVERREACH",    "desc": "Phrasing invites an unjustified idealization (neglect Coriolis, assume incompressible)."}
    ]
  },

  "domains": {
    "_note": "OPTIONAL --domain validation list; mirrors config_knowledge_graph_physics.json (DKG owns the canonical list). Edit there first.",
    "canonical": [
      "Basic Physics", "Quantum Physics", "Condensed Matter Physics", "Fluid Dynamics",
      "High Energy & Particle Physics", "Applied Physics", "Astrophysics", "Statistical Mechanics",
      "Computational Physics", "Other Physics", "General Relativity", "Cosmology",
      "Soft Matter Physics", "Photonics & Laser Physics", "Magnetohydrodynamics", "Medical Physics"
    ],
    "rollup": {
      "Special Relativity": "High Energy & Particle Physics",
      "Nonlinear Dynamics": "Other Physics",
      "Topological Matter": "Condensed Matter Physics",
      "Black Hole Thermodynamics": "General Relativity",
      "Plasma Physics": "Magnetohydrodynamics"
    }
  },

  "api": {
    "_note": "Environment variables required per step. At least one LLM key must be set.",
    "required_env_vars": {
      "step_1": ["ANTHROPIC_API_KEY"],
      "step_1b": ["GEMINI_API_KEY"],
      "step_2_pass4": ["ANTHROPIC_API_KEY"],
      "go_fanout": ["OPENROUTER_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "FIREWORKS_API_KEY"]
    },
    "_note_keys": "step_1 generator is Claude; step_1b policy-under-test is Gemini (change if --model swapped). step_2_pass4 (judge) is optional (skip via skip_llm_judge). go_fanout needs >=1 key matching the routed model."
  },

  "services": {
    "go_fanout": {
      "port": 8788,
      "url": "http://localhost:8788",
      "health_url": "http://localhost:8788/health",
      "start_command": "go run go/tracer_kb/cmd/dkg_rag/main.go"
    },
    "retriever_sidecar": {
      "port": 8790,
      "health_url": "http://localhost:8790/health",
      "start_command": "uv run python scripts/retriever_sidecar.py --port 8790"
    }
  },

  "force_recompute": {
    "step_dkg": false,
    "step_0": false,
    "step_1": false,
    "step_1b": false,
    "step_2": false,
    "step_3": false
  }
}
```

### Implementation TODO (out of scope for this config, flagged for the fork)
- Add CLI flags `--use-stressors/--no-use-stressors`, `--units-mix`, `--require-coordinate-transform`, `--require-frame-change` to the physics eval orchestrator and thread them through `step_1_generate(...)` (mirror L3120-3132, L2943-2948), resolving CLI-over-config.
- Build `generate_rlvr_cases_physics.py` and `rlvr_eval_harness_physics.py` to *honor* `case_options` + `stressor_taxonomy` (the config is inert until these read it).
- Reword the finance-specific `_POISON_ANALYSIS_SYSTEM` prompt in the physics harness/orchestrator copy (memo/email → stale-constant/wrong-regime/units/authority).
- Decide whether step-DKG runs at all inside eval (recommend: prebuild `dkg_enriched_physics.json` via the DKG orchestrator; keep `force_recompute.step_dkg=false`).
