# Structural Map — `orchestrate_evaluation.py` (finance eval factory → physics fork)

**Target file:** `tracer_process/evaluation_cases_creation/orchestrate_evaluation.py` (3327 lines)
**Config:** `tracer_process/evaluation_cases_creation/config_evaluation.json`
**Role:** Thin *orchestrator*. It loads config, ensures services are up, and shells out to subprocess scripts. The real RLVR engine (slice → intent → numbers → GT → rubric → stressors → render) lives in:
- `scripts/generate_rlvr_cases.py` (2391 lines) — case generation driver (Step 1)
- `python/tracer_kb/rlvr/` package (the `Pipeline`: slicer, fabricator, ground_truth, rubric, exhibit_gen, renderer)
- `scripts/rlvr_eval_harness.py` (1472 lines) — scoring engine (Step 2)
- `config/rlvr_tcgs_turnkey.md` + `config/rlvr_rubric.toon` + `config/rlvr_agent_profile.md` — prompts + stressor taxonomy + rubric categories

> **Fork note:** A physics executor already exists at `python/tracer_kb/rlvr/physics_eval_bridge.py` (`PhysicsExecutor`, `QUANTITY_RANGES`, `physics_range`, `coerce_physics_result`). The finance sandbox is byte-for-byte intact; the physics path runs the real decorated corpus function. The orchestrator and `generate_rlvr_cases.py` are **not yet wired** to select it — see §7.

---

## 1. Module-level (orchestrate_evaluation.py)

### Imports (stdlib only — no heavy internal deps in the orchestrator itself)
`argparse, datetime, hashlib, json, logging, os, re, subprocess, sys, time, urllib.error, urllib.request, base64, uuid, collections.defaultdict, pathlib.Path, typing.Any` (lines 24–40). Optional `tiktoken` for token counting with a `//4` fallback (46–58).

> The orchestrator imports **no** `tracer_kb`/`tracer_iii` modules directly. All internal-package use is inside the subprocesses it launches. `generate_rlvr_cases.py` does `sys.path.insert(.../python)` then `from tracer_kb.rlvr.pipeline import Pipeline` (`scripts/generate_rlvr_cases.py:276-289`).

### Constants
| Name | Line | Value / meaning |
| --- | --- | --- |
| `_SELF_DIR` | 75 | dir of this file |
| `STEP_ORDER` | 77 | `["dkg","0","1","1b","2","3"]` |
| `STEP_NAMES` | 78-85 | human labels for the 6 steps |
| `_EXC_TYPES` | 87-93 | tuple of exceptions caught in `build_all` |
| `_USER_AGENT` | 95-99 | spoofed Chrome UA for API calls |
| `_POISON_ANALYSIS_SYSTEM` | 529-584 | LLM system prompt for stressor tricked/resisted classification |

### Dataclasses / Pydantic models
**None in the orchestrator.** All output is built as raw `dict[str, Any]` and dumped to JSON. (The typed models — `TestCase`, `GroundTruth`, `SliceBundle`, `CanonicalTruthBundle`, rubric items — live in `python/tracer_kb/rlvr/types.py`.)

### Global state
Module logger `LOG = logging.getLogger("eval_pipeline")` → stderr (65-69). No other globals/singletons; all state flows through `cfg` dict and `Path` args.

### Config loading
- `load_config(path)` (113-122): reads `config_evaluation.json`, injects `cfg["_root"]` (via `_resolve_project_root`, 106-110, honors `project_root` key) and `cfg["_config_path"]`.
- Path helpers: `_p(cfg, *parts)` join under root (125), `_script(cfg, key)` resolves `cfg["scripts"][key]` (129), `_force_recompute(cfg, step)` reads `cfg["force_recompute"]["step_<x>"]` (143), `_backup_file` (147-158).

### Classes
- `ServiceManager` (778-811): **health-check only, does not start services.** `ensure_services_for_step("1")` warns if retriever sidecar (8790) down; `"1b"` **raises** if Go fan-out (8788) down.
- `EvaluationPipeline` (819-3067): all step implementations (see §3).
- `EvaluationOrchestrator` (3075-3092): thin facade — `build / status / list_cases / list_runs`.

