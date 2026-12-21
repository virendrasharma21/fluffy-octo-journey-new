# General-Case Physics Pipeline — Architecture & Run Guide

> **File under documentation:** `tracer_process/processes/physics/general_case/pipeline_physics_general.py`
> **Config:** `tracer_process/processes/physics/general_case/config_pipeline_physics_general.json`
> This README explains the whole pipeline, every config key, and the surrounding systems it drives
> (the knowledge graph, the case factory, and the stumping engine), plus the runtime step order.
> The chemistry general‑case pipeline is a **fork of this one**; the two are equivalent except that
> physics keeps the coordinate/frame knobs and the equation‑hardness selector (see §11).

---

## 0. TL;DR

`pipeline_physics_general.py` is a **general-case physics RLVR case generator + model‑stumping loop**. On each iteration it:

1. picks a random **physics domain** and one **equation** in it (from the Domain Knowledge Graph, `dkg_enriched_physics.json`) — uniform‑random by default, or the mathematically **hardest** if `select_hardest_equation`;
2. optionally grows a multi‑equation **stack** (dynamical‑problem group‑mates and/or a downstream data‑flow chain);
3. drives `orchestrate_evaluation_physics` **step 0 (flatten → seeds)** then **step 1 (generate)**, where `scripts/generate_rlvr_cases_physics.py` authors a complete RLVR case (ground truth → rubric → prose → audit → figures) using `config/rcgs_v2_system_prompt_physics.md`;
4. puts each produced **single‑question** case to a **subject model** (default `xai/grok-4.3`) for N trials via the reused `alibaba_physics` **examine** engine;
5. a case the subject **fails ≥ `stump_min`** times is appended to a destination **`stumped_physics_<level>.json`** (`_all` / `_phd` / `_grad`, per `domain_tagging.level`).

The run **loops until that file holds `run.target_stumps` cases** — the *only* ending flag. Everything is config‑driven; nothing (not even the authoring LLM) is hardcoded in the `.py`.

```
DKG ── pick domain+equation ──▶ stack ──▶ step_0_flatten ──▶ seeds.json
       (uniform random OR hardest)          │
                                            ▼
                        step_1_generate  (generate_rlvr_cases_physics.py)
                        GT ▶ rubric ▶ prose(RCGS) ▶ audit(C1–C30) ▶ figures ▶ case dir
                                            │
                                            ▼
                  examine (alibaba_physics): subject × N trials, grade,
                  append if stumped ─▶ stumped.json
                                            │
                               loop until len(stumped.json) ≥ target_stumps
```

---

## 1. Purpose

The goal is **training data**: RLVR cases that a *strong* model (the "subject") gets **wrong**, with a *verifiable* ground truth so the failure is real and gradeable. The pipeline is a factory + filter:

- **Factory:** turn one DKG equation (or a small executable chain) into a realistic physics problem whose every answer is computed *before* the prose is written (ground truth is never downstream of the scenario).
- **Filter:** only keep cases the subject **fails** (stumps). The solvability-judge and post-stump case-examiner lanes are **retired** — the subject stump gate is the only gate, and legitimacy is enforced upstream (GT-build gates + the C-series audits).

This is the **original** general‑case pipeline; the chemistry one was forked from it and drops the physics‑only coordinate‑transform / frame‑change knobs and the equation‑hardness selector.

---

## 2. The four subsystems

| # | Subsystem | Location | Role |
| - | --------- | -------- | ---- |
| **A** | **Domain Knowledge Graph (DKG)** | `tracer_process/knowledge_graph/` + `data/graph/dkg_enriched_physics.json` + `config_knowledge_graph_physics.json` | The **equation space**. Executable equation nodes, each pointing to a real function in the physics corpus, tagged by domain, wired by data‑flow (`feeds_out_to`) and grouped into compound problems. |
| **B** | **Case factory** | `tracer_process/evaluation_cases_creation/orchestrate_evaluation_physics.py` → `scripts/generate_rlvr_cases_physics.py` (+ `config/rcgs_v2_system_prompt_physics.md` + `PHYSICS_CORPUS`) | Turns a **seed equation/stack** into a **complete case** (`prompt.md`, `ideal_response.md`, `ground_truth.json`, `rubric.json`, `figures/`, `case_metadata.json`). |
| **C** | **Examine / stumping engine** | `alibaba_physics/` (imported via `examine.engine_orchestrator`) | Puts each case to the **subject** for N trials, grades them, and appends stumps to `stumped.json`. (The judge/examiner lanes are retired.) |
| **D** | **The driver** | `pipeline_physics_general.py` (this file) | Orchestrates A→B→C in a parallel loop until `target_stumps` is reached. Owns config, scoping, concurrency, and the ending flag. |
| **E** | **Domain tagging** | `tracer_process/processes/physics/domain_tagging.py` (shared verbatim with `pipeline_alibaba_physics.py`) | Writes `domain`, `subdomain`, `tertiary_domain` immediately after `case_id` into **every `results.json`** under the examine output root **and every entry appended to `stumped.json`**, so the corpus is sliceable by physics area. Values come from the equations source (`alibaba_physics/domain_lookup.py`) plus the DKG rollup; `domain_tagging.canonical_remap` additionally maps them onto the client taxonomy (`alibaba_domains/physics_domains.xlsx`). Set `domain_tagging.enabled=false` to omit the three keys entirely and skip the work (including its LLM call). Never fatal — a tagging failure logs and the case is still written. |

