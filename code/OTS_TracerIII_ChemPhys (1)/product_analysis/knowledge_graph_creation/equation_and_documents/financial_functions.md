# Functions That Analyze the Financial Equations

> **Source file:** `financial_functions_03-04-2026_1__4_.py` (813 equations, 711 KB)
>
> **Date:** 2026-04-20
>
> **Method:** Independent trace through all pipeline source code, cross-referenced against `graph_pipeline_report_combined.md`

---

## Executive Summary

The 813 financial equations in `financial_functions_03-04-2026_1__4_.py` are processed by **68 functions across 6 pipeline phases** and 4 programming languages (Go, Python, Rust, TypeScript).

**Pipeline flow:**

```
.py file (813 equations)
    |
    v
Phase F (Go) --- 17 functions --- parse, structure, transpile, slice
    |
    v
Phase D (Go+Python) --- 13 functions --- LLM enrich, RAG ground, merge
    |
    v
Phase G (Go) --- 2 functions (5 internal passes) --- build 8 constraint node types, 12 edge types
    |
    v
Phase H (Rust) --- 11 functions --- 9 centrality metrics + SCC + D_C scoring
    |
    v
Phase I (Python) --- 12 functions --- merge all artifacts into unified DKG exports
    |
    v
Phase J (TypeScript) --- 12 functions --- load, render, interact in browser
```

**Determinism split:**

| Phase | Functions | Deterministic | Non-Deterministic |
|-------|-----------|---------------|-------------------|
| F: Go Parser | 17 | 17 (100%) | 0 |
| D: Enrichment | 14 | 10 | 4 (LLM + RAG calls) |
| G: Constraint Builder | 2 | 2 (100%) | 0 |
| H: Rust Analysis | 11 | 11 (100%) | 0 |
| I: Assembly | 12 | 12 (100%) | 0 |
| J: Viewer | 12 | 12 (100%) | 0 |
| **Total** | **68** | **64 (94%)** | **4 (6%)** |

