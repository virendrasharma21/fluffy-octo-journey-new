# Finance → Physics Orchestrator Conversion Pattern

How `orchestrate_knowledge_graph.py` + `config_knowledge_graph.json` (FINANCE) were forked into
`orchestrate_knowledge_graph_physics.py` + `config_knowledge_graph_physics.json` (PHYSICS).
Diff: **+288 / −448 lines** (`git diff --no-index` between the two `.py` files).

Files compared:
- Finance: `tracer_process/knowledge_graph/orchestrate_knowledge_graph.py` + `config_knowledge_graph.json`
- Physics: `tracer_process/knowledge_graph/orchestrate_knowledge_graph_physics.py` + `config_knowledge_graph_physics.json`

The fork is **copy + edit-in-place**, NOT a rename (both files coexist; finance is byte-for-byte untouched).
The class/function skeleton is **identical** — `BuildPipeline`, `ServiceManager`, `GraphData`,
`EquationStacks`, `ViewerManager`, `KnowledgeGraphPipeline`, all the `_helpers`, and `cli_main` are
preserved with the same signatures. Only phase bodies, names, prompts, and config wiring change.

---

## 1. NAMING conventions

**Renamed (physics-suffixed or physics-vocab):**
- File names: every script/binary/artifact NAME gets `_physics` suffix or a physics stem.
  - `financial_functions_*.py` → `physics_functions_01-06-2026.py`
  - `finance_graph_ir.json` → `physics_graph_ir.json`; `finance_graph_analyzed.json` → `physics_graph_analyzed.json`
  - Go binary `bin/financegraph` → `bin/physicsgraph`; pkg `financegraph` → `physicsgraph`; `cmd/enrich` → `cmd/physics_enrich`
  - Rust bin `finance_graph_analyze` → `physics_graph_analyze`
  - Viewer dir `graph-viewer` → `graph-viewer-physics`; output dir `output` → `output_physics`
  - lancedb dir `lancedb` → `lancedb_physics`; all `ghost_*`/`build_*`/`embed_queries`/`ghost_enrichment` scripts+dirs get `_physics`
  - Config loader default: `config_knowledge_graph.json` → `config_knowledge_graph_physics.json` (in `load_config`)
- Vocab in code/docstrings/prompts: "financial"→"physical/physics", "economic meaning"→"physical meaning",
  "financial concept"→"physical quantity", `--domain equity_valuation`→`--domain quantum_physics`,
  example funcs (`abnormal_earnings_growth`, `abs_pool_factor`) → physics funcs (`fermi_energy_free_electron`, `debye_temperature`).
- Derived field name in analyzer/viewer text: `param_economic_types` → `param_quantity_kind`.

**Stayed IDENTICAL (deliberately — these carry NO finance vocab):**
- Neutral artifact KEYS: `constraint_graph_ir`, `variable_enrichment*`, `batch_queries`, `lancedb_dir`,
  viewer JSON keys, `enriched_graph` key.
- Phase letters C/D/E/G/H/I/J; helper fn names; all class names & method signatures.
- Domain-agnostic Go commands reused unchanged: `enrichment_bridge`, `constraint_graph`, `dkg_rag_start`.
- **THE ONE FINANCE-VOCAB SURVIVOR (documented loudly):** the JSON **value-slot key `economic_type`**
  in the enrichment/DKG schema. It now holds a physics **`quantity_kind` VALUE** (e.g. `energy`, `length`,
  `dimensionless`). Kept because Go/Rust consumers only READ this slot (never enum-validate it), so renaming
  it would fork those binaries needlessly. It is the only allowed exception to the de-financialization grep.

---

## 2. CONFIG changes (finance → physics mapping table)

