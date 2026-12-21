# How Financial Equations and RAG Documents Are Combined

> **Date:** 2026-04-20
>
> **Method:** Independent source code trace across Go, Python, and Rust modules, cross-referenced against `graph_pipeline_report_combined.md`
>
> **Scope:** Traces every combination point between the two primary data streams: financial equations (813 functions from `financial_functions_03-04-2026_1__4_.py`) and RAG source documents (16 textbooks from S3, 1.81 GB)

---

## Executive Summary

The two data streams have a **strictly one-directional relationship**: documents enrich equations, never the reverse. The RAG documents provide grounding context so an LLM can produce richer structured metadata on the existing 813 equations. That metadata then creates new constraint-layer topology in Phase G (for RLVR slicing), but the core equation-level graph analyzed by Phase H remains purely derived from the Python source file.

| Question | Answer |
|----------|--------|
| Do they enrich each other? | **No.** One-directional: documents → equations only |
| Do documents enrich functions? | **Yes.** RAG passages ground LLM-generated descriptions, constraints, confusion pairs |
| Do documents add more equations? | **No.** Ghost concepts are a separate node type, not equations. The 813 count never changes |
| How are they combined in Phase H? | **Metadata overlay only.** Enrichment data is passed through; graph topology and all centrality scores come exclusively from the .py file |

---

## Complete Data Flow Diagram

```
financial_functions.py              S3 RAG textbooks
(813 equations)                     (16 PDFs, 1.81 GB)
       |                                   |
       v                                   v
   Phase F                             Phase B
   Go parser                           OCR + chunk + embed
       |                                   |
       v                                   v
  finance_graph_ir.json               rag_index.json
  (graph topology:                    (200K chunks with
   813 nodes, FEEDS_INTO              4096-dim embeddings)
   + SHARED_INPUT edges)                   |
       |                                   |
       +----------> Phase D <--------------+
       |       Go enrichment uses BOTH:
       |       - IR tells it WHAT to enrich (813 equations)
       |       - RAG tells it HOW to ground descriptions
       |            |
       |            v
       |     variable_enrichment_with_rag.json
       |     (structured LLM output grounded in textbooks)
       |            |
       |            v
       |       Phase E: Ghost Protocol
       |       (more RAG queries for grounding/gaps)
       |            |
       |            v
       +------> Phase G: Constraint Graph Builder
       |       IR topology + enrichment fields
       |       -> NEW node types + edge types
       |       (this is where enrichment CHANGES topology)
       |            |
       |            v
       |     constraint_graph_ir.json (for viewer + RLVR slicer)
       |
       +------> Phase H: Rust Analyzer
                IR topology ONLY -> centrality scores
                enrichment = metadata overlay (no topology change)
                     |
                     v
              finance_graph_analyzed.json
```

---

## Q1: Do the Two Data Streams Enrich Each Other?

**No. The flow is strictly one-directional: documents enrich equations. Never the reverse.**

### Evidence

**`build_rag.py` has zero references to equation data.** The script imports `process_pdf` from `extract_documents` and `Chunker` from `tracer_kb.retrieval.chunker`. There are no references to `finance_graph_ir.json`, equations, or enrichment data anywhere in the file. It is a pure PDF-to-chunks pipeline: PDFs in, embedded chunks out to `rag_index.json`.

**`build_vector_store.py` creates separate LanceDB tables from the two streams.** The tables are independent and do not cross-pollinate:
- `build_chunks()` reads `rag_index.json` only -- no equation data flows in
- `build_functions()` reads `finance_graph_ir.json` and enrichment -- no raw chunk data flows in
- `build_variables()` reads enrichment only
- `build_params()` reads enrichment only

**The Retriever's `graph_search` is a stub.** There is an architectural hook in `retriever.py` where equations would expand document retrieval via NetworkX, but the edge-building code at line 114 is literally `pass` -- it is unimplemented. In practice, `graph_search` falls back to basic `hybrid_search`.

---

## Q2: Do the Documents Enrich the Functions?

**Yes. This is the primary combination mechanism.**

### How It Works

The Go enrichment pipeline (`go/tracer_kb/internal/enrich/`) performs the combination:

