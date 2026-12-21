# CLAUDE.md — Tracer III / TRACER KB

## What This Project Is

**TRACER KB** is an **RLVR (Reinforcement Learning with Verifiable Rewards) training data generator** for financial domain reasoning. It produces training data (SFT/DPO/GRPO) where every answer has **per-step verifiable ground truth** computed **before** the question is asked.

**Core thesis:** executable financial procedures with per-step ground truth produce a better training signal than LLM-judge-estimated reward. Roughly **85–90%** of evaluation criteria are formula-verified from extracted values; LLM judges cover communication quality (**~10–15%**).

**Atomic judgments:** Every **constraint** in the graph and every **answer component** in the rubric must reduce to judgment types a machine (or a constrained judge) can apply: **yes/no** (constraint satisfied / criterion met) **or** a **value** (scalar, money, rate, count, enumerated code, etc.) compared to ground truth with a **defined rule**—equality, tolerance band, set membership, or extraction-then-compare. Free-form “quality” items, if used at all, must be phrased as **binary** checklists (e.g. “cites at least three source IDs: yes/no”), not unbounded scores, if they participate in RLVR reward.

This is **not** primarily an agent evaluation product — it is a **training data generator**. The **knowledge base is the constraint space**. No customer documents are required for the core loop.

---

## The Four-Graph Architecture

TRACER's complete state space is defined by four graphs. Every test case is a composition drawn from all four:

| # | Graph | Role | Spec / Status |
| - | ----- | ---- | ------------- |
| **1** | **Domain Knowledge Graph (DKG)** | The environment's ground truth — what is true about the domain. 9 node types (var, eq, mod, conv, dom, docschema, reg, regbody, jur), 35 edge types, 24 machine-checkable invariants. | **Fully specified** → `docs/spec/domain-knowledge-graph-spec.md`; **Python models** → `python/tracer_kb/graph/nodes_dkg.py`, `common_dkg.py`, `enums_dkg.py`, `edges_dkg.py`, `invariants_dkg.py` |
| **2** | **Agentic Constraint Graph** | What the agent must do and can do — action space, tool definitions, task structure. | Spec in `docs/knowledge-agent/batch-05-agentic-nodes-edges.md`; Python in `python/tracer_kb/graph/nodes_agentic.py` |
| **3** | **Stressor Taxonomy** | What can go wrong and how it is delivered — context poisoning, noise injection, authority insertion. | Target: catalog aligned to DKG `is_not` / `confusable_with` enrichment fields |
| **4** | **Capabilities Taxonomy** | What good looks like — cognitive skills the trained policy must demonstrate. | Target: drives capability-driven slicer; maps to DKG `category_assignments` (9 rubric categories) |

**RL framing** (per DKG spec §3):
- **S** (state space) = the four graphs composed for one test case
- **A** (action space) = defined by Graph 2
- **T** (transition function) = multi-turn / multi-agent environment dynamics
- **R** (reward function) = vector of binary checks, pre-computable from S
- **π** (policy) = the agent. The only component not in the graphs. What TRACER trains.

**Key property:** ground truth is pre-computable because the state space fully specifies what "correct" means. This eliminates reward model drift and the need for learned judges on ~85% of checks.

**Relationship between the two ontological layers in this repo:**

| Layer | Purpose | Location |
| ----- | ------- | -------- |
| **Semantic ontology** (batches 01–05) | Broad conceptual graph — 35 node kinds across Computational / Governance / Epistemic / Contextual / Agentic layers. Used for agent prompts, enrichment tagging, cross-layer linking. | `docs/knowledge-agent/`, `python/tracer_kb/graph/nodes_*.py` |
| **Domain Knowledge Graph** (DKG spec) | Focused executable layer — 9 node types with full field specs, multi-language implementations, reasoning traces, binary-testable assumptions, and 24 enforced graph invariants. The ground truth engine reads this layer. | `docs/spec/domain-knowledge-graph-spec.md`, `python/tracer_kb/graph/*_dkg.py` |

These layers are complementary and alignable: DKG `var:` ↔ ontology `Variable`/`Metric`; DKG `eq:` ↔ `Equation`/`Algorithm`; DKG `mod:` ↔ `Model`. The DKG is the production-executable refinement of the semantic ontology's computational layer.

---

