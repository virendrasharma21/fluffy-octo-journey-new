# Tracer III

RLVR-oriented financial knowledge tooling: Go orchestration (`go/tracer_kb`), Python packages (`python/tracer_iii`, `python/tracer_kb`), semantic ontology specs (`docs/knowledge-agent/`), and optional Rust utilities.

## Quick links

- **Product thesis, pipeline, and invariants:** [CLAUDE.md](CLAUDE.md)
- **Onboarding:** [ONBOARDING.md](ONBOARDING.md)
- **Architecture & data flow:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **How to run CLIs and services:** [docs/OPERATIONS.md](docs/OPERATIONS.md)
- **All doc entry points:** [docs/DOCUMENTATION_INDEX.md](docs/DOCUMENTATION_INDEX.md)

## Install (Python)

```bash
pip install -e ".[dev,sympy-service]"
```

Go module root: **`go/`** (`go run ./tracer_kb/cmd/<command>`).