### Config file (`config_evaluation.json`) key values
| Key | Value |
| --- | --- |
| `factory_dir` | `data/rlvr/factory` (output root) |
| `scripts.generate_cases` | `scripts/generate_rlvr_cases.py` |
| `scripts.eval_harness` | `scripts/rlvr_eval_harness.py` |
| `scripts.decompose_and_enrich` / `dkg_enrich` | DKG build scripts |
| `dkg.dkg_path` | `data/graph/dkg_enriched.json` ← **ground truth source** |
| `dkg.source_graph` | `data/graph/tracer_kb_graph_full.json` |
| `case_generation` | `n_per_seed=1, max_depth=6, model=claude-opus-4-6, config_dir=config, max_workers=3` |
| `response_generation` | `model=gemini-3.1-pro-preview, provider=gemini, temperature=0.0, max_tokens=32768` |
| `eval_harness_config` | `skip_llm_judge=false, judge_model=claude-opus-4-6` |
| `api.required_env_vars` | step_1→`ANTHROPIC_API_KEY`; step_1b→`GEMINI_API_KEY`; step_2_pass4→`ANTHROPIC_API_KEY` |
| `services` | go_fanout :8788, retriever_sidecar :8790 |

---

## 2. CLI — every flag (`cli_main`, lines 3100-3318)

### Top-level
| Flag | Default | Controls |
| --- | --- | --- |
| `--config` / `-c` | None → `config_evaluation.json` | config path |
| `--verbose` / `-v` | False | DEBUG logging |

### Subcommands
`build, status, dkg, flatten, generate, respond, evaluate, assemble, compare, list-cases, list-runs`.

### `build` (3111-3133) — the main entrypoint
| Flag | Default | Controls |
| --- | --- | --- |
| `--stacks-file` | — | `stacks.json` or `out.md` input (Step 0) |
| `--seeds-file` | — | `seeds.json` (skips Step 0) |
| `--step` | — | run one of `STEP_ORDER` only |
| `--case-dir` | — | case dir (steps 1b/2/3) |
| `--run-dir` | — | run dir **name** (steps 2/3); joined as `case_dir/run_dir` |
| `--model` | config | override response model (Step 1b) |
| `--n-per-seed` | config (1) | cases per seed (Step 1) |
| `--max-depth` | config (6) | chain BFS depth (Step 1) |
| `--combined` | False | merge all seeds into ONE combined case |
| `--enable-charts` | False | PNG chart generation (visual-extraction stressor) |
| `--enable-fx` | False | FX currency-conversion injection |
| `--enable-temporal-disruption` | False | breaking-news / temporal disruption — **explicitly stressor S14** |
| `--gt-only` | False | compute only `ground_truth.json`+`rubric.json`, skip prose/charts/audit |
| `--use-real-data-source` | False | pull inputs from SQL db (fallback to fabricated) |
| `--db-path` | "" | SQLite path (needs `--use-real-data-source`) |

`generate` subcommand (3147-3163) duplicates the Step-1 flags + `--format`. `flatten` (3142) takes `--stacks-file`,`--output`. `respond` (3166), `evaluate` (3171), `assemble` (3176), `compare` (3181), `list-runs` (3188) take `--case-dir`/`--run-dir`.

### ⚠️ Difficulty / stressor / seed flags — current state
- **No `--difficulty`, `--stressor`, `--seed` flags on the orchestrator.** Stressors are toggled only indirectly via `--enable-charts` (S4-chart), `--enable-fx` (S6 unit/currency), `--enable-temporal-disruption` (S14). 
- **Difficulty is implicit:** the complexity class (`simple`/`medium`/`complex`) and `min_stressors` (3/5/7) are derived from `n_steps` inside `generate_rlvr_cases.py:855-863`, not from a CLI flag. `max_depth` is the closest difficulty lever.
- **Seed:** the RNG seed is derived inside the Pipeline from the sampled `world.seed`; not exposed on the CLI. `generate_rlvr_cases.py` has a `--seed-file` (list of seed equation IDs) and per-seed loop, but no numeric RNG seed flag on the orchestrator.

---

## 3. Pipeline stages → mapping to CLAUDE.md operational steps 1-9

