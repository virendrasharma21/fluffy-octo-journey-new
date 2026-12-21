# DKG Pipeline — Architecture & Contract

## §0 Status

Draft v1. Referenced by: [domain-knowledge-graph-spec.md](domain-knowledge-graph-spec.md), [dkg-model-clusters.md](dkg-model-clusters.md), [dkg-domain-hierarchy.md](dkg-domain-hierarchy.md), [dkg-viewer-ui.md](dkg-viewer-ui.md).

## §1 Purpose

Upgrade the DKG at [data/graph/dkg_enriched.json](../../data/graph/dkg_enriched.json) from LLM-placeholder quality to source-cited structured ground truth, and surface every field, provenance chain, and audit trail in a live-reloading viewer. The pipeline separates **serving** (which must be fast) from **enrichment** (which must be observable and reversible).

## §2 Data flow

```
[Enrichment Loop] Python scripts/dkg_enrich.py
    │ writes to dkg_enriched.staging.json (atomic rename)
    ▼
[Snapshot Builder] Rust rust/src/bin/dkg_snapshot.rs
    │ reads {staging|main}, recomputes analytics (diff-based), precomputes 3 layouts
    │ writes dkg_snapshot.msgpack + dkg_snapshot.meta.json
    │ archives prior to data/graph/snapshot_history/<timestamp>.msgpack
    ▼
[Server] Go go/tracer_kb/cmd/dkg_server/main.go
    │ serves snapshot + enrichment_log via HTTP (gzip, ETag)
    │ fsnotify watchers on snapshot, staging, enrichment_log
    │ WebSocket push on change: {event, path, etag, timestamp}
    ▼
[Viewer] TypeScript graph-viewer/src/dkg/*
    │ loads msgpack, swaps data in place on ws push
    │ renders with 3 layouts, 12+ filters, evidence cards, audit panel
```

Only the DKG view is live. The legacy finance graph view at [graph-viewer/src/main.ts](../../graph-viewer/src/main.ts) is untouched.

## §3 Snapshot format

Binary MessagePack. The canonical schema lives in `rust/src/bin/dkg_snapshot/schema.rs`; the TypeScript and Python mirrors are hand-kept in sync and validated against the shared fixture at [tests/fixtures/dkg_tiny.json](../../tests/fixtures/dkg_tiny.json).

Top-level structure:

```
Snapshot {
  schema_version: u32                    // currently 1
  generated_at: ISO8601 string
  source_file: string                    // path to dkg_enriched.json or .staging.json
  source_sha256: string                  // content hash of source
  stats: SnapshotStats
  variables: [VariableNode]
  equations: [EquationNode]
  models: [ModelNode]                    // may be empty in v1
  model_clusters: [ModelClusterNode]     // may be empty in v1
  domains: [DomainNode]
  domain_bridges: [DomainBridge]
  edges: [Edge]
  layouts: {
    force_atlas2: [NodeCoord]
    sugiyama: [NodeCoord]
    tree: [NodeCoord]
  }
  analytics: {
    pagerank: Map<node_id, f32>
    katz: Map<node_id, f32>
    betweenness: Map<node_id, f32>
    eigenvector: Map<node_id, f32>
    harmonic: Map<node_id, f32>
    k_core: Map<node_id, u32>
    burt_brokerage: Map<node_id, f32>
    scc_id: Map<node_id, u32>
    in_degree: Map<node_id, u32>
    out_degree: Map<node_id, u32>
  }
  enrichment_log_index: [LogFileRef]     // pointers to log files for audit lookup
}
```

Every narrative field on every node carries a sibling `FieldProvenance`:

```
FieldProvenance {
  status: "verified" | "rag_grounded" | "llm_inferred" | "inconsistent" | "unpopulated"
  source: string | null
  citation: Citation | null
  generated_at: ISO8601 string
  generator: "rag_v1" | "llm_v1" | "manual" | "legacy_import"
  model_version: string | null
  prompt_hash: string | null              // sha256(prompt)
  rag_chunk_ids: [string]                 // RAG chunks used, empty if none
  warnings: [string]
}

Citation {
  author: string
  title: string
  year: u32 | null
  publisher_or_journal: string | null
  page: string | null
  section: string | null
  passage_id: string | null               // RAG chunk_id when applicable
  isbn_or_doi: string | null
  retrieval_status: "verified" | "ungrounded"
}
```