The three files worth highlighting sit inside subsystems A and B:

- **`data/graph/dkg_enriched_physics.json`** — the ground‑truth knowledge graph that *seeds everything* (subsystem A).
- **`scripts/generate_rlvr_cases_physics.py`** — the case‑authoring engine that *executes the ground truth and writes the case* (subsystem B).
- **`config/rcgs_v2_system_prompt_physics.md`** — the author‑LLM **system prompt** that turns frozen GT into leak‑free prose (subsystem B).

---

## 3. End‑to‑end data flow

```
                       config_pipeline_physics_general.json   (single source of truth)
                                          │
                              _predefinitions() builds _RunCtx
                                          │
   ┌──────────────────────────────────────┴───────────────────────────────────────┐
   │                          N worker threads (loop_max_workers)                   │
   │                                                                                │
   │   _select_domain_and_stack()                                                   │
   │     dkg_main("domains")           ── weighted‑random DOMAIN                     │
   │     dkg_main("list --domain D")   ── SEED equation                             │
   │        (uniform random  OR  pick_hardest_equation if select_hardest_equation)  │
   │     + dynamical_problem group‑mates (+ optional downstream feeds_out chain)     │
   │        │                                                                        │
   │        ▼   stack = {domain, dynamical_problem, equations:[func_name,...]}       │
   │   _allocate_stack()  ──▶  stacks_dir/<project>/case_N.json  (atomic)            │
   │        │                                                                        │
   │        ▼                                                                        │
   │   pipe.step_0_flatten(stack)      ──▶  seeds_dir/<project>/case_N_seeds.json    │
   │        │                                                                        │
   │        ▼   difficulty draws:  stressors ⟂ image (independent);                  │
   │            coordinate‑transform XOR frame‑change (one SHARED draw)              │
   │   pipe.step_1_generate(seeds, ...)                                              │
   │        └── subprocess: generate_rlvr_cases_physics.py                           │
   │              DKG seed ▶ execute PHYSICS_CORPUS fn ▶ ground_truth.json           │
   │              ▶ rubric.json ▶ author prose (RCGS prompt) ▶ audit/fix C1–C30      │
   │              ▶ figures/figure_1.png (pysketcher) ▶ case dir(s)                  │
   │        │                                                                        │
   │        ▼   for each SINGLE‑question case dir:                                    │
   │   examine_run_fn (alibaba run_orchestration)                                    │
   │        split ▶ subject × trials ▶ grade (1% rule + LLM rescue)                  │
   │        ▶ append_case_from_folder(min_stumped) ──▶ stumped.json                  │
   └────────────────────────────────────────────────────────────────────────────────┘
                                          │
                     stop when len(stumped.json) ≥ target_stumps
```

---

## 4. Runtime orchestration — step by step

The file is structured as **module‑scope helpers** + a `_RunCtx` dataclass + `_predefinitions()` (all setup) + `main()` (the pool). Below is the exact order.

### 4.1 Startup — `_predefinitions(argv) -> _RunCtx`

1. **Parse args** (`--config`, else `$PHYSICS_GENERAL_CONFIG`, else the sibling default JSON) and force **UTF‑8** stdout/stderr (physics prompts carry Unicode: `×10ⁿ`, Greek, etc.).
2. **Load `.env` by hand** into `os.environ` (no `python-dotenv` dependency); **shell‑set vars win**. This makes provider keys reach both the generation subprocess *and* the examine's direct `os.environ` reads.
3. **Load + validate config.** `generation.model` is **REQUIRED** (raises if missing). `audit_model` defaults to `model`.
4. **Resolve knobs:** `run.*`, `equation_selection.*` (incl. the hardness knobs), `case_options.*` (incl. coord/frame probs), `examine.*`, `paths.*`.
5. **Import the examine engine** — `_import_examine_engine(examine.engine_orchestrator)` imports **one module** (`alibaba_physics.orchestrator`) and reads the whole engine interface off it (`run_orchestration`, `append_case_from_folder`, `Step1bRoutineClient`, `CappedModelClient`, `set_max_concurrent`, `load_config`, `RoleConfig`, optional `_call_opus`). Missing any required name → `ValueError`.
6. **Set examine env:** `ALIBABA_REPHRASE`, `ALIBABA_LATEXIFY`, `ALIBABA_LLM_MODEL` (from `examine.grading_model`).
7. **Fail‑fast preflights** (when `mode == "examine"`):
   - `_preflight_examine_judge()` pings the grading/rescue LLM (`_call_opus`, model = `grading_model` via `ALIBABA_LLM_MODEL`) once → `ValueError` if it doesn't answer.
