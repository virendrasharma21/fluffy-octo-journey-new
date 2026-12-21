# Operations: Tracer III

How to run implemented CLIs and services. Paths below assume repository root unless stated. The Go **module root is `go/`** (`go.mod`); there is no separate `go/tracer_kb/go.mod`.

## Graph stack (Go · Rust · TypeScript · Python)

| Stage | Language | Artifact | Role |
|-------|----------|----------|------|
| IR export | **Go** `financegraph` | `data/graph/finance_graph_ir.json` | Equations, `parameter_nodes`, IR edges |
| Analytics | **Rust** `finance_graph_analyze` | `data/graph/finance_graph_analyzed.json` | Centralities, `variable_candidates`, scores for the viewer |
| Full bundle | **Python** `build_graph_export.py` | `data/graph/tracer_kb_graph_full.json` | IR + analyzed + constraint graph + enrichment |
| Variable graph | **Python** `build_variable_graph.py` | `data/graph/tracer_kb_variable_graph.json` | Canonical **variable** nodes + equation↔var edges |
| Viewer | **TypeScript** `graph-viewer/` | Serves JSON from `graph-viewer/public/` | Force layout, detail panel, optional variable-graph mode |
| Check | **Rust** `variable_graph_summarize` | — | Validates / prints counts for `tracer_kb_variable_graph.json` |

Copy large JSON into the viewer: `cp data/graph/finance_graph_ir.json data/graph/finance_graph_analyzed.json data/graph/tracer_kb_variable_graph.json graph-viewer/public/` (IR/analyzed/variable graph are gitignored under `public/`).

## Prerequisites

- **Go:** version compatible with `go/go.mod` (currently 1.25).
- **Python:** ≥ 3.10; `pip install -e ".[dev,sympy-service]"` from repo root for tests + SymPy service (add `grpc`, `data`, **`ontology`** extras if needed per `pyproject.toml`).
- **Neo4j:** Only required for **`ingest`** when `NEO4J_SKIP` is not set.
- **API keys:** See [ARCHITECTURE.md](ARCHITECTURE.md) env table; **`ingest`** expects multiple keys per `cmd/ingest/main.go` comments. **`ingest`**, **`enrich`**, **`dkg_llm_agent`**, **`ocr_extractor`** (default `--api-key`), and **`maze_overlay`** (`NEO4J_PASSWORD`): if a key is unset in the shell, they load repo-root **`.env`** when found walking up from cwd (see `go/tracer_kb/internal/envbootstrap`). Already-set environment variables are not overwritten.

---

## SymPy rendering service (HTTP)

Used by **`ingest`** for deduplication/rendering. Default URL: `http://localhost:50051`.

From repo root (after editable install with `sympy-service` extra):

```bash
python -m tracer_kb.sympy_service.server --port 50051
```

Point **`ingest`** at it with `SYMPY_SERVICE_ADDR` if not using the default.

---

## Go commands

All examples use the module root **`go/`**. From repo root you can substitute `go run -C go ./tracer_kb/cmd/...` and adjust **flag paths** relative to `go/` (e.g. `../data/graph/finance_graph_ir.json`) or run from `go/` with `../data/...`.

### `financegraph` — corpus → IR JSON

Documented usage in `cmd/financegraph/main.go`:

```bash
cd go
go run ./tracer_kb/cmd/financegraph \
  -py "../data/File/financial_functions_03-04-2026_1 (4).py" \
  -out ../data/graph/finance_graph_ir.json
```

Optional enriched overlay and slice (see `-enriched`, `-slice`, `-slice-seeds`, `-slice-out` in `-h`).

### `enrich` — LLM enrichment over IR

Requires `--rag` and `--queries`. Example from `cmd/enrich/main.go` (paths adjusted for `cwd=go/`):

```bash
cd go
go run ./tracer_kb/cmd/enrich \
  --ir "../data/graph/finance_graph_ir.json" \
  --rag ../rag_index.json \
  --queries ../batch_queries.json \
  --output ../variable_enrichment.json
```