Fields with `unpopulated` status may be omitted from the msgpack to save space; the viewer treats missing as `unpopulated`.

## §4 HTTP + WebSocket protocol

Go server at `http://localhost:8787` (configurable via `--port`).

### HTTP endpoints

- `GET /snapshot` — returns the current `dkg_snapshot.msgpack` with headers:
  - `Content-Type: application/x-msgpack`
  - `Content-Encoding: gzip`
  - `ETag: "<sha256>"`
  - `Cache-Control: no-cache`
- `GET /snapshot/meta` — returns `dkg_snapshot.meta.json` with the same ETag
- `GET /snapshot/history` — returns `[{timestamp, etag, source_sha256, size_bytes}]` for time-travel
- `GET /snapshot/history/<timestamp>` — returns a specific historical snapshot
- `GET /enrichment-log` — returns list of log files with metadata
- `GET /enrichment-log/<filename>` — returns a specific log file
- `POST /staging/promote` — atomically moves staging → main (requires no-op if no staging)
- `POST /staging/discard` — deletes staging
- `GET /health` — liveness probe

### WebSocket endpoint

- `ws://localhost:8787/ws` — clients receive push messages on file changes:

```json
{
  "event": "snapshot_updated" | "staging_updated" | "log_updated",
  "path": "dkg_snapshot.msgpack",
  "etag": "sha256:...",
  "timestamp": "2026-04-10T...",
  "source": "main" | "staging"
}
```

Clients decide whether to re-fetch. Connection is lightweight; no server push of the actual data.

## §5 Enrichment loop contract

Entry point: `scripts/dkg_enrich.py`.

### Passes (ordered, each is a checkpoint boundary)

| # | Pass | Scope | Writes to |
|---|------|-------|-----------|
| 0 | Extract matcher (tier A, zero LLM) | all variables + equations | Tier-A `definitions[]` / `formula` / field-level citations promoted directly from `source_extracts`; candidate rows in `dkg_node_candidates` for unmatched extracts |
| 1 | Variable classification re-validation | all variables | `economic_type`, `source_type`, `how_obtained` + provenance |
| 2 | Variable narrative enrichment | all variables | `definitions[]`, `precise_description`, `definition_short`, `formal_definition`, `valid_range`, `edge_range`, `invalid_conditions`, `boundary_behaviors`, `aliases[]` (structured), `is_not[]`, `common_errors`, `data_sources`, `conventions`, `presentation_guidance`, `stressor_affinity`, `typical_value`, `representative_value`, `observability_latency`, `regime_dependence` |
| 3 | Confusable edges | cross-variable pass | `confusable_with[]` bidirectional with distinction prose |
| 4 | Equation narrative enrichment | all equations | `definitions[]`, `precise_description`, `formal_definition`, `function_context`, `use_case`, `exception_cases`, `common_errors`, `pedagogical_prerequisites[]`, `provenance_chain`, `teaching_value` |
| 5 | Equation structured constraints | all equations | `edge_cases[]` (with AST-validated `condition_evaluable`), `implicit_constraints[]`, `overlays[]`, `failure_modes[]`, `composability_with[]` |
| 6 | Dimensional chain | all equations | `dimensional_chain`, `dimensional_chain_status`, inconsistency warnings |
| 7 | Canonical scenarios | all equations | `canonical_scenarios[]` (≥ 2 per equation, ≥ 1 textbook-cited) |
| 8 | Clusters and bridges | models + domains | `MEMBER_OF_CLUSTER` edges, `DOMAIN_BRIDGE` edges, populated `parent_domain`/`child_domains` |

Each pass reads the current staging file (or main if no staging), processes its scope, and writes results to staging via atomic rename. Every pass also emits candidate rows for discovered new entities (see §5a).

### §5a Variable disambiguation rule (supersedes DKG spec §2.15)

When the enrichment loop (especially pass 1) encounters a variable usage that already resembles an existing variable node, it uses this rule to decide fuse/split/confuse:

**Disambiguation key** = `(canonical_name_normalized, economic_type, source_type, parent_equation_domain)`

