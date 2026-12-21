# Evaluation Orchestrator — Full Dependency Map ("the process") and Physics Fork Plan

**Entry point analyzed:** `C:/Users/ISR831/Documents/git/tracer-iii/tracer_process/evaluation_cases_creation/orchestrate_evaluation.py` (3328 lines)
**Companion config:** `C:/Users/ISR831/Documents/git/tracer-iii/tracer_process/evaluation_cases_creation/config_evaluation.json`
**Goal:** enumerate every external file/module/service the orchestrator touches, so each can be forked into a `_physics` variant (mirroring the DKG fork). For each: **FORK** (needs a `_physics` copy) vs **POINT** (reuse as-is, just pass a physics path/arg) vs **REUSE** (domain-agnostic, no change).

---

## 0. How the orchestrator is structured (why most deps are subprocesses)

`orchestrate_evaluation.py` is **self-contained at the Python-import level** — it imports only stdlib (`argparse, json, subprocess, urllib, hashlib, base64, …`) plus optional `tiktoken`. It does **NOT** `import tracer_kb` or `tracer_iii` directly. Instead it drives the pipeline by:

1. **`subprocess`-invoking scripts** named in `config_evaluation.json["scripts"]` (steps DKG, 0→1, 2).
2. **Inline `urllib` HTTP calls** to LLM providers (step 1b response generation; step 2 poison analysis; step 3 findings enrichment).
3. **Reading/writing JSON+MD case artifacts** under the factory dir.

Therefore the real fork surface lives in **the scripts it shells out to** and **the `tracer_kb.rlvr` engine package those scripts import**, not in the orchestrator's own imports.

Pipeline steps (`STEP_ORDER = ["dkg","0","1","1b","2","3"]`):
- **dkg**: `step_dkg_build()` → runs `decompose_and_enrich.py` then `dkg_enrich.py`.
- **0**: `step_0_flatten()` → stacks.json/out.md → `*_seeds.json` (inline, pure stdlib).
- **1**: `step_1_generate()` → subprocess `generate_rlvr_cases.py`.
- **1b**: `step_1b_respond()` → inline `urllib` provider call (writes `model_response.md`, `run_meta.json`).
- **2**: `step_2_evaluate()` → subprocess `rlvr_eval_harness.py`.
- **3**: `step_3_assemble()` → inline; reads case+run artifacts, calls LLM (poison analysis + findings enrichment), writes `full_evaluation_package.json`.

---

## 1. Internal Python modules imported (transitively, via the subprocess scripts)

### 1a. The orchestrator's OWN imports
Stdlib only + optional `tiktoken`. **No internal modules. REUSE** (the orchestrator file itself will still need a `_physics` copy only because it hard-points to `config_evaluation.json` next to it and embeds finance prompt strings — see §1d and §5).

### 1b. Scripts invoked by subprocess (declared in `config["scripts"]`)
All live in `C:/Users/ISR831/Documents/git/tracer-iii/scripts/`:

| Script (config key) | Path | Provides | Finance-specific? | Action |
| --- | --- | --- | --- | --- |
| `decompose_and_enrich` | `scripts/decompose_and_enrich.py` | Builds `dkg_enriched.json` from `tracer_kb_graph_full.json` | YES (finance corpus/graph) | **FORK → already exists:** `scripts/decompose_and_enrich_physics.py` |
| `dkg_enrich` | `scripts/dkg_enrich.py` | 8-pass LLM/RAG enrichment of the DKG | YES (finance prompts/RAG) | **FORK or SKIP** — physics enrichment is handled by the **Go** `physicsenrich` pkg (`go/tracer_kb/cmd/physics_enrich`), not this Python script. For eval, the physics DKG is already enriched on disk, so this step is **POINT/skip** (set `force_recompute.step_dkg=false`, DKG already present). |
| `generate_cases` | `scripts/generate_rlvr_cases.py` | **Step 1 engine** — slices DKG, fabricates inputs, executes GT, builds rubric/prompt/exhibits/charts | YES — hard-codes finance config paths + finance DKG; imports finance `tracer_kb.rlvr.Pipeline` | **FORK → `generate_rlvr_cases_physics.py`** (highest-effort fork; see §1c) |
| `run_case_eval` | `scripts/run_case_eval.py` | Declared in config but **NOT called** by the orchestrator (legacy/alt harness) | YES (finance) | **IGNORE for the process** (not in the call graph). Fork only if you later wire it. |
| `eval_harness` | `scripts/rlvr_eval_harness.py` | **Step 2 engine** — 5-pass scoring (formula/extraction/categorical/structural/LLM-judge) | **Mostly domain-agnostic** (reads only `rubric.json`/`ground_truth.json`/`prompt.md`/response); BUT LLM-judge/extraction **prompt strings say "financial"** | **FORK (light)** — a `_physics` copy that swaps the ~6 finance-flavored judge/extraction system prompts to physics. Logic, file I/O, pass structure unchanged. Alternatively parametrize the domain string. |

Sibling script imported by the generator (not in config, but in the call graph):

| Module | Path | Provides | Finance-specific? | Action |
| --- | --- | --- | --- | --- |
| `data_source` | `scripts/data_source.py` | `create_data_source()`, `apply_real_data()` — optional real-data overlay from a SQLite DB (`--use-real-data-source`) | Partly (SQL schema is finance) | **FORK only if** you use `--use-real-data-source` for physics. Default path is fabricated inputs → **POINT/skip** for the physics pilot. |

### 1c. The real engine package — `python/tracer_kb/rlvr/` (imported by `generate_rlvr_cases.py`)
`generate_rlvr_cases.py` does `from tracer_kb.rlvr.pipeline import Pipeline` and `from tracer_kb.rlvr.fx import fetch_fx_rate`. `Pipeline.__init__` then wires the whole engine. **This package IS the body of "the process" for step 1.**

`pipeline.py` imports (and thus the full step-1 engine surface):