Set `ANTHROPIC_API_KEY`. Checkpoints default under `data/enrichment/checkpoints` **relative to cwd** — use `--checkpoint ../data/enrichment/checkpoints` when running from `go/`.

### `enrichment_bridge` — enrichment → legacy enriched JSON

```bash
cd go
go run ./tracer_kb/cmd/enrichment_bridge \
  --enrichment ../variable_enrichment_with_rag.json \
  --ir ../data/graph/finance_graph_ir.json \
  --output ../data/enriched/enriched_graph.json
```

### `constraint_graph` — IR + enrichment → constraint JSON

```bash
cd go
go run ./tracer_kb/cmd/constraint_graph \
  --ir ../data/graph/finance_graph_ir.json \
  --enrichment ../variable_enrichment_with_rag.json \
  --output ../constraint_graph_ir.json
```

Enrichment is optional in **`internal/constraint`**: pass **`--enrichment=`** (empty value) to build from IR only; the flag default is `variable_enrichment_with_rag.json` relative to **cwd**.

### Variable-centric graph (`build_variable_graph.py`)

Rebuild after `tracer_kb_graph_full.json` changes. Produces **`data/graph/tracer_kb_variable_graph.json`** (`tracer_variable_graph_v1`): primary **variable** nodes (canonical IDs from `analysis.variable_candidates` plus synthetic `var:*` for unmapped params), with **`EQUATION_INPUTS_VARIABLE`**, **`EQUATION_OUTPUTS_VARIABLE`**, and IR-derived **`FEEDS_INTO`** / **`SHARED_INPUT`** edges (only between equations present in the export).

```bash
python scripts/build_variable_graph.py
python scripts/build_variable_graph.py --limit 100   # smoke subset
cargo run --release --bin variable_graph_summarize -- data/graph/tracer_kb_variable_graph.json
```

Use **Graph source → Variable graph** in `graph-viewer` after copying this file to **`graph-viewer/public/tracer_kb_variable_graph.json`**.

### DKG JSON — Python decompose, Rust shard, Go LLM agent

1. **Build DKG-shaped JSON** from the full graph (writes `data/graph/dkg_enriched.json`):

   ```bash
   python scripts/decompose_and_enrich.py
   python scripts/decompose_and_enrich.py --limit 20   # smoke
   ```

2. **Optional: shard** for parallel LLM workers (each shard keeps only variables referenced by its equations):

   ```bash
   cargo run --release --bin dkg_shard -- split data/graph/dkg_enriched.json data/graph/dkg_shards 8
   ```

3. **Fill `reasoning_trace` and `cross_validation.test_vectors`** with **`dkg_llm_agent`** (Anthropic; same client pattern as **`enrich`**). Checkpoints default under `--checkpoint`.

   Whole file:

   ```bash
   cd go
   go run ./tracer_kb/cmd/dkg_llm_agent \
     --input ../data/graph/dkg_enriched.json \
     --output ../data/graph/dkg_enriched_llm.json \
     --checkpoint ../data/graph/dkg_llm_checkpoints
   ```

   Per-shard (after split): run **`dkg_llm_agent`** with `--input` / `--output` / `--checkpoint` per shard (e.g. parallel `xargs -P` or background jobs), then **merge** shards:

   ```bash
   cargo run --release --bin dkg_shard -- merge data/graph/dkg_shards data/graph/dkg_merged.json
   ```

   Use **`--force-all`** to re-run every equation. Requires **`ANTHROPIC_API_KEY`**.

### RAG + ontology tags (Python, three-stage pipeline)

Three-stage tag assignment aligned with `docs/knowledge-agent/` ontology:

| Stage | What | Cost |
|-------|------|------|
| **1. Harvest** | Deterministic keyword/constraint mining from enrichment + IR domain | Zero API |
| **2. Embed-filter** | Cosine-rank equation vectors vs `tracer_kb.graph.enums` prototypes (`qwen/qwen3-embedding-8b`) | ~803 embed calls |
| **3. LLM-classify** | Gemini Flash confirms/rejects candidates; Claude Opus arbitrates low-confidence items | ~803 Gemini + ~N Claude |

Each tag carries provenance: `harvest`, `embed`, `llm`, `harvest+llm`, `embed+llm`.

Requires **`OPENROUTER_API_KEY`** (embeddings + Gemini) and **`ANTHROPIC_API_KEY`** (Claude arbiter). Install: `pip install -e ".[ontology]"`.

```bash
export OPENROUTER_API_KEY=...
export ANTHROPIC_API_KEY=...
python scripts/node_rag_ontology_tags.py \
  --ir data/graph/finance_graph_ir.json \
  --enrichment variable_enrichment_with_rag.json \
  --lancedb lancedb \
  --constraint-graph constraint_graph_ir.json \
  --out data/graph/node_rag_ontology_tags.json
```

Use `--skip-llm` for embedding-only mode (fast, no Gemini/Claude cost). Use `--no-constraint-graph` or `--no-enrichment` if artifacts are missing. Prototype embeddings cached under `data/graph/.cache/rag_ontology/`.

### `ingest` — full pipeline

Flags: `-csv`, `-py`, `-limit` (see `-h`). Example with Python corpus:

```bash
cd go
export NEO4J_SKIP=1
# Set API keys per cmd/ingest/main.go header when not skipping LLM-backed stages.
go run ./tracer_kb/cmd/ingest -py "../data/File/financial_functions_03-04-2026_1 (4).py" -limit 5
```

**Smoke without Neo4j:** `NEO4J_SKIP=1` or `true`. Graph writes are discarded; DuckDB files still default to `pipeline_checkpoint.db` and `grounding_cache.db` under **current working directory** unless overridden.

### `notebooklm_enterprise_push_finance` / `nlm_test_query`

- **Enterprise push:** GCP Application Default Credentials; see flags in `cmd/notebooklm_enterprise_push_finance/main.go` (`-project`, `-notebook`, `-py`, …).
- **MCP smoke:** `go run ./tracer_kb/cmd/nlm_test_query` from `go/`; optional query as argv; `NOTEBOOKLM_NOTEBOOK_ID` overrides default notebook.

---

## Rust (optional)

From repo root:

```bash
cargo test -q
# IR → analyzed JSON (see file header in rust/src/bin/finance_graph_analyze.rs for 2-arg vs 3-arg)
cargo run --bin finance_graph_analyze -- data/graph/finance_graph_ir.json data/graph/finance_graph_analyzed.json
# DKG split/merge for parallel Go LLM workers (see Go section above)
cargo run --release --bin dkg_shard -- split data/graph/dkg_enriched.json data/graph/dkg_shards 8
```

E2E wrapper: set `TRACER_E2E_SUBPROCESS=1` and run pytest (see `tests/python/e2e/test_subprocess_quality_gate.py`).

---

## Python tests

```bash
pytest tests/python/unit -q
pytest tests/python -q   # full tree per pyproject markers
```

---

## Common failure modes

| Symptom | Likely cause |
|---------|----------------|
| `required env var NEO4J_URI is not set` | Unset `NEO4J_SKIP` while Neo4j is not configured |
| SymPy / render errors during ingest | Service not running or wrong `SYMPY_SERVICE_ADDR` |
| `go: cannot find main module` | Ran `go run` from `go/tracer_kb` — use **`cd go`** |
| Wrong default IR path in enrich | Defaults are relative to **cwd**; pass explicit `--ir ../data/graph/...` from `go/` |

---

## Further reading

- Env and model routing details: `go/tracer_kb/cmd/ingest/main.go` (top-of-file comment block).
- Product/spec context: [CLAUDE.md](../CLAUDE.md).
- Doc index: [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md).