- **Fuse** (same variable) iff all four components match.
- **Split** (create a new variable or keep them separate) if any of the four components diverges. In particular, **two variables with the same symbol or canonical name used in equations from different domains are NEVER fused**, even if economic_type and source_type match.
- **Confuse** (CONFUSABLE_WITH edge between the two variables) when the matcher splits a pair that shares a name, symbol, or param_key. The edge's `distinction` is populated from the domain differences and any additional context the LLM surfaces during pass 3.

The key addition over DKG spec §2.15 is `parent_equation_domain`. This prevents the classic cross-domain collision: `R_f` in `Derivatives, options & volatility` (BSM risk-free rate) and `R_e` in `Equity valuation & asset pricing` (CAPM required return on equity) are both `rate` / `market_observable` but belong to different canonical variables and get a `CONFUSABLE_WITH` edge instead of being fused.

Normalization for the name component: lowercase, strip punctuation, collapse whitespace, expand acronyms from `QueryProcessor.FINANCIAL_ACRONYMS`. This makes `R_f`, `Rf`, `r_f`, `risk-free rate`, and `risk free rate` compare equal for the name dimension alone — but they'll only fuse if the other three dimensions also agree.

### §5b Retrieval tiers

Every field write follows this tier ladder. Higher tiers are cheaper and more authoritative; lower tiers are fallbacks.

- **Tier A — Direct extract match.** Queries `source_extracts` by cosine similarity (embedded once into `dkg_nodes` LanceDB table) + fuzzy name match, filtered by `type` matching the target field. Thresholds: cosine > 0.75 and name match > 0.8. Bulk-computed in Rust via the `dkg_match_extracts` binary. Zero LLM cost. Handles pass 0 entirely.
- **Tier B — RAG + LLM extraction.** `Retriever.hybrid_search` (vector + BM25 + RRF) → optional Cohere Rerank → Flash chunk compression → Opus or Sonnet extraction with verbatim citation. The standard path for most narrative fields in passes 2-7.
- **Tier C — Graph-aware retrieval.** `Retriever.graph_search` with `hop_depth=1` across `FEEDS_INTO` / `DECOMPOSES_INTO`, feeds an opus long-context call. Used for `dimensional_chain`, `canonical_scenarios`, `failure_modes`, `composability_with`.
- **Tier D — IRCoT fallback.** Iterative retrieval with chain-of-thought, used only when tiers A-C miss.

### §5c Fan-out execution model

Retrieval jobs are dispatched to the Go `dkg_rag` fan-out service (see §4a) via HTTP POST `/rag/batch`. Each batch contains up to 1000 jobs; the service performs two levels of parallelism:

- **Level 1** (per-job): query variants from `QueryProcessor.preprocess(mode="full")` run concurrently (~6-8 variants per job), their hits fused via RRF.
- **Level 2** (per-batch): up to 32 jobs processed concurrently, bounded by a Go worker pool.

The service talks to the Rust `dkg_similarity_server` HTTP binary for LanceDB-adjacent cosine search (Go has no native LanceDB SDK), and to OpenRouter for embedding, Flash compression, Opus extraction, and rerank. Rate limiters are implemented as buffered channels refilled by ticker goroutines. A shared atomic cost ledger enforces the hard caps from [config/enrichment_budget.toml](../../config/enrichment_budget.toml) and trips a circuit breaker on repeated 5xx from upstreams.

### Staging and promotion

- Enrichment always writes to `data/graph/dkg_enriched.staging.json`.
- Write pattern: write to `.staging.json.tmp`, fsync, rename to `.staging.json`. This is atomic on POSIX and prevents the file watcher from seeing half-written state.
- The main file `dkg_enriched.json` is never modified except by explicit promotion via `POST /staging/promote` on the Go server.
- Promotion is atomic: rename main → `main.bak`, rename staging → main, delete or keep `.bak` based on config.
- Discard: `POST /staging/discard` deletes the staging file, viewer reverts to main on next ws push.

### Checkpointing

Every pass writes a checkpoint after each node is processed:

```
data/graph/enrichment_checkpoint/pass_<N>_<node_id>.done
```

Re-running a pass skips nodes with existing checkpoint files. Clearing a checkpoint directory forces re-run. Checkpoints are cheap (empty files) and survive crashes.

### Budget and rate limits

