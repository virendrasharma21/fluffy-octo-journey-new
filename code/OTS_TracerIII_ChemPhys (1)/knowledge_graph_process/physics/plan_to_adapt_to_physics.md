# Plan — Adapt the Knowledge-Graph pipeline to **Physics** (no books)

**Date:** 2026-06-09  ·  **New entrypoint:** `tracer_process/knowledge_graph/orchestrate_knowledge_graph_physics.py`  ·  **Source:** `data/File/physics_functions_01-06-2026.py` (3117 functions, 16 domains, already richly enriched).  ·  **Basis:** the verdict in `data/File/one_book_analysis_GR_and_QM_enrichment.md` — *the function text suffices for content; books were provenance-only, which we are not doing.*

> Produced by an 8-agent code deep-read + architect synthesis. Goal: a new, **optimized, no-books** pipeline that builds a physics DKG from the functions' own enriched text, eval-compatible with `orchestrate_evaluation`.

## 0. Design principles (locked)

- **FORK THE WHOLE PIPELINE — duplicate every file to a `*_physics*` twin; never edit a finance original in place.** Every file in the `orchestrate_knowledge_graph.py` process is COPIED and the copy renamed with `_physics` inserted before the extension; only the copy is adapted, so the finance pipeline stays byte-for-byte intact and runnable. E.g. `orchestrate_knowledge_graph.py` → `orchestrate_knowledge_graph_physics.py`, `config_knowledge_graph.json` → `config_knowledge_graph_physics.json`, `build_vector_store.py` → `build_vector_store_physics.py`, `decompose_and_enrich.py` → `decompose_and_enrich_physics.py`, `ghost_protocol.py` → `ghost_protocol_physics.py`, … The physics orchestrator + config reference ONLY the `_physics` twins. This makes **every** `modify`/`keep`-but-used entry in the §5 manifest a `copy → rename _physics → adapt` entry — even domain-agnostic `keep` stages (G/H/J) are duplicated for full isolation (their logic is unchanged; only the name + I/O paths differ). **Language nuance (same intent, language-appropriate form):** for compiled Go/Rust, where two same-named symbols cannot coexist in one package, the "duplicate" is a PARALLEL package / binary named `physics*` — `internal/financegraph` → `internal/physicsgraph`, `cmd/financegraph` → `cmd/physicsgraph`, the Rust analyzer → a `*_physics` target — rather than a same-package file rename, so finance code still compiles untouched. The only things NOT duplicated are the dropped phases (A/B) and unchanged shared DATA inputs (the physics `.py` corpus itself and the `enforce_units` tables it already ships).
- **No RAG books anywhere.** Drop Phase A (S3 book sync) and Phase B (book OCR → `rag_index`). No textbook retrieval/grounding/citation steps.
- **Enrichment source = each function's own enriched text** (`function` / `:param` / `dynamical_uses` / `dynamical_problem_other_group_members`) + Python code body + `enforce_units` metadata. The LLM *extracts* structured fields (`is_not`, `valid_range`, `edge_cases`, `implicit_constraints`, `reasoning_trace`) from this — never from books.
- **Embeddings = the functions' enriched text** (function-only vector store), used for intra-corpus similarity/clustering — not book chunks.
- **Graph edges:** `y_as_x` → output→input data-flow (`FEEDS_INTO`); `dynamical_problem_other_group_members` → thematic group edges (`SHARED_INPUT`/`CONSISTENCY`/membership) to better structure the graph; `dynamical_uses` → `use_case`/`scenario_archetypes`.
- **Physics typing:** replace finance `economic_type` with physical-quantity / dimension / SI-unit typing from `enforce_units` (+ LLM `quantity_kind`). Keep the `economic_type` JSON *slot* as an alias so Go/Rust read-sites need no edits.
- **Keep the deterministic graph core** (F IR-build, G constraint graph, H Rust centrality/difficulty, I assembly) — adapt field names, drop finance assumptions.
- **Output = the existing `dkg_enriched.json` schema** (equations[] + variables[]) so the physics DKG plugs straight into `orchestrate_evaluation`.

## 1. The new pipeline at a glance