The orchestrator's 6 "steps" (DKG,0,1,1b,2,3) collapse most of CLAUDE.md's 9 operational steps into **Step 1** (a single subprocess) because the heavy lifting is delegated to `generate_rlvr_cases.py` + `tracer_kb.rlvr.Pipeline`.

| Orch step | Function (file:line) | Inputs → Outputs | LLM? | Prompt |
| --- | --- | --- | --- | --- |
| **DKG** | `step_dkg_build` (831-885) | `tracer_kb_graph_full.json` → `dkg_enriched.json` (via `decompose_and_enrich.py` + `dkg_enrich.py`) | yes (enrich passes) | enrichment passes |
| **0** | `step_0_flatten` (928-967) | `stacks.json`/`out.md` → `<stem>_seeds.json` (list of `eq:slug` IDs) | no | — |
| **1** | `step_1_generate` (971-1096) → subprocess `generate_rlvr_cases.py` | `seeds.json` + DKG → case folder(s) (`ground_truth.json`, `rubric.json`, `prompt.md`, `ideal_response.md`, `hidden_constraints.md`, `case_metadata.json`, `eval_harness.py`, `charts/`) | yes (Opus, prose+audit) | `rlvr_tcgs_turnkey.md` + `build_user_msg` |
| **1b** | `step_1b_respond` (1100-1215) | `prompt.md` (+chart PNGs) → `<model_slug>/model_response.md` + `run_meta.json` | yes (model under test) | `config.system_prompt` (null) |
| **2** | `step_2_evaluate` (1219-1256) → subprocess `rlvr_eval_harness.py` | `model_response.md`+`rubric.json` → `eval_report.json`/`.md` | yes (judge passes) | harness pass prompts |
| **3** | `step_3_assemble` (1260-2227) | case + run files → `full_evaluation_package.json` | yes (findings + poison) | `_POISON_ANALYSIS_SYSTEM` + 2-pass findings prompts |

### Where the 9 operational steps actually live (all inside Step 1's subprocess)
`generate_rlvr_cases.py` → `compute_ground_truth_for_seed` (276) → `Pipeline.generate_case` (`python/tracer_kb/rlvr/pipeline.py:84-180`):

| CLAUDE.md step | Implementation |
| --- | --- |
| **1. Slice** | `slicer.py` — `ChainStrategy` (default): picks a seed eq preferring `feeds_out_to`, then `graph.chain_from(seed, max_depth)` BFS over **FEEDS_INTO** edges (slicer.py:45-118). Also `SingleEquationStrategy`, `ScoredStrategy` (pagerank+betweenness, 122-150). |
| **2. Intent** | Implicit via `QuotaDistributionDesigner.next_request(world)` (distribution.py) — no separate "intent freeze" stage; the seed+world+request stand in for intent. |
| **3. Choose numbers** | `RangeFabricator.fabricate(slice, graph, world)` (fabricator.py) + `DKGFeasibilityCompiler.validate/repair` (feasibility.py). Optional real data via `--use-real-data-source`. **Physics fork:** `physics_eval_bridge.physics_range` / `QUANTITY_RANGES` supply per-`quantity_kind` ranges. |
| **4. Calculate answers + rubric** | `compute_ground_truth(slice, inputs, graph, engine)` (ground_truth.py) with `DKGExecutor` (executor.py) — **physics swaps in `PhysicsExecutor`**. Then `DKGRubricCompiler.compile(...)` (rubric.py) → rubric items locked to GT. GT is **frozen before any prose** (pipeline.py:110-138, before render at 141). |
| **5. Difficulty / stressors** | In `generate_rlvr_cases.py`: complexity class + `min_stressors` from `n_steps` (855-863); stressor budget injected into the gen prompt (`build_user_msg`, "Stressor Budget", 987-992). Taxonomy in `rlvr_tcgs_turnkey.md` §3. Exhibit noise via `exhibit_gen.py` (`noise_level=0.5`). |
| **6. Capabilities** | `capability_ids` derived per rubric item from DKG metadata (`rubric.py:_derive_capabilities`, 33-54); `slice.capability_tags`. |
| **7. Generate full case** | `generate_case_prose` (1003) + `CompoundSequentialRenderer.render` (renderer.py) → `prompt.md` etc. Charts via `_render_chart` (1606). Visibility (NEVER_STATED) enforced by renderer + rubric `visibility` field. |
| **8. Test / QA** | `audit_case` (1282) + `audit_and_fix` (1452) + `_fix_case` (1376) — LLM hygiene/GT-leak audit (skipped under `--gt-only`). Self-check categories S1–S5 in the audit prompt (1194-1228). |
| **9. Evaluate / score / export** | Steps 1b→2→3: harness scoring + `full_evaluation_package.json` (+ commented-out `_build_cd_grpo` SFT/DPO/GRPO at 2394-2753). |