Config at [config/enrichment_budget.toml](../../config/enrichment_budget.toml):

```toml
[budget]
per_pass_usd = 5.0
per_session_usd = 20.0
absolute_usd = 100.0

[rate]
requests_per_minute = 60
concurrent_requests = 4

[models]
extraction_model = "anthropic/claude-opus-4-6"
generation_model = "anthropic/claude-sonnet-4-6"
extraction_temperature = 0.0
generation_temperature = 0.2

[pass_overrides]
# per-pass model pins
pass_1_variable_reclassify = { model = "anthropic/claude-opus-4-6", temperature = 0.0 }
pass_6_dimensional_chain = { model = "anthropic/claude-opus-4-6", temperature = 0.0 }
```

The loop tracks cumulative cost. When any cap is reached, it writes a final checkpoint, writes a `BUDGET_EXCEEDED` marker, and exits with code 2.

### LLM determinism

- Model version is pinned in config.
- Temperature is specified per pass (extraction passes run at 0, generation passes at 0.2).
- Every LLM call logs the exact prompt hash, model version, and response hash.
- Re-running the loop from the same checkpoint with the same config should produce bit-identical results (modulo vendor-side non-determinism, which is logged but tolerated).

### Audit log format

One NDJSON file per pass at `data/graph/enrichment_log/pass_<N>_<start_timestamp>.ndjson`. Each line:

```json
{
  "timestamp": "2026-04-10T...",
  "pass": 2,
  "node_id": "var:risk-free-rate",
  "field": "definitions",
  "action": "write" | "skip" | "validate_fail",
  "rag_query": "risk-free rate definition financial textbook",
  "rag_chunks": [{"chunk_id": "...", "score": 0.87, "text": "..."}],
  "llm_model": "anthropic/claude-opus-4-6",
  "llm_temperature": 0.0,
  "prompt_hash": "sha256:...",
  "prompt_preview": "first 200 chars",
  "response_hash": "sha256:...",
  "response_preview": "first 200 chars",
  "validation": {"passed": true, "checks": [{"name": "valid_citation", "passed": true}]},
  "old_value": ...,
  "new_value": ...,
  "cost_usd": 0.0042,
  "duration_ms": 1847,
  "warnings": []
}
```

Log files are append-only during a pass and never rewritten. The Go server serves them over HTTP for the viewer's audit panel.

### §5d Model routing

The loop uses three classes of model, routed per-pass based on the field's precision requirements:

| Role | Model | Temp | Used for |
| --- | --- | --- | --- |
| Extraction (precision-critical) | `anthropic/claude-opus-4-6` | 0.0 | Pass 1 variable reclassification, pass 5 structured constraints, pass 6 dimensional chain, all validator/judge calls |
| Draft (bulk narrative) | `google/gemini-2.5-flash` | 0.0 | Initial drafts for passes 2, 4, 7; tier-A triage; RAG chunk compression |
| Refine (10% review) | `anthropic/claude-opus-4-6` | 0.0 | Reviews a 10% sample of Flash drafts; escalates the whole pass to Opus-only if correction rate exceeds 15% |
| Long-context | `google/gemini-2.5-flash` | 0.0 | Pass 8 clusters and bridges (1M-token context window, needed to reason across many models at once) |
| Rerank | `cohere/rerank-4-pro` | — | Tier B retrieval |
| Embedding | `qwen/qwen3-embedding-8b` | — | All node/query/chunk embeddings (4096 dim, cosine) |

The **draft-refine pattern** cuts slice 3 cost by ~4x versus Opus-only without measurable quality loss on narrative fields. Passes 1, 5, 6, and all validator calls bypass the draft phase and go straight to Opus because their outputs feed downstream structural invariants.

### §5e LanceDB tables used by the enrichment loop

These tables are the authoritative read-write surface for the pipeline. Schemas below are the minimum; existing tables may carry additional columns.

**Read-only sources (pre-built):**

- `chunks` (7,247 rows) — parent-child textbook chunks with 4096-dim qwen3 embeddings. Used by tier B RAG.
- `source_extracts` (8,175 rows) — typed, named, page-cited extracts: `{extract_id, type, source, page, textbook_section, name, content_json, text_for_embedding, embedding}`. Primary input to pass 0 tier-A matching.
- `functions` (803 rows) — every DKG equation as a searchable concept with embedding.
- `propositions`, `raptor_nodes` — optional, enabled by existing build scripts.