| Module | Path | Role | Finance-vocab hits | Action |
| --- | --- | --- | --- | --- |
| `pipeline.py` | `python/tracer_kb/rlvr/pipeline.py` | Orchestrates graph→world→slice→fabricate→GT→rubric→exhibits→render | 0 | **FORK (wiring)** — must select `PhysicsExecutor` instead of `DKGExecutor` when DKG is physics. **Currently NOT physics-aware** (grep confirms no physics branch). This is the single most important wiring change. |
| `graph.py` (`DKGGraph`) | `python/tracer_kb/rlvr/graph.py` | Loads DKG JSON, builds FEEDS_INTO edges, `chain_from()` | 0 | **REUSE / POINT** — already loads physics DKG per MEMORY ("dkg_enriched_physics.json ingests via DKGGraph.load"). Pass physics path. |
| `executor.py` (`DKGExecutor`) | `python/tracer_kb/rlvr/executor.py` | Finance GT execution via sandboxed `exec` (`_safety.py`) | 0 | **REPLACE at runtime** with `PhysicsExecutor` (see §6). Leave finance executor byte-for-byte intact. |
| `world.py` (`DKGWorldSampler`) | `python/tracer_kb/rlvr/world.py` | Samples a "world" (regime/jurisdiction/entity) | 4 | **FORK (light)** — finance world tags → physics regime/frame tags. |
| `fabricator.py` (`RangeFabricator`) | `python/tracer_kb/rlvr/fabricator.py` | Fabricates numeric inputs from ranges (finance `max(lo,0.001)` floor) | 12 | **FORK or BRIDGE** — physics needs sub-unit floors (Angstrom/eV). `physics_eval_bridge.physics_range()` already provides the physics range table (Cluster A). Wire fabricator to use it for physics. |
| `feasibility.py` (`DKGFeasibilityCompiler`) | `python/tracer_kb/rlvr/feasibility.py` | Validates/repairs fabricated inputs | 4 | **FORK (light)** — finance feasibility rules → physics. |
| `ground_truth.py` (`compute_ground_truth`) | `python/tracer_kb/rlvr/ground_truth.py` | Runs each slice step through the executor | 0 | **REUSE** — engine-agnostic; works with whichever executor it is handed. |
| `rubric.py` (`DKGRubricCompiler`) | `python/tracer_kb/rlvr/rubric.py` | Builds binary rubric items from GT | 5 | **FORK (light)** — finance category labels / phrasing → physics. |
| `exhibit_gen.py` (`TemplateExhibitGenerator`) | `python/tracer_kb/rlvr/exhibit_gen.py` | Builds exhibits + planted noise/stressors | **24** | **FORK (heaviest content fork)** — densest finance vocab (memos, reports, currency). |
| `exhibit_ir.py` | `python/tracer_kb/rlvr/exhibit_ir.py` | Exhibit intermediate representation | (low) | **FORK (light)** if exhibit_gen forks. |
| `renderer.py` (`CompoundSequentialRenderer`) | `python/tracer_kb/rlvr/renderer.py` | Renders the compound-sequential prompt | 1 | **FORK (light)** — domain framing text. |
| `distribution.py` (`QuotaDistributionDesigner`) | `python/tracer_kb/rlvr/distribution.py` | Quota/coverage requests | 0 | **REUSE.** |
| `slicer.py` (`ChainStrategy`/`ScoredStrategy`/`SingleEquationStrategy`) | `python/tracer_kb/rlvr/slicer.py` | Seed + chain selection over FEEDS_INTO | 2 | **REUSE / POINT** (graph-topology driven; minor vocab). |
| `types.py` | `python/tracer_kb/rlvr/types.py` | Dataclasses (`TestCase`, `SliceBundle`, `GroundTruth`, …) | 2 | **REUSE.** |
| `fx.py` (`fetch_fx_rate`) | `python/tracer_kb/rlvr/fx.py` | Currency FX rates (Frankfurter API) | (FX) | **N/A for physics** — only used when `--enable-fx`. **Do not enable** for physics; **POINT/skip.** |

Also present (not on the default `generate_case` path): `cross_validate.py`, `_safety.py`, `evaluator.py`, `exporter.py`, `manifest.py`, `protocols.py`, `registry.py`, `release_gates.py`, `prose_agent.py` (8 finance hits), and the entire **`agents/`** multi-agent subtree (architect/auditor/examiner/documentarian/executor_agent + `consensus.py`, `prompts.py`, `contracts.py`, `visibility.py`). These power the **LLM multi-agent prose/audit lane** (used when prose is generated, i.e. not `--gt-only`). They are **finance-prompt-heavy** and need **physics prompt forks** IF you run full prose generation. For a **GT-only physics pilot** (`--gt-only`), they are **NOT on the path → IGNORE**.

**`use_constraint_graph=True` branch** (pipeline.py lines 55-61) imports `python.tracer_kb.kb.graph.constraint_source.ConstraintGraphSource` and `python.tracer_kb.kb.executor.ProcedureExecutor`. The orchestrator/generator do **not** enable this (default `False`) → **IGNORE** unless adopted.

### 1d. Config-dir content files read by `generate_rlvr_cases.py` (hard-coded at module top)
`REPO_ROOT/config/`:

| File | Path | Finance-specific? | Action |
| --- | --- | --- | --- |
| `rlvr_tcgs_turnkey.md` | `config/rlvr_tcgs_turnkey.md` | YES | **FORK → `rlvr_tcgs_turnkey_physics.md`** |
| `rlvr_agent_profile.md` | `config/rlvr_agent_profile.md` | YES | **FORK → `rlvr_agent_profile_physics.md`** |
| `rlvr_rubric.toon` | `config/rlvr_rubric.toon` | YES (7 finance rubric categories) | **FORK → `rlvr_rubric_physics.toon`** |
| `enrichment_budget.toml` | `config/enrichment_budget.toml` | neutral | **REUSE** (only relevant to dkg_enrich, which physics skips). |

