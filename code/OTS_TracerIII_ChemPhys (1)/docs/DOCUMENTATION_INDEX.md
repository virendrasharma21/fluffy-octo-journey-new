# Documentation index

Single entry page for human-written docs in this repo. **Implementation details** for CLIs: `go/tracer_kb/cmd/*/main.go` usage headers and [OPERATIONS.md](OPERATIONS.md).

| Document | Purpose |
|----------|---------|
| [CLAUDE.md](../CLAUDE.md) | Product thesis, RLVR pipeline, target vs implemented scope, invariants |
| [ONBOARDING.md](../ONBOARDING.md) | New contributor read order and first commands |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System map: Go / Python / Rust, data flow, packages, env summary |
| [OPERATIONS.md](OPERATIONS.md) | Runbooks: SymPy service, `go run` examples, tests, troubleshooting |
| [knowledge-agent/README.md](knowledge-agent/README.md) | Semantic ontology batches 01–04 (node kinds, edges) |
| [knowledge-agent/batch-01-nodes-edges.md](knowledge-agent/batch-01-nodes-edges.md) | Computational layer |
| [knowledge-agent/batch-02-governance-nodes-edges.md](knowledge-agent/batch-02-governance-nodes-edges.md) | Governance layer |
| [knowledge-agent/batch-03-epistemic-nodes-edges.md](knowledge-agent/batch-03-epistemic-nodes-edges.md) | Epistemic layer |
| [knowledge-agent/batch-04-contextual-nodes-edges.md](knowledge-agent/batch-04-contextual-nodes-edges.md) | Contextual layer |
| [spec/domain-knowledge-graph-spec.md](spec/domain-knowledge-graph-spec.md) | **Complete formal spec for Graph 1 (Domain Knowledge Graph)** — 9 node types, 35 edge types, 24 invariants, RL framing, variable decomposition process, and the 9 rubric parent categories |
| [GAP_ANALYSIS_BINDING_GRAPH_FRAMEWORK.md](GAP_ANALYSIS_BINDING_GRAPH_FRAMEWORK.md) | Repo reality vs binding-graph / maze framework; what exists vs missing |
| [slice-algorithms.json](slice-algorithms.json) | Slice selection algorithms spec (not fully implemented in Go IR path) |
| [tracer-iii-architecture-viz.html](tracer-iii-architecture-viz.html) | Browser architecture diagram |
| [design/python-go-linking-bus.md](design/python-go-linking-bus.md) | **Design:** Python/Go bus for budgeted LLM barebones links, variables, skeleton steps, limitations (bullet-oriented) |
| [design/barebones-test-case.md](design/barebones-test-case.md) | **Design:** Minimum RLVR test-case schema (slice, intent, inputs, per-step GT + rubric—no narrative) |

**Tests as documentation:** `tests/python/` (pytest), `tests/json_schema_conformance.rs`, `tests/rust_project_smoke.rs`; e2e subprocess gates under `tests/python/e2e/`.

**Agent/editor config:** `.cursor/rules/`, `.cursor/rules/Codex.mdc` — tooling conventions, not a substitute for the docs above.

There is no root `AGENTS.md` at time of writing.