| Finance key / value | Physics key / value |
| --- | --- |
| `sources.financial_functions_py` = `data/File/financial_functions_03-04-2026_4.py` | `sources.physics_functions_py` = `data/File/physics_functions_01-06-2026.py` |
| `sources.s3_bucket` / `s3_rag_prefix` / `s3_sync_command` / `s3_equations_*` (S3 book + equations download) | **REMOVED** — single local corpus, no S3, no book RAG, no equations download |
| *(no domains list)* | **ADDED** `domains[]` = 16 canonical physics domains |
| *(none)* | **ADDED** `domain_rollup{}` — maps extra docstring tokens (Special Relativity→High Energy…, Plasma Physics→Magnetohydrodynamics, etc.) to a canonical primary so `--domain`/slicing never breaks |
| `artifacts.phase_A.rag_checkpoints_dir` | **REMOVED** (Phase A dropped) |
| `artifacts.phase_B.rag_index` | **REMOVED** (Phase B dropped) |
| *(none)* | **ADDED** `artifacts.phase_F0` = `unit_metadata.json` + `symmetry_frame_metadata.json` |
| `phase_C.lancedb_dir` = `lancedb` | `phase_C.lancedb_dir` = `lancedb_physics` |
| `phase_D.variable_enrichment` = `variable_enrichment.json` | `variable_enrichment_physics.json` |
| `phase_D.variable_enrichment_with_rag` = `variable_enrichment_with_rag.json` | `variable_enrichment_physics.json` (collapsed: same file, no separate RAG pass) |
| `phase_D.batch_queries` = `batch_queries.json` | `batch_queries_physics.json` |
| `phase_E.*` ghost passes (incl. **ghost_pass3**) under `data/ghost_enrichment/` | same minus **ghost_pass3 removed**, dir → `data/ghost_enrichment_physics/` |
| `phase_F.finance_graph_ir` = `data/graph/finance_graph_ir.json` | `phase_F.physics_graph_ir` = `data/graph/physics_graph_ir.json` |
| `phase_F.enriched_graph` (key unchanged) = `enriched_graph.json` | `enriched_graph_physics.json` |
| `phase_G.constraint_graph_ir` = `constraint_graph_ir.json` | `constraint_graph_ir_physics.json` |
| `phase_H.finance_graph_analyzed` = `finance_graph_analyzed.json` | `phase_H.physics_graph_analyzed` = `physics_graph_analyzed.json` |
| *(none)* | **ADDED** `artifacts.phase_Gr` = `grounding_sources_physics.json` + `grounding_summary_physics.json` |
| `phase_I.*` viewer paths under `graph-viewer/public/`, finance filenames | `graph-viewer-physics/public/`, physics filenames; **ADDED** `dkg_enriched`=`dkg_enriched_physics.json`, `ghost_nodes`, `dkg_viewer_html` |
| `scripts.extract_documents` / `build_rag` / `enrich_cases_with_rag` / `ghost_pass3` | **REMOVED** |
| *(none)* | **ADDED scripts** `extract_unit_metadata`, `build_symmetry_coordinate_tags`, `build_problem_group_edges`, `decompose_physics`, `build_ghost_nodes_physics`, `build_dkg_viewer_html`, `ground_equations`; all reused scripts get `_physics` filename |
| `go.binary` = `bin/financegraph`; cmds `financegraph_build/run/run_enriched` | `bin/physicsgraph`; `physicsgraph_build/run/run_enriched` (+ `-units {units}` arg threaded in) |
| `go.commands.enrich` = `cmd/enrich -- --ir --rag --queries` | `cmd/physics_enrich --ir --units --output --no-rag --domain physics --batch-size 6 --max-tokens 32000 --model claude-opus-4-8 --concurrency 6` |
| *(none)* | **ADDED** `phases.run_phase_E` = `false` (M1 gate); **ADDED** `phase_Gr_options{sample_domain, sample_only, judge:auto, max_sources:3}` |
| `rust.analyze_command` → `finance_graph_analyze` | `physics_graph_analyze` (+ `_rust_note`: reads `economic_type` slot read-only) |
| `api.required_env_vars.phase_B` = [OPENROUTER, GOOGLE_GEMINI] | **REMOVED** |
| `api.required_env_vars.phase_D` = [ANTHROPIC, OPENROUTER] | `phase_D` = [ANTHROPIC] only (de-RAG'd) |
| `api.models.vision_ocr` (gemini-2.5-flash) + `rerank` (cohere-rerank-4-pro) | **REMOVED** (no OCR/rerank) |
| `api.models.enrichment_llm` = `claude-opus-4-6` | `claude-opus-4-6` (unchanged in config; Go `enrich` cmd pins `claude-opus-4-8`) |
| `services.viewer.port` = 5179 | 5180 |
| `output.dir` = `knowledge_graph_process/output` | `knowledge_graph_process/output_physics` |
| `graph_display` node_radii/colors incl. `standard_rule`/`regulatory_body`/`jurisdiction` | those 3 finance regulatory kinds **REMOVED**; **ADDED** `PROBLEM_GROUP` edge to default_filters + edge_sampling_caps (2000) |
| `force_recompute` phases `A,B,…` | phases `F0,C,D,E,F,G,H,Gr,I,J` (A/B gone, F0/Gr added) |

---

## 3. PROMPT / docstring changes (physicization)

Pattern: financial nouns → physics nouns; remove book/RAG/citation demands; keep structure.
Representative before/after:

**(a) Embedding instruction prefix (Phase C)**
- BEFORE: `"Instruct: Represent this financial concept for retrieval\nDocument: "`
- AFTER:  `"Instruct: Represent this physical quantity for retrieval\nDocument: "`

**(b) Ghost / term-disambiguation intent (Phase E)**
- BEFORE: "clusters distinct **economic meanings**, grounds each in **textbook citations** via Claude."
- AFTER:  "clusters distinct **physical meanings**, grounds each in **the function text** citations via Claude."

**(c) Phase D contract (whole prompt-bearing docstring rewritten)**
- BEFORE: ~120-line "Phase D: Variable Enrichment (LLM + RAG)" describing D0 embed_queries, D1 Go+RAG
  Claude call (textbook passages, `economic_type` rate/price/ratio), D2 `enrich_cases_with_rag` injecting a
  "Reference Materials" section with textbook citations.
- AFTER: ~10-line "Variable enrichment (LLM extraction, de-RAG'd)": single `physics_enrich --no-rag --domain physics`
  pass extracting `is_not / valid_range / edge_cases / implicit_constraints / reasoning_trace` and classifying
  `quantity_kind` from the function's own docstring+code + F0 `unit_metadata.json`. "No book grounding, no
  embed_queries (D0), no enrich_cases_with_rag (D2), no retriever/go-rag services."

Also: every embedded JSON example in docstrings swaps finance ids
(`py://financial_functions_…#abnormal_earnings_growth`, domain "Equity valuation") for physics ids
(`py://physics_functions_01-06-2026.py#fermi_energy_free_electron`, domain "Quantum Physics", sub_domain "Wave Mechanics").

---

## 4. DATA WIRING (physics DKG data plumbing)

- Source corpus: `_source(cfg,"physics_functions_py")` → `data/File/physics_functions_01-06-2026.py`
  (3117 `@enforce_units` functions). No S3 download in Phase F (finance's `aws s3 cp` block deleted).
- New deterministic prelude **Phase F0**: `extract_unit_metadata.py --py <corpus> --output data/physics/unit_metadata.json`,
  then `build_symmetry_coordinate_tags.py` → `data/physics/symmetry_frame_metadata.json`. `unit_metadata.json`
  is the single unit source-of-truth, threaded into the Go parser via `-units {units}` and into Phase D + decompose.
- IR: Go `physicsgraph -py <corpus> -units <unit_metadata> [-enriched <enriched_graph>] -out data/graph/physics_graph_ir.json`.
- **Terminal eval-ready DKG** is built in Phase I step **I4** by `decompose_and_enrich_physics.py`:
  `--ir physics_graph_ir.json --output data/graph/dkg_enriched_physics.json [--enrichment variable_enrichment_physics.json] [--symmetry symmetry_frame_metadata.json] [--grounding grounding_sources_physics.json]`.
- Then I5 `build_ghost_nodes_physics.py --dkg dkg_enriched_physics.json`, I6 `build_dkg_viewer_html.py`.
- Viewer copy target derives from config: `_p(cfg, f"{cfg['viewer']['root']}/public")` → `graph-viewer-physics/public/`
  with physics filenames + a small `grounding_sources_physics.json` overlay (the 66 MB DKG is NOT copied to viewer).
- `GraphData.load()` reads `physics_graph_ir` / `physics_graph_analyzed` (vs finance equivalents).

---

## 5. STRUCTURAL changes (+288 / −448)

**DELETED (the −448 majority):**
- `phase_A` (S3 RAG-checkpoint sync) — whole method.
- `phase_B` (document extraction + `build_rag` → `rag_index.json`, Gemini OCR + Qwen embeddings) — whole method,
  incl. its huge determinism docstring.
- Phase D body: D0 `embed_queries`, D1 Go+RAG enrich, D2 `enrich_cases_with_rag`, `ensure_services_for_phase("D")`,
  and ~120-line RAG docstring → collapsed to one `physics_enrich --no-rag` call.
- Phase F S3 equations-download block (`aws s3 cp` + fallback).
- `build_all` **3-round F↔C↔D convergence loop** (Round 1/2/3) → flat single pass `F0→F→C→D→F(enriched)→[E]→G→H→Gr→I`.
- `ghost_pass3` (GHOST_CONCEPT textbook-gap pass — needs books) dropped from the Phase E pass tuple.
- Finance regulatory display config (`standard_rule`/`regulatory_body`/`jurisdiction`).

**ADDED (the +288):**
- `PHASE_ORDER = ["F0","F","C","D","E","G","H","Gr","I","J"]` (was `A..J`); `DETERMINISTIC` set adds `F0`;
  `NON_DETERMINISTIC = {C,D,E,Gr}`.
- `phase_F0()` method (units/dimension/frame typing prelude).
- `phase_Gr()` method (equation grounding: open-books→Wikipedia→lesser; incremental/diff-only, checkpoint-resumable,
  `judge=auto`, runs BEFORE Phase I so decompose merges grounding).
- Phase I steps **I4/I5/I6** (decompose → `dkg_enriched_physics.json`; ghost-node synthesis; self-contained HTML viewer).
- `phases.run_phase_E` gate in `build_all` (E off for M1, skips cleanly).
- `-units` arg threading through F0→F→D; `viewer.root`-derived viewer copy path.

Net: pipeline shrinks (drop 2 book phases + 3-round loop + 1 ghost pass) but gains 2 phases (F0, Gr) and a
richer terminal-DKG assembly (I4–I6). Skeleton, helpers, CLI unchanged.

---

## 6. REUSABLE CHECKLIST — convert an orchestrator finance → physics

1. **Copy, don't rename.** `cp orchestrate_X.py orchestrate_X_physics.py`; `cp config_X.json config_X_physics.json`.
   Leave finance files byte-for-byte intact. Add a loud `_fork_note` to the physics config.
2. **Repoint loader.** In `load_config`, default to the `_physics` config file.
3. **Rename every NAME, keep neutral KEYS.** Suffix `_physics` (or use a physics stem) on all script/binary/artifact/
   dir/viewer/output FILENAMES and Go/Rust pkg+binary names. Keep neutral artifact KEYS
   (`constraint_graph_ir`, `variable_enrichment`, `batch_queries`, `lancedb_dir`, `enriched_graph`) unchanged.
4. **Honor the one survivor.** Do NOT rename the JSON value-slot **`economic_type`**; it carries a physics
   `quantity_kind` VALUE and is read-only in Go/Rust. Document it as the sole de-financialization exception.
5. **Drop book/RAG infra** if no corpus of books: delete S3 sync (Phase A), document-extraction+RAG-index (Phase B),
   `embed_queries` (D0), `enrich_cases_with_rag` (D2), `ghost_pass3` (textbook-gap), vision_ocr + rerank models.
6. **Add a deterministic typing prelude (F0).** Read decorator/docstring metadata (units/dimension/frame) into a
   `unit_metadata.json`; thread it everywhere via `-units`. Mark symmetry/frame tags as LABELED OVERLAYS.
7. **De-RAG Phase D** to a single LLM extraction pass over the function's own docstring+code+unit metadata
   (`--no-rag --domain <domain>`); reduce `required_env_vars` to ANTHROPIC only.
8. **Flatten `build_all`.** Remove the 3-round F↔C↔D convergence loop (self-text converges in one D pass).
   New order: `F0→F(basic)→C→D→F(enriched)→[E gated]→G→H→Gr→I`. Wrap optional phases in try/except + a
   `phases.run_phase_E`-style config gate so missing keys skip cleanly.
9. **Add grounding (Gr) before I** if you want cite/verify on equations: incremental, checkpoint-resumable,
   `judge=auto`, `sample_domain`/`sample_only` knobs.
10. **Beef up Phase I** to emit the terminal DKG: decompose IR(+enrichment+symmetry+grounding) → `dkg_enriched_<domain>.json`,
    synthesize ghost nodes, build self-contained HTML viewer. Derive viewer copy dir from `cfg['viewer']['root']`.
11. **Physicize all prose.** financial→physical, "economic meaning"→"physical meaning", "financial concept"→
    "physical quantity"; swap every example func name, domain token, and embedded JSON id; rename derived field
    text `param_economic_types`→`param_quantity_kind`. Update CLI usage examples (`--domain quantum_physics`).
12. **Config domain machinery.** Add `domains[]` (canonical list) + `domain_rollup{}` (map stray tokens to a
    canonical primary). Update `graph_display` (drop finance-only node kinds; add domain edge types like PROBLEM_GROUP).
    Bump viewer port. Update `force_recompute` phase keys to the new phase set.
13. **Keep skeleton + helpers + CLI untouched** (`BuildPipeline`/`GraphData`/`EquationStacks`/`ViewerManager`/
    `KnowledgeGraphPipeline`, all `_helpers`, `cli_main`). Only phase bodies, names, prompts, wiring change.
14. **Verify the grep gate:** no finance VOCAB left in the physics tree except the documented `economic_type` slot.

---

## 7. PHYSICS DKG DATA (eval-case substrate)

File: `data/graph/dkg_enriched_physics.json` (≈ 65 MB; UTF-8). `meta.schema = dkg_v1`,
`source = physics_graph_ir.json`, `domain = physics`, `deterministic_only = false`.

**Counts (from `stats`):**
- equations (`node_type:"eq"`): **3116**  (difficulty all tier 2; formula_kind: scalar 2424, non_closed_form 461,
  branched 138, tuple 61, dict 32)
- variables (`node_type:"var"`): **7182**  (atomic 4066, composite 3116; max_decomposition_depth 1)
- `variables_with_enrichment`: 2301; `units_filled`: 5779; `variables_with_confusable`: 0
- equation grounding: all **3116 `ungrounded`** (Phase Gr not yet run on this artifact — grounding pending)

**Node types:** 2 — `eq` (equations), `var` (variables). **Edge/relation fields** on equations:
`feeds_in_from` / `feeds_out_to` (FEEDS_INTO, ~2044), `dynamical_problem_other_group_members`
(PROBLEM_GROUP/CONSISTENCY, ~4998), `y_as_x`. Variables carry `produced_by`, `components`, `appears_in`,
`is_not`, `confusable_with`, `dimensional_chain`.

**`economic_type` slot = physics quantity_kind VALUE** (top): unit_unknown 1406, dimensionless 1115, other 828,
length 703, energy 552, frequency 295, velocity 247, time 209, pressure 179, angle 138, …

**16 canonical physics domains** (+ rollup tokens), equation counts:
Basic Physics 415 · Quantum Physics 260 · Condensed Matter Physics 239 · Fluid Dynamics 231 ·
High Energy & Particle Physics 223 · Applied Physics 209 · Astrophysics 203 · Statistical Mechanics 176 ·
Computational Physics 170 · General Relativity 164 · Other Physics 159 · Cosmology 156 ·
Soft Matter Physics 150 · Photonics & Laser Physics 139 · Magnetohydrodynamics 112 · Medical Physics 102.
Rollup-only tokens seen: Special Relativity 7, Nonlinear Dynamics 1 (mapped to canonical primaries via
`domain_rollup`: Special Relativity→High Energy & Particle Physics, Nonlinear Dynamics→Other Physics,
Topological Matter→Condensed Matter, Black Hole Thermodynamics→General Relativity, Plasma Physics→Magnetohydrodynamics).

Rich per-equation fields available for eval authoring: `formula`, `input_variables`/`output_variable`,
`reasoning_trace`, `edge_cases`, `implicit_constraints`, `branch_conditions`, `scenario_archetypes`,
`stressor_targets`, `category_assignments`, `d_c_score`, `symmetry_class`, `preferred_coordinate_system`,
`solve_frame`, `return_unit`, `requires_data_file`, `implementations`, `cross_validation`.