1. **Loads the equation IR** (`runner.go` line 111: `LoadIR(cfg.IRPath)`) -- this tells the enrichment pipeline *what* to enrich
2. **Loads the RAG index** (`runner.go` line 120: `ragIndex.Search(queryEmb, cfg.TopK)`) -- this provides textbook grounding
3. **Per batch**: retrieves the top-K most relevant textbook passages by cosine similarity over the RAG chunk embeddings
4. **Injects passages into LLM prompt** (`prompts.go` lines 54-96): formatted as `[Source: <textbook name>, pp. <pages>]\n<chunk text>` under the heading `## Relevant textbook passages:`
5. **The LLM produces structured fields** for each equation, grounded in the retrieved passages

### What Fields Get Populated from RAG

| Field | RAG Influence | Source Evidence |
|-------|--------------|-----------------|
| `function_context` | Directly grounded in textbook definitions | System prompt: "one-sentence description grounded in textbook definitions" |
| `precise_description` (per-param) | Explicitly told to reference textbook definitions | System prompt: "2-3 sentences referencing textbook definitions from the retrieved passages" |
| `canonical_names` (per-param) | Grounded in Hull/Fabozzi/CFA terminology | System prompt: "standard CFA/Hull/Fabozzi terms" |
| `is_not` (per-param) | Domain confusion pairs grounded in textbook knowledge | System prompt: "top 3-5 plausible confusions" |
| `implicit_constraints` | Grounded in both textbook + code analysis | System prompt: "Use the retrieved textbook passages to GROUND your descriptions" |
| `edge_case_behavior` | Grounded in both textbook + code analysis | Same grounding instruction |
| `valid_range` / `edge_range` | Primarily LLM reasoning from code, RAG provides context | Ranges derived from implementation but informed by domain knowledge |
| `economic_type` / `source_type` | Primarily LLM classification | Categories from domain knowledge |

**Important:** All fields are LLM-generated. There is no programmatic extraction of specific textbook passages into specific fields. The LLM synthesizes from both the Python implementation code and the RAG passages simultaneously.

### The RLVR Case Enrichment Path

A separate Python script (`scripts/enrich_cases_with_rag.py`) also combines documents and equations for RLVR test cases:
- `_enrich_equation` queries RAG for `"{human_name} formula calculation definition financial"` per equation
- `_enrich_variable` queries RAG for `"{var_name} definition meaning finance"` per variable
- `_collect_formula_quotes` filters retrieved passages for formula-related content
- `_collect_convention_notes` filters for GAAP/IFRS/convention content
- `_enrich_rendered_prompt` injects these RAG-sourced quotes into test case prompts as a "Reference Materials" section

---

## Q3: Do the Documents Add More Equations?

**No. The 813 equation count never changes. Ghost concepts are a separate node type.**

### Evidence

**`ghost_pass3_concepts.py` creates `GHOST_CONCEPT` nodes, NOT `EquationNode`s.** Each gap discovered by the LLM becomes a node with:
```json
{
  "ghost_id": "ghost:concept:{domain}:{slug}",
  "node_type": "GHOST_CONCEPT",
  "name": "...",
  "formula": "...",
  "description": "...",
  "textbook_citation": "...",
  "domain": "...",
  "semantic_neighbors": ["nearest_func_1", "nearest_func_2"],
  "never_stated": true,
  "created_by_pass": "ghost_pass3_concepts"
}
```

These are NOT `EquationNode`s. They have a completely different schema -- no `id`, no `func_name`, no `params`, no `y_as_x`, no `computation_steps`, no `implementation_python`.

**`ghost_merge.py` adds ghost nodes as a SEPARATE section.** When it extends the IR (via `--extend-ir`), it adds `ghost_nodes` and `ghost_edges` as separate top-level keys in `finance_graph_ir.json` and bumps `schema_version` to `2.0.0`. It does NOT append to the `equations` array.

**Both the Rust analyzer and constraint graph builder ignore ghost nodes.** Neither `rust/src/bin/finance_graph_analyze.rs` nor `go/tracer_kb/internal/constraint/builder.go` has a `ghost_nodes` field in their deserialization structs. Ghost nodes in the IR JSON are silently skipped during deserialization.

---

## Q4: How Are They Combined in Phase H?

**Enrichment data is metadata overlay only. Graph topology and all centrality scores come exclusively from the .py file.**

### What the Rust Analyzer Loads

The Rust analyzer (`rust/src/bin/finance_graph_analyze.rs`) accepts 2 or 3 arguments:
- **2-arg mode:** `finance_graph_analyze ir.json out.json` (no enrichment)
- **3-arg mode:** `finance_graph_analyze ir.json enrichment.json out.json`

It does NOT load `rag_index.json` or any RAG data directly. RAG data enters only indirectly through the enrichment file.