## What Exists in *This* Repository Today (Tracer III)

| Area | Status | Location |
| ---- | ------ | -------- |
| **Python package surface** | **Active** | `python/tracer_iii/` — setuptools package `tracer-iii` per root `pyproject.toml` (LLM clients, HTTP, Pydantic, YAML stack per description) |
| **Polyglot math stack catalog** | **Active** | `python/tracer_iii/pure_math_stack/` — registry + orchestration for Julia / Wolfram / Python / Lean / Rust / Go / R / MATLAB / MathML tool routing |
| **Semantic knowledge graph spec (ontology)** | **Active (docs only)** | `docs/knowledge-agent/` — **20 node kinds**, **129 directed edge rows** across four **semantic** layers (batches 01–04). This is the *financial knowledge* schema (computation, governance, epistemics, context); **not** yet implemented as Python graph code |
| **DKG Python schema** | **Active** | `python/tracer_kb/graph/*_dkg.py` — Pydantic v2 models for all 9 DKG node types, 35 edge types, shared sub-models, and 24 graph invariant validators |
| **DKG formal spec** | **Active** | `docs/spec/domain-knowledge-graph-spec.md` — complete formal specification for Graph 1 of 4 |
| **DKG data** | **Active** | `data/graph/dkg_enriched.json` — 1325 variables, 803 equations, 32 domains; all narrative fields currently `ungrounded` (enrichment loop in progress) |
| **DKG enrichment loop** | **Active** | `scripts/dkg_enrich.py` + `python/tracer_kb/enrichment/` — 8-pass LLM+RAG enrichment pipeline with per-node checkpointing, budget caps, NDJSON audit log, atomic staging. Pass 0 (embedding match) via `scripts/dkg_pass0.py`. |
| **RAG pipeline** | **Active** | `scripts/retriever_sidecar.py` (port 8790) + `lancedb/` — FastAPI sidecar wrapping LanceDB vector search + BM25 + Cohere rerank |
| **Go fan-out service** | **Active** | `go/tracer_kb/cmd/dkg_rag/main.go` (port 8788) — HTTP fan-out with token bucket rate limiting; endpoints `/rag/batch`, `/llm/batch` (Anthropic + Gemini + Vertex AI + OpenRouter), `/embed/batch` |
| **TypeScript graph viewer** | **Active** | `graph-viewer/` — d3-force viewer for the legacy finance graph; DKG viewer mode in progress |
| **Rust snapshot builder** | **Active** | `rust/src/bin/dkg_snapshot.rs` — file watcher on `dkg_enriched.staging.json`, builds msgpack snapshot for the viewer |
| **Executable KB (`tracer_kb` procedure layers)** | **Not started** | Described below as target layout (`terms`, `blocks`, `equations`, `procedures`) — scaffold when ready |
| **Constraint graph builder** | **Not started** | Target: KB → evaluable obligation graph; core compile is deterministic—optional LLM/embeddings passes may augment linking (see invariant 4) |
| **Execution / rubric / rendering / stressor engines** | **Not started** | Pipeline stages documented; implementation TBD |

### Running services

| Service | Port | Start command |
| ------- | ---- | ------------- |
| Retriever sidecar (RAG) | 8790 | `uv run python scripts/retriever_sidecar.py --port 8790` |
| Go fan-out (RAG + LLM) | 8788 | `go run go/tracer_kb/cmd/dkg_rag/main.go` |
| Go DKG server (viewer WS) | 8787 | `go run go/tracer_kb/cmd/dkg_server/main.go` |

### Layer clarification — three “four-layer” stories in this repo

1. **Semantic ontology (docs):** *Computational → Governance → Epistemic → Contextual* — `docs/knowledge-agent/README.md`. Use when reasoning about *what* financial objects and relationships mean.
2. **Domain Knowledge Graph (active code):** *var → eq → mod → conv → dom → reg → …* — Pydantic models + enrichment pipeline. The production-executable ground truth layer. See `docs/spec/domain-knowledge-graph-spec.md`.
3. **Executable KB procedure layer (target, not started):** *Terms → Building blocks → Equations → Procedures* — the RLVR procedure library that runs and produces numbers. When built, it maps onto the ontology and is verified against the DKG.

---

## How It Works (The Pipeline)

```text
KB procedures + inputs → Ground truth at every step → Question → Model response → Per-step scoring → Training data
```