### `build_all` orchestration (2918-2992)
DKG → 0 → 1 → then per case loop `1b → 2 → 3`. Factory is **scoped per input stem**: `factory/<input_stem>/<input_stem>_case_N/` (step_1_generate:996-999). Has TODOs: move done folders to `done_cases`, fix naming and per-seed completion checks (2990-2991).

---

## 4. Data sources & output locations

### Ground-truth source
- **DKG JSON:** `data/graph/dkg_enriched.json` (`config.dkg.dkg_path` and `case_generation.dkg_path`). Built from `data/graph/tracer_kb_graph_full.json`.
- **Physics DKG (fork):** `data/graph/dkg_enriched_physics.json` (per memory; ingested via same `DKGGraph.load`). GT executed by calling the real physics corpus function (`PhysicsExecutor`).
- Seeds: `<input>.parent.parent/seeds_dir/<stem>_seeds.json` (step_0_flatten:932-935).
- Stacks input: `tracer_process/stacks_dir/case_N.json` (see footer comment, 3322-3328).

### Outputs (per case under `data/rlvr/factory/<stem>/<stem>_case_N/`)
`ground_truth.json`, `rubric.json`, `prompt.md`, `ideal_response.md`, `hidden_constraints.md`, `case_metadata.json`, `eval_harness.py`, `charts/*.png`. Per run subdir `<model_slug>/`: `model_response.md`, `run_meta.json`, `eval_report.json`/`.md`, `full_evaluation_package.json`. Case-level: `comparative_report.json`/`.md` (compare).

### Logs / reports
Logging to **stderr** only (no log file). `status`/`list-cases`/`list-runs` print JSON/tables to stdout. `_backup_file` makes dated `.YYYY-MM-DD` backups on overwrite.

---

## 5. Stressor mechanism

### Representation
Stressors live as a `stressor_manifest` list inside `case_metadata.json` (legacy: `poison_variants` in `ground_truth.json`). Each entry: `{stressor_id (S1..), type/stressor_name, exhibit_placement / reinforcement_sources, what_it_tests, description}`. The actual misleading numbers live in exhibit `noise_values` / `embedded_values` (parsed in step_3_assemble:1509-1551).

### Taxonomy — **9 types**, `config/rlvr_tcgs_turnkey.md` §3 (lines 56-104)
S1 CONTEXT POISONING · S2 DISTRACTOR ROW · S3 CONFLICTING INTEREST DEFINITIONS · S4 FORMULA TRAP · S5 NOISE INJECTION · S6 UNIT/CURRENCY MISMATCH · S7 MULTI-INPUT LOGIC · S8 REGIME PRESSURE · S9 IMPOSSIBLE RECONCILIATION.
> The generation prompt in `generate_rlvr_cases.py` references a **broader S-code set** (S7 cascade, S10 multi-source reinforcement, S11 corrupted reference, S13 prior-work errors, S14 temporal disruption — build_user_msg:989-992), so two slightly different numbering schemes coexist. **All are finance-flavored** and need a physics taxonomy.

### Application
- **At generation:** `build_user_msg` injects a "Stressor Budget" (min count + mandatory S7/S11/S13) into the gen prompt; the LLM plants them into exhibits. CLI toggles map to specific stressors: `--enable-charts`→chart-trap (S4), `--enable-fx`→S6, `--enable-temporal-disruption`→S14.
- **At scoring (assemble):** step_3_assemble links each manifest stressor to a GT param via word-overlap heuristics (1533-1667), then `_llm_poison_analysis` (587-730) makes ONE judge call classifying each stressor as **tricked** or **resisted** (with self-contradiction reclassification + dedup). Output → `pkg["poison_analysis"]` (2148-2204).

