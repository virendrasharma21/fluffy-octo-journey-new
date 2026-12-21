# Onboarding — Tracer III

Short path for contributors. Deep product and RLVR semantics: [CLAUDE.md](CLAUDE.md). Operations and exact CLI invocations: [docs/OPERATIONS.md](docs/OPERATIONS.md).

## Read order

1. [CLAUDE.md](CLAUDE.md) — what the system is for, pipeline invariants, what is **target** vs **implemented**.
2. [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — where code lives and how artifacts flow.
3. [docs/OPERATIONS.md](docs/OPERATIONS.md) — run SymPy service, Go commands, tests.
4. [docs/knowledge-agent/README.md](docs/knowledge-agent/README.md) — semantic ontology (docs-only schema; distinct from `finance_graph_ir.json`).
5. [docs/GAP_ANALYSIS_BINDING_GRAPH_FRAMEWORK.md](docs/GAP_ANALYSIS_BINDING_GRAPH_FRAMEWORK.md) — optional: reconciles theory docs with repo reality.

## Where code lives

| Area | Path |
|------|------|
| Go module (`tracer-iii/orchestrator`) | `go/` — commands under `go/tracer_kb/cmd/` |
| Go libraries | `go/tracer_kb/internal/` |
| Python (`tracer-iii` package) | `python/tracer_iii/`, `python/tracer_kb/` (see root `pyproject.toml`) |
| Rust | `rust/`, manifest [Cargo.toml](Cargo.toml) |
| Ontology markdown | `docs/knowledge-agent/` |
| Large corpora / generated graphs | `data/` (often gitignored or local) |

## First build / test commands

**Python** (from repo root):

```bash
pip install -e ".[dev,sympy-service]"
pytest tests/python/unit -q
```

**Go** (from `go/`):

```bash
cd go && go test ./...
```

**Rust** (from repo root):

```bash
cargo test -q
```

Optional cross-language gate: `TRACER_E2E_SUBPROCESS=1 pytest tests/python/e2e -q` (requires Go + Rust + Python paths as in tests).

## First useful CLI

Deterministic IR from the finance Python corpus (no Neo4j, no LLM):

```bash
cd go
go run ./tracer_kb/cmd/financegraph -py "../path/to/financial_functions_*.py" -out ../data/graph/finance_graph_ir.json
```

## Doc index

[docs/DOCUMENTATION_INDEX.md](docs/DOCUMENTATION_INDEX.md)