**Read-write (enrichment writes back):**

- `citations` (existing, sparse) — `{func_name, param_name, field, source, pages_json, quote, similarity, chunk_id, dkg_node_id}`. Pass N writes every successful field citation here.
- `grounding_qa` (existing, 2,325 rows) — per-func-param verification verdicts. Pass 1 updates verification_verdict on every variable it touches.
- `provenance` (existing, 4 rows) — pass-level provenance. Every pass appends one row on start and updates it on complete.

**New tables (created by the enrichment loop on first run):**

**`dkg_nodes`** — one-time embedding index for every DKG node, built at the start of each enrichment session.

```text
node_id: str (primary key)
node_type: str  // var | eq | mod | modcluster | dom | conv | docschema | reg | regbody | jur
canonical_name: str
aliases_json: str
parent_equation_domain: str | null  // for variables; used by disambiguation key
embedding_text: str  // what was embedded: canonical_name + aliases + definition_short
embedding: list[float, 4096]
built_at: timestamp
```

Rebuilt whenever the DKG's source_sha256 changes. Built in under 60 seconds for the full DKG (2128 nodes × one embed call per 32-row batch = 67 batches).

**`dkg_node_candidates`** — candidates for new DKG nodes discovered during enrichment.

```text
candidate_id: str  // UUID
source: str  // "extract" | "dangling" | "llm_proposed"
source_ref_json: str  // extract_id, or list of referencing node_ids
proposed_node_type: str
proposed_canonical_name: str
proposed_aliases_json: str
proposed_symbol: str | null
proposed_definition: str
proposed_citation_json: str
confidence: float
embedding: list[float, 4096]
top_similar_existing_json: str  // top 3 similar DKG nodes
dedup_verdict: str  // "new" | "merge:<node_id>" | "confusable:<node_id>" | "uncertain"
reference_count: int
first_discovered_at: timestamp
last_referenced_at: timestamp
discovered_by_pass: str
review_status: str  // "pending" | "approved" | "rejected" | "merged"
approved_node_id: str | null
reviewer: str | null
reviewed_at: timestamp | null
```

**Very limited auto-promotion rules** (per `candidates.auto_promote` config):

- **Source A** (extract-matched), auto-promote only when all three hold: cosine > 0.92 AND fuzzy name match > 0.95 AND the source extract's `name` matches an exact alias of an existing node (or matches no existing node at all with zero similar candidates). Expected ~5-10% auto-promote rate from source A.
- **Source B** (dangling references): never auto-promote.
- **Source C** (LLM-proposed during enrichment): never auto-promote.

All other candidates sit in the review queue until reviewed via the viewer's Candidates panel.

### RAG integration

The loop calls the existing RAG retrieval at [scripts/rag_server.py](../../scripts/rag_server.py) (HTTP) or directly via [python/tracer_kb/retrieval/bm25.py](../../python/tracer_kb/retrieval/bm25.py) for BM25 and the LanceDB vector store for semantic.

After a successful field write with a cited passage, the loop writes back to the RAG chunk metadata:

```
chunk.dkg_node_tags.append({
  "node_id": "var:risk-free-rate",
  "field": "definitions",
  "confidence": 0.87,
  "written_at": "2026-04-10T..."
})
```

Future retrievals preferentially return chunks that already support related DKG nodes (reduces hallucination and speeds up convergence).

### Validation

Per-pass validators live in `python/tracer_kb/enrichment/validators.py`:

- **AST validation for `condition_evaluable`**: parse as Python, reject imports, attribute access outside a whitelist, undefined name references, calls outside a whitelist.
- **Citation validation**: every `citation` object has non-null `author`, `title`, and at least one of `page`/`section`/`passage_id`. `retrieval_status == "verified"` requires `passage_id` to exist in the RAG corpus.
- **Dimensional consistency**: for equations with computed `dimensional_chain`, verify that the chain terminates at the `output_variable`'s `economic_type` and that intermediate steps are self-consistent. Inconsistencies flag the field as `dimensional_chain_status: "inconsistent"` and surface as warnings in the audit log.
- **Test vector cross-validation**: for edge cases with `condition_evaluable`, evaluate the Python implementation at the boundary and verify the `behavior` description matches.
- **Provenance completeness**: every field written in a pass must have non-null `FieldProvenance`.