(`DKG_PATH`, `OUTPUT_DIR` are also module-level constants in the generator — overridden by `--dkg` and `--output-dir` from the orchestrator, so **POINT** via CLI.)

---

## 2. Config files loaded + keys read

### 2a. `config_evaluation.json` (loaded by `load_config()`)
Keys the orchestrator reads:
- `project_root` → repo root (currently `C:/Users/ISR831/Documents/git/tracer-iii`).
- `factory_dir` = `data/rlvr/factory` → where cases are written.
- `template_path` = `data/rlvr/case_tamplate/full_evaluation_package_tamplate.json` (referenced; assembly builds package programmatically).
- `scripts.{decompose_and_enrich, dkg_enrich, generate_cases, run_case_eval, eval_harness}` → the subprocess targets (see §1b).
- `dkg.{source_graph, dkg_path, enrich_passes, enrich_config}` → `data/graph/tracer_kb_graph_full.json`, `data/graph/dkg_enriched.json`.
- `case_generation.{n_per_seed, max_depth, model, config_dir, dkg_path, max_workers}` → `model=claude-opus-4-6`, `config_dir=config`, `dkg_path=data/graph/dkg_enriched.json`.
- `response_generation.{model, provider, temperature, max_tokens, system_prompt}` → `model=gemini-3.1-pro-preview`, `provider=gemini`.
- `eval_harness_config.{skip_llm_judge, judge_model}` → `judge_model=claude-opus-4-6` (also used by step-3 poison analysis + findings enrichment).
- `api.required_env_vars.{step_1, step_1b, step_2_pass4, go_fanout}` → env-var gates (see §5).
- `services.{go_fanout, retriever_sidecar}.{port, url, health_url, start_command}` → 8788 / 8790.
- `force_recompute.{step_dkg, step_0, step_1, step_1b, step_2, step_3}` → all `false`.
- `stacks_file` → read in `status()`/`build()` but **NOT a key in the current JSON** (defaults to `"stacks.json"` via `.get`); in practice `--stacks-file` is passed on the CLI (e.g. `tracer_process/stacks_dir/case_1.json`).

**Action: FORK → `config_evaluation_physics.json`** with every path/model repointed:
- `dkg.source_graph` → physics graph (or drop; physics DKG prebuilt).
- `dkg.dkg_path` **and** `case_generation.dkg_path` → **`data/graph/dkg_enriched_physics.json`** (the physics DKG; **65 MB**, present on disk).
- `scripts.decompose_and_enrich` → `scripts/decompose_and_enrich_physics.py` (exists).
- `scripts.generate_cases` → `scripts/generate_rlvr_cases_physics.py` (to be forked).
- `scripts.eval_harness` → `scripts/rlvr_eval_harness_physics.py` (light fork) or keep finance + parametrize.
- `case_generation.config_dir` → a physics config dir (or keep `config` but ensure the generator reads the `_physics` content files).
- Add a physics-only key the forked generator/Pipeline will read: **`physics_corpus_path` = `data/File/physics_functions_01-06-2026.py`** (needed by `PhysicsExecutor`; see §6).
- Models: this machine has **no ANTHROPIC/OPENROUTER keys** → set `case_generation.model` and `eval_harness_config.judge_model` to a **Gemini** model (GEMINI_API_KEY assumed present), or run **GT-only** (no LLM).

### 2b. Other config consumed downstream
- `config/rlvr_*` content files (§1d) — read by the generator, **FORK**.
- `config/enrichment_budget.toml` — physics enrichment is in Go; **REUSE/skip**.

---

## 3. Data files read (DKG / ground-truth JSON) + physics analogues

