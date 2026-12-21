# Architecture: Tracer III

This document maps **implemented** components and data flow. Product goals, pipeline invariants, and RLVR semantics live in [CLAUDE.md](../CLAUDE.md) (source of truth). Items described there as **target** or **planned** but not present in code are out of scope here unless noted as speculative.

## 1. High-level decomposition

| Layer | Location | Role |
|--------|----------|------|
| **Go orchestrator** | `go/tracer_kb/` | Ingestion + enrichment orchestration, finance IR export, constraint graph build, Neo4j persistence, NotebookLM / Perplexity clients |
| **Python packages** | `python/tracer_iii/`, `python/tracer_kb/` | LLM/HTTP utilities (`tracer_iii`); graph Pydantic models, formula safety, **SymPy HTTP render service** (`tracer_kb`) |
| **Rust crate** | `rust/`, root `Cargo.toml` | Serialization/validation utilities; binary **`finance_graph_analyze`** reads `finance_graph_ir.json` (+ optional enrichment) and writes analyzed JSON (e.g. `data/graph/finance_graph_analyzed.json`) — usage: positional args documented in `rust/src/bin/finance_graph_analyze.rs` |
| **Semantic ontology (docs)** | `docs/knowledge-agent/` | Batch specs for node kinds and edges — **documentation/schema direction**; not the same JSON shape as `finance_graph_ir.json` |
| **Data artifacts** | `data/` | Corpus (`data/File/`), generated graphs (`data/graph/`), enrichment checkpoints (`data/enrichment/checkpoints/`) |

**Go module path:** `tracer-iii/orchestrator` — **`go.mod` lives in `go/` only.** Commands are `go run ./tracer_kb/cmd/<name>` with working directory `go/` (or `go run -C go ...` from repo root).

## 2. End-to-end data flow (implemented)

```text
financial_functions_*.py  ──►  cmd/financegraph  ──►  finance_graph_ir.json
                                        ▲
variable_enrichment*.json ◄──  cmd/enrich (LLM)      │
     │                                               │
     └── cmd/enrichment_bridge (+ IR) ─► enriched_graph.json (optional -enriched)
     
finance_graph_ir.json + optional enrichment  ──►  cmd/constraint_graph  ──►  constraint_graph_ir.json

Parallel path (different purpose):
  CSV / PY / default URLs  ──►  cmd/ingest  ──►  DuckDB checkpoints + Neo4j (or noop if NEO4J_SKIP)
```

- **`finance_graph_ir.json`:** Deterministic document extracted from the Python corpus (equations, typed edges, bindings). Built by **`financegraph`**; optional merge of **`enriched_graph.json`** shape via `-enriched`.
- **`variable_enrichment*.json`:** LLM enrichment over IR + RAG index; produced by **`enrich`**.
- **`enrichment_bridge`:** Maps new enrichment JSON into **legacy `enriched_graph.json`** for **`financegraph -enriched`** (no LLM).
- **`constraint_graph_ir.json`:** Full constraint graph (8 node / 12 edge families per `constraint_graph` command comments) — **deterministic, no LLM**.
- **`ingest`:** Full multi-stage pipeline (grounding, SymPy dedup, semantic/gap-fill, rubric generation, graph commit). Writes through **`internal/graph`** to Neo4j when enabled.

**Neo4j:** Implemented in `go/tracer_kb/internal/graph/neo4j.go` (`Neo4jBridge`, MERGE-style writes). Used by **`ingest`**, not by `financegraph` / `constraint_graph` (those are file-in / file-out).

**SymPy:** Go pipeline calls an **HTTP** service (`POST /render`) at `SYMPY_SERVICE_ADDR` (default `http://localhost:50051`). Server: `python/tracer_kb/sympy_service/server.py`.

## 3. Command inventory (`go/tracer_kb/cmd/`)

| Command | Purpose |
|---------|---------|
| `ingest` | Full ingestion pipeline → registry + Neo4j (optional skip) |
| `financegraph` | PY corpus → `finance_graph_ir.json`; optional BFS slice export |
| `enrich` | IR + RAG + batch queries → variable enrichment JSON |
| `constraint_graph` | IR + optional enrichment → `constraint_graph_ir.json` |
| `enrichment_bridge` | New enrichment format → `enriched_graph.json` for `-enriched` |
| `notebooklm_enterprise_push_finance` | Push equation cards to NotebookLM Enterprise (GCP ADC) |
| `nlm_test_query` | Smoke: one NotebookLM MCP query |

## 4. Key Go packages (`internal/`)

| Package | Responsibility |
|---------|----------------|
| `ingestion` | Parse corpus, pipeline stages, scavenger/parser/deduplicator |
| `enrichment` | NotebookLM, Perplexity, query rewrite, grounded cache, model router |
| `graph` | `NodeRegistry`, `EdgeEmitter`, Neo4j bridge, edge emission |
| `financegraph` | IR document build, slice from document |
| `constraint` | Constraint graph build from IR + enrichment |
| `rendering` | SymPy HTTP client |
| `rubric` | Rubric generation (used from ingest path) |
| `nodes` | Pipeline node types (equation, variable, term, constraint) |

## 5. Python packages (root `pyproject.toml`)

- **`tracer_iii`:** LLM clients, HTTP, YAML, pure math stack registry/orchestration.
- **`tracer_kb`:** `graph/` Pydantic models aligned with **knowledge-agent** ontology direction; `validation/formula_safety.py`; `sympy_service/` HTTP server.

Install from repo root: `pip install -e ".[dev,sympy-service]"` (adjust extras as needed).

## 6. Environment variables (summary)

| Variable | Used by | Notes |
|----------|---------|--------|
| `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD` | `ingest` | Required unless `NEO4J_SKIP=1` or `true` |
| `NEO4J_SKIP` | `ingest` | Neo4j writes become no-ops |
| `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `FIREWORKS_API_KEY`, `OPENROUTER_API_KEY`, `PERPLEXITY_API_KEY` | `ingest` | Declared required in `ingest` header comments for full pipeline |
| `SYMPY_SERVICE_ADDR` | `ingest` | Default `http://localhost:50051` |
| `CHECKPOINT_DB`, `CACHE_DB` | `ingest` | DuckDB paths |
| `NOTEBOOKLM_*`, `POOL_SIZE`, model overrides | `ingest` | See `cmd/ingest/main.go` |
| `ANTHROPIC_API_KEY` | `enrich` | Required for enrich |
| `NOTEBOOKLM_NOTEBOOK_ID` | `nlm_test_query` | Optional override |

Full ingest env documentation: **`go/tracer_kb/cmd/ingest/main.go`** file header.

## 7. Visualization & specs (non-executable)

- **Interactive architecture diagram:** [tracer-iii-architecture-viz.html](tracer-iii-architecture-viz.html) — open in a browser; use alongside this doc.
- **`docs/slice-algorithms.json`:** Selection/scoring spec (PageRank, DPP, etc.) — **not** implemented in Go for the finance IR path; see [GAP_ANALYSIS_BINDING_GRAPH_FRAMEWORK.md](GAP_ANALYSIS_BINDING_GRAPH_FRAMEWORK.md).

## 8. Disappearance Test notes

A new engineer can trace **file-backed** pipelines from `cmd/*/main.go` usage strings and this document. **Gap:** `finance_graph_analyze` uses **positional arguments** (no subcommand); contract and schema version are in `rust/src/bin/finance_graph_analyze.rs` (`OUT_SCHEMA`). **Gap:** `CLAUDE.md` describes future `tracer_kb` execution engines; distinguish from the **implemented** tree under `python/tracer_kb` and Go `internal/`.