**RLVR integrity chain:** Math → constraints → **intent** → **numbers** → rubric → **difficulty** → **capabilities** → **full case** → **test** → **evaluate** → training data. **Ground truth and rubric are never downstream of scenario copy.**

**Compound sequential question principle:** A case is not a single question with a single answer. It is a **sequence of sub-questions** where each answer unlocks the next. The graph topology of the slice *is* the question structure: each FEEDS_INTO hop is one sub-question step; each CONSISTENCY edge is a reconciliation step; each join node is a synthesis question. Every sub-answer is an independent rubric criterion with its own GT value. The model must answer correctly at every step — not just the final one — because each intermediate answer is graded and used as training signal.

### Operational sequence (per test case)

This is the **authoring order** for one evaluable case, once the shared **KB**, **constraint graph**, and **overlays** exist (see platform stages below).

| Step | What happens |
| ---- | ------------ |
| **1. Slice** | Choose the **subgraph** (obligations, procedures, terms) that this case will exercise. |
| **2. Intent** | Freeze **what this case is for**: use case, learning objective, which obligations the slice is meant to probe *as pedagogy*—so **inputs** (step 3) can be chosen **to that purpose**. No narrative; not yet difficulty, capability tags, or final copy. |
| **3. Choose numbers** | Fix or **fabricate inputs** (including boundary / near-miss / contradiction designs via reverse engineering), **consistent with intent**. No narrative yet. |
| **4. Calculate answers + rubric** | **Execute** the procedure(s) → **ground truth** for every step; **rubric** rows are **only** **yes/no** or **value + compare rule**, each **locked to** that GT. |
| **5. Difficulty** | Set **stressors** and load (content + cognitive): how hard it is to discover and satisfy the rubric in natural language. Same GT and rubric **targets**; stressors do not change numeric answers. |
| **6. Capabilities** | Assign **capability tags** and what is **graded**—which skills or obligation surface the case exposes to the runner. Still the same frozen GT and rubric. |
| **7. Generate full case** | **Render / package** the complete scenario (prompt, exhibits, metadata for the runner), respecting visibility (**NEVER_STATED** stays out of text). The prompt is a **compound sequential question**: each sub-question in the sequence is derived from one graph level in the slice. Sub-question N depends on the answer to sub-question N−1; the model must answer them in order. |
| **8. Test** | **QA / harness**: checklist and automated checks—rubric complete, GT precedes copy, units/tolerances, visibility, fixtures run, no drift between package and frozen GT. |
| **9. Evaluate** | Invoke models, **per-step scoring** against the rubric (one criterion per sub-question answer), judge-only slots if any, **training export** (SFT/DPO/GRPO), and **reporting**. |

**1** picks the **slice**; **2** fixes **intent** before inputs are committed. Steps **3–4** are the **maze with the key** (inputs fixed, then GT and rubric—still **before** any scenario copy). **5** fixes **how hard**; **6** fixes **what capability surface** is exercised and scored; **7** materializes the case; **8–9** **test** then **score**.

### Platform stages (shared library — implementation status in this repo)

| # | Stage | Operational step | Status here |
| - | ----- | ---------------- | ----------- |
| 1 | **Build KB** | *Platform* | **Spec:** `docs/knowledge-agent/`; **DKG layer active** (`python/tracer_kb/graph/`); procedure layers (`terms`, `blocks`, `equations`, `procedures`) not started |
| 2 | **Build constraint graph** | *Platform* | **Not started** |
| 3 | **Overlay constraints** | *Platform* | Planned |
| 4 | **Slice** | 1 | Planned |
| 5 | **Intent determination** | 2 | Planned |
| 6 | **Inputs + ground truth execution** | 3 | Planned (`kb/execution/`, fabrication) |
| 7 | **Rubric from GT** | 4 | Planned |
| 8 | **Difficulty** (stressors / load) | 5 | Planned |
| 9 | **Capabilities** (tags / graded surface) | 6 | Planned |
| 10 | **Full case generation** | 7 | Planned |
| 11 | **Test** (QA / harness) | 8 | Planned |
| 12 | **Evaluate** + training export + report | 9 | Partially supported (`tracer_iii` LLM deps); orchestration TBD |