### Finance data read by the process:
- **DKG (ground-truth engine input):** `data/graph/dkg_enriched.json` — read by `generate_rlvr_cases.py` (via `DKGGraph.load`) and referenced in config (`dkg.dkg_path`, `case_generation.dkg_path`).
- **Source graph (DKG build input):** `data/graph/tracer_kb_graph_full.json` — only for `step_dkg_build` Phase 1.
- **Per-case artifacts read in steps 2/3** (written by step 1, domain-agnostic): `prompt.md`, `ground_truth.json`, `rubric.json`, `case_metadata.json`, `ideal_response.md`, `hidden_constraints.md`, optional `charts/*.png`.
- RAG/vector store (only if `dkg_enrich`/retriever runs): `lancedb/` (tables incl. `source_extracts`, `dkg_nodes`).

### PHYSICS analogues found in the repo (grep: `dkg_enriched_physics`, `physics_eval_bridge`, `physicsgraph`, `physicsenrich`):

| Finance artifact | **Physics analogue (exact path)** | Status |
| --- | --- | --- |
| `data/graph/dkg_enriched.json` | **`data/graph/dkg_enriched_physics.json`** | **EXISTS** (65,305,725 bytes / ~65 MB, modified 2026-06-11) — **THE physics DKG / ground-truth data path** |
| `scripts/decompose_and_enrich.py` | **`scripts/decompose_and_enrich_physics.py`** | EXISTS |
| (Go) `financegraph`/finance enrich | **`go/tracer_kb/internal/physicsgraph/`** (document.go, parse.go, slice.go, formula.go, units.go) and **`go/tracer_kb/internal/physicsenrich/`** (runner.go, batch.go, pass1.go, rag.go, prompts.go, merge.go, …) + **`go/tracer_kb/cmd/physicsgraph/main.go`**, **`go/tracer_kb/cmd/physics_enrich/main.go`** | EXISTS (parallel Go pkgs; finance byte-for-byte intact per MEMORY) |
| GT-execution bridge | **`python/tracer_kb/rlvr/physics_eval_bridge.py`** | EXISTS (see §6) |
| Physics corpus (the trusted code GT executes) | **`data/File/physics_functions_01-06-2026.py`** (~24 MB, ~3117 `@enforce_units` fns) + sidecar **`data/File/_cooling_tables_grackle.npz`** (1.6 MB, needed only for the 8 radiative-cooling fns' execution) | EXISTS |
| KG orchestrator config | **`tracer_process/knowledge_graph/config_knowledge_graph_physics.json`** + **`orchestrate_knowledge_graph_physics.py`** | EXISTS (precedent for the eval fork) |
| Ghost/stressor enrichment | **`data/ghost_enrichment_physics/`** (ghost_nodes.json, ghost_pass1/2/4/5) | EXISTS |
| RAG vector dir | **`lancedb_physics/`** (per physics KG config) | per config (only needed if physics enrich/retriever runs) |

**Eval-side data fork action:** the eval process needs only to **POINT** `config_evaluation_physics.json` at `data/graph/dkg_enriched_physics.json` (DKG already enriched) and at the **physics corpus** for execution. No new eval-data file must be authored.

---

## 4. Files / dirs the orchestrator WRITES

Under `cfg["_root"]` (repo root), via the factory dir `data/rlvr/factory`:
- **Seeds:** `<stacks_parent>/../seeds_dir/<stem>_seeds.json` (step 0).
- **Factory cases (step 1, written by `generate_rlvr_cases.py`):** `data/rlvr/factory/<input_stem>/<input_stem>_case_N/` each containing `prompt.md`, `ideal_response.md`, `hidden_constraints.md`, `ground_truth.json`, `rubric.json`, `case_metadata.json`, `eval_harness.py`, `README.md`, optional `charts/*.png`.
- **Run dir (step 1b):** `<case_dir>/<model_slug>/` with `model_response.md`, `run_meta.json`.
- **Eval (step 2):** `<run_dir>/eval_report.json`, `<run_dir>/eval_report.md` (written by harness).
- **Package (step 3):** `<run_dir>/full_evaluation_package.json`.
- **Compare:** `<case_dir>/comparative_report.json`, `comparative_report.md`.
- **Backups:** `*.<date>.<suffix>` via `_backup_file` (if used).
- **Logs:** stderr only (Python `logging`); no log file.

**Action: POINT** — these are all derived from `factory_dir` in config. Set a physics factory dir (e.g. `data/rlvr_physics/factory` or reuse `data/rlvr/factory` with physics-stem subdirs). Per MEMORY a physics eval seed already lives at `data/rlvr_physics/case1` (TOV) — keep physics outputs under a `*_physics` factory root to avoid collisions. **No code fork needed** for the write layer.

---

## 5. Subprocess / HTTP calls to services + env-var dependencies

### 5a. Services (health-checked, NOT started by the orchestrator)
| Service | Port | Used in | Start cmd | Action |
| --- | --- | --- | --- | --- |
| Retriever sidecar (RAG) | **8790** | step 1 (warn-only if down) | `uv run python scripts/retriever_sidecar.py --port 8790` | **POINT/optional** — only needed if generation does RAG. For physics, RAG enrichment is upstream (already in the DKG). For GT-driven generation it is warn-only. A physics RAG would use `lancedb_physics/`. |
| Go fan-out (RAG + LLM) | **8788** | step 1b ONLY when model routed through it; `ServiceManager` raises if down for step "1b" | `go run go/tracer_kb/cmd/dkg_rag/main.go` | **POINT** — domain-agnostic LLM fan-out. (Note: the orchestrator's step 1b actually calls providers **directly via urllib**, not the Go service — the 8788 health gate is defensive. Physics needs no fork here.) |
| (Go DKG viewer server) | 8787 | not used by eval | — | **IGNORE.** |

### 5b. Direct LLM HTTP calls (inline `urllib` in the orchestrator)
- **Anthropic** `https://api.anthropic.com/v1/messages` — when model contains `claude`. Header `x-api-key: ANTHROPIC_API_KEY`.
- **Gemini** `https://generativelanguage.googleapis.com/v1alpha/...` — when model starts `google/` or `gemini`. Query `key=GEMINI_API_KEY`.
- **OpenRouter** `https://openrouter.ai/api/v1/chat/completions` — fallback. Header `Authorization: Bearer OPENROUTER_API_KEY`.

Used by: step 1b (`_get_response_from_prompt`), step 3 poison analysis (`_llm_poison_analysis`) and findings enrichment (`_enrich_findings_with_llm`) — both use `eval_harness_config.judge_model`.

The **harness** (`rlvr_eval_harness.py`, step 2) independently calls **Anthropic or OpenRouter** for its LLM-judge passes (`ANTHROPIC_URL`, `OPENROUTER_URL`); needs `ANTHROPIC_API_KEY` **or** `OPENROUTER_API_KEY`.

### 5c. Env-var dependencies (from `config.api.required_env_vars`)
- step_1 → `ANTHROPIC_API_KEY` (case generation model = `claude-opus-4-6`).
- step_1b → `GEMINI_API_KEY` (response model = `gemini-3.1-pro-preview`).
- step_2_pass4 → `ANTHROPIC_API_KEY` (LLM-judge; skippable via `skip_llm_judge`).
- go_fanout → one of `OPENROUTER_API_KEY / ANTHROPIC_API_KEY / GEMINI_API_KEY / FIREWORKS_API_KEY`.

**CRITICAL constraint (this machine):** per MEMORY + task, this box has **NO ANTHROPIC and NO OPENROUTER keys**. Consequences for the physics fork config:
- Re-point **`case_generation.model`** and **`eval_harness_config.judge_model`** away from `claude-*` → a **Gemini** model (assumes `GEMINI_API_KEY` present), **or**
- Run **GT-only / no-LLM**: generate with `--gt-only` (skips prose + the multi-agent LLM lane), and run the harness with **`skip_llm_judge=true`** (formula/extraction/categorical/structural passes are deterministic and need no key). Step 3's LLM poison-analysis + findings-enrichment will simply degrade gracefully (they `try/except` and emit empty findings) when no judge key/model is set.
- Set `api.required_env_vars` in the physics config to match whatever key actually exists (e.g. `step_1: ["GEMINI_API_KEY"]`) so the preflight gate does not abort.

**Action:** **FORK config** to retarget models/keys; **REUSE** the HTTP/service code (domain-agnostic).

---

## 6. The GT-execution bridge (`physics_eval_bridge`) and its relation to the eval orchestrator

**Path:** `C:/Users/ISR831/Documents/git/tracer-iii/python/tracer_kb/rlvr/physics_eval_bridge.py` (153 lines). Exports `load_physics_corpus`, `PhysicsExecutor`, `coerce_physics_result`, `physics_range`, `QUANTITY_RANGES`.

**What it is:** a **parallel ground-truth executor** for physics that **mirrors `DKGExecutor`'s structural contract** (`compile_equation(eq_data)` + `execute(fn, inputs)`), so the step-1 `Pipeline` can **swap it in** when the DKG is physics. Instead of `exec`-ing a sandboxed snippet (the finance path in `executor.py`/`_safety.py`), it:
- **Imports the trusted physics corpus** (`data/File/physics_functions_01-06-2026.py`) once via `importlib` (`load_physics_corpus`, lru-cached), and
- **calls the REAL authored `@enforce_units` function** by `func_name` against the module's own namespace (resolves `np`, scipy, sympy, module constants `c/hbar/k_B/G`, private helpers `convert_units/_safe_derivative` — the things the finance sandbox lacks → fixes the "Cluster D NameError"), and
- **coerces tuple/list/ndarray/dict/complex returns** component-wise (`coerce_physics_result`) — fixes the finance executor's scalar-only assumption (~991 physics fns return non-scalars).
- **Cluster A:** `physics_range()` / `QUANTITY_RANGES` give **physical input ranges** with sub-unit floors (1e-10 m, 1e-19 J) instead of the finance `max(lo, 0.001)` floor — for the **fabricator**.

**Relation to the orchestrator:** the orchestrator never imports it directly. It is reached **transitively** through step 1: `orchestrate_evaluation.step_1_generate` → subprocess `generate_rlvr_cases.py` → `tracer_kb.rlvr.Pipeline` → (must select) `PhysicsExecutor` + `physics_range`.

**GAP / required wiring (verified by grep — none of these are physics-aware today):**
- `pipeline.py` currently **hard-instantiates `DKGExecutor`** (line 64) and has **no physics branch**. → **FORK pipeline.py (or add a `physics=` flag)** to instantiate `PhysicsExecutor(corpus_path)` when the DKG is physics, and to pass `physics_range` into the fabricator.
- `fabricator.py` uses the finance floor; → wire it to `physics_eval_bridge.physics_range` for physics inputs.
- `generate_rlvr_cases.py` calls `Pipeline(dkg_path=..., strategy="chain")` with **no executor/corpus argument**; → the `_physics` generator fork must pass the corpus path / physics flag through to the Pipeline.

So `physics_eval_bridge.py` is the **engine half that already exists**; what remains is the **selection/wiring** in `pipeline.py` (+ generator fork) so the eval process actually uses it. The bridge itself is **REUSE as-is** (already physics); the **Pipeline + generator are the FORKs that activate it**.

---

## SUMMARY TABLE — fork vs point vs reuse

| Dependency | Path | Verdict |
| --- | --- | --- |
| `orchestrate_evaluation.py` | tracer_process/evaluation_cases_creation/ | **FORK** (light: points to physics config; step-3 finance prompt strings) |
| `config_evaluation.json` | tracer_process/evaluation_cases_creation/ | **FORK** → `config_evaluation_physics.json` (repoint DKG path, scripts, models/keys, add `physics_corpus_path`) |
| `decompose_and_enrich.py` | scripts/ | **FORK — done** (`decompose_and_enrich_physics.py`) |
| `dkg_enrich.py` | scripts/ | **POINT/skip** (physics enrich = Go; DKG prebuilt) |
| `generate_rlvr_cases.py` | scripts/ | **FORK** → `generate_rlvr_cases_physics.py` (physics config paths + pass corpus/executor to Pipeline) |
| `data_source.py` | scripts/ | **POINT/skip** (only `--use-real-data-source`) |
| `rlvr_eval_harness.py` | scripts/ | **FORK (light)** physics judge/extraction prompts — or parametrize domain |
| `run_case_eval.py` | scripts/ | **IGNORE** (not in call graph) |
| `tracer_kb.rlvr.pipeline` | python/tracer_kb/rlvr/pipeline.py | **FORK/EDIT** — select `PhysicsExecutor` + physics ranges (NOT physics-aware today) |
| `tracer_kb.rlvr.physics_eval_bridge` | python/tracer_kb/rlvr/physics_eval_bridge.py | **REUSE** (already physics; needs to be wired in) |
| `tracer_kb.rlvr.executor` (DKGExecutor) | python/tracer_kb/rlvr/executor.py | **REUSE** (finance; replaced at runtime by bridge) |
| `tracer_kb.rlvr.graph` / `ground_truth` / `distribution` / `types` | python/tracer_kb/rlvr/ | **REUSE/POINT** |
| `tracer_kb.rlvr.fabricator` | python/tracer_kb/rlvr/fabricator.py | **FORK/BRIDGE** (use `physics_range`) |
| `tracer_kb.rlvr.world` / `feasibility` / `rubric` / `renderer` / `slicer` | python/tracer_kb/rlvr/ | **FORK (light)** finance vocab → physics |
| `tracer_kb.rlvr.exhibit_gen` / `exhibit_ir` / `prose_agent` / `agents/*` | python/tracer_kb/rlvr/ | **FORK (heavy) IF full-prose**; **IGNORE if `--gt-only`** |
| `tracer_kb.rlvr.fx` | python/tracer_kb/rlvr/fx.py | **N/A** (don't `--enable-fx`) |
| `config/rlvr_tcgs_turnkey.md`, `rlvr_agent_profile.md`, `rlvr_rubric.toon` | config/ | **FORK** → `_physics` variants |
| `config/enrichment_budget.toml` | config/ | **REUSE** |
| DKG data | `data/graph/dkg_enriched.json` → **`data/graph/dkg_enriched_physics.json`** | **POINT** (physics DKG EXISTS, 65 MB) |
| Source graph | `data/graph/tracer_kb_graph_full.json` | **POINT/skip** |
| Physics corpus + sidecar | **`data/File/physics_functions_01-06-2026.py`** + `_cooling_tables_grackle.npz` | **POINT** (GT execution input; EXISTS) |
| Go fan-out (8788) / retriever (8790) | go/…/dkg_rag, scripts/retriever_sidecar.py | **POINT** (domain-agnostic; optional) |
| LLM providers (Anthropic/Gemini/OpenRouter) | api.anthropic / generativelanguage / openrouter | **POINT** — but NO Anthropic/OpenRouter keys here → use **Gemini** or run **GT-only + skip_llm_judge** |
| Factory/output dirs | data/rlvr/factory (+ seeds_dir, run dirs, packages) | **POINT** (config-driven; use a `_physics` factory root) |

**Minimum viable physics eval (no Anthropic/OpenRouter keys):**
1. `config_evaluation_physics.json` → `dkg_path = data/graph/dkg_enriched_physics.json`, `generate_cases = generate_rlvr_cases_physics.py`, `eval_harness` finance-or-physics with `skip_llm_judge=true`, models = Gemini, add `physics_corpus_path = data/File/physics_functions_01-06-2026.py`.
2. Wire `pipeline.py`/`generate_rlvr_cases_physics.py` to instantiate `PhysicsExecutor` + `physics_range` (the bridge already exists).
3. Run step 1 with `--gt-only` (avoids the finance multi-agent prose lane), step 2 with deterministic passes only.