### Graph Topology Is Purely From the .py File

The petgraph `DiGraph` is constructed exclusively from:
1. **Nodes:** One node per equation in `doc.equations` (the 813 from the .py file), keyed by `eq.id`
2. **Directed edges:** `FEEDS_INTO` and `DEPENDENCY` edges from the IR (derived from `y_as_x` cross-references and function call detection in the .py file)
3. **Undirected adjacency:** `CONSISTENCY` and `SHARED_INPUT` edges populate a separate `shared_adj` map (derived from shared parameter names in the .py file)

No enrichment data participates in graph construction. No new nodes or edges are created from enrichment.

### What Enrichment Fields Appear in the Output

When the enrichment file is loaded, the analyzer extracts these **metadata-only** overlays:

| Enrichment Field | What It Contains | Affects Centrality? |
|-----------------|------------------|---------------------|
| `function_contexts` | One-sentence descriptions (RAG-grounded) | No |
| `implicit_constraint_counts` | Count of constraints per equation | No |
| `edge_case_counts` | Count of edge cases per equation | No |
| `param_economic_types` | Economic type per param per equation | No |
| `param_canonical_primary` | First canonical name per param | No |
| `param_precise_descriptions` | RAG-grounded descriptions per param | No |
| `variable_candidates` | Full variable candidate array | No |
| `orbit_counts` | Histogram of orbit levels | No |
| `top_by_constraint_density` | Ranked list by constraint/param ratio | No |
| `implicit_constraints_by_func` | Full constraint objects | No |
| `edge_case_behavior_by_func` | Full edge case strings | No |

All centrality scores are computed from graph topology alone:

| Metric | Input | Enrichment Involved? |
|--------|-------|---------------------|
| PageRank | FEEDS_INTO + DEPENDENCY edges | No |
| Katz Centrality | FEEDS_INTO + DEPENDENCY edges | No |
| Betweenness | All edges (undirected) | No |
| Eigenvector | FEEDS_INTO subgraph | No |
| Harmonic | BFS over all edges | No |
| K-core | Degree-based pruning | No |
| Burt Brokerage | CONSISTENCY + SHARED_INPUT | No |
| SCC (Tarjan) | Directed edge cycles | No |
| Orbit Level | SCC DAG topological sort | No |
| D_C Score | `0.25 * out_degree_norm + 0.20 * burt_norm` | No |

### Where Enrichment DOES Create New Topology

The constraint graph builder (Phase G, `go/tracer_kb/internal/constraint/builder.go`) is the one place where enrichment data creates new graph structure. Pass 3 of the builder creates:

| New Structure | Source | Created From |
|--------------|--------|--------------|
| EDGE_CASE nodes + EQUATION_CONTAINS edges | `edge_case_behavior[]` | Enrichment (RAG-grounded LLM output) |
| THRESHOLD nodes + REQUIRES edges | `valid_range` per param | Enrichment |
| COMMON_ERROR_AVOIDANCE nodes + BLOCK_IMPLEMENTS edges | `common_errors[]` per param | Enrichment |
| OVERLAY nodes + ENABLES edges | `implicit_constraints` (convention/instrument_scope) | Enrichment |
| TEMPORAL_BEFORE edges | `implicit_constraints` (precondition) | Enrichment |
| CONFLICTS edges | `implicit_constraints` (regime) | Enrichment |
| CONSISTENCY edges | `implicit_constraints` (mathematical/joint_parameter) | Enrichment |

However, this constraint graph is a **separate output** (`constraint_graph_ir.json`), consumed by the viewer and RLVR slicer -- NOT by the Rust centrality analyzer. Phase H never reads the constraint graph.

---

## Key Architectural Insight

The pipeline has a clear separation of concerns:

| Layer | Topology Source | Enrichment Role | Consumer |
|-------|----------------|-----------------|----------|
| **Equation graph** (IR) | .py file only (y_as_x, shared params) | None | Rust analyzer (Phase H) |
| **Enrichment metadata** | LLM + RAG documents | Descriptions, constraints, confusion pairs | Rust analyzer (pass-through), Constraint builder |
| **Constraint graph** | IR topology + enrichment fields | Creates new node types and edge types | Viewer (Phase J), RLVR slicer |

The documents never change the core 813-equation graph that drives centrality analysis. They provide grounding context that flows through the LLM into structured metadata, which then creates a richer constraint-layer graph for downstream RLVR training data generation.