8. **Build the generation pipeline:** `EvaluationOrchestrator(config_evaluation_physics.json)`; **inject** `pipe.cfg["case_generation"]["model"] = generation.model`; project‑scope `seeds_dir` / `factory_dir` in memory (the shared on‑disk backend config is untouched); set the step‑1 provider‑key gate via `_provider_env_var(model)`.
9. **Wire generation env:** `RCGS_DEFAULT_MODEL = generation.model`, `RCGS_AUDIT_MODEL = audit_model`, and — if `generation.providers` lists ≥ 2 keys — the **generation key pool** `RCGS_GEN_POOL` (+ a fresh run‑scoped `RCGS_GEN_POOL_DEAD` file).
10. **Concurrency cap:** `_set_max_concurrent(max_concurrent_model_calls)` **and** the engine's own `set_max_concurrent`.
11. **Build the examine config + client:** `_build_examine_cfg()` sets the subject (the engine's `qwen` role slug ← `examine.subject_model`), threads `tol_pct` / `integer_grading` / `early_stop_*` onto `cfg.thresholds`. Then `CappedModelClient(Step1bRoutineClient(cfg))` is the capped subject client.
12. **Load the DKG index + domain table:** `_load_dkg_index()` reads `dkg_enriched_physics.json` (path from `config_knowledge_graph_physics.json`) → `node_by_func` + `feeds_out`. `dkg_main("domains")` → the weighted domain table (filtered to `equation_selection.domains` if non‑empty; fail‑fast on no match). When `domain_tagging.level` is `PHD`/`GRAD`, `_build_level_pool()` also materializes that level's seed pool once (and filters the verified multistep seed list down to it); fail‑fast if either comes out empty.
13. **Print the run banner** and pack everything into a `_RunCtx`.

### 4.2 The worker pool — `main()`

```python
ctx = _predefinitions(argv)
pool = ThreadPoolExecutor(max_workers=ctx.loop_max_workers)
futures = [pool.submit(_worker, w, ctx) for w in range(ctx.loop_max_workers)]
for fut in futures: fut.result()          # surface worker exceptions
# KeyboardInterrupt / key‑abort → stop_event.set(); shutdown; print summary
```

### 4.3 One worker & one iteration — `_worker` → `_run_iteration`

`_worker` loops **`while not stop_event`**, checking `_count_stumped(stumped_path) >= target_stumps` before **and** after each `_run_iteration`. The count is checked **only at iteration boundaries**, so with N workers the final count can **overshoot the target by up to ~N** (see §11 — physics ships with `loop_max_workers: 700`).

`_run_iteration` does, for one case:

1. `_select_domain_and_stack()` (under `select_lock`):
   - **EDC‑level lane** — when `domain_tagging.level` is `PHD`/`GRAD`, `_select_level_seed()` draws the seed **uniformly from that level's pool** and *derives* the domain from it (no domain pre‑selection); the chain fence becomes same‑domain **and** same‑level, and group‑mates are level‑filtered. `"all"` skips this lane and takes the domain draw below;
   - **weighted‑random domain** from the domain table (`weights="probability"`);
   - **seed equation:** if `select_hardest_equation`, `pick_hardest_equation(funcs, node_by_func, exclude=used_seeds, use_llm=use_llm_hardness, top_k=hardness_top_k)` (a deterministic difficulty score, optionally LLM‑re‑ranked); **otherwise uniform‑random** in the domain (excluding seeds already built this run);
   - **group‑mates:** add up to `group_mates` OTHER equations from ONE of the seed's `dynamical_problem_other_group_members` groups;
   - **downstream chain (optional):** when `include_downstream_chain`, add each chosen equation's transitive `feeds_out_to` chain, then **domain‑filter**;
   - returns `(domain, problem, equations, rationale)`; `equations == []` (skip) when the domain has no usable equation.
2. `_allocate_stack()` — atomically claim `stacks_dir/<project>/case_N.json` (in‑process `Lock` **and** cross‑process `FileLock`), so the whole derived name tree is collision‑free.
3. **Per‑case difficulty draws** (none change ground‑truth numbers):
   - `use_stressors` and `use_image` are **independent** `random.random()` draws;
   - the **coordinate‑transform** and **frame‑change** gates **share ONE draw** `r ∈ [0,1)`: `r < coord_prob` → require a coordinate transform; `elif r < coord_prob + frame_prob` → require a frame change; else neither — so the two are **mutually exclusive**, applied sparingly (both reject slices that aren't coord/frame‑dependent).
4. `pipe.step_0_flatten(stack)` → the seeds file.
5. Under a global model‑call slot: `pipe.step_1_generate(seeds, combined=True, use_stressors=…, units_mix=…, require_coordinate_transform=…, require_frame_change=…, use_image=…, phys_constants_state=…, round_order_to_state=…, textbook_only=…)` → the **factory dir**.
6. **Collect produced case dirs** (those with `prompt.md` + `ideal_response.md` + `ground_truth.json`).
7. **Examine each SINGLE‑question case** (`_question_count(gt) == 1`; multi‑question cases are dropped):
   - `examine_run_fn(prompt, ideal, gt, examine_out_root, mode, trials, max_workers, cfg, exam_client, author_with_llm)` runs the stumping battery;
   - for each returned sub‑dir, `append_stump_fn(case_json, stumped_path, min_stumped)` appends it to `stumped.json` **iff** the subject stumped ≥ `stump_min` (serialized by an in‑thread lock **and** a cross‑process `FileLock`).
8. **Error handling:** any `is_key_error` trips `KeyAbort` → `stop_event.set()`; any other failure deletes the stack + seeds, bumps a stat, and never kills the worker.

### 4.4 Termination

The run ends when **`len(stumped_physics_<level>.json) ≥ target_stumps`** (resume‑by‑default: an existing file of that name is *continued*, not wiped; a legacy bare `stumped.json` is **not** adopted — the banner prints the `mv` to carry it over), or on `KeyboardInterrupt` / a tripped `KeyAbort`.

---

## 5. Subsystem A — the Domain Knowledge Graph (DKG)

### 5.1 `tracer_process/knowledge_graph/orchestrate_knowledge_graph_physics.py`

The physics knowledge‑graph orchestrator (build / enrich / analyze / query). The general‑case pipeline uses only its **query CLI**, imported as `dkg_main = cli_main`:

| `dkg_main` call | Returns | Used by the pipeline for |
| --------------- | ------- | ------------------------ |
| `dkg_main(argv=["--config", cfg, "domains"])` | **pandas DataFrame** (`domain`, `equations`, `probability`) | weighted‑random **domain** selection (`.sample(weights="probability")`) |
| `dkg_main(argv=["--config", cfg, "list", "--domain", D])` | **list[dict]** equation records, each with `func_name`, … | the per‑domain **equation pool** (`pd.DataFrame(eqs).func_name.to_list()`) |

### 5.2 `config_knowledge_graph_physics.json`

- `project_root` — repo root (auto‑detected if empty).
- `artifacts.phase_I.dkg_enriched` → **`data/graph/dkg_enriched_physics.json`** (the DKG the pipeline loads).
- `domain_rollup` + `domains.canonical` — map raw `sub_domain` tags onto the canonical **physics** domains (e.g. *Basic Physics, Classical Mechanics, Electromagnetism, Thermodynamics & Statistical Mechanics, Quantum Physics, Relativity, Optics, Waves, …* — the authoritative list lives in this file). The pipeline's `equation_selection.domains` accepts these canonical names.

### 5.3 `data/graph/dkg_enriched_physics.json` — **the seed of everything**

The executable ground‑truth graph. Top level: `meta`, `stats`, `variables`, `equations`. Fields the pipeline/generator rely on, per **equation node**:

| Field | Meaning / use |
| ----- | ------------- |
| `func_name` | **The executable function name** in the physics corpus (`data/File/physics_functions_01-06-2026.py`). The bridge from graph → runnable math; the pipeline indexes nodes by it (`node_by_func`). |
| `domain` / `sub_domain` | Domain tagging; `sub_domain` (rolled up) is the granular domain used for selection. |
| `formula`, `description`, `input_variables`, `output_variable` | The equation's math + I/O (consumed by the generator). |
| `feeds_out_to` (the `y_as_x` chain) | The **downstream data‑flow** (this equation's output `y` becomes a downstream equation's input `x`). Followed by `_downstream_chain` when `include_downstream_chain` is on. |
| `dynamical_problem_other_group_members` | A **dict** `{group_name → [member func_names]}` — equations in the same *compound problem*; the pipeline samples group‑mates from one group. |

The physics corpus (`physics_functions_01-06-2026.py`) holds the ~3 k executable, calculus‑first physics functions each equation node points at.

---

## 6. Subsystem B — the case factory

### 6.1 `orchestrate_evaluation_physics.py` — `EvaluationOrchestrator`

A façade over an `EvaluationPipeline` with the full eval steps **0 (flatten) → 1 (generate) → 1b (respond) → 2 (score) → 3 (assemble)**. **The general‑case pipeline invokes only steps 0 and 1.** Key attributes: `.pipeline`, `.pipeline.cfg` (the `config_evaluation_physics.json` dict), `.pipeline.factory_dir`.

**`step_0_flatten(input_file) -> Path`** — reads the stack JSON (`{domain, dynamical_problem, equations}`) and writes `<stem>_seeds.json`. It **honors `cfg["seeds_dir"]`** (which the pipeline sets), so seeds land at **`seeds_dir/<project>/case_N_seeds.json`**.

**`step_1_generate(seeds_file, *, combined, use_stressors, units_mix, require_coordinate_transform, require_frame_change, use_image, phys_constants_state, round_order_to_state, textbook_only, …) -> Path`** — resolves output scoping, runs the step‑1 API preflight, then **launches `scripts/generate_rlvr_cases_physics.py` as a subprocess** with the injected `--model` and the difficulty flags, and returns the **factory dir**. Each case dir contains `prompt.md`, `ideal_response.md`, `ground_truth.json`, `rubric.json`, `case_metadata.json`, and (if a figure was requested) `figures/figure_1.png`.

**Provider dispatch** (`_get_response_from_prompt`, used by the examine subject/judges): slug‑prefix routing — `xai/…`/bare `grok…` → xAI direct (`GROK_API_KEY`); `alibaba/…`,`dashscope/…` → aiarena gateway (`ALIBABA_API_KEY`); `deepseek1p/…` → DeepSeek 1st‑party (`DEEPSEEK_API_KEY`); `claude…` → Anthropic; `google/…`,`gemini…` → Gemini; anything else (incl. `deepseek/…`, `x-ai/…` *with hyphen*) → **OpenRouter** (`OPENROUTER_API_KEY`).

### 6.2 `scripts/generate_rlvr_cases_physics.py` — **the case‑authoring engine**

The RLVR factory itself (constants: `PHYSICS_CORPUS = data/File/physics_functions_01-06-2026.py`, `DKG_PATH = data/graph/dkg_enriched_physics.json`, `DEFAULT_MODEL`/`AUDIT_MODEL` from `RCGS_DEFAULT_MODEL`/`RCGS_AUDIT_MODEL`). Per seed it runs an ordered pipeline:

1. **Ground truth** — resolve the seed's `func_name` in `PHYSICS_CORPUS`; an LLM **value chooser** proposes physically coherent, in‑regime input **ranges**; a deterministic **fabricator** draws values; a **regime gate / coupling checker** rejection‑samples until consistent. Then **execute** the equation chain via the `python/tracer_kb/rlvr_physics` executor (`execute_with_intermediates`, which also captures scalar intermediates) → `build_gt_json` (+ `_build_equation_descriptions`, threading each step's `source_ref` = the real corpus code). *Ground truth is frozen here, before any prose.*
2. **Rubric** — the per‑answer criteria (yes/no or value‑with‑tolerance), locked to the frozen GT.
3. **Prose authoring** — a single LLM call (`_call_llm`) using **`config/rcgs_v2_system_prompt_physics.md`** as the system prompt turns the GT + rubric into `prompt_md` + `ideal_response_md` (plus `worked_steps`, `stressor_manifest`, `pinned_choices`, `chart_specifications`) — **without leaking any answer**.
4. **Audit & fix** (`audit_and_fix` / `_audit`) — deterministic checks (`C-COHERENCE` via `check_case_coherence_physics.analyze_gt`; the **C30** worked‑arithmetic verifier via `check_worked_arithmetic_physics.verify_worked_steps`), the LLM C‑series audit (through **C28** round‑off GT‑integrity and **C29** authoritative‑value), the coherence/regime judge, and the two‑sided stressor‑concealment judge — with a bounded **fixer loop**. The gate `passed` only if **C1–C30** (+ the symbolic checks) pass.
5. **Figures** — for each `chart_specifications` entry, run its `python_code` to render `figures/figure_1.png` (physics uses **pysketcher** schematic/read‑off diagrams — RCGS §10) and link it in `prompt_md`.
6. **Write** the factory folder.
- **Providers / key pool:** `_call_llm` dispatches by slug (Anthropic / OpenRouter / Alibaba / xAI‑direct / DeepSeek‑1p); when `RCGS_GEN_POOL` is set it **round‑robins across live keys with per‑key failover** (dead‑key state shared via `RCGS_GEN_POOL_DEAD`). `--gt-only` skips prose/audit. `--physics-corpus` overrides `PHYSICS_CORPUS`.

### 6.3 `config/rcgs_v2_system_prompt_physics.md` — **the author's rulebook**

The (very large) **system prompt** instructing the author LLM — the single source of truth for how a case is written and what the audit enforces. Major sections:

- **Requirements R1–R14** — GT frozen first; **zero** GT outputs in `prompt_md`; every numeric input in labeled exhibits; **formula wins** over docstring; every input pinned to one definition/convention; `prompt_md` is **DATA ONLY** (narrow exceptions for flagged constants, disambiguation pins, case‑specific fiducial constants).
- **Format taxonomy F1–F9** — direct analysis, case study, client request, peer‑review/audit, multi‑actor session, exam/problem‑set (F6, pinned by `--textbook-only`), research memo, process run, data‑exploration.
- **Stressor architecture (§3, S‑codes)** — conflicting sources, distractor data, formula traps, unit/scale mismatch, cascades, authority‑backed wrong approaches, temporal disruptions, … governed by **"HIDDEN but never AMBIGUOUS"** ("old is fine, wrong is not").
- **Coordinate‑transform / frame‑change** — how a case requires the solver to work a transform or change reference frame (the `require_coordinate_transform` / `require_frame_change` gates); convention‑dependent GT (metric signature/sign) is handled by pinning the convention or grading the invariant.
- **Figures — §10 (pysketcher)** — one unmarked read‑off figure, **gated to figure‑appropriate domains**, no read‑off clues; plus §6.1‑style data charts.
- **Pins/constants/rounding (C19/C20/C21/C22)**, **worked_steps schema**, and the **audit gate line** (`passed` iff **C1–C30** all pass).

### 6.4 Why these three files matter

- `dkg_enriched_physics.json` **defines the problem space** (what can be asked and how to compute it).
- `generate_rlvr_cases_physics.py` **executes the ground truth and authors the case** (math → GT → rubric → prose → audit).
- `rcgs_v2_system_prompt_physics.md` **constrains the author** so the case is realistic, leak‑free, and machine‑verifiable.

---

## 7. Subsystem C — the examine / stumping engine (`alibaba_physics`)

Selected by **one** config key, `examine.engine_orchestrator = "alibaba_physics.orchestrator"`. Per produced single‑question case, `run_orchestration`:

1. **splits** the case into per‑item dirs (optionally **rephrasing** and **latexifying** the copy — both run *inside this orchestrator*; the source under `data/` is untouched);
2. runs the **subject** (`examine.subject_model`, the engine's `qwen` role) for `trials` independent attempts;
3. **grades** each trial with the deterministic **1 % rule** (`tol_pct`), plus an **LLM unit‑equivalence rescue** on stumped trials (so `38.88 %` ≡ `0.3888`, `9 nm` ≡ `9e‑9 m` don't false‑stump). Integer GTs graded strictly when `integer_grading` is on;
4. optional **early‑stop** (probe `after` trials, abandon if not stumped enough — saves subject API cost; lossy vs `stump_min`);
6. `append_case_from_folder(min_stumped)` appends the case to `stumped.json` iff the subject failed ≥ `stump_min` of the trials actually run.

> **Grading/rescue LLM:** `alibaba_physics/template_export._call_opus` reads its model from **`$ALIBABA_LLM_MODEL`** (set by the pipeline from `examine.grading_model`, default `deepseek/deepseek-v4-pro` via OpenRouter) — no Opus is hardcoded, so grading runs cheaply and needs no Anthropic key. Reports label the subject by its role name **`qwen`** (with its actual slug in parentheses, e.g. `qwen (xai/grok-4.3)`).

---

## 8. Config reference — every key in `config_pipeline_physics_general.json`

> Each key has a matching `_<key>_note` in the file. Defaults shown are the committed values.

### top level
| Key | Purpose |
| --- | ------- |
| `project_name` | Scopes **all** outputs under `/<project_name>/` (stacks, seeds, cases, the stumped set). The stumped **file** is additionally split by EDC level, so PHD/GRAD/all runs never merge even under one project name. Committed: `alibaba_physics_examples`. Empty `""` → flat legacy layout. |

### `generation`
| Key | Purpose |
| --- | ------- |
| `model` | **REQUIRED.** The author LLM for step 1 (default `deepseek/deepseek-v4-pro` → OpenRouter). Injected into `pipe.cfg["case_generation"]["model"]` and passed as `--model`. |
| `audit_model` | The audit/verify/fix sub‑model. Empty → same as `model`. Exported as `RCGS_AUDIT_MODEL`. |
| `providers` | **Optional generation key pool** of `{model, key_env}`; round‑robins every generation call across live keys with per‑key failover. Committed: OpenRouter deepseek + DeepSeek 1st‑party. `< 2` entries disables the split. Passed via `RCGS_GEN_POOL`. |

### `run`
| Key | Purpose |
| --- | ------- |
| `target_cases` | Legacy fallback target, used only when `target_stumps` is omitted. |
| `target_stumps` | **The only ending flag.** Loop until `stumped_physics_<level>.json` holds this many stumps — the count is **per level**. Committed: **41**. May overshoot by up to `loop_max_workers` (§11). |
| `loop_max_workers` | Worker threads (each stack generates in a subprocess). Committed: **700**. |
| `max_concurrent_model_calls` | Global cap on simultaneous generation LLM calls. Committed: **700**. `≤ 0` disables. |

### `equation_selection`
| Key | Purpose |
| --- | ------- |
| `select_hardest_equation` | `false` = uniform‑random seed in the domain; `true` = pick the mathematically **hardest** via `equation_hardness.pick_hardest_equation`. |
| `use_llm_hardness` | When selecting the hardest **and** `ANTHROPIC_API_KEY` is set, re‑rank the top deterministic candidates with an internal Opus call; else deterministic score only. |
| `hardness_llm_top_k` | How many top deterministic candidates the LLM re‑ranks (only under `select_hardest_equation` + `use_llm_hardness`). |
| `domains` | Selection scope. `[]` = random over **all** physics domains (share‑weighted); a list restricts to those. Unknown names ignored; no match → fail fast. |
| `group_mates` | Multi‑equation stacks: OTHER equations from one dynamical‑problem group. `0` = single‑equation (test one seed like alibaba); `"random"` = `[1, max_group_mates]`; integer N = exactly N. |
| `max_group_mates` | Upper bound when `group_mates == "random"`. |
| `include_downstream_chain` | `true` also adds each chosen equation's transitive `feeds_out_to` chain (domain‑filtered). |

> **Note:** `domain_tagging.level` (below) can **replace** the domain draw entirely. When it is `PHD` or `GRAD`, the seed is drawn uniformly from that level's pool and the domain is *derived* from the seed; `domains` then acts as an additional filter (intersection).

### `domain_tagging`
| Key | Purpose |
| --- | ------- |
| `enabled` | `true` (default) writes `domain` / `subdomain` / `tertiary_domain` after `case_id` in every `results.json` + `stumped.json` entry. `false` omits them and skips the work (including the LLM call). |
| `canonical_remap` | `true` remaps the raw corpus pair onto the client taxonomy (`alibaba_domains/physics_domains.xlsx`); `false` keeps the raw corpus values. Env `ALIBABA_DOMAIN_CANONICAL` wins. |
| `edc_level` | `true` also writes `graduate_level` = **PHD** / **GRAD**, looked up from the physics domain. Default `false` (additive to a delivered schema). Env `ALIBABA_DOMAIN_EDC_LEVEL` wins. |
| `level` | **Seed scope** — the one key here that changes which equations are *used*, not how a case is *tagged*. `"all"` (default) = the normal domain‑then‑equation draw. `"PHD"` / `"GRAD"` = draw every seed **uniformly from that level's pool** (domain derived from the seed), so the whole run is level‑homogeneous. Applied to the **entire stack**: the multistep allowlist is filtered to the level at startup and every walk hop is fenced to it, the downstream chain fence becomes same‑domain **and** same‑level, and group‑mates are level‑filtered. Intersects with `equation_selection.domains`; fails fast if the two select nothing, or if `make_question_multistep == 1.0` leaves no in‑level verified seed. Independent of `edc_level`. **Corpus split: 1012 PHD / 2107 GRAD** of 3119 equations (PHD = HEP/particle 223, astrophysics 201, GR 160, cosmology 159, soft matter 150, MHD 111, + the few multi‑domain topological‑matter / plasma / BH‑thermo nodes). Verified multistep seeds split **33 PHD / 97 GRAD** of 130. |

The **stumped file name carries the level** — `stumped_physics_all.json` / `_phd.json` / `_grad.json` — so the three batteries never merge and `target_stumps` counts per level. Stacks, seeds and case dirs are still shared per `project_name`; change that too if you want those separated as well.

### `case_options` — generation‑time toggles (none change GT numbers)
| Key | Purpose |
| --- | ------- |
| `textbook_only` | Pin format **F6 (Exam/Problem‑Set)**; forbid email/memo framing. |
| `use_stressors_prob` | Per‑case probability of injecting hidden content **stressors** (independent draw). |
| `use_image_prob` | Per‑case probability of attaching ONE read‑off **pysketcher figure** (independent draw). |
| `phys_constants_state` | When true, every physical constant the case needs is stated numerically in `prompt_md` (audit C19). |
| `round_order_to_state` | When true, `prompt_md` states the reporting precision for every answer in **significant figures only** (default 4, never fewer than 3). **Decimal places are forbidden** — flagged CRITICAL by audit **C22**, because N d.p. bounds only absolute error and so destroys small-magnitude answers (an obedient solver is then graded wrong). |
| `units_mix` | `off` (all SI) \| `auto` (domain‑idiomatic non‑SI the model must convert; GT stays SI) \| `aggressive` (a units trap on every dimensional input). |
| `require_coordinate_transform_prob` | Per‑case probability the case **requires a coordinate transform**. |
| `require_frame_change_prob` | Per‑case probability the case **requires a reference‑frame change**. **Shares one draw with the coord gate** → the two are mutually exclusive; `r < coord` → coord, `elif r < coord+frame` → frame, else neither. Both `0.0` = disabled. |

### `examine`
| Key | Purpose |
| --- | ------- |
| `subject_model` | **The model to stump** (committed `xai/grok-4.3` → xAI direct). Routed by slug prefix. |
| `subject_max_tokens` | Max output tokens per subject trial (too small → false stump). |
| `grading_model` | The grading/rescue helper LLM (extraction + unit‑equivalence rescue), read at call time via `ALIBABA_LLM_MODEL` (committed `deepseek/deepseek-v4-pro` → OpenRouter; no Opus hardcoded). |
| `trials` / `stump_min` | Subject attempts per case / how many it must fail to count as a stump (default 3‑of‑5). |
| `early_stop` `{enabled, after, max_stumps}` | Subject‑only early abandonment (probe `after` trials; abandon if stumped ≤ `max_stumps`). **Lossy** vs `stump_min`. (The judge lane is retired, so only the subject runs.) |
| `tol_pct` | The "1 % rule" grading tolerance. |
| `integer_grading` | `true` = integer GTs graded strictly; `false` = by the `tol_pct` % rule. |
| `rephrase` | Run the question‑rephrase + ideal‑strip pass on the examined copy (`ALIBABA_REPHRASE=1`). |
| `latexify` | Run the LaTeX format pass on the examined copy, **inside the orchestrator right after rephrase** (`ALIBABA_LATEXIFY=1`). |
| `max_workers` | Trial‑level parallelism inside one case's examine. |
| `judge_models` | Optional frontier **validator** slugs that must *solve* a stumped question. `[]` = subject‑only. |
| `authoring_model` | `null` = deterministic sub‑question authoring; a slug = author with an LLM. |
| `mode` | `examine` = split + stump; `build-only` = emit samples without contacting the subject. |
| `engine_orchestrator` | The examine ENGINE, named by its single module (`alibaba_physics.orchestrator`). |

### `paths` — repo‑relative unless absolute (each gets `/<project_name>` appended)
| Key | Purpose |
| --- | ------- |
| `config_dkg` | The DKG config (`config_knowledge_graph_physics.json`) that drives domain/equation choice. |
| `stacks_dir` | Base for stack files → `stacks_dir/<project>/case_N.json`. |
| `seeds_dir` | Base for flattened seeds → `seeds_dir/<project>/case_N_seeds.json` (honored). |
| `cases_root` | Base for generated factory cases → `cases_root/<project>/…` (`data/rlvr_physics`). |
| `output_project_dir` | Base for run outputs → `output_project_dir/<project>/`: examine split dirs under `…/cases/` and the destination `…/stumped_physics_<level>.json` (`outputs_physics`). |

---

## 9. Outputs — what lands where (with `project_name = alibaba_physics_examples`)

| Artifact | Path |
| -------- | ---- |
| Per‑iteration **stack** | `tracer_process/stacks_dir/alibaba_physics_examples/case_N.json` |
| Flattened **seeds** | `tracer_process/seeds_dir/alibaba_physics_examples/case_N_seeds.json` |
| Generated **factory case** | `data/rlvr_physics/alibaba_physics_examples/case_N_seeds/case_N_seeds_case_1/` → `prompt.md`, `ideal_response.md`, `ground_truth.json`, `rubric.json`, `case_metadata.json`, `figures/` |
| Examine **split dirs** | `outputs_physics/alibaba_physics_examples/cases/<case>_1/` → `model_responses.md`, `report.md`, `results.json`, `samples.json`, `submission.md`, … |
| Destination **stumped set** | `outputs_physics/alibaba_physics_examples/stumped_physics_all.json` — or `…_phd.json` / `…_grad.json` under `domain_tagging.level` (the ending‑flag counter, per level) |

---

## 10. Running it

```bash
# default config (next to the file)
python tracer_process/processes/physics/general_case/pipeline_physics_general.py

# a different config
python tracer_process/processes/physics/general_case/pipeline_physics_general.py --config /path/to/other.json
#   or:  set PHYSICS_GENERAL_CONFIG=/path/to/other.json
```

**Keys needed** (from the repo `.env` or the shell): the provider key implied by `generation.model` (default `OPENROUTER_API_KEY`), `DEEPSEEK_API_KEY` for the second pool key, `GROK_API_KEY` for the `xai/grok-4.3` subject, and `OPENROUTER_API_KEY` for the deepseek judges + grading. Step 0 needs no key. (`ANTHROPIC_API_KEY` is only needed if you point `use_llm_hardness` / `audit_model` / a model slug at Claude.)

**To make a small‑target run stop close to the target**, lower `loop_max_workers` (and `max_concurrent_model_calls`) — the committed `700` means the run can overshoot `target_stumps` by a large margin (§11).

---

## 11. Notes & caveats

- **Overshoot.** The ending flag is checked at iteration boundaries, so up to ~`loop_max_workers` iterations already in flight when the target is crossed run to completion. With `loop_max_workers: 700` and `target_stumps: 41`, expect substantial overshoot; lower the worker count for tighter adherence.
- **Figures.** Physics `use_image` figures are **pysketcher** schematic/read‑off diagrams (RCGS §10), **gated to figure‑appropriate domains** (unlike chemistry, which is not domain‑gated and uses rdkit/matplotlib). The examine subject is prompted with case **text** (the stumping loop does not attach figure images — image attachment lives only in the full‑eval respond step), so a `use_image` case's read‑off can't be answered by the subject; hence `use_image_prob` ships at `0.0`.
- **Difficulty knobs at `0.0`.** The committed config disables all per‑case draws (`use_stressors_prob`, `use_image_prob`, `require_coordinate_transform_prob`, `require_frame_change_prob` = `0.0`, `units_mix = "off"`) for a clean baseline‑stump run. Raise them to exercise the stressor / figure / transform machinery.
- **Grading & latexify are already canonical here.** Unlike the chemistry fork (which needed patches), physics' `template_export._call_opus` is config‑driven (`ALIBABA_LLM_MODEL`), the latexify pass runs inside the orchestrator, and `step_0_flatten` honors `cfg["seeds_dir"]` out of the box.
- **Report label.** The examined model is shown by its engine role name **`qwen`** (with its real slug in parentheses). The chemistry fork relabels this to "examined model"; physics keeps `qwen`.

---

*Generated for the physics general‑case pipeline. The chemistry fork lives at `tracer_process/processes/chemistry/general_case/`.*