Validation failures are logged but do not halt the pass; they mark the field as `status: "inconsistent"` with warnings.

## §6 Decomposition contract

Entry point: `scripts/dkg_decompose.py`. Runs before enrichment (variable decomposition is a prerequisite for equation constraints).

Algorithm per spec §7 of the DKG spec:

1. Read `dkg_enriched.json`.
2. Build the equation→variable bipartite graph from `input_variables[]` and `output_variable`.
3. For each composite variable (one that appears as `output_variable` on ≥ 1 equation), walk `OUTPUT_OF → equation → INPUT_TO → variables` recursively until all paths reach atomic variables.
4. Populate `components` (direct inputs of the producing equation), `decomposition_depth` (longest path to an atomic), `fully_expanded_atomics` (all leaf node_ids), `cycles` (when recursion revisits a variable already in the current path).
5. Cycle handling: record the cycle in `cycles` and break at the repeated node. Continue processing other paths.
6. Max depth guard: if depth exceeds 20, halt and flag.
7. Dimensional chain: **leave null in decomposition pass**; it is populated by enrichment pass 6 via LLM+RAG.
8. Write results to staging via atomic rename.

The decompose script is idempotent: re-running against an unchanged DKG produces a bit-identical output.

## §7 Snapshot versioning and migration

The snapshot carries `schema_version: u32` at the top level. The Rust builder writes the current version (v1 initially). The viewer reads the version and:

- Equal to expected: load normally.
- Less than expected: attempt in-memory migration via `rust/src/bin/dkg_snapshot/migrate.rs`. Log a warning.
- Greater than expected: show a prominent "viewer is out of date" banner, fall back to the best-effort read.

Schema changes:

- Adding fields: bump minor version within v1 (e.g., v1.1), no migration required because msgpack skips unknown fields.
- Removing or renaming fields: bump major version (v2), write an explicit migration function.
- Changing field types: bump major version, write a migration that coerces the old shape.

Migrations are implemented in Rust, tested with a fixture per migration boundary.

## §8 Thin slice delivery plan

**Slice 0 — Phase 1 contracts.** This doc + the 9 other artifacts listed in the plan file. No code runs.

**Slice 1 — 10 nodes end-to-end.** Pick 5 representative equations (WACC, Black-Scholes call, YTM, Sharpe, NPV) and their input variables. Run:
1. Decomposition on the 10-node subset
2. Pass 2 of enrichment (variable definitions only) on the 10-node subset
3. Rust snapshot build
4. Go server startup and WebSocket round-trip
5. TS viewer display with detail panel and audit panel
6. Manual file edit → file watcher → live reload verified

Exit criterion: modify one node field in staging, see it update in the browser within 3 seconds without a page reload.

**Slice 2 — 1 domain** (Derivatives, options & volatility: 58 equations + ~100 variables). Full 8-pass enrichment. Surfaces scale issues and budget tracking accuracy.

**Slice 3 — Full DKG** (803 equations + 1325 variables). Mechanical scale-up. Target: overnight run with < $50 total spend and < 10% ungrounded narrative fields remaining.

## §9 Verification

Per-slice verification criteria are spelled out in the plan file at `/Users/YBrander/.claude/plans/rippling-humming-mango.md` under "Verification."

For the contract layer (slice 0): every artifact in this doc must be referenced by at least one other artifact, and the shared fixture [tests/fixtures/dkg_tiny.json](../../tests/fixtures/dkg_tiny.json) must round-trip cleanly through Python → Rust → TypeScript without loss.

## §10 Non-goals

- **Ghost node migration from `finance_graph_ir.json`**. Variable decomposition from equations replaces this.
- **Formal unit system library**. Dimensional chain is LLM+RAG, not `pint`/`uom`/custom.
- **Replacing the legacy viewer**. The legacy `src/main.ts` path is untouched; DKG is a new view mode.
- **Server-side rendering**. Everything renders client-side for interactivity.
- **Cross-session enrichment state**. Each enrichment run is a new session; checkpoints survive crashes within a session but not across sessions unless explicitly named.
