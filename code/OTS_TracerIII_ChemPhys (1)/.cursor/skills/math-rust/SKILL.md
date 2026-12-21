---
name: math-rust
description: Production numerics in Rust—nalgebra and faer for LA, ndarray for tensors, num-* and arbitrary integers/rationals, petgraph for graphs, uom for units, good_lp and argmin for optimization, simba for algebraic traits, serde for interchange, pyo3 for Python embedding. Use when memory safety, performance, compile-time dimensions, or FFI to Python matter.
---

# Rust math stack (Archimedes lane 5)

## Route here when

- Shipping numerics to production with hard safety/perf requirements.
- Compile-time matrix dimensions or unit dimensions must not drift (`nalgebra`, `uom`).
- Fast graph kernels with controlled memory (`petgraph`).
- Exact rationals/bigints in service code (`num-rational`, `num-bigint`).
- Exposing kernels to Python: core in Rust, thin PyO3 boundary.

## Core crates

| Area | Crates |
|------|--------|
| Dense LA | `nalgebra`, `faer` |
| ND arrays | `ndarray` |
| Numbers | `num-bigint`, `num-rational`, `num-complex`, `num-traits` |
| Graphs | `petgraph` |
| Units | `uom` |
| Abstract structure | `simba` (trait-level algebra) |
| LP | `good_lp` |
| Optimization | `argmin` |
| RNG | `rand`, `rand_distr` |
| Interchange | `serde`, `serde_json` |
| Python FFI | `pyo3` |

## Heuristic shortcuts

- Static size known at compile time → prefer `nalgebra` static shapes.
- Need raw speed on *dense* LA → benchmark `faer` vs `nalgebra` for your size regime.
- Dimensional analysis bugs unacceptable → `uom` at boundaries.

## Verification

- Cross-check against Julia `LinearAlgebra` or Python `numpy`/`scipy` on reference instances.
- For LP/MIP, validate small instances against another solver (HiGHS/Gurobi/etc.) via `good_lp` backend.

## Multi-language

- **Python prototype → Rust ship:** keep API surfaces small; test parity on golden vectors.
- **Go services calling Rust:** prefer serialized contracts (serde) or stable C ABI if required—document precision expectations.