### Toggle
Stressor *density* is automatic from `n_steps`; only the three `--enable-*` flags toggle specific stressor families. No per-stressor enable/disable CLI.

---

## 6. Rubric & scoring mechanics

### Rubric item shape (`rubric.json`, built by `DKGRubricCompiler` → serialized in `generate_rlvr_cases.py:342-381`)
`item_id, equation_id, check_type, description, expected, tolerance, visibility, d_c_weight, categories[], source_constraint_id, capability_ids[], step_id`.

### check_type taxonomy → judgment kind (atomic yes/no or value+rule)
| check_type | Judgment | Where |
| --- | --- | --- |
| `formula` | **value + tolerance** (`abs(n-exp)/max(abs(exp),1e-10) < tol`); boolean-expected → deferred to LLM judge | rubric.py:120; harness pass1_formula:327 |
| `extraction` / `chart_extraction` | value extracted from exhibit/chart, compared to GT | rubric.py:279; harness pass2:477 |
| `categorical` | enumerated/keyword coverage, LLM-judged | rubric.py:202; harness pass3:573 |
| `llm_judge` | binary qualitative (communication/overlay) | rubric.py:228; harness pass4:804 |

### d_c_weight (difficulty weight) defaults
final output 1.0, intermediate 0.3, implicit/never_stated constraint ~0.3, edge-case categorical 0.2, overlay 0.2, extraction 0.3 (rubric.py:128-285). Composite scoring weights items by d_c_weight (range 0.4–1.5 per assembler methodology, 1423).

### The 7 TRACER rubric categories (`scoring_methodology`, step_3_assemble:1427-1435; source labels in `rlvr_rubric.toon`)
`quantitative_precision`, `content_quality_domain_knowledge`, `distractor_resistance`, `formula_selection_and_application`, `cross_check_and_consistency`, `judgment_and_threshold_evaluation`, `communication_clarity`. Categories come from DKG `category_assignments` (rubric.py:111).

### Visibility (NEVER_STATED enforcement)
`visibility ∈ {stated, implicit, never_stated}`. never_stated items must not surface in `prompt.md` (rubric.py:168; renderer respects it; hidden_constraints collected at pipeline.py:146-152).

### Per-step scoring
- **Harness (Step 2):** 4 passes → `PassReport`/`ItemResult` (rlvr_eval_harness.py:75-96) with `result ∈ PASS/FAIL/SKIP/WARN`, `d_c_weight`, `pass_name`, `relative_error_pct`, `model_value`. Aggregates `summary.by_category`, `passes[]`.
- **Assembler (Step 3):** `step_by_step` (2059-2134) tallies rubric items per GT step (`equation_id`/`step_id`), per-step verdict = all items pass; status `correct/partial/incorrect/no_rubric_items`. Cascade attribution: root vs downstream failures via `execution_order` dependency map (1473-1502, 1761-1846, `_ERROR_CASCADE_THRESHOLD=10.0`).

### GT-locked-before-content guarantee
`Pipeline.generate_case` computes GT + compiles rubric (pipeline.py:110-138) **before** `renderer.render` (141) and before any prose LLM call. `--gt-only` stops after GT+rubric. `rlvr_tcgs_turnkey.md` "GT first" is the #1 non-negotiable. SHA256 of GT/rubric stamped into `full_evaluation_package.json["files"]` (2013-2014).

---

## 7. Finance vocabulary baked into code identifiers (needs physics renaming)

### A. In `orchestrate_evaluation.py`
| Identifier (file:line) | Finance term | Physics rename suggestion |
| --- | --- | --- |
| `_POISON_ANALYSIS_SYSTEM` text (529-584) | "financial reasoning case", "stale memo value", "colleague's email number", "swaption", "annuity", `pv_annuity`, `eq:black-swaption-price` examples | physics scenario; stale/wrong-source language generalizes; replace finance example IDs |
| `_enrich_findings_with_llm` prompts (2313, 2357) | "precision evaluation diagnostician for **financial** computations", "RLVR training data specialist for **financial** reasoning models" | "physics computations" / "physics reasoning models" |
| `scoring_methodology.categories` (1427-1435) | `quantitative_precision` (ok), `distractor_resistance` (ok), `formula_selection_and_application`, `cross_check_and_consistency`, `judgment_and_threshold_evaluation` (finance-risk flavored), `content_quality_domain_knowledge`, `communication_clarity` | mostly domain-neutral; "judgment_and_threshold_evaluation" reads as finance risk — rephrase for physics (e.g. regime/limit validity) |
| `cd_grpo` head names (commented) | `tracer_category` finance cats | same as above |
| `inject_fx_conversion` references, `--enable-fx` | FX / currency conversion | physics unit conversion (already partly covered by `convert_units` in corpus) |
| `domain`, `domains_covered`, `_detect_domains` | finance domains (lending/capital-markets) | physics domains (mechanics/EM/thermo/QM) |
| field keys: `poison_variants`, `stressor_manifest`, `noise_values`, `embedded_values`, `reinforcement_sources` | generic-ish but finance-origin | keep or rename consistently |