Full **operational** detail is in the table above; platform **#** here is implementation backlog numbering, not the same as operational **steps** 1–9.

---

## Semantic KB Architecture (In Repo) — `docs/knowledge-agent/`

Batches **01–04** define a **queryable conceptual graph** (not the same as the executable constraint graph, but **alignable**):

| Batch | Layer | Node kinds (examples) |
| ----- | ----- | --------------------- |
| 01 | Computational | `Variable`, `Equation`, `Algorithm`, `Metric`, `Model`, `FinancialInstrument`, `Index` |
| 02 | Governance | `RegulatoryBody`, `StandardRule`, `ProvenanceSource` |
| 03 | Epistemic | `DomainAssumption`, `ValidityCondition`, `FailureMode` |
| 04 | Contextual | `Entity`, `Jurisdiction`, `AssetClass`, `MarketRegime`, `CrisisEvent`, `UseCase`, `Observation` |

**129** globally numbered edge rows; many **edge names** repeat across different `(from_kind, to_kind)` triples — validators must use **triples**, not names alone. See batch docs for homonyms (e.g. `CASCADES_TO`, `OPERATES_IN`, `DOCUMENTS`).

**Use for:** documentation, agent prompts, future graph DB schema, linking RLVR scenarios to “says who,” regime assumptions, and observation-level ground truth.

---

## Target Executable KB Architecture — Procedure Layers (not started)

This is the **original four-layer code design**; paths are **targets** once the package exists under the repo (or a submodule).

### Layer 1: Terms (`kb/layers/terms.py`)
Domain vocabulary as types: base type, unit, precision, ranges, **confusion pairs** with context. Enables composition-time type checking (`qualifying_income` vs `gross_income`).

### Layer 2: Building Blocks (`kb/layers/blocks.py`)
Atomic pure functions. **Six** execution strategies: **ALGEBRAIC**, **DISCRETE_BINNING**, **ROOT_FINDER**, **STATIC_LOOKUP**, **DECISION_TREE**, **FUZZY_EXTRACT**. Typed payloads per strategy; validators enforce exactly one matching payload.

### Layer 3: Equations (`kb/layers/equations.py`)
Named compositions of blocks; **no** branching.

### Layer 4: Procedures (`kb/layers/procedures.py`)
Control flow: branches, edge cases, proficiency. **`terms_referenced`**, **`blocks_used`**, **`equations_used`** auto-computed from content — never hand-maintained. Ordering via **`ordering_constraints`** and **`required_computations`**.

### DomainKBItem (`kb/layers/item.py`)
Versioned wrapper; exactly one content field per `item_type`; acquisition metadata (Tier 0–3); validation results.

---

## Target Constraint Graph (`graph/`)

Built **from** the executable KB. The **structural** `GraphBuilder` pass (procedure topology, explicit dependencies, shared-input consistency, term-distinction and error-avoidance nodes derived *only* from typed KB fields) should be **deterministic**: same KB snapshot → same node/edge multiset. **Auxiliary** passes may **not** be fully deterministic—e.g. embedding similarity for suggested cross-links, or LLM-assisted disambiguation when the author leaves intent underspecified. Those augmentations must be **labeled** (provenance / `overlay` / separate edge flavor) so formula-verified obligations stay auditable.

### Node types (8) — planned

| Type | Visibility | Verification |
| ---- | ---------- | ------------ |
| PROCEDURE_STEP | implicit | formula |
| BRANCH_CONDITION | implicit | formula (inferred) |
| EDGE_CASE | implicit | formula |
| THRESHOLD | configurable | formula |
| TERM_DISTINCTION | **never_stated** | formula |
| CROSS_PROCEDURE | **never_stated** | formula |
| COMMON_ERROR_AVOIDANCE | **never_stated** | formula |
| OVERLAY | stated | llm_judge |

**Visibility:** NEVER_STATED constraints must **not** appear in rendered scenarios; the model must satisfy them without being told.

### Edge types (12) — planned

`DEPENDENCY`, `FEEDS_INTO`, `CONSISTENCY`, `SHARED_INPUT`, `ENABLES`, `REQUIRES`, `CONFLICTS`, `OVERRIDES`, `TEMPORAL_BEFORE`, `PROCEDURE_CONTAINS`, `EQUATION_CONTAINS`, `BLOCK_IMPLEMENTS`

