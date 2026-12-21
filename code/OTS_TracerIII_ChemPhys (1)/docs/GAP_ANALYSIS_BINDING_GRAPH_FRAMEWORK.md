# TRACER-KB vs. binding-graph / maze framework — gap analysis

**Scope:** Repository state as of audit date. **Method:** Read `go/tracer_kb`, `python/tracer_kb`, `docs/`, `data/graph/`, and `CLAUDE.md`. No guessing.

**Executive summary:** The repo implements **two parallel stories**: (1) a **full ingestion graph** (`internal/nodes`, `internal/graph`, `internal/ingestion`, Neo4j, rubric generator) oriented to scavenged equations and LLM enrichment; (2) a **deterministic finance IR** (`internal/financegraph`) built from `financial_functions_*.py` plus optional enrichment JSON, with **BFS slicing** and **external Rust** centrality (`finance_graph_analyzed.json`). The theoretical framework’s **tripartite binding graph** (variables ↔ domain constraints ↔ **agent-behavior** constraints), **typed bindings** (bounding / equational / conditional / identity / cross with hardness), **maze skeleton** (givens / targets / intermediates), **constraint propagation**, **stressors**, **CASCADE eval**, and **factored training export** are **largely absent or only sketched** in docs.

---

## 1. Repo map (what exists)

| Area | Role |
|------|------|
| `go/tracer_kb/internal/nodes/` | `EquationNode`, `VariableNode`, `TermNode`, `ConstraintNode`; `TypedParam`; rubric questions on equations. |
| `go/tracer_kb/internal/graph/` | `NodeRegistry`, `EdgeEmitter`, Neo4j bridge; edge types: `USES_VARIABLE`, `SHARED_VARIABLE`, `DEPENDENCY`, `CONSISTENCY`, etc. |
| `go/tracer_kb/internal/ingestion/` | Multi-stage pipeline: scavenge/parse → variable grounding → SymPy dedup → semantic/gap-fill → rubric → commit. |
| `go/tracer_kb/internal/financegraph/` | `BuildDocument` from Python corpus: equations, `TypedEdge` (`FEEDS_INTO`, `SHARED_INPUT`, `USES_PARAMETER`), `VariableBinding`, `Layer`, `SliceBundle` / `SliceFromDocument`. |
| `go/tracer_kb/internal/rubric/` | `Generator`: structural + variable + golden-vector + common-error questions on `nodes.EquationNode`. |
| `go/tracer_kb/cmd/financegraph/` | Emit `finance_graph_ir.json`. |
| `go/tracer_kb/cmd/ingest/` | Run full pipeline (not the same as `financegraph` only). |
| `python/tracer_kb/graph/` | Ontology-style nodes/edges (computational, governance, epistemic, contextual) — **documentation/schema direction**, not the finance IR. |
| `python/tracer_kb/validation/formula_safety.py` | AST allowlist for safe formulas. |
| `docs/slice-algorithms.json` | **Spec** for PageRank, betweenness, DPP, etc. on constraint-graph node types — **not implemented** in Go for finance IR. |
| `docs/knowledge-agent/` | Semantic KB batches (node kinds, edges). |
| `data/graph/finance_graph_ir.json`, `finance_graph_analyzed.json`, `sample_slice.json` | Generated artifacts; analyzed file contains PageRank-style metrics per function name. |
| `demo/enrich_with_notebooklm.py` | Enrichment path for finance corpus (separate from Enterprise REST push). |

---

## 2. Framework component matrix

Legend: **COMPLETE** / **PARTIAL** / **MISALIGNED** / **ABSENT**

### a. Variable extraction and typing — **PARTIAL**

| Question | Finding |
|----------|---------|
| ~500 params extracted & deduped? | **PARTIAL.** `financegraph.buildVariableBindings` emits one `VariableBinding` per **(equation, param)** slot (`…::param:{param_key}`), not one global deduped variable universe. Cross-function linking is via **`paramKey` string normalization** (`paramKey` in `document.go`), not a single node per economic quantity. |
| Economic types (rate, price, …)? | **ABSENT** as enums in IR. `nodes.TypedParam` has `Unit` and `Domain` **strings** (`common.go`); finance IR `Param` has `Name`, `Desc`, `Definition` only. |
| Validity ranges / zones? | **ABSENT** in finance IR. |
| Units & dimensionality? | **PARTIAL** at best: optional `TypedParam.Unit` in **ingestion** path; not populated in `financegraph` JSON. |

### b. Equational constraints (multi-directional) — **PARTIAL / MISALIGNED**