### B. In `scripts/generate_rlvr_cases.py` (Step-1 engine — heaviest finance load)
| Identifier (file:line) | Finance term |
| --- | --- |
| Module docstring + `build_user_msg` (835) | "financial reasoning model", "exhibits", "broker memo", "volatility surface", "fair value", "confirmed market data" examples (955-963, 994) |
| `EVAL_HARNESS_TEMPLATE` (72-115) | generic numeric extraction (domain-neutral) |
| `inject_fx_conversion` (388) | FX rate tables |
| audit prompt (1085-1132) | "deliberately wrong stressor values" (neutral) |
| `world` metadata | entity, jurisdiction, regime, currency, accounting_basis (turnkey schema 212-219) — **all finance**, replace with physics scenario fields (system, conditions, units) |

### C. In `config/rlvr_tcgs_turnkey.md` (the generation system prompt) — **fully finance**
"financial reasoning model", Exhibit Method "Truman", §3 stressor examples all finance (EBIT, FCFF, interest expense, GAAP, EV/EBITDA, statutory tax rate), §4.2 exhibit allocation (valuation/balance-sheet/market data/statutory), schema `world` = entity/jurisdiction/regime/currency/period/accounting_basis. **This file needs a physics rewrite** (a `physics_tcgs_turnkey.md`).

### D. In `config/rlvr_rubric.toon`
Category source rows reference "exhibit row", "distractor", "Formula Correctness", "Input Extraction" — domain-neutral wording but financial examples; categories themselves are the 7 above.

### E. In `python/tracer_kb/rlvr/` (the Pipeline)
`DKGExecutor` (finance sandbox) vs `PhysicsExecutor` (already exists). `fx.py`, `world.py` (`DKGWorldSampler` → entity/jurisdiction/regime/currency), `exhibit_gen.py` (financial exhibit templates), `distribution.py` (`QuotaDistributionDesigner`). The DKG node field `economic_type` is reused as `quantity_kind` for physics (per memory). Pipeline selection of `DKGExecutor` vs `PhysicsExecutor` is **hard-coded** (pipeline.py:62-64) — needs a physics branch keyed on DKG type.

### Output-schema keys (finance) appearing in `full_evaluation_package.json`
`poison_analysis`/`poison_variants`, `tricked`/`resisted`, `stressor_manifest`, `exhibits`/`noise_values`, `domain`/`domains_covered`, category keys (§7A), `sft_pair`, `cd_grpo` heads. Rename or keep but redefine for physics.

---

## Key takeaways for the fork
1. **The orchestrator is mostly domain-neutral plumbing** — the finance logic lives in `generate_rlvr_cases.py`, `config/rlvr_tcgs_turnkey.md`, and `python/tracer_kb/rlvr/`. Forking the orchestrator alone is insufficient.
2. **GT execution is already physics-ready** via `physics_eval_bridge.PhysicsExecutor`; the gap is wiring (`pipeline.py:62-64` and `generate_rlvr_cases.compute_ground_truth_for_seed`) plus a physics DKG path.
3. **Stressor taxonomy (9 types) and the `world`/exhibit schema are the biggest finance artifacts** to redesign for physics; difficulty/stressor/seed are not first-class CLI flags today and could be added during the fork.
4. **Rubric/scoring (check_types, tolerances, d_c_weight, 7 categories, NEVER_STATED visibility, cascade attribution) are domain-neutral** and largely reusable; only category *labels* and judge *prompts* carry finance phrasing.