*(If you standardize on 11 names, merge or alias one pair for tooling.)*

### GraphBuilder (`graph/builder.py`) — planned phases

1. Procedure steps → nodes + intra-procedure dependencies  
2. Cross-procedure consistency (shared names)  
3. Term distinction nodes (confusion pairs)  
4. Error avoidance nodes (block common errors)  

Output: `ConstraintGraph` (e.g. NetworkX DiGraph).

---

## Slice Algorithms (`graph/slice.py`) — planned

Adapted from TRACER FINAL `tracer_stress` selection stack. The input is a fully-built `ConstraintGraph`; the output is a `SliceBundle` (subgraph of node IDs + edge IDs) handed to **operational step 1**.

### Node roles in selection

| Node type | Selection role |
| --------- | -------------- |
| `PROCEDURE_STEP` | Primary selectable unit; centrality scores computed over these |
| `BRANCH_CONDITION` | Always included when its parent `PROCEDURE_STEP` is selected (implicit pull-through) |
| `EDGE_CASE` | Included selectively — raises D_C; prefer when difficulty target is high |
| `THRESHOLD` | Included when PROCEDURE_STEP depends on it via `REQUIRES`; visibility may be `configurable` |
| `TERM_DISTINCTION` | **Never injected directly** — pulled in by confusion-pair detection pass; always `NEVER_STATED` |
| `CROSS_PROCEDURE` | Pulled in when two selected PROCEDURE_STEPs share inputs across procedures; raises D_C |
| `COMMON_ERROR_AVOIDANCE` | Pulled in whenever a selected block has a known `CommonError`; always `NEVER_STATED` |
| `OVERLAY` | Optional augmentation pass only; `stated` visibility; must be labeled with provenance |

### Edge roles in selection

| Edge type | Selection role |
| --------- | -------------- |
| `DEPENDENCY` | Defines required inclusion: selecting a node pulls in all `DEPENDENCY` predecessors |
| `FEEDS_INTO` | Data-flow edge; use for cascade scoring (blast radius = reachable `FEEDS_INTO` successors) |
| `CONSISTENCY` | Signals shared-input obligations between PROCEDURE_STEPs; raises D_C when both ends selected |
| `SHARED_INPUT` | Triggers `CROSS_PROCEDURE` node creation; always follow for cross-procedure slices |
| `ENABLES` | Optional pull-through: selecting the enabler may include the enabled node at lower weight |
| `REQUIRES` | Hard pull-through: selecting a PROCEDURE_STEP always includes its `REQUIRES` targets |
| `CONFLICTS` | **Minefield signal** — two nodes connected by `CONFLICTS` raise both D_C and stressor load |
| `OVERRIDES` | Ordering constraint; include both ends or neither to preserve rubric integrity |
| `TEMPORAL_BEFORE` | Used to enforce DAG ordering in the slice; blocks cycles in frame selection |
| `PROCEDURE_CONTAINS` | Structural containment; used to group nodes into frames (one procedure = one candidate frame) |
| `EQUATION_CONTAINS` | Sub-frame grouping; EQUATION_CONTAINS edges define equation-level sub-slices |
| `BLOCK_IMPLEMENTS` | Links PROCEDURE_STEP → building block; used to pull in `COMMON_ERROR_AVOIDANCE` nodes |

### Selection strategies

| Strategy | How it maps to Tracer III |
| -------- | ------------------------- |
| `PAGERANK_MAX` | Highest PageRank over the `FEEDS_INTO` + `DEPENDENCY` subgraph; identifies steps that most others depend on |
| `BETWEENNESS_BRIDGE` | PROCEDURE_STEPs on shortest paths between procedure clusters; useful for cross-domain cases |
| `STRUCTURAL_HOLE` | Burt brokerage over `CONSISTENCY` + `SHARED_INPUT` edges; finds steps that broker between otherwise disconnected procedures |
| `MINEFIELD_CLUSTER` | Subgraphs with high `CONFLICTS` edge density; raises compound stressor bonus |
| `TREE_LIKE` | Pure `DEPENDENCY` + `PROCEDURE_CONTAINS` DAG with no `CONFLICTS`; isolated single-procedure cases |
| `DIFFICULTY_EXTREME` | Maximize EDGE_CASE + BRANCH_CONDITION + CONFLICTS node count in slice |
| `DIFFICULTY_GRADIENT` | Sequence of slices ordered by ascending D_C; used for curriculum |
| `MMR_DIVERSITY` | Maximal Marginal Relevance over capability-tag vectors; avoids redundant slices in a battery |
| `DPP_SELECTION` | Determinantal Point Process over constraint-embedding matrix; mathematically guaranteed diversity |
| `CAPABILITY_COVERAGE` | Greedy set cover over `terms_referenced` capability tags; maximizes unique financial skills touched |
| `RUBRIC_ALIGNMENT` | Select nodes whose formula-verification types (algebraic, lookup, root-finder, etc.) match a target rubric parent category |
| `HYBRID_SCORED` | Default composite (weights below) |