| Question | Finding |
|----------|---------|
| 814 functions as constraints? | **PARTIAL.** Each function → one `financegraph.EquationNode` with `Formula` (often **`:return:` / narrative**, not a closed symbolic equality) + `ImplementationPython`. |
| Parameter list as binding set? | **PARTIAL.** Params are listed; `USES_PARAMETER` edges connect equation → parameter slot nodes. Not framed as a single **multi-equation constraint network** with propagation. |
| Propagation any direction? | **ABSENT** as engine. No CAS-backed inverse/solve loop tied to the finance IR. SymPy appears in **ingestion** `Deduplicator` / bundle for **harvested** formulas, not for the full Python corpus as reversible constraints. |

### c. Dependency graph (`y_as_x`) — **PARTIAL**

| Question | Finding |
|----------|---------|
| Graph built? | **YES.** `YAsX` → `FEEDS_INTO` edges in `BuildDocument` (`document.go`). |
| DAG with typed edges? | **MISALIGNED.** Edges are **`FEEDS_INTO` only** for data flow; no separate types for “identity” vs “definitional” vs “approximation.” **Cycles exist** in practice (e.g. `sample_slice.json`: `unlevered_beta` ↔ `levered_beta_hamada`), so not a DAG. |
| Fan-out / bridge metrics? | **PARTIAL.** `finance_graph_analyzed.json` carries **PageRank** (and related analysis) keyed by function name — good signal, but **not** the full framework list (e.g. explicit bridge variable ranking in IR). |

### d. Domain / subdomain taxonomy — **PARTIAL**

| Question | Finding |
|----------|---------|
| ~179 domains organized? | **PARTIAL.** **Flat** `domain` / `sub_domain` strings from docstrings; `buildLayers` groups by `(domain, subdomain)` into `Layer` (`document.go`). |
| 5-orbit TRACER-KB structure? | **ABSENT** in executable code for finance IR (only described in `CLAUDE.md` / plans). |
| Cross-domain edges? | **ABSENT** beyond graph topology (shared params + `y_as_x`); no typed “cross-domain relation” edge family in finance JSON. |

### e. Identity constraints — **PARTIAL**

| Question | Finding |
|----------|---------|
| Shared names → equivalence? | **PARTIAL.** `SHARED_INPUT` links equations sharing **normalized parameter name** (`addSharedParamEdges`). Same **string** ⇒ treated as same input channel; **not** formalized as “one value in one scenario.” |
| Semantic near-matches (`required_return` ≈ `discount_rate`)? | **ABSENT** in financegraph. Ingestion path has **term confusion** machinery (`TermNode`, `TERM_CONFLICTS`) — different abstraction. |
| “Same name in scenario = same value” formalized? | **ABSENT** as scenario-level constraint object. |

### f. Bounding constraints — **ABSENT**

No **valid / edge / invalid** zones in `financegraph` schema; no joint inequalities (e.g. `call_date < maturity`) as first-class edges. Optional free-text `TypedParam.Domain` in ingestion does not drive IR.

### g. Conditional activation (regimes) — **ABSENT**

No dynamic layer that activates subgraphs from regime flags (e.g. callable → YTC). `ConstraintNode.SourceType` encodes **procedure** provenance, not **runtime regime selection** over finance equations.

### h. Binding graph (tripartite, typed edges, hardness) — **MISALIGNED**

| Question | Finding |
|----------|---------|
| Variable ↔ constraint ↔ behavior? | **PARTIAL** at most: **bipartite-ish** equation–variable in registry; **no agent-behavior node set** in finance IR. |
| Typed bindings (bounding, equational, …)? | **MISALIGNED.** `graph.EdgeType` is rich for **planned** constraint graphs; **financegraph** uses only **`FEEDS_INTO`**, **`SHARED_INPUT`**, **`USES_PARAMETER`**. |
| Hard vs soft? | **ABSENT** on finance edges. |
| Cliques, diameter, …? | **PARTIAL** via external analysis JSON; not part of `SliceBundle` or a unified graph API in Go. |

### i. Behavioral overlay (9 rubric families) — **ABSENT**

`rubric.Generator` produces **per-equation** checks (formula ID, definitions, golden vectors, common errors). It does **not** model **Safety, Compliance, …** as nine **constraint families** with selective activation, priority **Safety > Compliance > …**, or cross-binding to domain variables.

### j. Maze skeleton specification — **PARTIAL**

`SliceBundle` (`slice.go`) has **`seed_ids`, `node_ids`, `edges`, `layer_ids`, `rationale`** — useful subgraph container. **Missing:** explicit **givens / targets / intermediates**, **constraint manifest**, **derivation DAG**, **binding-edge hardness**, **ground-truth closure** from skeleton alone.

### k. Subgraph selection / maze generation — **PARTIAL**

| Question | Finding |
|----------|---------|
| Mechanism? | **BFS** over `FEEDS_INTO` and optional `SHARED_INPUT` with seeds, domain filter, `max_nodes` (`SliceFromDocument`). |
| Difficulty / capability spec? | **ABSENT** as selectors (no rubric-family constraints, no CSP / biased walk). |
| `docs/slice-algorithms.json` | **SPEC ONLY** for richer algorithms on **constraint** node types — **not wired** to financegraph. |

