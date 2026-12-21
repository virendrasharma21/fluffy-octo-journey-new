# Knowledge Graph Pipeline — Phase Flowchart (A through J)

## Pipeline Flow

```
         ┌─────────────────────────┐
         │  A — S3 download        │
         │  Acquire raw inputs     │
         └────────────┬────────────┘
                      │
                      v
         ┌─────────────────────────┐
         │  B — Document extraction│
         │  OCR + embed → RAG index│
         └────────────┬────────────┘
                      │
    ╔═════════════════╪════════════════════╗
    ║  Round 1        │          bootstrap ║
    ║                 v                    ║
    ║    ┌─────────────────────────┐       ║
    ║    │  F1 — Go parser (basic) │       ║
    ║    │  Python src → IR (no    │       ║
    ║    │  enrichment)            │       ║
    ║    └────────────┬────────────┘       ║
    ║                 │                    ║
    ║                 v                    ║
    ║    ┌─────────────────────────┐       ║
    ║    │  C1 — Vector store      │       ║
    ║    │  chunks + functions     │       ║
    ║    │  tables only            │       ║
    ║    └────────────┬────────────┘       ║
    ║                 │                    ║
    ║                 v                    ║
    ║    ┌─────────────────────────┐       ║
    ║    │  D1 — LLM enrichment    │       ║
    ║    │  First pass: canonical   │       ║
    ║    │  names, types, ranges,  │       ║
    ║    │  constraints, citations │       ║
    ║    └────────────┬────────────┘       ║
    ╚═════════════════╪════════════════════╝
                      │
    ╔═════════════════╪════════════════════╗
    ║  Round 2        │               full ║
    ║                 v                    ║
    ║    ┌─────────────────────────┐       ║
    ║    │  F2 — Go parser (w/ D1) │       ║
    ║    │  Re-parse with D1's     │       ║
    ║    │  enrichment bridge      │       ║
    ║    └────────────┬────────────┘       ║
    ║                 │                    ║
    ║                 v                    ║
    ║    ┌─────────────────────────┐       ║
    ║    │  C2 — Vector store      │       ║
    ║    │  All 4 tables: chunks,  │       ║
    ║    │  functions, variables,  │       ║
    ║    │  params                 │       ║
    ║    └────────────┬────────────┘       ║
    ║                 │                    ║
    ║                 v                    ║
    ║    ┌─────────────────────────┐       ║
    ║    │  D2 — LLM enrichment    │       ║
    ║    │  Re-enrich with richer  │       ║
    ║    │  vector store → better  │       ║
    ║    │  RAG retrieval          │       ║
    ║    └────────────┬────────────┘       ║
    ╚═════════════════╪════════════════════╝
                      │
    ╔═════════════════╪════════════════════╗
    ║  Round 3        │          converged ║
    ║                 v                    ║
    ║    ┌─────────────────────────┐       ║
    ║    │  F3 — Go parser (w/ D2) │       ║
    ║    │  Re-parse with D2's     │       ║
    ║    │  improved enrichment    │       ║
    ║    └────────────┬────────────┘       ║
    ║                 │                    ║
    ║                 v                    ║
    ║    ┌─────────────────────────┐       ║
    ║    │  C3 — Vector store      │       ║
    ║    │  Final rebuild with     │       ║
    ║    │  D2's enrichment        │       ║
    ║    └────────────┬────────────┘       ║
    ║                 │                    ║
    ║                 v                    ║
    ║    ┌─────────────────────────┐       ║
    ║    │  D3 — LLM enrichment    │       ║
    ║    │  Final converged        │       ║
    ║    │  enrichment quality     │       ║
    ║    └────────────┬────────────┘       ║
    ╚═════════════════╪════════════════════╝
                      │
         ┌────────────┴────────────┐
         │  E — Ghost protocol     │
         │  Discover NEVER_STATED  │
         │  hidden constraints     │
         └────────────┬────────────┘
                      │
                      v
         ┌─────────────────────────┐
         │  G — Constraint graph   │
         │  8 node types, 12 edge  │
         │  types from IR + enrich │
         └────────────┬────────────┘
                      │
                      v
         ┌─────────────────────────┐
         │  H — Rust graph analysis│
         │  9 centrality algos,    │
         │  D_C scores, orbits     │
         └────────────┬────────────┘
                      │
                      v
         ┌─────────────────────────┐
         │  I — Artifact assembly  │
         │  Merge F+G+H → 4 JSONs │
         │  Copy to viewer public/ │
         └────────────┬────────────┘
                      │
                      v
         ┌─────────────────────────┐
         │  J — TypeScript viewer  │
         │  d3-force graph →       │
         │  index.html             │
         └─────────────────────────┘
```