### Hybrid scoring weights (default)

```text
coverage         0.30   — fraction of target capability tags covered by slice nodes
difficulty_fit   0.20   — closeness of slice D_C to intent-specified difficulty target
structural       0.20   — PageRank + betweenness + brokerage signal over FEEDS_INTO / CONSISTENCY
conflicts_load   0.15   — count of CONFLICTS edges in slice (minefield signal)
inherent         0.10   — pre-scored procedure/block quality from KB (e.g. Tier 0 validation status)
never_stated_cov 0.05   — coverage of TERM_DISTINCTION + COMMON_ERROR_AVOIDANCE nodes (hidden difficulty)
```

### Constraint scoring within a frame

Once frames (procedure-level subgraphs) are candidate-selected, individual PROCEDURE_STEP nodes are scored:

```text
0.25 × pagerank           (over FEEDS_INTO + DEPENDENCY)
0.20 × betweenness        (shortest paths across all procedure pairs)
0.15 × eigenvector        (recursive centrality; identifies dense dependency cores)
0.15 × katz               (dampened path-count centrality; stable for sparse graphs)
0.15 × brokerage          (Burt structural hole score over CONSISTENCY + SHARED_INPUT)
0.10 × is_root            (True if no incoming DEPENDENCY edges within procedure)
```

### Full orchestration pipeline (`SliceOrchestrator`)

1. **Topology profiles per procedure-frame** — tree-likeness (ratio of DEPENDENCY to all edges), minefield score (CONFLICTS density), edge density  
2. **Advanced metrics** — eigenvector, katz, harmonic centrality; k-core decomposition over FEEDS_INTO graph; motif analysis (feedforward loops via TEMPORAL_BEFORE chains); Burt brokerage over CONSISTENCY/SHARED_INPUT  
3. **Frame scoring** — `select_frames_for_intent`: score each procedure-frame against intent's capability targets and difficulty target  
4. **MMR + UCB** — Maximal Marginal Relevance for battery diversity; Upper Confidence Bound for exploration across underused procedures  
5. **Node selection within frames** — composite score above; pull-through via DEPENDENCY/REQUIRES/BLOCK_IMPLEMENTS  
6. **NEVER_STATED injection** — add TERM_DISTINCTION + COMMON_ERROR_AVOIDANCE nodes post-selection; never surfaced in scenario text  
7. **Validate** — min 2 PROCEDURE_STEP nodes; at least 1 capability tag covered; D_C within intent range; no orphaned BRANCH_CONDITION or EDGE_CASE  
8. **Output `SliceBundle`** — node IDs, edge IDs, topology class, D_C estimate, covered capability tags, selection rationale  

### Subgraph sampling (`generate.constraint_subset_sample` analogue)

```text
Target count:    3–15 PROCEDURE_STEP nodes per slice (vs 25–50 constraints in TRACER FINAL)
Sampling split:  70% topology-aware neighbor growth (follow DEPENDENCY + FEEDS_INTO)
                 30% random injection from underexplored procedures
```

### Difficulty components from slice structure

| Component | Source in graph |
| --------- | --------------- |
| D_C (structural) | Network density × layer depth over selected nodes: conflict edges (×0.40) + cascade chains via FEEDS_INTO (×0.25) + CONSISTENCY clusters (×0.20) + OVERLAY/emergent (×0.15) |
| D_K (capability) | Count of distinct capability-tag families in `terms_referenced` across slice nodes |
| D_S (stressor) | Set in **operational step 5 (Difficulty)**; not computed during slice |

---

## Target File Structure

**Current repo (excerpt):**