### l. Value instantiation — **ABSENT** (finance IR path)

No module assigns concrete **givens**, propagates to **targets**, or plants inconsistencies **from** `SliceBundle`. Ingestion `EquationNode.Bundle` may carry **golden vectors** after SymPy — **orthogonal** to finance graph JSON.

### m. Scenario rendering (stage 8) — **ABSENT**

No layer turns `SliceBundle` + values into NL / multi-turn scenarios. `ConstraintVisibility` in `nodes` is **conceptual** for future rendering.

### n. Eval harness (binding decomposition, CASCADE) — **ABSENT**

No implementation that scores along **binding graph**, separates domain vs behavioral vs stressor, or does **CASCADE** failure attribution. Rubric rows exist at **equation** granularity in ingestion.

### o. Training signal (factored reward, SFT/DPO/GRPO) — **ABSENT**

No exporter producing **factored** rewards aligned to the framework.

### p. Ingestion pipeline (814-function file) — **PARTIAL / COMPLETE** (split)

| Path | Status |
|------|--------|
| **Python corpus → finance IR** | **COMPLETE** for: parse functions, docstrings (`domain`, `subdomain`, `function`, `y_as_x`, params, body), build graph JSON + slices. Implemented in `ingestion/py_finance.go` + `financegraph.BuildDocument`. |
| **CLASSIFIER → … → JUDGE (7 named stages)** | **MISALIGNED naming.** Ingestion pipeline is **Stage 1–3** (terms, equations+variables, constraints from sources) plus passes 2–6 on fragments — not a literal 7-stage classifier/coder/reasoner/embedder/judge **on the py file** as a single linear pipeline. |

---

## 3. Prioritized remediation plan

| ID | Gap | Build / change | Depends on | Type | Size |
|----|-----|----------------|------------|------|------|
| R1 | Unified **variable universe** for finance IR | Global `VariableNode`-like entities with stable IDs; map `VariableBinding` → global var; keep slot edges | financegraph schema | schema + code | **L** |
| R2 | **Economic types + units + ranges** | Enum types; optional JSON Schema; validators; populate from rules or LLM-assisted tagging | R1 or binding model | schema + extraction | **L** |
| R3 | **Symbolic / executable** view of each equation | Parse Python return / expressions to SymPy or IR; link to `formula_safety` | Python AST or SymPy | module | **L** |
| R4 | **Regime / conditional** subgraphs | Small DSL or tags on equations; slice filter activates subgraphs | R3 or metadata | module | **M** |
| R5 | **Maze skeleton** struct | Extend `SliceBundle` or new `MazeSpec`: givens, targets, active bindings, hardness | R1, slice | schema | **M** |
| R6 | **Value instantiation + propagation** | Constraint solver or numeric executor over selected subgraph | R3, R5 | module | **L** |
| R7 | **9-family behavioral overlay** | New node type + edges; priority rules; optional LLM expansion | maze spec | schema + data | **L** |
| R8 | **Subgraph selection** from spec | Implement subset of `slice-algorithms.json` or port to Go/Rust | finance IR stable | code | **L** |
| R9 | **Rendering** | Deterministic NL from skeleton + visibility rules | R5, R6 | module | **L** |
| R10 | **Eval + CASCADE + training export** | Harness consuming rubric + bindings | R5–R9 | system | **L** |
| R11 | **Identity / synonym clustering** | Embedding or curated map; edges `SAME_AS` / `ALIAS_OF` | R1 | data + code | **M** |

**Early wins (smaller):** document **cycle** semantics for `FEEDS_INTO`; precompute **degree / fan-out** in `BuildStats`; add **optional** `edge_properties` map for future hardness.

---

## 4. Where the codebase is **ahead** of the framework (theory lag)

1. **SymPy isomorphism + `IsAdversarialTrap`:** Explicit handling of duplicate math under different surface forms — the prompt’s framework does not mention adversarial isomorphs for RLVR.
2. **Review / provenance chain:** `ReviewStatus`, grounding sources, XBRL hooks — stronger governance than the abstract “variables + constraints” writeup.
3. **Dual IR strategy:** Deterministic **financegraph** for reproducible slices + analysis JSON **vs.** rich **ingestion** graph for enrichment — clear separation the theory collapses into one graph.
4. **Executable ontology docs** (`docs/knowledge-agent/`) + **slice algorithm spec** (`docs/slice-algorithms.json`): institutional specification surface that many codebases lack.
5. **`formula_safety.py`:** Concrete trust-boundary for eval strings.

---

## 5. Suggested prompt tweak for Claude Code (next iteration)

When re-running the audit, pin **which graph** is in scope (`financegraph` JSON vs Neo4j ingestion vs Python ontology) — they answer differently on “variables” and “constraints.”

---

*Generated as a Ralph-loop / framework audit artifact; refine against new commits.*