| Phase | Name | Disposition | Rationale |
|---|---|---|---|
| **F0** | Units, dimension & physical-frame typing (NEW prelude) | `new` | Import physics .py, read fn.input_units/.return_unit, resolve SI factor + dim7 via corpus _UNIT_ATOMS/_udim -> unit_metadata.json. **ALSO** tag `symmetry_class` + `preferred_coordinate_system`/`preferred_reference_frame` (carousel->cylindrical, isotropic->spherical) via `build_symmetry_coordinate_tags.py`, linking the 37 coord-transform fns. Deterministic single source of truth for Go/Rust/Python. |
| **A** | S3 book RAG sync | `drop` | No books: nothing to sync. Method deleted; rag_checkpoints artifact + s3_* sources removed. |
| **B** | Doc extraction + book rag_index (Gemini OCR) | `drop` | No books: rag_index was book OCR. Deleted; GOOGLE_GEMINI_API_KEY / vision_ocr / rerank removed. |
| **C** | Function-only vector store | `rewrite` | Drop book chunks table; embed the 4 docstring fields per fn into function-keyed LanceDB for intra-corpus similarity/clustering. physics prefix. |
| **D** | LLM field extraction (de-RAG'd) | `modify` | Drop D2 citations; D1 extracts is_not/valid_range/edge_cases/implicit_constraints/reasoning_trace/canonical names + quantity_kind from function text+code+units. --rag optional. economic_type slot=quantity_kind. |
| **E** | Ghost / NEVER_STATED mining | `modify` | OFF by default for MVP. When on: keep passes 2/3/4/5 re-sourced to function text + physics regimes; drop 1/6 (book grounding) and pass3_concepts (textbook-gap null without books). |
| **F** | Go physicsgraph parser -> IR | `modify` | Point at physics .py; multi-line def accumulation, enforce_units capture, dpogm/dynamical_uses parse, code-derived formula; read unit_metadata; emit FEEDS_INTO(y_as_x)+GROUP/CONSISTENCY(dpogm); SI unit/dim replaces economic_type. |
| **G** | Constraint graph build (Go) | `keep` | Domain-agnostic; BRANCH_CONDITION from computation_steps (939 physics if-stmts retained verbatim). Only --ir/--enrichment paths swap via config. |
| **H** | Rust centrality / difficulty analysis | `keep` | Domain-agnostic analytics over IR+enrichment. Reads economic_type key (now quantity_kind value) so no Rust edits; only paths swap. |
| **I** | Assembly, export & DKG decompose | `modify` | Copy 3 export scripts physics-named; FIELD_DEFINITIONS->physics (drop regulatory block); add PROBLEM_GROUP edges; param_economic_types->physical_quantity/dim/unit; fork decompose to emit dkg_enriched_physics.json, same keys. |
| **J** | TS d3 viewer serve/build | `keep` | Viewer dest filenames kept stable. Optional additive types.ts physical_quantity fields later; not on MVP path. |

**End-to-end data flow:**

> physics .py (3117 enforce_units fns, 4 docstring fields) -> [F0] read units -> unit_metadata.json (SI unit + dim7 + quantity_kind) -> [F] Go parser scans each def, parses dynamical_uses/dpogm/y_as_x, derives formula from code return, joins units -> physics_graph_ir.json (equations[]+unit/dim, FEEDS_INTO from y_as_x, GROUP/CONSISTENCY from dpogm) -> [C] embed 4 fields into function-only LanceDB -> [D] Claude EXTRACTS is_not/ranges/edge_cases/implicit_constraints + classifies quantity_kind, merges by canonical+dimension -> variable_enrichment_physics.json -> [F re-run] merge into IR -> [G] constraint_graph_ir.json -> [H] physics_graph_analyzed.json -> [I] physics_kb_graph_full.json -> decompose_physics -> dkg_enriched_physics.json (same schema: economic_type=quantity_kind, unit filled, dimensional_chain, is_not, y_as_x/formula) -> orchestrate_evaluation consumes unchanged.

## 2. Key physics design decisions

- UNITS->TYPING via sidecar: enforce_units(.input_units/.return_unit) + corpus _UNIT_ATOMS/_udim resolve each param to SI unit + dim7 (m,kg,s,A,K,mol,rad). F0 emits ONE unit_metadata.json (Python importing corpus = truth) read by Go/Rust/Python, not reimplemented 3x. Fills the NULL dkg unit slot.
- **COORDINATES & REFERENCE FRAME -> PREFERRED SYSTEM (companion to units — enforcing units is NOT enough):** many dynamical problems have a *natural coordinate system or reference frame* dictated by their symmetry, and the ground truth / scenario must be posed in it. F0/D therefore also tag each function and each generated scenario with a **`symmetry_class`** + **`preferred_coordinate_system`** (and, when the dynamics demand it, a **`preferred_reference_frame`**) — new physics-only DKG fields with no finance analog:
  - axial / rotational symmetry (a carousel, a rotating disk, a solenoid, flow in a pipe) -> **cylindrical**;
  - spherical / isotropic symmetry (a central force, a point source, isotropic diffusion or radiation, the hydrogen atom) -> **spherical**;
  - rectilinear / translational symmetry -> **Cartesian**.
  The corpus already ships the machinery to express and *verify* this: the 37 coordinate-transform fns (`cartesian_to_cylindrical`/`spherical` point & vector transforms, `jacobian_cylindrical`/`spherical`, `scale_factors_*` (Lamé), `velocity_`/`acceleration_{cylindrical,spherical}`, `basis_vectors_time_derivative_*`, `volume_element_*`), plus the reference-frame transforms (`lorentz_transformation_x`/`_t`, `lorentz_boost_four_vector`, `relativistic_velocity_addition`, four-vector boosts; CM / rest / lab frame). A new tagger (`scripts/build_symmetry_coordinate_tags.py`, run inside F0 or D) infers the natural frame from the function's domain + `dynamical_uses` symmetry cues + whether it already uses `coord_*` machinery, and links the transform fns. **Payoff:** the rubric can then VERIFY the model picked/used the right coordinates or frame (e.g. "recognised the cylindrical symmetry of the carousel", "boosted to the CM frame") — a physics-only, formula-checkable rubric criterion finance never had.
  - *Content gap to flag (see Q1):* relativistic frame change is fully covered, but the **Galilean / inertial boost** (`x'=x−vt`, classical non-relativistic velocity addition) has **no** dedicated function — candidate to author so the Galilean<->Lorentz frame pair is symmetric.
- **REFERENCE-FRAME CHANGE AS A SOLUTION STRATEGY (a frame change can make a problem *easier or analytically solvable* — then transform the answer back):** beyond *which coordinates*, the pipeline must consider *which frame to solve in*. Many dynamical problems are intractable in the lab frame but closed-form in a better one, and the canonical move is a **round trip**: forward-transform to the convenient frame -> solve there -> **inverse-transform the answer back** to the original frame if the question asks for it there. In-corpus levers:
  - **center-of-mass frame** for collisions / two-body — total momentum zero trivialises the algebra (`four_momentum`, `relativistic_velocity_addition`), then boost the result back to the lab;
  - **rest / proper frame** for an object's own clock or ruler (`time_dilation`, `length_contraction`, `radial_free_fall_proper_time`, `gravitational_time_dilation`);
  - **co-rotating frame** for a carousel / rotating disk (`coriolis_force_magnitude`, `centrifugal_force`) — the pseudo-forces freeze the trajectory, then map the result back to the inertial frame;
  - **field-simplifying boost** (`sr_boost_EB_fields`) — Lorentz-boost to the frame where **E** or **B** vanishes, solve the pure-field motion, boost back;
  - **freely-falling / local-inertial frame** for GR (equivalence principle; `gps_relativistic_correction`, `frame_dragging_rate`).
  So F0/D records a **`solve_frame`** (= the `preferred_reference_frame` above: where the GT engine actually computes) distinct from a **`report_frame`** (usually the original / lab frame where the answer must be expressed), plus the **forward+inverse transform pair** linking them. By the **compound-sequential-question** principle (CLAUDE.md), this decomposes into three independently graded, formula-checkable rubric steps — **(1)** chose the frame that makes it tractable · **(2)** solved correctly *in* that frame · **(3)** inverse-transformed the answer back to the original frame — so the policy is rewarded for the *strategy*, not only the final number. (When `report_frame == solve_frame`, step 3 is a no-op.)
- economic_type SLOT KEPT, VALUE=quantity_kind: the dkg JSON key 'economic_type' is preserved everywhere (Go json tag, Rust, viewer); only its value changes price/rate->energy/length/time/mass. LLM classifies the kind but TRUSTS the SI units. Honors 'same schema' and dodges Go/Rust/viewer key edits.
- y_as_x->FEEDS_INTO: y_as_x is the output->downstream-consumers list (3356 entries, already parsed, present in dkg equation.y_as_x/feeds_out_to). Maps 1:1 to FEEDS_INTO with no new machinery — highest-confidence, lowest-cost edge source.
- dpogm->GROUP/CONSISTENCY edges: dynamical_problem_other_group_members is dict {theme:[co-member fns]} (3116). New builder emits GROUP_MEMBER + reinforced SHARED_INPUT/CONSISTENCY among co-members + per-theme cluster. Author-curated groups beat param-name collision for slicing structure.
- dynamical_uses->SCENARIOS: dynamical_uses prose (3116) becomes equation.use_case + scenario_archetypes (existing dkg fields) and joins the embedding text. It is the application surface, NOT a constraint source.
- FUNCTION-TEXT EMBEDDINGS, NO BOOK CHUNKS: the chunks table is replaced by per-fn text from the 4 docstring fields. Embeddings serve intra-corpus similarity/clustering only (term collisions, constraint clusters), never textbook retrieval. qwen3-8b model/dim unchanged; only prefix flips.
- FORMULA FROM CODE, NOT DOCSTRING: physics has no formula field, so equation.formula derives from the code body return expr (reuse julia_emit, backtrack bare locals like 'return float(g)'); '# check:' kept as GT. Non-closed-form bodies (optimize/eigvalsh/callable) fall back to body+'# check:'.
- **RUNTIME DATA SIDECAR (`_cooling_tables_grackle.npz`) IS A FIRST-CLASS EXECUTION DEPENDENCY, not just a file to copy:** 8 radiative-cooling fns (`cooling_function_collisional`/`_photoionized`, `radiative_cooling_rate`, `radiative_surface_brightness`(`_integral`), `xray_luminosity_cooling`, `radiative_cooling_time`, `coronal_loop_cooling_time`) lazy-load a ~1.6 MB Grackle/Cloudy table via `_load_cooling_tables()`; the module declares it in `REQUIRED_DATA_FILES` + `_COOLING_DEPENDENTS` and raises `FileNotFoundError`/`KeyError` if absent/corrupt. Three pipeline implications: **(a) DKG BUILD is SAFE** — F0 reads only decorator metadata (`.input_units`/`.return_unit`) and F parses source text; NEITHER triggers the lazy load, so no graph-building phase (F0/F/C/D/G/H/I) needs the npz to produce `dkg_enriched_physics.json`. **(b) GROUND-TRUTH EXECUTION is where it is load-bearing** — the eval / case-generation side that actually CALLS these fns must CO-LOCATE the npz in the executed module's directory (`_cooling_sidecar_path()` resolves relative to the `.py`) and the GT harness must catch the `FileNotFoundError`/`KeyError` (verify-present before slicing a cooling case, else skip+flag). **(c) PROPAGATE the dependency into the DKG** — the F parser tags those 8 equation nodes with a `requires_data_file` field (read from `REQUIRED_DATA_FILES`/`_COOLING_DEPENDENTS`) so the slicer includes/avoids them knowingly and the renderer/packager ships the npz with any case that exercises them. This is the physics analogue of a `STATIC_LOOKUP` (external-table) block — the only non-pure-function execution dependency in the corpus, and the template for any future tabulated-data fns (opacity tables, EoS grids, cross-section libraries).
- NO BOOKS ANYWHERE: per the project GR/QM verdict, function text suffices for CONTENT; books were provenance-only (not done). Deletes Phase A (S3 sync), B (OCR->rag_index), D2 (citations), all ghost book-grounding, pass3_concepts. Removes GOOGLE_GEMINI_API_KEY, vision_ocr, rerank.
- E (GHOST) OFF FOR MVP: NEVER_STATED mining is deferred to M3 — its feedstock (is_not/implicit_constraints) is a Phase D output, so running E before D yields zero nodes. Kept passes 2/3/4/5 are corpus-intrinsic (regimes from code if/elif, constraint clusters, is_not traps).
- DETERMINISTIC GRAPH CORE PRESERVED: F (IR), G (constraint graph), H (Rust centrality/difficulty), I (assembly) stay deterministic + domain-agnostic — only field names + paths change. BRANCH_CONDITION still derives from computation_steps, retaining all 939 physics if/elif/match lines verbatim.

## 3. Roadmap (milestones)

### M0 — Scaffold & config
- **Deliverable:** orchestrate_knowledge_graph_physics.py (A/B deleted, F0 added, F-C-D 3-round loop collapsed, E gated off) + config_knowledge_graph_physics.json (physics source, no S3/book, 16-domain rollup, economic_type->quantity_kind). build/status/list CLI run without crashing.
- **Includes:** Phase A/B deletion, PHASE_ORDER=[F0,F,C,D,G,H,I,J], load_config default rename, _source('physics_functions_py'), env trimmed to ANTHROPIC+OPENROUTER, api drops Gemini/OCR/rerank.

### M1 — MVP eval-compatible DKG (no analysis/viewer/ghost)
- **Deliverable:** data/graph/dkg_enriched_physics.json with variables[]+equations[] in the existing schema, quantity_kind in economic_type slot, unit+dimensional_chain populated, FEEDS_INTO from y_as_x, is_not/valid_range/edge_cases from D. orchestrate_evaluation ingests it.
- **Includes:** F0 extract_unit_metadata.py; Go parser physics changes -> physics_graph_ir.json; build_vector_store_physics.py; de-RAG'd Phase D (prompts_physics.go, units.go, --no-rag, quantity_kind); fork decompose_and_enrich_physics. Skip G/H/I-master/E/J (or thin IR->DKG bridge).

### M2 — Constraint graph + analysis + full export
- **Deliverable:** physics_graph_analyzed.json (Rust centrality/difficulty) + constraint_graph_ir.json (BRANCH_CONDITION, edges) + physics_kb_graph_full.json master export with PROBLEM_GROUP/CONSISTENCY edges, physics FIELD_DEFINITIONS (no regulatory); DKG gains d_c_score/difficulty_tier/scenario_archetypes.
- **Includes:** Phase G/H run as-is on physics IR (path swaps); build_problem_group_edges; build_graph_export_physics.py + build_variable_graph_physics.py; decompose consumes full export. Verify Go/Rust don't enum-validate economic_type.

### M3 — Ghost (NEVER_STATED) + viewer
- **Deliverable:** Optional ghost_nodes.json (passes 2/3/4/5 re-sourced) merged into DKG confusable_with/term_distinction; physics viewer mode rendering physical_quantity/dimension, regulatory/jurisdiction nodes guarded out.
- **Includes:** function_store.py + ghost_physics_typing.py; re-source ghost_protocol 2/3 + standalone 2/4/5 (drop 1/6/pass3_concepts); ghost_merge physics path; export_constraint_graph_viewer_physics.py; additive types.ts. Needs OPENROUTER_API_KEY for embeddings.

## 4. Per-subsystem adaptation specs

### Orchestrator & phase structure  ·  *disposition: `mixed` · effort: Large*

**Current role.** orchestrate_knowledge_graph.py drives the finance KG end-to-end, phases A-J. BuildPipeline.phase_A..phase_I each skip-check, validate API keys, start services (ServiceManager), shell out to Python/Go/Rust per config_knowledge_graph.json, and assert artifacts exist. build_all() runs a 3-round F-C-D convergence loop then E-G-H-I. GraphData/EquationStacks/ViewerManager + a CLI (build/status/serve/list/search/detail/metrics/select/merge/topo) consume the JSON. All paths/commands/services/env-vars live in config_knowledge_graph.json.

**Finance coupling.** config sources=S3 finance bucket + financial_functions_*.py (cfg L5-13). Phase A (L413)=aws s3 sync of book RAG. Phase B (L455)=build_rag -> rag_index.json (Gemini book OCR). Phase C=LanceDB 'chunks' table + embed prefix 'Represent this financial concept' + economic_type cols (build_vector_store.py L43,232). Phase D prompt emits economic_type/is_not + RAG citations. Phase E ghost passes query textbook LanceDB. Go slice seeds accounting_identity,accrued_interest (main.go L62). DKG schema has economic_type (dkg_enriched.json L38). GOOGLE_GEMINI_API_KEY wired for phase_B (cfg L119).

**Changes:**

| Target | Change | Why |
|---|---|---|
| `orchestrate_knowledge_graph_physics.py :: PHASE_ORDER / PHASE_NAMES / DETERMINISTIC (L111-125)` | Drop A and B. New order [F0, F, C, D, G, H, I, J]; F0=units extraction (det). Rename labels finance->physics. | No books => no S3 book sync (A) and no doc-extraction/rag_index (B); add unit-typing prelude. |
| `orchestrate_knowledge_graph_physics.py :: phase_A (L413-451)` | Delete method and its build_all/build_from_phase references; remove rag_checkpoints artifact. | Phase A only S3-synced book RAG checkpoints, which are removed. |
| `orchestrate_knowledge_graph_physics.py :: phase_B (L455-514)` | Delete method; remove extract_documents/build_rag wiring, rag_index artifact + GOOGLE_GEMINI_API_KEY requirement. | Phase B was book OCR -> rag_index.json; books dropped per GR/QM verdict. |
| `orchestrate_knowledge_graph_physics.py :: phase_C (L518-692)` | Rewrite to build a FUNCTION-ONLY vector store from the 4 enriched docstring fields; drop rag_index 'chunks' table dependency and its FileNotFoundError. | Embeddings now come from function text for intra-corpus similarity/clustering, not book chunks. |
| `orchestrate_knowledge_graph_physics.py :: phase_D (L696-870)` | Drop D2 (enrich_cases_with_rag) book-citation step; keep D1 but de-financialize prompt (is_not/valid_range/edge_cases/reasoning_trace + quantity_kind from own text). ir is sole input. | Enrichment source = function docstring+code+units, not book passages. |
| `orchestrate_knowledge_graph_physics.py :: phase_E (L874-1072)` | Make E optional/off via cfg run_phase_E=false. If kept, repoint ghost passes 3/6 + pass3_concepts off textbook LanceDB to function store; drop citation/grounding_qa/panel_content grounding. | Ghost passes depend on textbook retrieval; negative-space now from D over function text. |
| `orchestrate_knowledge_graph_physics.py :: phase_F (L1076-1183)` | Remove S3 equations-download block (L1094-1110); point py_src at physics_functions_01-06-2026.py; add -units arg for unit_metadata.json. y_as_x parsing unchanged. | Local physics file is source; FEEDS_INTO from y_as_x already works; units must reach IR. |
| `orchestrate_knowledge_graph_physics.py :: build_all (L1816-1916)` | Replace 3-round F-C-D loop with F0 -> F -> (optional C->D) -> F-enriched -> [E?] -> G -> H -> I; drop round-2/3 gates keyed on enrichment file. | Self-text enrichment converges in one D pass; book bootstrap rounds no longer apply. |
| `orchestrate_knowledge_graph_physics.py :: ServiceManager.ensure_services_for_phase (L356-361)` | Remap: start retriever sidecar only for C/D over the function store; drop go_rag_fanout book usage unless reused for D LLM fanout. | Services must target the function vector store; no textbook retrieval. |
| `config_knowledge_graph_physics.json :: sources/artifacts/scripts/api` | sources={physics_functions_py, unit_metadata}; remove s3_*/rag_index/rag_checkpoints/ghost (if E off); scripts add extract_unit_metadata, build_function_vector_store, build_problem_group_edges; api drops GOOGLE_GEMINI_API_KEY. | Config is the wiring layer; dropped/added phases must be reflected here, not in code. |
| `config_knowledge_graph_physics.json :: go.commands / rust` | Add -units flag to financegraph_run/_enriched; add problem-group edge builder command; keep constraint_graph + rust analyze_command unchanged. | F must ingest units + dpogm groups; G/H/I stay as-is per locked constraint. |
| `orchestrate_knowledge_graph_physics.py :: GraphData / viewer copy_map (L1794) / CLI` | Keep finance_graph_* filenames for viewer + dkg_enriched.json compat; relabel only. search_equations weights unchanged (domain/sub_domain/formula present in physics IR). | Keep output schema stable so the physics DKG plugs into orchestrate_evaluation. |

**New components:**
- `tracer_process/knowledge_graph/orchestrate_knowledge_graph_physics.py` — Copy of orchestrator with A/B removed, F0 units phase added, F-C-D loop collapsed, finance prompts/labels de-financialized.
- `tracer_process/knowledge_graph/config_knowledge_graph_physics.json` — Physics config: physics_functions_01-06-2026.py source, no S3/book/rag_index artifacts, unit+problem-group scripts, quantity-kind LLM, E off by default.
- `scripts/extract_unit_metadata.py` — Phase F0: import physics module, read fn.input_units/.return_unit, resolve dimension7+SI factor via _UNIT_ATOMS -> data/physics/unit_metadata.json.
- `scripts/build_function_vector_store.py` — Phase C replacement: embed the 4 enriched docstring fields into a function-only LanceDB for intra-corpus similarity/clustering (no book chunks).
- `scripts/build_problem_group_edges.py` — Parse dynamical_problem_other_group_members into SHARED_INPUT/CONSISTENCY/membership IR edges feeding G/H structure.

**Physics specifics.** units: @enforce_units exposes fn.input_units/.return_unit (L99-104,534) + _UNIT_ATOMS 7-dim table (L106-152); F0 resolves dimension7+SI factor -> unit_metadata.json -> Go -units -> variables[] unit+dimension; D supplies only quantity_kind, replacing economic_type. y_as_x: docstrings (L542) ALREADY parsed by Go (document.go YAsX L46) -> FEEDS_INTO. dpogm: group dict (L541) -> new builder -> SHARED_INPUT/CONSISTENCY edges, used by G/H. dynamical_uses (L540) -> D use_case/archetypes. These 4 fields are the SOLE enrichment+embedding source, killing A/B + book half of C/E.

**Risks / open.** (1) 3-round F-C-D loop assumes book bootstrap; collapse to 1 D pass, verify enrichment still feeds F-enriched. (2) G/H Go+Rust may hard-key economic_type/is_not - keep economic_type as JSON key (alias quantity_kind) to avoid editing them. (3) offset units degC/degF + dimensionless/rad need a F0 typing fallback. (4) F0 import lazy-loads _cooling_tables_grackle.npz for 8 fns (import-safe) but GT execute needs it. (5) dkg variables[] expects economic_type/source_type.

### Go financegraph parser -> physics  ·  *disposition: `mixed` · effort: Large*

**Current role.** Deterministic stdlib-only Go parser+IR builder producing finance_graph_ir.json (Document v1.3.0) for Rust analyze, constraint_graph, TS viewer. pyparse.go line-scans each def, captures docstring+body, regex-extracts domain/subdomain/function/y_as_x/:param/:return. financegraph/document.go BuildDocument makes EquationNode (formula=:return\|\|function; computation_steps=filtered body), emits FEEDS_INTO(y_as_x), SHARED_INPUT(param keys), USES_PARAMETER, Layers. julia_emit.go ports scalar bodies; slice.go BFS slices; cmd/financegraph/main.go CLI invoked as Phase F via config financegraph_run.

**Finance coupling.** No book/S3/RAG here (upstream Phase A/B). (1) package financegraph, ParseFinancePyFunctions, buildPyRowContext "Finance equation function" (py_finance.go:117). (2) EnrichmentFields=NotebookLM formal_definition/use_case/review_status/common_errors/exception_cases (document.go:90). (3) Default seeds accounting_identity,accrued_interest (main.go:62). (4) Formula synthesized from :return (document.go:167). (5) economic_type<rate\|price\|ratio> fed downstream (builder.go:63, prompts.go:26) + dkg variables[].economic_type/unit -> replaced by SI dimension.

**Changes:**

| Target | Change | Why |
|---|---|---|
| `pyparse.go reDefLine + def-detection` | Replace single-line def regex with paren-depth accumulation: append lines until `)` balanced, then split params (strip =default and type annotations). | 85 physics funcs have multi-line signatures; current regex silently drops them and all their param/variable nodes + edges. |
| `pyparse.go ParsedPyFunction + parseDocstring` | Add DynamicalUses, ProblemGroups map[string][]string, Units map[string]string, ReturnUnit. New regexes for dynamical_uses (long single-line, optional <>/() wrap) and dpogm (single-line dict). subdomain regex already works. | Physics-only fields drive group edges + scenario_archetypes; both confirmed always single-line in corpus. |
| `pyparse.go decorator capture` | Buffer preceding @enforce_units(...) lines and attach to NEXT def (not prior body); parse pname='unit' + _return='unit' into Units/ReturnUnit. | Decorator precedes def; commit-on-next-def mis-files it as prior fn body line, losing the SI-unit typing source. |
| `pyparse.go new dict helper` | Tolerant splitter for `{'label':['a','b'],...}` reusing ParseBracketedList; regex-split per 'label':[...] segment, no Python eval. | dpogm uses dict syntax not the bracketed list y_as_x uses; stay stdlib-only + deterministic. |
| `financegraph/document.go formula derivation` | Replace formula=:return\|\|function with code-derived: reuse julia_emit extractReturnExpr/parseSimpleAssign to get final return; if bare local (return float(g)) backtrack assignment chain to RHS. Keep :return as ReturnDescription, trailing `# check:` as ClosedFormCheck. | Physics has no formula docstring field; formula must come from return expr of CODE body, many returning a local var. |
| `financegraph/document.go branch extraction` | Keep if/elif/else/match lines verbatim in computation_steps so constraint/builder.go reBranch still fires. | Builder derives BRANCH_CONDITION only from computation_steps matching reBranch; 939 physics if-statements must survive. |
| `financegraph/document.go EquationNode + EnrichmentFields` | Add DynamicalUses, ProblemGroups, per-param Units to EquationNode. Make own-docstring the primary enrichment source; keep enriched_graph.json merge optional. | Locked design: enrichment source is the function text itself; parser must surface these for downstream LLM extraction. |
| `financegraph/document.go edge emission` | Keep y_as_x->FEEDS_INTO. From ProblemGroups add GROUP_MEMBER edges among co-members + reinforced CONSISTENCY/SHARED_INPUT; add group buckets by label (parallel buildLayers). | Design maps dpogm->SHARED_INPUT/CONSISTENCY/membership; author-curated groups beat param-name collision for slicing. |
| `financegraph/document.go param typing (replace economic_type)` | Populate VariableBinding with unit (SI from Units/ReturnUnit) + dim vector (m,kg,s,A,K,mol,rad) via Go port of corpus _UNIT_ATOMS/_udim; leave QuantityKind for LLM. | Replaces economic_type<rate\|price\|ratio> with SI unit+dimension from existing enforce_units; dkg variables[] already carry unit. |
| `cmd/financegraph/main.go defaults` | Default -out physics_graph_ir.json, physics seeds (bragg_law_wavelength,fermi_energy_free_electron), update doc-comment chain. Keep all flags identical. | Seeds/paths are finance-specific; flag contract must stay stable so physics orchestrator/config just swap -py/-out. |
| `ingestion/py_finance.go buildPyRowContext` | Drop finance/notebook prose; add DynamicalUses/ProblemGroups/Units into RawFragment embedding text. Keep snakeToTitle. | Embeddings must come from physics enriched text (function/params/dynamical_uses/dpogm); notebook prose is book-RAG residue. |

**New components:**
- `go/tracer_kb/internal/physicsgraph/document.go` — Physics BuildDocument: equations[]/variables[] IR with FEEDS_INTO(y_as_x), SHARED_INPUT, GROUP_MEMBER/CONSISTENCY(dpogm), USES_PARAMETER, SI-unit+dim typing. Or refactor financegraph to neutral core.
- `go/tracer_kb/internal/pyparse/units.go` — Go port of corpus _UNIT_ATOMS/_UNIT_PREFIXES/_udim + ResolveUnit(unit)->(factorSI,dim7) so enforce_units strings map deterministically to SI dimension vectors, no LLM.
- `go/tracer_kb/internal/pyparse/decorators.go` — Decorator capture + enforce_units(...) arg parser (pname='unit', _return='unit') -> Units map + ReturnUnit; shared by ingestion + physicsgraph.
- `go/tracer_kb/cmd/physicsgraph/main.go` — CLI mirroring cmd/financegraph (same flags, physics defaults); Phase F entrypoint for orchestrate_knowledge_graph_physics.py via config_knowledge_graph_physics.json.
- `go/tracer_kb/internal/physicsgraph/document_test.go` — Golden tests for deterministic node/edge multisets: multi-line signatures, dpogm group edges, enforce_units typing, branch retention.

**Physics specifics.** UNITS: @enforce_units(p='m',_return='m') on the line before def; decorators.go captures it, units.go maps each unit to a 7-tuple (m,kg,s,A,K,mol,rad) via a Go port of corpus _UNIT_ATOMS/_udim -> unit+dimension replaces economic_type (quantity-kind via LLM). Y_AS_X->FEEDS_INTO unchanged. DPOGM dict {'label':['fn']} -> per-label group + GROUP_MEMBER/CONSISTENCY among co-members. DYNAMICAL_USES->EquationNode field + embedding text. FORMULA from code-body return expr (reuse julia_emit), backtracking locals like return float(g); keep # check: as GT. These four docstring fields are the only source.

**Risks / open.** (1) Formula extraction is hard: bare-local returns need backtracking; many bodies non-closed-form (meshgrid sums, optimize, eigvalsh, callable branches) -> fall back to body + # check:; decide if formula allows numeric sentinels. (2) Multi-line sigs + callable/None defaults strain line-scanner; AST is safer but breaks no-CGO. (3) dpogm parse brittle on colon/bracket/quote. (4) Unit port must match corpus (m/T/c, degC/degF). (5) New IR fields must reach builder.go+Rust+dkg. (6) fork vs refactor.

### Enrichment engine (Phase D)  ·  *disposition: `mixed` · effort: Large*

**Current role.** D1 = Go cmd/enrich -> internal/enrich: runner.go loads IR+rag_index+queries, batches by domain w/ FEEDS_INTO edges (batch.go), per-batch cosine RAG search (rag.go), prompt (prompts.go), Claude temp=0 (client.go), then merge.go dedups params via union-find -> variable_candidates + variable_dag + orbits. LLM fields: function_context; params{precise_description,canonical_names,source_type,economic_type,is_not,valid_range,edge_range,invalid_conditions}; implicit_constraints; edge_case_behavior. D2 = enrich_cases_with_rag.py injects book citations. embed_queries.py = query vectors.

**Finance coupling.** prompts.go SYSTEM_PROMPT: "CFA charterholder/quant finance expert", Hull/Fabozzi, hard-codes economic_type enum rate\|price\|ratio + source_type market_observable\|contractual, is_not=YTM/IRR. BuildUserPrompt injects "## Relevant textbook passages". types.go field EconomicType. merge.go key=CanonicalNames[0]+"\|"+EconomicType (~L135). embed_queries.py "Financial models in {domain}". enrich_cases_with_rag.py wholly book-grounding (:8790/retrieve, _short_source hard-codes CFA/Fabozzi/Bloomsbury PDFs+pages). main.go/runner.go REQUIRE --rag/--queries. IR carries NO units, NO dynamical_uses/dpogm.

**Changes:**

| Target | Change | Why |
|---|---|---|
| `scripts/enrich_cases_with_rag.py + orchestrator phase_D D2 + config` | DROP D2 entirely (book grounding). Remove its invocation from phase_D; make variable_enrichment_physics.json the Phase D output (drop the _with_rag artifact). No replacement — function's own text carries content. | D2 only adds book citations/pages; project verdict says books were provenance-only, which we are not doing. |
| `go/.../enrich/prompts.go SYSTEM_PROMPT` | New physics persona: param=PHYSICAL QUANTITY. Replace economic_type enum w/ quantity-kind (energy\|length\|time\|mass\|temperature\|force\|...). Add dimension(SI vector)+si_unit from enforce_units; LLM trusts units, classifies kind only. Remove book grounding + Hull/Fabozzi. | De-financialize; re-source extraction from function text + units, not books. |
| `go/.../enrich/prompts.go BuildUserPrompt` | Delete ragResults loop + 'textbook passages' block. Add per-fn block: the 4 enriched docstring fields (function/dynamical_uses/dpogm) from IR + a UNITS block (input_units[p] + return unit). Keep Formula/Params/steps/impl + 'Feeds into:'=fmtYAsX(YAsX). Drop []RAGResult arg. | Context = function's own enriched text + enforce_units, not retrieved chunks. |
| `go/.../enrich/types.go ParamEnrichment+VariableCandidate` | Rename EconomicType->QuantityKind but KEEP json:"economic_type". Add SIUnit (json:"unit") + Dimension (json:"dimensional_chain"). Add IR Equation/IRParam fields for dynamical_uses/dpogm/input_units. | Physics typing from units while preserving dkg_enriched.json variables[] keys for the eval pipeline. |
| `go/.../enrich/merge.go union-find key (~L135)` | Keep key canonical+EconomicType (now kind); optionally tighten to canonical+'\|'+dimension(SI vector) so quantities merge only if dimensionally identical. Roll SIUnit/Dimension into candidate like EconomicType. | Variable dedup must respect physical dimension; units give a deterministic merge guard. |
| `go/.../enrich/runner.go + cmd/enrich/main.go` | Make --rag/--queries OPTIONAL: when absent skip LoadRAGIndex/LoadQueryIndex + Search, pass empty ragResults, batch via BuildBatchesFromLayers (existing fallback). Remove the required-args guard. | Function-only enrichment removes the book vector store + query embeddings. |
| `scripts/embed_queries.py` | Repurpose to embed each function's enriched text (function+:param+dynamical_uses+dpogm) into a func-name-keyed vector store for intra-corpus clustering; drop the finance book-retrieval QUERY_PREFIX/build_query. No book chunks. | Embeddings come from functions' enriched fields (locked constraint), used for term/constraint clustering. |
| `orchestrate_knowledge_graph_physics.py phase_D + config_knowledge_graph_physics.json` | Copy orchestrator; phase_D drops go_rag_fanout + --rag/--queries; runs enrich -> variable_enrichment_physics.json. Config: drop with_rag artifact; go.commands.enrich w/o --rag/--queries; required_env_vars.phase_D=[ANTHROPIC_API_KEY]. | Wire the de-RAG'd Phase D and physics filenames into the new orchestrator + config. |

**New components:**
- `go/tracer_kb/internal/enrich/prompts_physics.go` — Physics SYSTEM_PROMPT + BuildUserPrompt (units + 4 docstring fields, no RAG); keep finance prompts.go, select via --domain.
- `go/tracer_kb/internal/enrich/units.go` — Map enforce_units input_units/return_unit + convert_units dim table to per-param SI unit + (m,kg,s,A,K,mol,rad) vector for prompt + merge dedup.
- `go/tracer_kb/cmd/enrich (flag only)` — Add --domain {finance\|physics} / --no-rag to pick prompt set and bypass RAG loading; no new binary.

**Physics specifics.** UNITS: enforce_units exposes .input_units/.return_unit; convert_units+_UNIT_ATOMS give SI dim table (surface into IR first). D injects per-param unit+dimension into prompt; writes variables[].unit/.dimensional_chain. y_as_x: 'Feeds into:' + FEEDS_INTO intra-batch edges (batch.go) + variable_dag (merge.go). dpogm: IR field + prompt + cluster membership -> SHARED_INPUT/CONSISTENCY. dynamical_uses -> use_case/scenario_archetypes. The 4 docstring fields + code + units replace books as the source for is_not/ranges/edge_cases/implicit_constraints/canonical_names.

**Risks / open.** BLOCKING DEP: IR parser extracts no dynamical_uses/dpogm/input_units/return_unit (grep-confirmed); Equation/IRParam must be extended or D parses the .py directly. OPEN: reimplement _udim/_UNIT_ATOMS in Go (drift) vs precompute a units sidecar JSON. dpogm is dict-of-lists -> new IR type. Quantity-kind enum for 16 domains risks 'other' overuse; derive from dimension. 3117 fns ~4x batches/cost. enforce_units only on a subset -> handle missing units.

### Ghost protocol (Phase E)  ·  *disposition: `mixed` · effort: Large*

**Current role.** Phase E mines hidden NEVER_STATED ghost/constraint nodes (graded but unseen in scenarios) from the enriched corpus, via 6 passes in ghost_protocol.py plus 5 standalone ghost_passN scripts merged by ghost_merge.py.

**Finance coupling.** Book-RAG grounding (chunks/propositions LanceDB tables) in every pass; 'financial' embed prefixes + prompts; economic_type field/enum; finance inputs variable_enrichment_with_rag.json, finance_graph_analyzed.json, finance_graph_ir.json.

**Changes:**

| Target | Change | Why |
|---|---|---|
| `ghost_protocol.py run_pass1 (l.193-317) + run_pass4 (l.565-577)` | DROP both. They only cosine-match param descriptions to book `chunks` and emit citations/grounding_qa = pure provenance, which project explicitly drops. Remove from orchestrate_knowledge_graph_physics phase_E E1 loop (l.999 range). | 100% book-grounding, no content value without books |
| `ghost_protocol.py run_pass6 Panel Content (l.649-767, PASS6_SYSTEM l.635)` | DROP for v1 (or re-source rag_text l.672-681 to the fn's own function/dynamical_uses+code, strip cite/citations[]). Physics function/:param/:return already near-ceiling per one_book_analysis 2. | description already rich; citations not done |
| `ghost_protocol.py run_pass3 (l.490) + ghost_pass1_term_distinction.py` | KEEP, re-source+de-financialize. Drop collision source finance_graph_analyzed (l.492) -> physics Phase-D collisions; drop RAG ctx (l.527 / pass1 l.327) -> function-text neighbours. Rewrite SYSTEM: physical not economic meaning; economic_type->physical_quantity; drop citation. | collision disambiguation is corpus-intrinsic |
| `ghost_protocol.py run_pass2 Ghost Node Discovery (l.348, PASS2_SYSTEM l.322)` | KEEP as intra-corpus discovery, re-source. Drop rag_text (l.367-372) -> same-batch fn summaries + function/dynamical_uses. Rewrite prompt GBM/Basel/IFRS/European bullets -> physics regimes (non-rel/weak-field/ideal/collisionless, conserved-qty, idealizations). Drop textbook_citations. | hidden-assumption discovery valid; grounding is finance-bound |
| `ghost_pass3_concepts.py (whole file)` | DROP for v1. Premise 'concepts in textbook chunks but absent from corpus' (SYSTEM l.156, _find_gaps l.186, _search_chunks_by_domain l.108) is meaningless with no books — no textbook side to diff. Drop ghost_pass3 from merge list. Optionally re-scope to prose-only gap finder later. | textbook-gap concept loses all meaning without books |
| `ghost_pass2_regimes.py (_extract_conditions l.131, SYSTEM l.188)` | KEEP (code/enrichment-derived: implicit_constraints+edge_case_behavior). Remove RAG block l.377-382 (rag_text=''). Rename regime_class enum+prompt to physics (relativistic\|classical_limit\|continuum\|quantum\|symmetry\|edge_case). Add if/elif extractor over physics CODE body. | branch/regime discovery is code+enrichment intrinsic |
| `ghost_pass4_constraints.py (_load_constraints l.204, _make_node l.266)` | KEEP (clusters implicit_constraints @cos 0.85). Remove hybrid_search+search_propositions grounding (l.281-290), textbook_citations (l.314). Rewrite SYSTEM (l.243) type->symmetry\|conservation_law\|domain_of_validity\|boundary_condition\|dimensional. Re-source DOC_PREFIX (l.59). | constraint clustering corpus-intrinsic; only citation is book |
| `ghost_pass5_traps.py (_load_is_not_records l.109, _make_trap_node l.219, SYSTEM l.196)` | KEEP — strongest pass (groups params[].is_not). Remove search_propositions+search_chunks('definition') grounding (l.234-237) and textbook_citations (l.270). Rewrite prompt: wrong physical-quantity/frame/gauge/coord-vs-curvature, not wrong finance variable. Keep DISAMBIGUATES edges. | is_not traps are the canonical keep |
| `ghost_merge.py PASS_FILES (l.35-41), IR_PATH (l.44)` | KEEP (generic dedup). Trim PASS_FILES to surviving passes (drop ghost_pass3 row). Config-drive IR_PATH to the physics IR instead of hardcoded finance_graph_ir.json. Edge-key collection (l.72-74) already covers kept passes. | merge is domain-agnostic; only file list + IR path |
| `python/tracer_kb/retrieval/retriever.py prefixes (l.29-32), search_chunks/propositions` | Kept passes must stop calling book-table methods (search_chunks/propositions/hybrid_search). Route similarity through new function_store over the `functions` table (already fn-derived, build_vector_store.py l.153). FUNC_PREFIX 'financial'->'physics'. chunk_type filters die with grounding blocks. | embeddings must come from function text, not book chunks |
| `orchestrate_knowledge_graph_physics.py phase_E (l.874-1071) + config_knowledge_graph_physics.json` | E1 loop (l.999) runs only kept ghost_protocol passes 2,3 (drop 1,4,6). E2-E6 loop (l.1047) drops 'ghost_pass3'. Drop Phase-C(book lancedb) precondition; require physics Phase-D checkpoints + functions store. Keep merge (l.1063). De-textbook docstrings. | orchestrator must stop invoking dropped/book passes |
| `All passes: economic_type reads + DKG mapping (pass3 l.521; pass1 l.231,281; pass5 l.147)` | Replace economic_type reads/enums with physical_quantity from enforce_units(input_units/_return)+convert_units dim table + LLM quantity-kind. TERM_DISTINCTION/trap nodes carry physical_quantity so they map onto dkg_enriched.json variable nodes (economic_type+unit+confusable). | physics typing replaces economic_type per locked constraint |

**New components:**
- `scripts/ghost_physics_typing.py` — Parse @enforce_units args + convert_units _UNIT_ATOMS dim table -> per-param (si_unit, dimension-vector, quantity_kind); LLM only for the kind label. Replaces economic_type.
- `python/tracer_kb/retrieval/function_store.py` — Function-only vector store + similarity (search/nearest/collision_clusters) over the `functions` table embedded from function/:param/dynamical_uses/dpogm. Sole embedding source; no book tables.
- `data/ghost_enrichment_physics/ + config phase_E artifacts` — Physics ghost outputs (ghost_pass{1,2,4,5}, ghost_nodes.json, checkpoints) separate from finance data/ghost_enrichment so both pipelines coexist.

**Physics specifics.** enforce_units(input_units/_return)+convert_units dim table -> physical_quantity typing replacing economic_type (ghost_physics_typing.py). dpogm thematic groups pre-cluster ghost_pass2/4 and seed CONSISTENCY/SHARED_INPUT membership. y_as_x scopes bound_functions and data-flow traps. dynamical_uses + function prose replace book rag_text in re-sourced pass2/3. is_not + implicit_constraints (feedstock of ghost_pass4/5/2) come from physics Phase D, not the raw file.

**Risks / open.** (1) ORDER: is_not/implicit_constraints absent in raw physics file (grep=0); produced by Phase D. Phase E yields 0 nodes until Phase D emits them + renames economic_type->physical_quantity. (2) Two stacks (ghost_protocol vs ghost_passN) duplicate regimes/term work; only standalone feed merge — collapse or keep? (3) Dropping ghost_pass3 removes GHOST_CONCEPT; confirm G/H/eval don't need it. (4) OPENROUTER_API_KEY blocked but needed. (5) Confirm traps land in dkg confusable_with.

### Embedding / vector infra  ·  *disposition: `rewrite` · effort: Large*

**Current role.** build_vector_store.py (Phase C) drops/recreates 4 embedded LanceDB tables: chunks (book passages from rag_index.json, embeddings reused), functions (from finance_graph_ir.json equations[]), variables+params (from variable_enrichment_with_rag.json), plus 8 empty scaffolds. All embeds via OpenRouter qwen3-8b (dim 4096, batch 32) with a finance prefix. embed_queries.py groups IR layers[] into domain batches and embeds a textbook-retrieval query per batch -> batch_queries.json. retriever_sidecar.py (FastAPI 8790) wraps retrieval/retriever.py over HTTP; embed_client.py is the shared EmbedClient.

**Finance coupling.** Finance prefixes hardcoded: build_vector_store.py:43, embed_queries.py:30-33, embed_client.py:52-61, retriever.py:29-32 (all "financial"). build_variables/build_params embed+store economic_type+source_type (:249,329); params carries citations_json/grounding_score/review_flag (book provenance). build_functions embeds "{fn}:{desc} Formula:{formula}" (:188). chunks table=book passages (:110-150); source_extracts/citations/novel_equations/golden_vectors are book-grounding scaffolds (:380-420). build_query hardcodes "Financial models in {domain}" (:160).

**Changes:**

| Target | Change | Why |
|---|---|---|
| `NEW scripts/build_vector_store_physics.py` | Copy of build_vector_store.py. Delete build_chunks. Add build_function_chunks: per function emit docstring text (function para + :param + dynamical_uses + flattened dpogm) as the chunks table, embedded fresh. Re-point build_functions to physics_graph_ir.json. | No book chunks; chunks table becomes function-text. IR already carries y_as_x+params. |
| `build_functions embed+schema (was :187-216)` | Embed text = name + `function` para (truncated) + formula + joined input_units/return_unit, with PHYS_DOC_PREFIX. Add input_units_json/return_unit/quantity_kind columns. | Embed from rich docstring not short desc; physical-quantity typing replaces economic_type. |
| `build_variables / build_params (was :221-365)` | Replace economic_type with quantity_kind + add dimension + si_unit columns; drop citations_json/grounding_score/review_flag book fields. Embed '{name} ({quantity_kind}, {si_unit}): {precise_description}'. Source from physics enrichment file. | PHYSICS TYPING: units/dimension/SI from enforce_units + LLM quantity-kind; remove book provenance. |
| `build_empty_tables (was :368-433)` | Delete citations/novel_equations/golden_vectors/panel_content and source_extracts page/textbook_section fields. Keep ghost_nodes, grounding_qa (repurpose to cluster cohesion), cross_validation. Optionally add clusters table from dpogm. | No book grounding/citations; intra-corpus clustering replaces it. |
| `NEW scripts/embed_queries_physics.py` | Copy embed_queries.py. Keep layer->batch grouping; change QUERY_PREFIX to physics intra-corpus and build_query (was :159-175) to use `function`/`dynamical_uses` snippet not '{description}'+param desc. | Finance query prefix (:30-33); query text must reflect physics semantics, no textbook target. |
| `embed_client.py (edit)` | Add PHYS_QUERY/DOC/FUNC/PROP_PREFIX constants ('physics function/quantity for retrieval'); make active prefix set selectable (env TRACER_DOMAIN or module const) so one client serves both corpora. Model/dim/batch unchanged. | Shared client; finance prefixes at :52-61 must not be hardcoded for physics. |
| `retrieval/retriever.py (edit or subclass)` | Switch QUERY/DOC/FUNC/PROP_PREFIX (:29-32) to physics. Re-point IR path (:93) to physics_graph_ir.json and build edges in _build_networkx_graph (no-op :102-114) from y_as_x (FEEDS_INTO) + dpogm (SHARED_INPUT). Citation fallback func-id (no pages). | Retriever serves intra-corpus similarity + graph expansion; missing edges break physics graph_search. |
| `scripts/retriever_sidecar.py (edit)` | Update PREFIX_MAP + EmbedRequest prefix enum (:80-85,118) to physics prefixes (import from embed_client). HitOut pages/source become empty/func-id; no structural change. | Sidecar imports finance prefixes by name; must track renamed prefixes. |
| `NEW config_knowledge_graph_physics.json` | scripts.build_vector_store->build_vector_store_physics.py, embed_queries->embed_queries_physics.py. Remove s3 book sync, extract_documents/build_rag, phase_B.rag_index. financial_functions_py->physics_functions_01-06-2026.py; F IR->physics_graph_ir.json. | Orchestrator resolves scripts/artifacts from config; drop books = drop Phase A book sync + B. |
| `orchestrate_knowledge_graph_physics.py phase_C/phase_B` | phase_C: remove rag_index.json precondition (:682-684). phase_B: drop or make no-op asserting the physics .py exists. PHASE_ORDER drops B; sidecar still started for C/D/E (:356-361). | Phase C hard-requires rag_index.json from book Phase B; physics has no books. |
| `build_vector_store_physics.py provenance + cache` | Repoint Provenance.record_input (:461-463) to physics IR + enrichment. Reuse dkg_embedding_cache.prepare_requests content-hash cache, repointing embed_text to function/dynamical_uses, if the store feeds the DKG loop. | Provenance + lazy cache are reusable; avoids re-embedding 3117 functions per rebuild. |

**New components:**
- `scripts/build_vector_store_physics.py` — Physics vector-store builder: function-text chunks + functions/variables/params from physics enrichment + units; no book chunks, physics prefix.
- `scripts/embed_queries_physics.py` — Physics batch/cluster query embedder using IR layers + dpogm; physics intra-corpus prefix (only if Phase D-physics keeps batch retrieval).
- `tracer_process/knowledge_graph/config_knowledge_graph_physics.json` — Physics config wiring new vector-store/query scripts, dropping book sources/Phase B, pointing F IR at physics_graph_ir.json.
- `python/tracer_kb/retrieval/physics_prefixes.py (or constants in embed_client.py)` — Single source of truth for physics instruction prefixes, imported by builder, sidecar, retriever.

**Physics specifics.** Units: enforce_units gives <fn>.input_units/.return_unit (:100-105) + convert_units 7-vector dim table (:106-152); builder fills input_units/return_unit/dimension cols, seeds quantity-kind via LLM (dim->energy/length/time), replacing economic_type. y_as_x (in IR equations[]) drives FEEDS_INTO edges for graph_search. dpogm {theme:[funcs]} is flattened into each chunk + optional clusters/SHARED_INPUT edges. dynamical_uses para is embedded and sources use_case/scenario_archetypes. Chunk=function+param+dynamical_uses+dpogm beats finance desc+formula.

**Risks / open.** variables/params enrichment schema (quantity_kind, valid_range, is_not) is another subsystem's deliverable; until then build functions-only/--skip-embed. physics_graph_ir.json must carry y_as_x + docstring fields + enforce_units; finance IR had NO units, verify F parser emits them. dynamical_uses paras ~2-4k tokens x3117 -> cost; need chunking. retriever._build_networkx_graph is no-op (:102-114) -> graph_search degrades unless edges built. chunks pages drop ripples into search_chunks+HitOut.

### Assembly, export & output schema (Phase I/J)  ·  *disposition: `modify` · effort: Large*

**Current role.** Phase I is deterministic assembly (orchestrate_knowledge_graph.py phase_I L1689-1812): runs 3 scripts then copies 4 JSONs to graph-viewer/public/. build_graph_export.py merges finance_graph_ir/analyzed.json + constraint_graph_ir.json + 2 enrichment-checkpoint dirs into tracer_kb_graph_full.json (meta/equations/ir_edges/constraint_nodes/cg_edges/analysis + ~350-line FIELD_DEFINITIONS self-schema). build_variable_graph.py emits tracer_kb_variable_graph.json. export_constraint_graph_viewer.py is a parallel DKG->viewer exporter. Phase J = TS d3 viewer (types.ts).

**Finance coupling.** tracer_kb_graph_full.json feeds decompose_and_enrich.py -> eval-consumed dkg_enriched.json (step_dkg_build L831); export keys are load-bearing. build_graph_export.py: finance_graph_* paths (L39); sub_domain + param_economic_types (L196,235); FIELD_DEFINITIONS hardcodes economic_type enum (L497) and regulatory ontology -- STANDARD_RULE/REGULATORY_BODY/JURISDICTION + ISSUES/ENFORCES/GOVERNS edges + accounting_standard + regulatory_merged_at (L589-652). build_variable_graph.py economic_type (L100). export_constraint_graph_viewer.py world.jurisdiction/currency. types.ts hardcodes economic_type.

**Changes:**

| Target | Change | Why |
|---|---|---|
| `build_graph_export_physics.py (NEW copy) L39-44 paths` | Repoint IR/ANALYZED/CG/OUT to physics_graph_ir.json / physics_graph_analyzed.json / physics CG / physics_kb_graph_full.json (config-driven). | Phase I must consume physics F/G/H artifacts and emit a physics master export. |
| `build_graph_export_physics.py build_equation() L196,L235` | Keep sub_domain passthrough (Go maps docstring 'subdomain:' list). Replace param_economic_types with param_physical_quantity/param_dimension/param_si_unit; add per-eq return_unit/input_units from @enforce_units. y_as_x already passed (L203). | Physics typing = @enforce_units units + convert_units dimensions + LLM quantity-kind, not economic_type. |
| `build_graph_export_physics.py FIELD_DEFINITIONS L352-696` | Rewrite finance prose to physics; economic_type enum -> physical_quantity+dimension+si_unit; DELETE regulatory node defs (L605-652) and ISSUES/ENFORCES/.../SUPPLEMENTS edge defs (L589-599); drop regulatory_merged_at; document problem_group edge + dynamical_uses->scenario_archetypes. | Self-describing schema must not advertise books/regulators absent in physics. |
| `build_graph_export_physics.py edges L249-255` | Keep FEEDS_INTO+SHARED_INPUT grouping; add PROBLEM_GROUP / CONSISTENCY edges from dynamical_problem_other_group_members co-members; ensure y_as_x-derived FEEDS_INTO survives. | User locks dpogm->group/cluster edges and y_as_x->FEEDS_INTO. |
| `build_variable_graph_physics.py (NEW copy) L100-101,L120-134` | Rename economic_type->physical_quantity on node template + _merge_enrichment; repoint DEFAULT_INPUT/OUTPUT to physics_kb_*.json. Rest of logic is domain-agnostic, reuse unchanged. | Variable graph is generic; only economic_type label is finance-specific. |
| `export_constraint_graph_viewer_physics.py (NEW copy) L26-29,L144-189` | Repoint --dkg to physics DKG; replace world regime/jurisdiction/entity_type/currency (L155-160) with physics world (regime/limit/frame/unit_system) or drop. _export_nodes/_export_edges unchanged (domain read as list L93). | Node/edge export is generic; only RLVR overlay world is finance. |
| `orchestrate_knowledge_graph_physics.py phase_I L1778-1799` | Invoke *_physics export scripts; update copy_map sources to physics_graph_ir/analyzed/CG + physics_kb_variable_graph.json (keep viewer dest filenames stable). Phase J serve/build unchanged. | Wire orchestrator to physics artifacts; copy is otherwise mechanical. |
| `config_knowledge_graph_physics.json phase_I L50-57 + scripts L74-76` | Add physics-named phase_I artifacts + script keys for the *_physics.py files; set source -> data/File/physics_functions_01-06-2026.py. | Config is the path source-of-truth the orchestrator resolves. |
| `scripts/decompose_and_enrich.py (FLAG: out-of-scope but consumes my output)` | Fork to read physics_kb_graph_full.json; map physical_quantity/dimension/si_unit into variable typing slot; keep SAME dkg_enriched.json equations[]+variables[] shape. Keep dkg field NAMES (economic_type slot) identical, change only values. | Real Phase I->eval bridge; my export keys are its hard contract. |
| `graph-viewer/src/types.ts (Phase J, optional) L79-187,L224-314` | Add EquationIR.physical_quantity/dimension; Analyzed.param_physical_quantity; VariableNodeIR.physical_quantity; guard/remove JURISDICTION/REGULATORY_BODY/STANDARD_RULE + accounting fields. Keep additive so finance mode still loads. | Optional viewer repoint; minimal typing lets it render physics without breaking finance. |

**New components:**
- `scripts/build_graph_export_physics.py` — Physics copy of build_graph_export.py: merge physics IR+analyzed+CG into physics_kb_graph_full.json; physics FIELD_DEFINITIONS, units typing, problem-group edges, no regulatory block.
- `scripts/build_variable_graph_physics.py` — Physics copy of build_variable_graph.py: variable-centric graph; economic_type slot -> physical_quantity; paths repointed.
- `scripts/export_constraint_graph_viewer_physics.py` — Physics CG/overlay exporter: physics DKG -> constraint_graph_ir.json + physics RLVR overlay (physics world, no jurisdiction/currency).
- `tracer_process/knowledge_graph/config_knowledge_graph_physics.json` — Physics config: phase_I artifacts + script keys + source physics_functions_01-06-2026.py.

**Physics specifics.** UNITS: @enforce_units carries per-arg units as kwargs, e.g. (d_spacing='m', theta='rad', _return='m') on 3117 fns; these + convert_units dimensions are the typing source, routed into equations[].analysis as param_physical_quantity/dimension/si_unit (replacing param_economic_types L235). Y_AS_X: first-class field (L203), 3357 entries -> FEEDS_INTO. DPOGM: docstring dict literal {'theme':['fn',...]} -> PROBLEM_GROUP/CONSISTENCY edges. DYNAMICAL_USES: scenario text -> use_case + scenario_archetypes. The 4 docstring fields are LLM-extracted UPSTREAM into enrichment_checkpoint; export only routes.

**Risks / open.** (1) decompose_and_enrich.py (out-of-scope but the real Phase I->eval bridge): renaming economic_type/sub_domain breaks dkg_enriched.json unless that fork mirrors -- keep dkg field NAMES, change only VALUES. (2) build_graph_export needs upstream IR/analyzed/CG to carry physics units + dpogm groups; blocked on sibling F/G/H. (3) variable_candidates (L687) from Phase H; absent typing there, variables lose physical_quantity. (4) FIELD_DEFINITIONS ~350 lines -- easy to leave stale regulatory terms.

### I/O contract, config & schema  ·  *disposition: `mixed` · effort: Medium*

**Current role.** orchestrate_knowledge_graph.py loads config_knowledge_graph.json via load_config() (L135) and resolves all I/O through _source/_artifact/_p (L147-163). config.sources points at financial_functions_03-04-2026_4.py + S3; config.artifacts names per-phase outputs (rag_index.json, finance_graph_ir.json, finance_graph_analyzed.json). Terminal contract is data/graph/dkg_enriched.json = {meta, stats, variables[1325] (42 fields), equations[803] (46 fields)} incl. economic_type/unit/y_as_x/input_variables/is_not/valid_range; this is what the eval pipeline reads.

**Finance coupling.** (1) sources finance-only: s3_bucket, s3_rag_prefix, financial_functions_py, s3_equations_* (L5-13). (2) names hard-code finance: finance_graph_ir/_analyzed, financegraph, finance_graph_analyze (L40-101). (3) economic_type finance enum {price,rate,currency,ratio,...}; unit NULL 0/1325. (4) Phase D prompt asks economic_type + financial function_context (L740). (5) Qwen prefix this financial concept (L648); embed uses economic_type (L589). (6) Phase A=S3 sync (L413); Phase B=build_rag->rag_index from PDFs (L455). (7) ghost_nodes carry economic_type+textbook_citation.

**Changes:**

| Target | Change | Why |
|---|---|---|
| `config_knowledge_graph_physics.json (NEW)` | sources: drop all s3_*/s3_equations_*/s3_sync_command; set physics_functions_py='data/File/physics_functions_01-06-2026.py'. Add 'domains'=16 canonical + 'domain_rollup' mapping the 5 extra docstring tags (Black Hole Thermo, Special Rel, Plasma, Nonlinear Dyn, Topological) to the 16. | No books/S3; corpus is one .py. 21 docstring domain: values must reconcile to declared 16. |
| `config artifacts (physics)` | Delete phase_A.rag_checkpoints_dir + phase_B.rag_index. Rename finance_graph_ir->physics_graph_ir, finance_graph_analyzed->physics_graph_analyzed under data/graph/ + new physics_output dir. Add terminal dkg_enriched_physics.json. | No book phases; de-financialize names; emit the dkg_enriched.json contract. |
| `config go/rust/scripts (physics)` | Rename financegraph->physicsgraph + all go.commands; rust finance_graph_analyze->physics_graph_analyze; drop scripts.extract_documents/build_rag and book parts of build_vector_store/enrich_cases_with_rag. | Binary/command names finance-coded; book-extraction scripts dropped with A/B. |
| `config api (physics)` | Remove vision_ocr + rerank models and their env vars (book OCR/rerank); keep enrichment_llm + embedding only. | No OCR/rerank without books. |
| `config graph_display (physics)` | Drop node kinds standard_rule/regulatory_body/jurisdiction from colors/radii; keep equation/parameter/variable/edge_case/threshold/branch/term_distinction/cross_procedure/overlay; default edge_types stay FEEDS_INTO+SHARED_INPUT. | Physics has no regulatory/jurisdiction nodes; data-flow + shared-input edges map from y_as_x and problem-groups. |
| `dkg schema: variable.economic_type + variable.unit` | Repurpose economic_type -> physics quantity_kind {length,time,mass,energy,temperature,pressure,velocity,charge,frequency,angle,dimensionless,...}; populate the NULL unit field from enforce_units .input_units/.return_unit + add dimension_vector 7-tuple from convert_units _udim. | Replaces finance typing with SI/dimension typing already machine-readable in corpus; fills empty unit slot. |
| `dkg schema: equation.use_case/function_context/source_file` | Source use_case/function_context from docstring dynamical_uses + function text; source_file -> 'py://physics_functions_01-06-2026.py#{func}'. Keep field names identical. | Same schema keys, physics values; preserves eval-pipeline compatibility. |
| `orchestrate_knowledge_graph_physics.py: load_config + _source` | Default config filename -> config_knowledge_graph_physics.json (L137); replace _source('financial_functions_py') with _source('physics_functions_py'). | New copy reads physics config + corpus. |
| `orchestrate_knowledge_graph_physics.py: phase_A/phase_B` | Delete/stub phase_A (S3, L413-451) + phase_B (extract+build_rag->rag_index, L455-514); remove rag_index from all downstream guards (L682-684, L851). | No books => no S3 sync/doc extraction/rag_index; function text suffices for content. |
| `orchestrate_knowledge_graph_physics.py: embeddings + Phase D` | Change Qwen prefix (L648) + embed templates (L589,598) to embed function/:param/dynamical_uses/dpogm text + (quantity_kind,unit). Repoint Phase D enrich prompt to EXTRACT is_not/valid_range/edge_cases/implicit_constraints/reasoning_trace from docstring+code+enforce_units; drop RAG block + D2. | Enrichment+embedding source is each function's own enriched text, not book chunks; economic_type->quantity_kind. |
| `orchestrate_knowledge_graph_physics.py: CLI help` | Update docstring examples (L55) and finance strings to physics; keep --domain (L2706) validating against the 16 physics domains. | Cosmetic de-financialization of CLI. |

**New components:**
- `tracer_process/knowledge_graph/config_knowledge_graph_physics.json` — Physics config: sources=physics .py (no S3/rag), 16 domains + rollup, de-financialized artifact/binary/model names, physics output dir, terminal dkg_enriched_physics.json.
- `tracer_process/knowledge_graph/orchestrate_knowledge_graph_physics.py` — Copy of orchestrator on physics config: Phase A/B removed, embed/enrich prompts retargeted, economic_type->quantity_kind, unit filled from enforce_units.
- `tracer_process/knowledge_graph/physics_units_extract.py` — Imports physics .py to read each fn's .input_units/.return_unit + convert_units/_udim, emitting per-param SI unit + 7-tuple dimension + quantity_kind seed for Phase D/F.
- `tracer_process/knowledge_graph/docs/physics_io_contract.md` — Freezes the INPUT docstring grammar + enforce_units metadata and the TARGET dkg_enriched.json field map (which equation/variable fields produced, from where).

**Physics specifics.** enforce_units (L268-303) attaches fn.input_units (param->unit, e.g. d_spacing=m, theta=rad)+return_unit to 3117 fns; read via import. convert_units (L235)+_udim (L106) give SI factor + 7-tuple (m,kg,s,A,K,mol,rad) -> fills NULL unit + dimension_vector + seeds quantity_kind. y_as_x (d_spacing_cubic->bragg_law_wavelength) maps 1:1 to equation.y_as_x + FEEDS_INTO. dynamical_problem_other_group_members (problem->funcs) drives SHARED_INPUT/CONSISTENCY + clusters. dynamical_uses -> use_case/scenario_archetypes. The 4 docstring fields + code are BOTH LLM-extraction source and embedding text.

**Risks / open.** (1) Header says 16 domains but docstrings carry 21 domain: values (extra: Black Hole Thermo, Special Rel, Plasma, Nonlinear Dyn, Topological) -> needs rollup or slicing breaks. (2) economic_type read in Phase D prompt, embed templates, ghost_nodes, Rust param_economic_types (L1638/2425), viewer -> rename needs Go/Rust/viewer edits. (3) array/callable params ambiguous unit. (4) overloaded atoms (keV energy vs temp) resolve at call-time -> use declared input_units.

### Graph build / constraint graph / Rust analysis (F/G/H)  ·  *disposition: `keep` (mostly) · effort: Small*

*(This subsystem's dedicated agent did not return a structured spec; synthesized from the orchestrator + architect coverage.)*

- **G (constraint graph, Go)** and **H (Rust centrality/difficulty)** are **domain-agnostic** — they operate on the IR + enrichment graph (node/edge types, PageRank/Katz/Betweenness, `d_c_score`). Keep as-is.
- The **one** coupling to neutralize: Go/Rust read the JSON key `economic_type`. **Do not rename it** — populate it with the physics `quantity_kind` value so no Go/Rust edits are needed (confirm these sites only *read*, not enum-validate).
- Ensure the new IR fields (`units`/`dimension`, `dynamical_uses`, dpogm group edges) flow through G/H untouched; `d_c` difficulty weights (TERM_DISTINCTION 0.6, CROSS_PROCEDURE 0.7, etc.) are already physics-appropriate.
- Rename output artifacts `finance_graph_*` → `physics_graph_*` **only if** it doesn't break the viewer copy-map; otherwise keep filenames and relabel.

## 5. File-by-file change manifest

> **Naming rule (per §0 fork principle):** the `✏️ Modify` and the used `✅ Keep` rows below are **NOT** in-place edits of finance files — each is **copied to a `*_physics*` twin** (Python: `_physics` before the extension; Go/Rust: a parallel `physics*` package/binary) and only the twin is touched. Read every `Modify`/`Keep` entry as "copy → `_physics` → adapt." Finance originals are never modified.

**🆕 Create new**

| Path | Note |
|---|---|
| `scripts/extract_unit_metadata.py` | Phase F0: import physics module, read fn.input_units/.return_unit, resolve SI factor + dim7 via corpus _UNIT_ATOMS/_udim -> data/physics/unit_metadata.json. Single source of truth; avoids Go/Rust reimplementation drift. |
| `go/tracer_kb/internal/pyparse/decorators.go` | Capture preceding @enforce_units(...) lines, attach to NEXT def, parse pname='unit'+_return='unit' into Units map + ReturnUnit. Shared by ingestion + physicsgraph. |
| `go/tracer_kb/internal/enrich/prompts_physics.go` | Physics SYSTEM_PROMPT (param=physical quantity; quantity_kind enum; trust SI units, classify kind) + BuildUserPrompt injecting 4 docstring fields + units block, NO RAG. Selected via --domain physics. |
| `go/tracer_kb/internal/enrich/units.go` | Map enforce_units input_units/return_unit + dim table to per-param SI unit + dim7 for prompt + merge dedup (or load unit_metadata.json sidecar). |
| `scripts/build_vector_store_physics.py` | Copy: delete build_chunks; chunks table = function-text (function+:param+dynamical_uses+flattened dpogm); functions/variables/params from physics enrichment; quantity_kind+dim+si_unit cols; drop citations/grounding; physics prefix. |
| `scripts/embed_queries_physics.py` | Copy: keep layer->batch grouping; physics intra-corpus QUERY_PREFIX; build_query from function/dynamical_uses snippet. Only needed if Phase D keeps batch retrieval. |
| `python/tracer_kb/retrieval/function_store.py` | Function-only vector store + similarity (search/nearest/collision_clusters) over functions table embedded from the 4 docstring fields; no book tables. Used by ghost passes (M3). |
| `scripts/build_graph_export_physics.py` | Copy: repoint to physics IR/analyzed/CG -> physics_kb_graph_full.json; param_economic_types->physical_quantity/dim/si_unit + return_unit; FIELD_DEFINITIONS->physics; DELETE regulatory/jurisdiction defs; add PROBLEM_GROUP/CONSISTENCY edges. |
| `scripts/build_variable_graph_physics.py` | Copy: economic_type label->physical_quantity on node template + _merge_enrichment; repoint DEFAULT_INPUT/OUTPUT to physics_kb_*.json; rest domain-agnostic, reused. |
| `scripts/export_constraint_graph_viewer_physics.py` | Copy: repoint --dkg to physics DKG; replace world jurisdiction/currency with physics world (regime/limit/frame/unit_system) or drop; _export_nodes/_export_edges unchanged. |
| `scripts/ghost_physics_typing.py` | M3: parse enforce_units args + dim table -> per-param (si_unit, dim7, quantity_kind); LLM only for kind label; replaces economic_type reads so trap/term_distinction nodes map onto dkg variable nodes. |
| `data/physics/unit_metadata.json` | F0 output: per-fn per-param SI unit + dim7 + quantity_kind seed. Read by Go parser (F), Phase D prompt, and decompose (I). |
| `go/tracer_kb/internal/financegraph/document_physics_test.go` | Golden tests for deterministic node/edge multisets: multi-line sigs, dpogm group edges, enforce_units typing, branch retention. |

**📋 Copy + modify**

| Path | Note |
|---|---|
| `tracer_process/knowledge_graph/orchestrate_knowledge_graph_physics.py` | Delete phase_A/phase_B, add phase_F0 (units), PHASE_ORDER=[F0,F,C,D,G,H,I,J], collapse 3-round F-C-D loop to one D pass, E gated by run_phase_E, de-financialize prompts/labels/CLI, economic_type slot=quantity_kind. |
| `tracer_process/knowledge_graph/config_knowledge_graph_physics.json` | sources=physics .py + unit_metadata (no S3/rag); drop A/B artifacts; finance_graph_*->physics_graph_*; add F0/vector-store/group scripts; api drops Gemini/OCR/rerank; 16 domains + rollup; drop regulatory node kinds; run_phase_E=false. |
| `scripts/decompose_and_enrich.py` | Fork to decompose_and_enrich_physics.py (real I->eval bridge): read physics_kb_graph_full.json; map physical_quantity/dim into variable slot; emit dkg_enriched_physics.json, IDENTICAL keys (economic_type=quantity_kind; unit filled). |

**✏️ Modify**

| Path | Note |
|---|---|
| `go/tracer_kb/internal/pyparse/pyparse.go` | Replace single-line def regex with paren-depth accumulation (85 multi-line sigs); add DynamicalUses/ProblemGroups/Units/ReturnUnit to ParsedPyFunction + parseDocstring; tolerant dpogm dict splitter; wire decorator capture. |
| `go/tracer_kb/internal/financegraph/document.go` | Formula from code return expr (reuse julia_emit; backtrack bare locals); keep '# check:' as GT; add dynamical_uses/dpogm/per-param units to EquationNode; emit FEEDS_INTO+GROUP/CONSISTENCY; unit+dim replaces economic_type. |
| `go/tracer_kb/cmd/financegraph/main.go` | Default -out physics_graph_ir.json; physics seeds (bragg_law_wavelength, fermi_energy_free_electron); keep all flags so orchestrator only swaps -py/-out. |
| `go/tracer_kb/internal/ingestion/py_finance.go` | buildPyRowContext: drop finance/notebook prose; add DynamicalUses/ProblemGroups/Units into RawFragment embedding text; keep snakeToTitle. |
| `go/tracer_kb/internal/enrich/types.go` | Rename EconomicType->QuantityKind but KEEP json:'economic_type'; add SIUnit(json:'unit') + Dimension(json:'dimensional_chain'); add IR fields for dynamical_uses/dpogm/input_units. |
| `go/tracer_kb/internal/enrich/merge.go` | Union-find key canonical+QuantityKind; optionally tighten to canonical+'\|'+dim7 so quantities merge only when dimensionally identical; roll SIUnit/Dimension into candidate. |
| `go/tracer_kb/internal/enrich/runner.go` | Make --rag/--queries optional: when absent skip LoadRAGIndex/Search, pass empty ragResults, batch via existing BuildBatchesFromLayers fallback; drop required-args guard. |
| `go/tracer_kb/cmd/enrich/main.go` | Add --domain {finance\|physics} + --no-rag flags to pick prompt set and bypass RAG loading; no new binary. prompts.go finance path gated on --domain (left intact). |
| `python/tracer_kb/retrieval/embed_client.py` | Add PHYS_QUERY/DOC/FUNC/PROP_PREFIX constants; make active prefix set selectable (env TRACER_DOMAIN) so one client serves both corpora; model/dim/batch unchanged. |
| `python/tracer_kb/retrieval/retriever.py` | Physics prefixes; repoint IR path to physics_graph_ir.json; build edges in _build_networkx_graph (currently no-op) from y_as_x(FEEDS_INTO)+dpogm(SHARED_INPUT); citation fallback=func-id, no pages. |
| `scripts/retriever_sidecar.py` | Update PREFIX_MAP + EmbedRequest prefix enum to physics (import from embed_client); HitOut pages/source=func-id; sidecar started only for C/D (+E if on). |
| `scripts/ghost_protocol.py` | M3: drop run_pass1+run_pass4+run_pass6 (book grounding); keep run_pass2 (re-source rag_text->same-batch fn summaries, physics-regime prompt) + run_pass3 (collision source=physics Phase-D, function-text neighbours, drop citations). |
| `scripts/ghost_pass2_regimes.py` | M3: remove RAG block; regime_class enum->physics (relativistic\|classical_limit\|continuum\|quantum\|symmetry\|edge_case); add if/elif extractor over physics code body. |
| `scripts/ghost_pass4_constraints.py` | M3: remove hybrid_search/search_propositions grounding + textbook_citations; type enum->symmetry\|conservation_law\|domain_of_validity\|boundary_condition\|dimensional; re-source DOC_PREFIX. |
| `scripts/ghost_pass5_traps.py` | M3: remove search_propositions/search_chunks grounding + textbook_citations; prompt->wrong physical-quantity/frame/gauge/coord-vs-curvature; keep DISAMBIGUATES edges (strongest pass). |
| `scripts/ghost_pass1_term_distinction.py` | M3: keep, re-source collisions to physics Phase-D + function-text neighbours; physical-quantity not economic_type; drop citations. |
| `scripts/ghost_merge.py` | M3: trim PASS_FILES to surviving passes (drop ghost_pass3); config-drive IR_PATH to physics IR instead of hardcoded finance_graph_ir.json; generic dedup unchanged. |

**🗑️ Drop**

| Path | Note |
|---|---|
| `scripts/ghost_pass3_concepts.py` | Drop: premise 'concepts in textbook chunks absent from corpus' is null with no books (no textbook side to diff). Remove from merge list. |
| `scripts/extract_documents.py` | Phase B book OCR extraction; no books. Removed from config scripts. |
| `scripts/build_rag.py` | Phase B rag_index builder (book OCR->chunks); no books. Removed from config scripts. |
| `scripts/enrich_cases_with_rag.py` | Phase D2 book-citation injector (hardcodes CFA/Fabozzi PDFs+pages); pure provenance, dropped. variable_enrichment_physics.json becomes the D output. |

**✅ Keep as-is**

| Path | Note |
|---|---|
| `go/tracer_kb/cmd/constraint_graph/main.go` | Phase G unchanged; accepts physics IR via --ir/--enrichment path swap. BRANCH_CONDITION derivation domain-agnostic. |
| `go/tracer_kb/internal/constraint/builder.go` | reBranch fires on computation_steps (if/elif/else/match) which physics parser retains verbatim; no edit needed. |
| `rust/src/bin/finance_graph_analyze` | Phase H unchanged; reads economic_type JSON key (now quantity_kind value) + IR edges; only rust.analyze_command paths swap. Verify no enum hard-keys rate/price/ratio (risk). |

## 6. Risks & open questions

- ORDERING (blocking): is_not/implicit_constraints/valid_range do NOT exist in the raw physics file (grep=0); they are Phase D outputs. Ghost (E) and any trap/rubric step yield 0 nodes until D runs AND renames economic_type->quantity_kind. MVP must run F0->F->C->D before E is meaningful.
- IR MUST CARRY NEW FIELDS END-TO-END: current finance IR has NO units, NO dynamical_uses/dpogm. Go parser (Equation/IRParam) must be extended or D parses the .py directly. Every new IR field (unit, dim7, dynamical_uses, dpogm) must reach builder.go (G), Rust (H), export/DKG (I) or it silently drops.
- economic_type READ SITES: confirm Rust param_economic_types and viewer only READ the key, not ENUM-validate against rate/price/ratio. If they validate, alias the enum or patch Rust/viewer. Spec keeps the key name to avoid this but it must be verified, not assumed.
- FORMULA EXTRACTION is the hardest parser problem: bare-local returns need backtracking; many bodies non-closed-form (meshgrid, optimize, eigvalsh, callable). Decide policy: body+'# check:' sentinel vs symbolic. AST is safer but breaks no-CGO Go; paren-scan must handle multi-line sigs.
- DOMAIN COUNT MISMATCH: header declares 16 domains but docstrings carry 21 domain: values (extras: Black Hole Thermo, Special Rel, Plasma, Nonlinear Dyn, Topological). Config needs a domain_rollup mapping the 5 extras into 16, or --domain validation and slicing break.
- UNIT EDGE CASES: offset units (degC/degF), dimensionless, rad/angle, overloaded atoms (keV energy vs temp) need an F0 fallback. Use declared input_units (call-time truth) not guessing; flag array/callable-valued params as unit-ambiguous.
- COST/SCALE: 3117 fns ~4x finance; dynamical_uses paras 2-4k tokens each. Phase C embeddings + D extraction need batching + the embed cache repointed. OPENROUTER_API_KEY currently blocked -> C and E cannot run; M1 can proceed Anthropic-only D with --no-rag skipping the function store.
- decompose_and_enrich.py is OUT-OF-SCOPE but the real eval bridge: the physics fork must mirror the exact dkg field NAMES (keep economic_type slot, value=quantity_kind; fill unit). Any rename there breaks orchestrate_evaluation. Needs explicit ownership.
- retriever._build_networkx_graph IS A NO-OP today: physics graph_search/ghost neighbour expansion has zero edges unless built from y_as_x+dpogm. Low priority for M1 (no E), required for M3.
- FORK vs IN-PLACE for Go financegraph: in-place risks regressing finance; forking to physicsgraph duplicates document.go. Recommend neutral-core refactor or --domain-guarded fork — decide before M1. Same for enrich prompts + ghost stacks; two ghost stacks (protocol vs passN) also overlap.
- _cooling_tables_grackle.npz LAZY-LOAD (see the §2 runtime-data-sidecar decision): F0 imports the module; the 8 cooling fns lazy-load the .npz so DKG BUILD never triggers it (import-safe — F0 reads only decorator metadata, F reads source). GT EXECUTION is where it is load-bearing: it must be CO-LOCATED with the executed module (`_cooling_sidecar_path()` resolves relative to the .py), the GT harness catches FileNotFoundError/KeyError, the F parser tags those 8 nodes `requires_data_file` from REQUIRED_DATA_FILES/_COOLING_DEPENDENTS, and the renderer ships data/File/_cooling_tables_grackle.npz with any case that exercises a cooling fn.

## 7. Physics-adaptation completeness — de-financialization audit

**Hard requirement (answers "make sure ALL files / names / fields are physics"):** nothing finance-specific may survive anywhere reachable from `orchestrate_knowledge_graph_physics.py` — not a file name, symbol, JSON-field *semantics*, LLM prompt, domain/seed list, embedding instruction, viewer label, comment, or env var. **M0 ships a guard:** a sweep `grep -rIiE "financ|economic|equity|bond|portfolio|coupon|accrual|interest[_ ]rate|basel|regulat|jurisdiction|securit|notebooklm"` over every new/copied file must return **zero** hits — except the single deliberate alias in row 7.

| # | Surface | Finance today | Physics target |
|---|---|---|---|
| 1 | Entry / config | `orchestrate_knowledge_graph.py`, `config_knowledge_graph.json` | `*_physics.py`, `*_physics.json` (physics source; no S3 / book / OCR keys) |
| 2 | Go cmd + IR artifacts | `financegraph`, `finance_graph_ir.json`, `finance_graph_analyzed.json` | `physicsgraph`, `physics_graph_ir.json`, `physics_graph_analyzed.json` |
| 3 | Go package / context | `package financegraph`, `ParseFinancePyFunctions`, `"Finance equation function"` | `physicsgraph`, `ParsePhysicsPyFunctions`, `"Physics equation function"` |
| 4 | LLM prompts (D + ghost) | "financial concept"; instrument / regulatory wording | "physical quantity / observable"; dimension / unit / symmetry / coordinate wording |
| 5 | Embedding instruction prefix | "Represent this financial concept…" | "Represent this physical quantity / equation…" |
| 6 | Domain + slice seeds | finance domains; seeds `accounting_identity`, `accrued_interest` | the 16 physics domains; seeds e.g. `newton_second_law`, `schwarzschild_radius` |
| 7 | Field-schema **values** | `economic_type`∈{price,rate,ratio}; `source_type`∈{market_observable,contractual} | `quantity_kind`∈{energy,length,time,mass,charge,…}; `source_type`∈{measured,derived,defined,fundamental_constant}; **+ new** `unit`, `dimension`, `symmetry_class`, `preferred_coordinate_system` |
| 8 | Export `FIELD_DEFINITIONS` | regulatory / standard-rule block | drop regulatory; add unit / dimension / coordinate-frame / symmetry blocks |
| 9 | Viewer labels / colors | `regulatory_body`, `jurisdiction` node kinds | physics node kinds (no regulators); relabel + recolor |
| 10 | Env vars | `GOOGLE_GEMINI_API_KEY` (book OCR) | removed |

**The ONE deliberate exception:** the JSON *key* `economic_type` is **kept** (so Go/Rust/viewer read-sites need no edits) but holds the physics `quantity_kind` *value*. It is the only finance string allowed to survive, and only as a structural key — document it loudly so it is not mistaken for a leftover. If a full Go/Rust/viewer rename pass is in budget, rename it to `quantity_kind` and delete this exception.

**Acceptance gate for "fully physics":** (1) the de-fin grep is clean (modulo the row-7 alias); (2) every `*_physics.*` artifact references only the physics file + physics config; (3) `dkg_enriched_physics.json` carries `unit` / `dimension` / `quantity_kind` / `symmetry_class` / `preferred_coordinate_system` on every node and **zero** finance vocabulary in any text field; (4) `orchestrate_evaluation` runs a physics case end-to-end.

## 8. Appendix — concrete mappings

### A. Docstring field mapping (finance parser → physics)

The Go `financegraph` parser reads finance fields; the physics file uses different ones. Mapping:

| Finance field (parser reads) | Physics field | Handling |
|---|---|---|
| `sub_domain` | `subdomain` | rename in parser regex |
| `human_name` / `description` | `function` | use `function` prose as description/human_name |
| `formula` | — (none) | **AST-derive** from the code body return expression (`equation.formula = :return || function` today; needs code-return backtracking) |
| `computation_steps` | — (none) | **extract from code body** (the `if/elif` branches → `BRANCH_CONDITION`) |
| `y_as_x` | `y_as_x` | already parsed → `FEEDS_INTO` edges (no change) |
| `:param` / `:return` | `:param` / `:return` | already parsed (no change) |
| — (none) | `dynamical_uses` | → `use_case` / `scenario_archetypes` |
| — (none) | `dynamical_problem_other_group_members` | → new group-edge builder (`SHARED_INPUT`/`CONSISTENCY`) |
| `economic_type` (LLM) | `quantity_kind` (LLM) + dimension/unit | from `enforce_units`; **stored under the `economic_type` key** as an alias |

### B. Units → typing (F0)

- `@enforce_units` exposes `fn.input_units` / `fn.return_unit` per function; the module's `_UNIT_ATOMS` + `_udim` give a 7-dimension vector + SI factor per unit.
- **Phase F0** (`scripts/extract_unit_metadata.py`): import the physics module, read each fn's declared units, resolve `(dimension7, SI_factor, SI_unit)` per param/return → `data/physics/unit_metadata.json` → passed to the Go parser via a new `-units` flag → lands on `variables[].unit`/`.dimension`.
- **Fallbacks needed** for: offset units (`degC`/`degF`), dimensionless, `rad`/angle, and overloaded atoms (e.g. `keV` energy vs temperature).

### C. Eval-compatibility (output schema)

Produce `data/graph/dkg_enriched.json` (or `dkg_enriched_physics.json`) with the **same** `equations[]` + `variables[]` field names the eval pipeline (`orchestrate_evaluation` → `generate_rlvr_cases.py --dkg`) consumes. Keep `economic_type`/`source_type` keys (aliased to physics values). Mirror the exact dkg field NAMES — `decompose_and_enrich.py` is the real eval bridge and is field-name-sensitive.

---

*Note: one of the 8 subsystem agents (Graph build / Rust analysis) did not return a structured spec; that subsystem is `keep-as-is` and is covered above from the orchestrator + architect synthesis.*