```text
Tracer III/
├── pyproject.toml                    # tracer-iii + tracer-kb packages under python/
├── Cargo.toml                        # Rust workspace (dkg_snapshot, bm25_rrf, ...)
├── python/
│   ├── tracer_iii/
│   │   └── pure_math_stack/          # Math lane registry + workflow orchestration
│   └── tracer_kb/
│       ├── graph/                    # DKG Pydantic models (*_dkg.py)
│       ├── enrichment/               # Passes 0–8 + budget/llm/rag/audit/checkpoint
│       │   └── passes/               # pass1_variable_reclassify.py … pass8_clusters_bridges.py
│       ├── retrieval/                # Retriever, BM25, LanceDB wrappers
│       └── pipeline/                 # staging.py (atomic rename)
├── go/tracer_kb/cmd/
│   ├── dkg_rag/                      # Port 8788 — RAG + LLM fan-out service
│   └── dkg_server/                   # Port 8787 — WebSocket viewer server
├── rust/src/bin/
│   ├── dkg_snapshot.rs               # File watcher → msgpack snapshot
│   └── bm25_rrf/                     # BM25 index builder
├── graph-viewer/                     # TypeScript d3-force viewer
├── scripts/
│   ├── dkg_enrich.py                 # Main enrichment orchestrator (passes 1–8)
│   ├── dkg_pass0.py                  # Pass 0 (embedding match, separate CLI)
│   └── retriever_sidecar.py          # Port 8790 — FastAPI RAG sidecar
├── data/graph/
│   ├── dkg_enriched.json             # Live DKG (1325 vars, 803 eqs)
│   ├── dkg_enriched.staging.json     # Enrichment output (promote via staging.py)
│   └── enrichment_checkpoint/        # Per-node .done files for resume
├── lancedb/                          # LanceDB tables (source_extracts, dkg_nodes, …)
├── config/enrichment_budget.toml     # Budget caps + model version pins
├── docs/
│   ├── knowledge-agent/              # Semantic ontology (batches 01–05)
│   └── spec/                         # DKG formal spec + pipeline specs
└── CLAUDE.md                         ← this file
```

**Target `tracer_kb/` procedure layer (not yet started):**

```text
python/tracer_kb/
└── kb/
    ├── layers/
    │   ├── terms.py        # Domain vocabulary + confusion pairs
    │   ├── blocks.py       # Atomic pure functions (6 execution strategies)
    │   ├── equations.py    # Named block compositions
    │   ├── procedures.py   # Control flow + ordered steps
    │   └── item.py         # DomainKBItem versioned wrapper
    ├── validation/
    │   └── formula_safety.py
    └── execution/          # Ground truth engine
```

---

## Design Decisions (Target — Unchanged Intent)

### Formula safety
AST whitelist (`kb/validation/formula_safety.py`): arithmetic, `math.*`, `numpy_financial.*`, `sympy.*`; reject imports, unsafe builtins, bad attribute access.

### Tier 0 introspection
Walk Python financial libs → signatures + test vectors; library as ground truth. Examples may live in `outputs/` as referenced in your workflow. **RustQuant** as spec; Python as implementation; cross-check.

### Embeddings for discovery
Optional embeddings on terms/blocks for confusion pairs and variant groups (cosine similarity heuristics).

### Reverse engineering inputs
Target output + procedure → solve backward (SymPy, bin search, `scipy.optimize`, table invert, SAT on decision trees). Boundary / near-miss / contradiction cases.

### Stressors (16 types)
8 content + 8 cognitive. Apply at **operational step 5 (Difficulty)** only: **after** intent (**step 2**) and **after** the maze (GT + rubric in **steps 3–4**). Capability tags (**step 6**) are separate. Stressors **do not** change ground truth or the rubric’s expected values—only how hard it is to satisfy them in natural language.

---

## Models Summary (Target — ~30 Models)

These Pydantic models live in the **future** `tracer_kb` tree; field counts are design targets, not generated from this repo.

| Model | Fields (target) | Layer file |
| ----- | --------------- | ---------- |
| FinancialType, ConfusionPair | … | terms.py |
| BuildingBlock + payloads | … | blocks.py |
| Equation, EquationStep, … | … | equations.py |
| Procedure, ProcedureStep, branches, edge cases, … | … | procedures.py |
| DomainKBItem, AcquisitionMetadata, ValidationResult | … | item.py |
| ConstraintNode, GraphEdge | … | graph/ |
| TypedParam, TestVector, CommonError, … | … | common.py |

