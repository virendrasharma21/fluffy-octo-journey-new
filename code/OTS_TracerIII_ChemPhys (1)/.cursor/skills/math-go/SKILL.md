---
name: math-go
description: Go for concurrent math orchestration and services—gonum (mat, stat, optimize, graph, integrate, plot), structured concurrency (conc), rate limits, shopspring/decimal for financial exact decimals, uint128 for widened integer arithmetic. Use when fanning out independent computations, building math microservices, or deploying low-latency coordinators over Wolfram/Julia/Python workers.
---

# Go math stack (Archimedes lane 6)

## Route here when

- Many **independent** numeric jobs need goroutine-level parallelism and clean cancellation.
- A stable **HTTP/gRPC** tier orchestrates CAS engines, GPU workers, or hybrid pipelines.
- **Decimal** money semantics forbid binary float (`shopspring/decimal`).
- Wider-than-64 bit unsigned arithmetic without big.Int overhead where uint128 suffices.
- Plotting or simple analysis in Go services (`gonum/plot`).

## Core modules / libraries

| Area | Library |
|------|---------|
| Dense LA | `gonum.org/v1/gonum/mat` |
| Statistics | `gonum.org/v1/gonum/stat` |
| Optimization | `gonum.org/v1/gonum/optimize` |
| Graphs | `gonum.org/v1/gonum/graph` |
| Quadrature | `gonum.org/v1/gonum/integrate` |
| Plotting | `gonum.org/v1/gonum/plot` |
| Concurrency patterns | `github.com/sourcegraph/conc` |
| Rate limit outbound APIs | `golang.org/x/time/rate` |
| Financial decimals | `github.com/shopspring/decimal` |
| UInt128 | `github.com/lukechampine/uint128` |

## Heuristic shortcuts

- CPU-light coordination + fan-out fan-in → Go + `conc`.
- Heavy LA belongs in Rust/Julia; Go **coordinates** and aggregates.
- Call Wolfram Cloud / local kernels / Python workers from Go with explicit timeouts and retries.

## Verification

- Golden tests against reference implementations (Julia/Python) on small deterministic inputs.
- For decimals: property tests on rounding modes and scale.

## Multi-language

- **Coordinator pattern:** Go owns HTTP/RPC; Rust/Julia/Python own kernels.
- **Do not** implement deep CAS in Go—delegate to WL/SymPy/Sage as appropriate.