**Key insight:** Only 4 of 68 functions are non-deterministic (all in Phase D's LLM/RAG enrichment). Once the enrichment JSON files exist, the entire downstream chain (G -> H -> I -> J) is fully deterministic and reproducible.

**What each phase produces from the equations:**

- **Phase F** produces `finance_graph_ir.json` (8.7 MB) -- structured graph IR with 813 equation nodes, 3 edge types (FEEDS_INTO, SHARED_INPUT, USES_PARAMETER), domain layers, Julia transpilations, and per-param variable bindings.
- **Phase D** produces `variable_enrichment_with_rag.json` (5.9 MB) -- per-equation: implicit_constraints, edge_case_behavior, common_errors, param canonical_names, valid_ranges, is_not confusion pairs, RAG-grounded textbook quotes.
- **Phase G** produces `constraint_graph_ir.json` (13.7 MB) -- 8 node types and 12 edge types derived from equations + enrichment.
- **Phase H** produces `finance_graph_analyzed.json` (4.2 MB) -- 10 centrality metrics per equation (PageRank, Katz, Betweenness, Eigenvector, Harmonic, K-core, Burt Brokerage, SCC, Orbit, D_C).
- **Phase I** produces `tracer_kb_graph_full.json` (43.9 MB), `tracer_kb_variable_graph.json` (6.0 MB), and `dkg_enriched.json` (24.4 MB) -- unified exports merging all upstream artifacts.
- **Phase J** renders the interactive d3-force visualization at `http://localhost:5179/`.

---

## Phase F -- Go Parser (17 functions, all deterministic)

Parses the raw `.py` file into the graph intermediate representation.

| # | File | Function | What it does to equations | Det |
|---|------|----------|--------------------------|-----|
| 1 | go/tracer_kb/internal/ingestion/py_finance.go | `ParseFinancePyFunctions` | Primary parser -- reads all 813 `def` statements via regex, extracts name, params, domain, y_as_x, body | YES |
| 2 | go/tracer_kb/internal/ingestion/py_finance.go | `parsePyFunctions` | Line-by-line scanner: detects `def` boundaries, accumulates docstring + body lines | YES |
| 3 | go/tracer_kb/internal/ingestion/py_finance.go | `parseDocstring` | Extracts structured fields (domain, subdomain, function, y_as_x, params, return) via 7 regex patterns | YES |
| 4 | go/tracer_kb/internal/ingestion/py_finance.go | `LoadFinancePyFunctions` | Wrapper: parses then converts each equation to a RawFragment | YES |
| 5 | go/tracer_kb/internal/ingestion/py_finance.go | `pyFunctionToFragment` | Converts one parsed equation to structured text + PreParsedEquation sub-struct | YES |
| 6 | go/tracer_kb/internal/ingestion/py_finance.go | `buildPyRowContext` | Builds NotebookLM-style context string per equation for RAG queries | YES |
| 7 | go/tracer_kb/cmd/financegraph/main.go | `main` | CLI entry: calls BuildDocument with .py path, writes finance_graph_ir.json | YES |
| 8 | go/tracer_kb/internal/financegraph/document.go | `BuildDocument` | Core IR builder: creates EquationNode per function, builds FEEDS_INTO from y_as_x, SHARED_INPUT from param overlap, USES_PARAMETER edges, groups into layers | YES |
| 9 | go/tracer_kb/internal/financegraph/document.go | `extractComputationSteps` | Filters equation body to substantive lines (assignments, returns, conditionals) | YES |
| 10 | go/tracer_kb/internal/financegraph/document.go | `addSharedParamEdges` | Discovers equation pairs sharing normalized parameter names, emits SHARED_INPUT edges | YES |
| 11 | go/tracer_kb/internal/financegraph/document.go | `buildVariableBindings` | Creates one VariableBinding per parameter per equation | YES |
| 12 | go/tracer_kb/internal/financegraph/document.go | `buildLayers` | Groups equations by domain+subdomain into Layer objects | YES |
| 13 | go/tracer_kb/internal/financegraph/document.go | `buildParamDefinition` | Synthesizes human-readable parameter definitions from docstring + context | YES |
| 14 | go/tracer_kb/internal/financegraph/julia_emit.go | `EmitJuliaReference` | Transpiles each equation's Python body to Julia skeleton (runnable or stub) | YES |
| 15 | go/tracer_kb/internal/financegraph/julia_emit.go | `tryJuliaPortableBody` | Line-by-line Python-to-Julia translation of equation body | YES |
| 16 | go/tracer_kb/internal/financegraph/julia_emit.go | `translatePyExprToJulia` | Translates individual Python expressions (np.sqrt->sqrt, **->^) | YES |
| 17 | go/tracer_kb/internal/financegraph/slice.go | `SliceFromDocument` | BFS from seed equations over FEEDS_INTO/SHARED_INPUT to extract connected subgraphs | YES |

---

## Phase D -- Enrichment (14 functions, 4 non-deterministic)

Enriches equations with LLM-generated constraints, edge cases, and variable metadata.

| # | File | Function | What it does to equations | Det |
|---|------|----------|--------------------------|-----|
| 18 | go/tracer_kb/cmd/enrich/main.go | `main` | Orchestrates concurrent LLM enrichment of all equations | NO |
| 19 | go/tracer_kb/internal/enrich/corpus.go | `LoadIR` | Loads all equations from finance_graph_ir.json into enrichment structs | YES |
| 20 | go/tracer_kb/internal/enrich/corpus.go | `BuildEquationMap` | Indexes equations by func_name for O(1) lookup | YES |
| 21 | go/tracer_kb/internal/enrich/corpus.go | `BuildParamIndex` | Indexes params by param_key for collision analysis | YES |
| 22 | go/tracer_kb/internal/enrich/corpus.go | `CandidateLeaves` | Identifies atomic leaf variables (inputs not produced by any equation) | YES |
| 23 | go/tracer_kb/internal/enrich/corpus.go | `FeedsIntoEdges` | Filters to FEEDS_INTO edges between equations | YES |
| 24 | go/tracer_kb/internal/enrich/batch.go | `BuildBatchesFromLayers` | Groups equations into enrichment batches by domain layers | YES |
| 25 | go/tracer_kb/internal/enrich/prompts.go | `BuildUserPrompt` | Assembles LLM prompt per batch: domain, RAG passages, equations with params/formula/steps/body | YES |
| 26 | go/tracer_kb/internal/enrich/merge.go | `Merge` | Flattens LLM results, clusters variables by canonical_name, classifies leaves vs derived | YES |
| 27 | go/tracer_kb/internal/enrich/merge.go | `attachDefiningEquations` | Links variable candidates to their defining equation's formula/return/steps | YES |
| 28 | go/tracer_kb/internal/enrich/merge.go | `computeOrbits` | Assigns orbit levels using equation dependency structure (leaves=0, derived=max(inputs)+1) | YES |
| 29 | scripts/enrich_cases_with_rag.py | `_enrich_equation` | RAG-retrieves textbook passages per equation, scores sentences by relevance | NO |
| 30 | scripts/enrich_cases_with_rag.py | `_collect_formula_quotes` | Filters RAG quotes for formula-related content per equation | YES |
| 31 | scripts/enrich_cases_with_rag.py | `_collect_convention_notes` | Filters RAG quotes for convention-related content per equation | YES |

---

## Phase G -- Constraint Graph Builder (2 functions, all deterministic)

Builds the full constraint graph from equations + enrichment.

| # | File | Function | What it does to equations | Det |
|---|------|----------|--------------------------|-----|
| 32 | go/tracer_kb/internal/constraint/builder.go | `Build` | Top-level: loads IR + enrichment, populates function name set from all equations, calls build() | YES |
| 33 | go/tracer_kb/internal/constraint/builder.go | `graphBuilder.build` | **5 passes:** (1) PROCEDURE_STEP node per equation. (2) Re-emit FEEDS_INTO, SHARED_INPUT, USES_PARAMETER from IR. (3) Per-equation: detect branches via regex on computation_steps; call dependencies from function names in body; EDGE_CASE from edge_case_behavior[]; THRESHOLD from valid_range; COMMON_ERROR_AVOIDANCE from common_errors[]; OVERLAY from implicit_constraints (convention/instrument_scope); TEMPORAL_BEFORE from preconditions; CONFLICTS from regime constraints; CONSISTENCY from mathematical/joint_parameter constraints. (4) TERM_DISTINCTION for params with 2+ canonical_names. (5) CROSS_PROCEDURE for params in 2+ domains with different names. | YES |

---

## Phase H -- Rust Graph Analysis (11 functions, all deterministic)

Computes centrality metrics on the equation graph.

| # | File | Function | What it does to equations | Det |
|---|------|----------|--------------------------|-----|
| 34 | rust/src/bin/finance_graph_analyze.rs | `main` | Builds petgraph with one node per equation (keyed by func_name), adds FEEDS_INTO + DEPENDENCY edges, computes all metrics, overlays enrichment metadata, writes analyzed JSON | YES |
| 35 | rust/src/bin/finance_graph_analyze.rs | `pagerank` | PageRank over equation graph (d=0.85, eps=1e-6) -- identifies most-depended-on equations | YES |
| 36 | rust/src/bin/finance_graph_analyze.rs | `katz_centrality` | Dampened path-count centrality per equation (alpha=0.08) -- stable for sparse graphs | YES |
| 37 | rust/src/bin/finance_graph_analyze.rs | `betweenness_union_undirected` | Brandes betweenness -- identifies bridge equations on shortest paths between clusters | YES |
| 38 | rust/src/bin/finance_graph_analyze.rs | `eigenvector_centrality` | Recursive influence centrality on FEEDS_INTO subgraph -- identifies dense dependency cores | YES |
| 39 | rust/src/bin/finance_graph_analyze.rs | `harmonic_centrality` | Average inverse BFS distance from each equation to all others | YES |
| 40 | rust/src/bin/finance_graph_analyze.rs | `k_core_decomposition` | Iterative pruning -- identifies dense equation sub-communities | YES |
| 41 | rust/src/bin/finance_graph_analyze.rs | `burt_brokerage` | Structural-hole brokerage over CONSISTENCY+SHARED_INPUT -- equations bridging disconnected clusters | YES |
| 42 | rust/src/bin/finance_graph_analyze.rs | `scc_orbits` | Tarjan SCC + Kahn topo sort on SCC DAG -- orbit levels per equation | YES |
| 43 | rust/src/bin/finance_graph_analyze.rs | `weakly_connected_components` | Connected component count in the equation graph | YES |
| 44 | rust/src/bin/finance_graph_analyze.rs | D_C score (inline in main) | `0.25 * out_degree_norm + 0.20 * burt_norm` -- per-equation difficulty-of-constraint score | YES |

---

## Phase I -- Artifact Assembly (12 functions, all deterministic)

Merges all upstream artifacts into unified exports per equation.

| # | File | Function | What it does to equations | Det |
|---|------|----------|--------------------------|-----|
| 45 | scripts/build_graph_export.py | `build_equation` | Canonical unified record per equation: IR fields + enrichment checkpoints + constraint graph nodes + analysis scores | YES |
| 46 | scripts/build_graph_export.py | `_load_checkpoint_dir` | Loads enrichment checkpoint JSONs per equation (func_name -> record) | YES |
| 47 | scripts/build_graph_export.py | `_merge_enrich_records` | Merges two enrichment passes per equation (scalar overlay, list union) | YES |
| 48 | scripts/build_variable_graph.py | `build_variable_graph` | Creates EQUATION_OUTPUTS/INPUTS_VARIABLE edges per equation, propagates FEEDS_INTO/SHARED_INPUT | YES |
| 49 | scripts/build_variable_graph.py | `_output_var_mapping` | Maps each equation's func_name to its output variable candidate_id | YES |
| 50 | scripts/decompose_and_enrich.py | `build_equation_registry` | Indexes all equations by func_name for fast lookup | YES |
| 51 | scripts/decompose_and_enrich.py | `aggregate_variable_enrichment` | Merges per-param enrichment across all equations into per-variable records | YES |
| 52 | scripts/decompose_and_enrich.py | `classify_variable_types` | Uses FEEDS_INTO edges to classify variables as ATOMIC/COMPOSITE | YES |
| 53 | scripts/decompose_and_enrich.py | `decompose_variables` | Traces full dependency tree through equations (components, depth, atomics, cycles) | YES |
| 54 | scripts/decompose_and_enrich.py | `build_equation_nodes` | Emits DKG Equation nodes with formulas, implementations (Python+Julia), constraints, analysis scores, difficulty tiers | YES |
| 55 | scripts/decompose_and_enrich.py | `build_variable_nodes` | Emits DKG Variable nodes with appears_in equations, thresholds, appears_in_count | YES |
| 56 | scripts/decompose_and_enrich.py | `enrich_confusion_surface` | Adds CONFUSABLE_WITH edges between variables from equations sharing inputs (SHARED_INPUT) | YES |

---

## Phase J -- TypeScript Viewer (12 functions, all deterministic)

Loads, renders, and provides interaction for equation data in the browser.

| # | File | Function | What it does to equations | Det |
|---|------|----------|--------------------------|-----|
| 57 | graph-viewer/src/main.ts | `main` | Loads all 4 JSON artifacts, builds equation index maps (byId, parameterById), wires UI | YES |
| 58 | graph-viewer/src/main.ts | `buildGraphMulti` | Creates one SimNode (kind="equation") per equation with PageRank, samples edges, injects CG satellite nodes | YES |
| 59 | graph-viewer/src/main.ts | `buildGraphVariableMode` | Creates SimNodes for equations + canonical variables, links via input/output edges | YES |
| 60 | graph-viewer/src/main.ts | `fillDetail` | Populates detail panel: human_name, formula, params, steps, Python, Julia, PageRank, enrichment, constraints, D_C | YES |
| 61 | graph-viewer/src/main.ts | `fillParameterDetail` | Shows parent equation's formula, steps, implementation when a param node is clicked | YES |
| 62 | graph-viewer/src/main.ts | `fillConstraintDetail` | Shows constraint text, threshold, binding for CG satellite nodes linked to equations | YES |
| 63 | graph-viewer/src/main.ts | `renderEnrichmentPanel` | Renders formal_definition, use_case, common_errors, exception_cases per equation | YES |
| 64 | graph-viewer/src/main.ts | `renderConstraintEdgeLists` | Renders implicit constraints and edge case behaviors per equation | YES |
| 65 | graph-viewer/src/main.ts | `renderAnalyzedMetaPanel` | Renders orbit, D_C score bar, constraint count, SCC per equation | YES |
| 66 | graph-viewer/src/combine.ts | `topoSortFeedsInto` | Topological sort of selected equations by FEEDS_INTO edges | YES |
| 67 | graph-viewer/src/combine.ts | `equationByFuncName` | Builds func_name -> EquationIR map | YES |
| 68 | graph-viewer/src/combine.ts | `formatStackedCombinedReport` | Generates merged markdown report from selected equation stacks | YES |