---

## What To Build Next (Priority)

### Immediate — DKG enrichment pipeline completion

1. **Go fan-out LLM Python client** — `python/tracer_kb/enrichment/go_llm_client.py` that POSTs to `/llm/batch` on port 8788. Replaces the sequential `await` loop bottleneck in all passes.
2. **Refactor passes 1–8 to batch mode** — build all prompts for a pass, POST one batch, iterate results. Target: 100 parallel jobs, ~10–20s per pass instead of ~1100s.
3. **Vertex AI backend** — add `callVertex()` to `go/tracer_kb/cmd/dkg_rag/main.go`; prefer over Gemini AI Studio for `google/` models when `VERTEX_AI_API_KEY` is set.
4. **Run passes 1–8 in production** — full DKG enrichment (~$10–50 at Gemini Flash pricing).
5. **DKG viewer DKG mode** — TypeScript `graph-viewer/src/dkg/` rendering enriched nodes with evidence cards and provenance badges.

### After DKG is enriched — RLVR pipeline

1. **Procedure layer scaffold** — `python/tracer_kb/kb/layers/` (terms, blocks, equations, procedures) aligned with the monorepo conventions already in use.
2. **Block registries** — common, capital_markets, lending (Tier 0 introspection from numpy-financial + sympy).
3. **Ground truth execution engine** — procedure + inputs → per-step `ComputedValue`; cross-validate numpy-financial vs SymPy.
4. **Reverse engineering engine** — backward solve for free inputs (SymPy, scipy.optimize, SAT on decision trees).
5. **Rubric generator** — constraint graph slice → criteria (formula vs judge).
6. **Rendering engine** — visibility rules (NEVER_STATED / STATED / IMPLICIT).
7. **Tests** — model round-trips, GraphBuilder golden graphs, formula safety, payload validators.
8. **Ontology bridge** — map `DomainKBItem` / graph nodes to `docs/knowledge-agent` kinds for provenance and epistemic queries.

---

## Coding Conventions (Target + Current)

- **Pydantic v2** for data models; `model_validator(mode='after')` for cross-field rules.  
- **Type hints everywhere** — `str | None`, not bare `Optional`.  
- **UUIDs** for IDs where the spec uses `new_id()` from common.  
- **Enums** for categorical fields — no magic strings for closed sets.  
- **Derived fields** in `model_post_init` / validators — not hand-synced lists.  
- **Formula fields** must pass `validate_formula_safety()` when that module exists.  
- **Provenance** — KB item → source reference → execution trace for every GT value.  

**This repo today:** follow the same style for new `tracer_iii` and future `tracer_kb` code.

---

## Domain Coverage (Pilot Target)

Unchanged: **Lending**, **Capital markets**, **Wealth management**, **Investment banking** — ~50 procedures pilot scale.

---

## Key Invariants

1. **Ground truth is never downstream of content generation.**  
2. **Every formula-verified constraint has a provenance chain** to formula → block → library → reference.  
3. **NEVER_STATED constraints never appear in rendered scenarios.**  
4. **The executable constraint graph is mostly deterministic from the KB:** the **primary** `GraphBuilder` compile (topology and KB-derived obligations) is model-free and reproducible for a fixed KB snapshot. **Supplemental** graph enrichment may use LLMs or embeddings and is **not** fully deterministic—treat it as optional layers with explicit provenance, not as the ground truth for formula verified scoring unless promoted into the KB.  
5. **Common block errors propagate** to all procedures using that block.  
6. **Auto-computed reference lists stay derived** from content on construction.  
7. **Typed payloads match execution strategies** — reject at construction time.  
8. **Every constraint and answer component is judgeable as yes/no or as a value** under a specified rule—no orphan criteria that cannot be verified or compared to GT.

---

## Helper: Math orchestration

For multi-language math routing (Julia, Wolfram, Python, Lean, Rust, Go, R, MATLAB, MathML), use `tracer_iii.pure_math_stack` and the **archimedes** Cursor agent (`.cursor/agents/archimedes.md`). This supports **specification and verification** work; it does not replace the RLVR execution engine.