### Why three rounds?

The F-C-D loop has a **bootstrap dependency** — each phase improves the next:

| Round | F (Go parser) | C (vector store) | D (Claude enrichment) |
|-------|---------------|-------------------|-----------------------|
| **1** | Parses Python source with **no enrichment** — produces basic IR | Builds **chunks + functions** tables only (no variables/params because D hasn't run yet) | First enrichment pass with **partial** vector store — produces canonical names, types, ranges, constraints |
| **2** | Re-parses with **D1's enrichment bridge** — IR now contains enrichment metadata | Rebuilds **all 4 tables** (chunks, functions, variables, params) using D1's output | Re-enriches with **full** vector store — better RAG retrieval, improved results |
| **3** | Re-parses with **D2's improved enrichment** — IR converges to final quality | Final rebuild with **D2's improved enrichment** | Final enrichment pass — **converged** quality, no further improvement expected |

---

## Phase Details

### Phase A — Raw Inputs (S3 Download)

> **Essence:** Acquires the two raw materials everything else is built from — the **Python source file** containing 813 financial equations, and the **textbook PDF checkpoints** that ground enrichment in authoritative references. Without Phase A there is nothing to parse, nothing to embed, and nothing to enrich. Its contribution to the final viewer: every node and every edge ultimately traces back to these two inputs.

```
                +-----------+
                |   AWS S3  |
                +-----------+
                      |
          aws s3 sync (incremental)
                      |
                      v
  +-------------------------------------------+
  |  Phase A                                  |
  |  - Download RAG checkpoints from S3       |  |
  +-------------------------------------------+
                      |
           +----------+----------+
           |                     |
           v                     v
  data/rag_checkpoints/    financial_functions.py
  (*.json checkpoint        (Python source: 813
   files from S3)            financial equations)
```

- **Determinism:** deterministic (byte-level copy)
- **Requires:** AWS CLI configured
- **Creates:** `data/rag_checkpoints/`, verifies `financial_functions.py`

---

### Phase B — Document Extraction & RAG Index

> **Essence:** Turns raw textbook PDFs into a **searchable knowledge base** — OCR-extracted text chunks, each carrying a 4096-dim embedding vector. This is the **evidence layer**: when later phases need to ground a claim ("what does 'risk-free rate' mean?"), they search the RAG index B produced. Its contribution to the final viewer: every citation badge, textbook quote, and grounding score displayed on an equation's detail panel originates from this index.

```
  data/rag_checkpoints/
           |
           v
  +-------------------------------------------+
  |  Phase B                                  |
  |  B1: extract_documents.py                 |
  |      - Gemini vision OCR on PDFs          |
  |      - Yields text blocks (async gen)     |
  |  B2: build_rag.py                         |
  |      - Collects blocks, chunks them       |
  |      - Embeds with Qwen3-8B (4096-dim)    |
  |      - Saves to JSON with embeddings      |
  +-------------------------------------------+
           |
           v
     rag_index.json
     (all document chunks
      with embeddings)
```

- **Determinism:** near-deterministic (Gemini seed:42 + Qwen3 seed:42, but GPU non-determinism)
- **Requires:** Phase A, `OPENROUTER_API_KEY`, `GOOGLE_GEMINI_API_KEY`
- **Creates:** `rag_index.json`

---

### Phase C — Vector Store & Retrieval Infrastructure

> **Essence:** Builds the **retrieval engine** — a persistent LanceDB vector database that lets any downstream phase ask "find me the most relevant chunks/equations/variables for this query" and get ranked results in milliseconds. Phase C is the **bridge between raw data and intelligent lookup**. Without it, Phases D and E would have no way to find relevant textbook passages or related equations. Its contribution to the final viewer: the functions, variables, and params tables power the viewer's search, filtering, and cross-reference features.

```
  rag_index.json (Phase B)
  finance_graph_ir.json (Phase F)
  variable_enrichment_with_rag.json (Phase D, optional)
           |
           v
  +-------------------------------------------+
  |  Phase C                                  |
  |  build_vector_store.py                    |
  |                                           |
  |  Data tables (with Qwen3 embeddings):     |
  |   - chunks     (from rag_index.json)      |
  |   - functions  (from IR, ~813 eqs)        |
  |   - variables  (from Phase D, optional)   |
  |   - params     (from Phase D, optional)   |
  |                                           |
  |  Scaffold tables (empty, filled later):   |
  |   - ghost_nodes        (Phase E)          |
  |   - citations          (Phase E)          |
  |   - panel_content      (Phase E)          |
  |   - grounding_qa       (Phase E)          |
  |   - cross_validation   (Phase E)          |
  |   - source_extracts    (Phase E)          |
  |   - golden_vectors     (future)           |
  |   - novel_equations    (future)           |
  +-------------------------------------------+
           |
           v
       lancedb/
       (14+ LanceDB tables,
        PyArrow columnar format)
```

- **Determinism:** near-deterministic (embedding API only non-determinism source)
- **Requires:** Phase B (`rag_index.json`), Phase F (`finance_graph_ir.json`)
- **Creates:** `lancedb/` directory

---

### Phase D — Variable Enrichment (LLM + RAG)

> **Essence:** Transforms raw parameter names from Python docstrings into a **structured, grounded variable universe**. Before D, a parameter is just `rate` with a one-line docstring. After D, it has canonical names (`risk_free_rate`, `rf`, `r_f`), an economic type (`rate`), valid ranges, confusion pairs (`is_not`), implicit constraints, and textbook citations. D also deduplicates variables across all 813 equations and builds the `variable_dag` (which equation feeds which). Its contribution to the final viewer: the "Context" tab, "Constraints" tab, "Edge Cases" tab, parameter tooltips with canonical names and economic types, and the variable-mode graph all depend on D's enrichment.

```
  finance_graph_ir.json (Phase F)
  rag_index.json (Phase B)
  lancedb/ (Phase C)
           |
           v
  +-------------------------------------------+
  |  Phase D                                  |
  |                                           |
  |  D0: embed_queries.py                     |
  |      - Pre-compute query embeddings       |
  |      --> batch_queries.json               |
  |                                           |
  |  D1: Go enrich (go run ./cmd/enrich)      |
  |      - Groups 813 eqs by domain/subdomain |
  |      - 5 concurrent workers per batch     |
  |      - RAG cosine search for context      |
  |      - Claude (temp=0) produces:          |
  |        * function_context                 |
  |        * per-param: precise_description,  |
  |          canonical_names, source_type,    |
  |          economic_type, is_not,           |
  |          valid_range, edge_range,         |
  |          invalid_conditions               |
  |        * implicit_constraints             |
  |        * edge_case_behavior               |
  |      - Deduplicates variables by canon    |
  |        name, builds variable_dag          |
  |      --> variable_enrichment.json         |
  |                                           |
  |  D2: enrich_cases_with_rag.py             |
  |      - Queries LanceDB via retriever      |
  |        sidecar (port 8790) for textbook   |
  |        citations per equation & variable  |
  |      - Injects "Reference Materials"      |
  |      --> variable_enrichment_with_rag.json|
  +-------------------------------------------+
           |
           v
  variable_enrichment_with_rag.json
  (813 enriched functions + deduplicated
   variable universe + DAG + citations)
```

- **Determinism:** near-deterministic (Claude temp=0, seed:42)
- **Requires:** Phase F (IR), Phase B (rag_index), Phase C (lancedb), retriever sidecar (port 8790), Go RAG fan-out (port 8788)
- **Creates:** `batch_queries.json`, `variable_enrichment.json`, `variable_enrichment_with_rag.json`

---

### Phase E — Ghost Protocol (Hidden Constraint Discovery)

> **Essence:** Discovers **knowledge that is true about the domain but never explicitly stated in the source code**. These become `NEVER_STATED` nodes in the constraint graph — the model must satisfy them without being told they exist. Phase E finds five kinds of hidden knowledge: term distinctions (same name, different meaning), branch conditions (regime logic), ghost concepts (textbook ideas missing from the corpus), implicit constraints (mathematical invariants), and confusion traps (`is_not` disambiguation). This is what makes TRACER's training data harder than simple Q&A. Its contribution to the final viewer: ghost nodes appear as dashed-border satellite nodes around equations, and ghost edges show hidden dependency relationships that wouldn't be visible from code alone.

```
  variable_enrichment_with_rag.json (Phase D)
  lancedb/ (Phase C)
           |
           v
  +-------------------------------------------------------+
  |  Phase E                                              |
  |                                                       |
  |  Stage 1: ghost_protocol.py (6 passes)                |
  |   Pass 1: Citation Grounding                          |
  |     - Embed params, retrieve top-3 RAG chunks         |
  |     - Attach citations (cosine sim > 0.6)             |
  |   Pass 2: Ghost Node Discovery                        |
  |     - Claude identifies implied but absent concepts    |
  |   Pass 3: Term Disambiguation                         |
  |     - Cluster top-20 collision params by meaning       |
  |   Pass 4: QA Grounding Score                          |
  |     - Cosine score per param vs best RAG chunk         |
  |   Pass 5: Regime Activation Graph                     |
  |     - Extract conditional activations + regime rules   |
  |   Pass 6: LLM-Perfected Panel Content                 |
  |     - Grounded definitions, use cases, common errors   |
  |                                                       |
  |  Stage 2: Standalone ghost passes (5 scripts)         |
  |   ghost_pass1: TERM_DISTINCTION nodes                 |
  |     - Params with name collisions across 10+ funcs    |
  |   ghost_pass2: BRANCH_CONDITION nodes                 |
  |     - Parse if/elif from 803 function implementations |
  |   ghost_pass3: GHOST_CONCEPT nodes                    |
  |     - Textbook concepts absent from equation corpus   |
  |   ghost_pass4: CONSTRAINT nodes                       |
  |     - ~2851 implicit constraints, clustered (cos>0.85)|
  |   ghost_pass5: CONFUSION_TRAP nodes                   |
  |     - is_not fields (8700+ entries), grouped/canonical|
  |                                                       |
  |  Stage 3: ghost_merge.py                              |
  |   - Deduplicates on ghost_id (later pass wins)        |
  |   - Unifies edges list, annotates source pass         |
  |   - Extends finance_graph_ir.json with ghost nodes    |
  +-------------------------------------------------------+
           |
           v
  ghost_nodes.json (merged ghost nodes)
  + ghost keys injected into finance_graph_ir.json
```

- **Determinism:** near-deterministic (Claude temp=0, Qwen3 seed:42; ordering & hash-seed caveats)
- **Requires:** Phase D (enrichment), Phase C (lancedb), retriever sidecar (port 8790)
- **Creates:** `ghost_pass{1-5}.json`, `ghost_nodes.json`; extends `finance_graph_ir.json`

---

### Phase F — Graph IR Generation (Go Parser)

> **Essence:** Produces the **Intermediate Representation (IR)** — the single JSON file that defines the graph's topology. The Go parser reads the Python source and extracts every equation as a node, every data-flow dependency as an edge (FEEDS_INTO, SHARED_INPUT, USES_PARAMETER, DEPENDENCY), and every computation step. This is the **skeleton** of the entire knowledge graph. When run in enriched mode (after Phase D), it fuses enrichment metadata into the IR, making the skeleton richer with each convergence round. Its contribution to the final viewer: the IR is the primary data source — every circle (equation node), every line (edge), every parameter label, and every domain grouping in the viewer's main graph comes directly from `finance_graph_ir.json`.

```
   - Verify financial_functions.py exists (in S3 or locally), get the file 
   - variable_enrichment_with_rag.json (Phase D, optional)
           |
           v
  +-------------------------------------------+
  |  Phase F                                  |
  |                                           |
  |  1. Build Go binary (if needed)           |
  |     go build -o financegraph              |
  |                                           |
  |  Basic mode (no enrichment available):    |
  |    financegraph -in src.py -out ir.json   |
  |    - Parses Python functions              |
  |    - Extracts params, formulas, edges,    |
  |      computation_steps, docstrings        |
  |                                           |
  |  Enriched mode (Phase D available):       |
  |    1. Enrichment bridge                   |
  |       enrichment_with_rag.json            |
  |         --> enriched_graph.json           |
  |    2. financegraph -in src.py             |
  |         -enriched enriched_graph.json     |
  |         -out ir.json                      |
  |       - Merges enrichment into IR         |
  |                                           |
  |  Go parser extracts:                      |
  |   - Each Python func --> equation node    |
  |   - Output-as-input links --> FEEDS_INTO  |
  |   - Shared param names --> SHARED_INPUT   |
  |   - Param usage --> USES_PARAMETER        |
  |   - if/elif/else --> BRANCH_CONDITION     |
  |   - Func calls --> DEPENDENCY             |
  +-------------------------------------------+
           |
           v
  finance_graph_ir.json
  (813 equations with params, formulas,
   edges, computation_steps, enrichment)
  +
  enriched_graph.json (if enrichment available)
```

- **Determinism:** deterministic
- **Requires:** Phase A (`financial_functions.py`), Go toolchain; optionally Phase D
- **Creates:** `finance_graph_ir.json`, optionally `enriched_graph.json`

---

### Phase G — Constraint Graph Construction (Go Builder)

> **Essence:** Transforms human-readable enrichment into a **machine-traversable constraint graph** with typed nodes and edges. Where the IR (Phase F) says "this equation exists and feeds into that one," Phase G says "this equation has a threshold at `rate > 0`, an edge case when `maturity = 0`, a term distinction where `spread` means something different in fixed income vs derivatives, and a common error where users confuse annual vs periodic rates." G produces the 8 node types and 12 edge types that encode **what must be true** for a correct answer — the constraint space that the future slicer will sample from. Its contribution to the final viewer: the colored satellite nodes (orange edge cases, amber thresholds, purple overlays, green branch conditions, blue term distinctions, cyan cross-procedure nodes) and constraint edges (REQUIRES, CONFLICTS, CONSISTENCY) all come from `constraint_graph_ir.json`.

```
  finance_graph_ir.json (Phase F+E)
  variable_enrichment_with_rag.json (Phase D)
           |
           v
  +-------------------------------------------+
  |  Phase G   (5 passes)                     |
  |                                           |
  |  Pass 1: PROCEDURE_STEP nodes             |
  |    - One node per equation (813)          |
  |                                           |
  |  Pass 2: Re-emit IR edges                 |
  |    - FEEDS_INTO, SHARED_INPUT,            |
  |      USES_PARAMETER from Phase F          |
  |                                           |
  |  Pass 3: Enrichment-derived nodes/edges   |
  |    - BRANCH_CONDITION (code if/elif)      |
  |    - EDGE_CASE (boundary behaviors)       |
  |    - THRESHOLD (valid_range min/max)      |
  |    - COMMON_ERROR_AVOIDANCE (known traps) |
  |    - OVERLAY (conventions/scope)          |
  |    - DEPENDENCY, TEMPORAL_BEFORE,         |
  |      CONFLICTS, CONSISTENCY edges         |
  |                                           |
  |  Pass 4: TERM_DISTINCTION nodes           |
  |    - Same param_key, 2+ canonical_names   |
  |                                           |
  |  Pass 5: CROSS_PROCEDURE nodes            |
  |    - Same param in 2+ domains, different  |
  |      canonical names                      |
  +-------------------------------------------+
           |
           v
  constraint_graph_ir.json
  (8 node types, 12 edge types,
   visibility rules, D_C weights)
```

**Node types produced:**

| Node Type | Visibility | D_C Weight |
|-----------|------------|------------|
| PROCEDURE_STEP | implicit | 0.5 |
| BRANCH_CONDITION | implicit | 0.3 |
| EDGE_CASE | implicit | 0.4 |
| THRESHOLD | configurable | 0.3 |
| TERM_DISTINCTION | never_stated | 0.6 |
| CROSS_PROCEDURE | never_stated | 0.7 |
| COMMON_ERROR_AVOIDANCE | never_stated | 0.5 |
| OVERLAY | stated | 0.2 |

**Edge types produced:** FEEDS_INTO, SHARED_INPUT, USES_PARAMETER, DEPENDENCY, CONSISTENCY, ENABLES, REQUIRES, CONFLICTS, TEMPORAL_BEFORE, EQUATION_CONTAINS, BLOCK_IMPLEMENTS, OVERRIDES

- **Determinism:** deterministic
- **Requires:** Phase F (IR), Phase D (enrichment), Go toolchain
- **Creates:** `constraint_graph_ir.json`

---

### Phase H — Rust Graph Analysis

> **Essence:** Answers the question **"which equations matter most, and why?"** by running 9 centrality algorithms and structural analysis over the graph topology. PageRank reveals the most-depended-on equations; betweenness finds bridge nodes between domains; Burt brokerage identifies equations that broker between disconnected clusters; k-core decomposition exposes the dense cores; and D_C scores quantify per-node difficulty. These scores are what the future slicer will use to decide which equations to include in a test case and how hard that case will be. Its contribution to the final viewer: the highlight dropdown (select an algorithm, top-N nodes glow), orbit badges, SCC grouping, D_C difficulty column, ranked top-32 sidebar lists, and collision count badges all come from `finance_graph_analyzed.json`.

```
  finance_graph_ir.json (Phase F+E)
  variable_enrichment_with_rag.json (Phase D, optional)
           |
           v
  +-------------------------------------------+
  |  Phase H                                  |
  |                                           |
  |  9 centrality algorithms:                 |
  |   - PageRank                              |
  |   - Katz centrality                       |
  |   - Betweenness (undirected)              |
  |   - Eigenvector centrality                |
  |   - Harmonic centrality                   |
  |   - k-core decomposition                  |
  |   - Burt structural-hole brokerage        |
  |   - In-degree / Out-degree                |
  |                                           |
  |  Structural analysis:                     |
  |   - SCC orbits (Tarjan's algorithm)       |
  |   - D_C difficulty score per node         |
  |   - Weakly connected components           |
  |   - Shared param collision counts         |
  |                                           |
  |  Enrichment overlay (if Phase D exists):  |
  |   - function_contexts                     |
  |   - implicit_constraints_by_func          |
  |   - edge_case_behavior_by_func            |
  |   - param metadata (canonical, economic)  |
  |   - variable_candidates                   |
  |   - Ranked top-32 lists                   |
  +-------------------------------------------+
           |
           v
  finance_graph_analyzed.json
  (IR + per-function centrality scores,
   orbits, D_C, ranked lists, enrichment)
```

- **Determinism:** deterministic (pure math on graph topology)
- **Requires:** Phase F (IR), Rust/Cargo toolchain; optionally Phase D
- **Creates:** `finance_graph_analyzed.json`

---

### Phase I — Artifact Assembly

> **Essence:** The **final merge and delivery** step. Phases F, G, and H each produce one JSON from their own perspective. Phase I merges them into a unified `tracer_kb_graph_full.json` (the master artifact with everything), extracts a variable-centric view (`tracer_kb_variable_graph.json`), and physically copies all 4 JSON files into `graph-viewer/public/` where the viewer can fetch them. Without Phase I, the viewer would have no data to render. Its contribution to the final viewer: Phase I is the direct supplier — the 4 JSON files it places in `public/` are exactly what the viewer's `fetch()` calls load at runtime.

```
  finance_graph_ir.json (Phase F)
  finance_graph_analyzed.json (Phase H)
  constraint_graph_ir.json (Phase G)
           |
           v
  +-------------------------------------------+
  |  Phase I                                  |
  |                                           |
  |  I1: build_graph_export.py                |
  |    - Merges IR + analyzed + constraint    |
  |      graph into one unified JSON          |
  |    --> tracer_kb_graph_full.json          |
  |                                           |
  |  I2: build_variable_graph.py              |
  |    - Extracts variable-centric view       |
  |    - Canonical variables as primary nodes |
  |    - eq<->var bindings as edges           |
  |    --> tracer_kb_variable_graph.json      |
  |                                           |
  |  I3: Copy to graph-viewer/public/         |
  |    finance_graph_ir.json                  |
  |    finance_graph_analyzed.json            |
  |    constraint_graph_ir.json               |
  |    tracer_kb_variable_graph.json          |
  +-------------------------------------------+
           |
           v
  graph-viewer/public/
  (4 JSON files ready for the viewer)
```

- **Determinism:** deterministic (read, merge, copy)
- **Requires:** Phases F, G, H
- **Creates:** `tracer_kb_graph_full.json`, `tracer_kb_variable_graph.json`, copies 4 JSONs to `graph-viewer/public/`

---

### Phase J — TypeScript Viewer

> **Essence:** Renders everything into an **interactive, explorable graph visualization** — the `index.html` that is the final product. A d3-force layout where 813 equations are circles connected by typed edges; clicking an equation reveals its parameters, enrichment, constraints, edge cases, centrality scores, and textbook citations. The viewer has two modes: equation graph (relationships between functions) and variable graph (canonical variables with equation bindings). It is the human interface to the entire knowledge graph — the place where a user can visually explore, search, select equations into stacks, and export them as markdown for the RLVR pipeline.

```
  graph-viewer/public/*.json (Phase I)
           |
           v
  +-------------------------------------------+
  |  Phase J                                  |
  |                                           |
  |  npm install (if no node_modules/)        |
  |                                           |
  |  Dev mode (serve command):                |
  |    npm run dev --> http://localhost:5179/  |
  |                                           |
  |  Static mode (serve --build):             |
  |    npm run build --> dist/                 |
  |    Copy index.html + assets/ to output    |
  |    npm run preview --> serve static files  |
  +-------------------------------------------+
           |
           v
  Interactive d3-force graph viewer
  (equations, params, constraint nodes,
   centrality highlights, variable mode)
```

- **Determinism:** deterministic
- **Requires:** Phase I (JSONs in `graph-viewer/public/`), Node.js/npm
- **Creates:** `dist/` (static HTML + assets)

---

## CLI Commands

### `build` — Run Pipeline

```
orchestrate_knowledge_graph.py build
  |
  +-- (no flags)       --> full pipeline: A -> convergence rounds -> E -> G -> H -> I
  +-- --phase F        --> single phase F only
  +-- --from-phase G   --> G -> H -> I (from a phase onward)
```

### `serve` — Start Viewer

```
orchestrate_knowledge_graph.py serve
  |
  +-- (no flags)   --> npm run dev (hot-reload on port 5179)
  +-- --build      --> npm run build (static HTML) then npm run preview
  +-- --port 3000  --> override port
```

### `search` — Find Equations

```
orchestrate_knowledge_graph.py search "black scholes"
  |
  v
  Load finance_graph_ir.json + finance_graph_analyzed.json
  |
  v
  Score equations by: exact match (100) > func_name substring (40) >
    human_name (30) > domain (10) > sub_domain (10) > formula (5) >
    description (5) > word hits (8/5)
  |
  v
  Print top-25 ranked results (func_name, human_name, domain, PageRank)
```

### `list` — List Equations

```
orchestrate_knowledge_graph.py list --domain equity_valuation --limit 50
  |
  v
  Load IR + analyzed data
  |
  v
  Filter by domain / sub_domain, print with PageRank scores
```

### `select` — Build Equation Stacks

```
orchestrate_knowledge_graph.py select func1 func2 func3 --stack 0
  |
  v
  Load IR, add func_names to stack[0]
  |
  v
  Save stacks to --stacks-file (JSON array of arrays)
```

### `merge` — Export Stacked Markdown

```
orchestrate_knowledge_graph.py merge --stacks-file stacks.json --output out.md
  |
  v
  Load stacks.json (array of func_name arrays)
  |
  v
  For each layer (stack):
    Topological sort via FEEDS_INTO (Kahn's algorithm)
    |
    v
    Render: human_name, func_name, formula, return, description
  |
  v
  Merged execution order across all layers (topo-sorted union)
  |
  v
  Write markdown to --output (or config default)
```

---

## Full End-to-End Flow (build + search + select + merge)

```
 1. build
    A --> B --> F1 --> C1 --> D1 --> F2 --> C2 --> D2 --> F3 --> C3 --> D3
      --> E (ghost protocol) --> G (constraint graph) --> H (Rust analysis)
      --> I (assembly)

 2. serve --build
    I (JSONs in public/) --> J (npm build --> static HTML)

 3. list / search
    Load IR + analyzed --> filter/rank --> print equations

 4. select
    Choose equations --> add to stacks --> save stacks.json

 5. merge
    Load stacks.json --> topo-sort per layer --> render markdown
    --> output feeds full_evaluation_package.json process
```

---

## Services Required During Build

| Service | Port | Started For | Purpose |
|---------|------|-------------|---------|
| Retriever sidecar | 8790 | Phases C, D, E | LanceDB vector search + BM25 + Cohere rerank |
| Go RAG fan-out | 8788 | Phase D | HTTP fan-out with rate limiting (Anthropic, Gemini, Vertex AI, OpenRouter) |

---

## Determinism Summary

| Phase | Deterministic? | Non-determinism source |
|-------|---------------|----------------------|
| A | Yes | - |
| B | Near | Gemini OCR (GPU), Qwen3 embeddings (GPU) |
| C | Near | Qwen3 embeddings (GPU) |
| D | Near | Claude (temp=0, best-effort), Qwen3 embeddings |
| E | Near | Claude, Qwen3 embeddings, thread ordering, hash seed |
| F | Yes | - |
| G | Yes | - |
| H | Yes | - |
| I | Yes | - |
| J | Yes | - |
